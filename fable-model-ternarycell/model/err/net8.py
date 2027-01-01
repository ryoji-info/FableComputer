# -*- coding: utf-8 -*-
"""net8.py: the small network of lane err (PLAN8.md, Section 7), in the form used for training.

A decoder-only transformer on bytes: RMSNorm before each sub-layer, rotary positions, causal attention, SwiGLU.
All matrices of the attention and MLP layers and the output head are ternary: every group of 128 weights along the inputs
has the values -s, 0, +s (one scale s per group and output), trained with the straight-through method.  The input of every
ternary matrix is turned into 8-bit values in blocks of 32 with one scale per block (the odd form of lane arch's unit8.py:
q' = 2a - 255, a = 0 ... 255, d' = max|x| / 255).  The embedding (a table, no product) and the norm gains stay full precision.
With ternary=False the same network has full-precision matrices and no 8-bit blocks (the reference).

Label: a small ternary network (one program).  Nothing here is the 27-billion-parameter model.
Python: PY_SYS (PyTorch 2.6.0 for the processor), 3 threads.
"""
import os
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "3")
import math
import torch
import torch.nn as nn
import torch.nn.functional as F

GRP, BLK = 128, 32


def ternarise(w):
    """latent weights [M, N] -> (t, s): t in {-1, 0, 1} [M, N/128, 128], s [M, N/128, 1].
    Threshold: half the mean size of the group; scale: mean size of the weights that are kept (least squares for this t)."""
    g = w.view(w.shape[0], -1, GRP)
    a = g.abs().mean(-1, keepdim=True)
    t = torch.clamp(torch.round(g / (a + 1e-12)), -1, 1)
    s = (g * t).sum(-1, keepdim=True) / t.abs().sum(-1, keepdim=True).clamp(min=1)
    return t, s


def block8(x):
    """values of the odd 8-bit form in blocks of 32 (one scale per block), as real numbers"""
    xb = x.reshape(x.shape[:-1] + (-1, BLK))
    d = (xb.abs().amax(-1, keepdim=True) / 255.0)
    d = torch.where(d == 0, torch.ones_like(d), d)
    q = xb / d
    q.add_(255).mul_(0.5).round_().mul_(2).sub_(255).clamp_(-255, 255).mul_(d)
    return q.reshape(x.shape)


class _B8(torch.autograd.Function):
    """block8 forward, identity backward (straight through)"""
    @staticmethod
    def forward(ctx, x):
        return block8(x)

    @staticmethod
    def backward(ctx, g):
        return g


class _T3(torch.autograd.Function):
    """ternary weights forward, identity backward (straight through)"""
    @staticmethod
    def forward(ctx, w):
        t, s = ternarise(w)
        return (t * s).view_as(w)

    @staticmethod
    def backward(ctx, g):
        return g


class Lin(nn.Module):
    """y = x W^T, W [M, N]; the input x has already been put into 8-bit blocks by the caller.
    noise: None or a function (y, x, W) -> y, used by the training with errors switched on"""

    def __init__(self, n, m, ternary, std):
        super().__init__()
        self.w = nn.Parameter(torch.randn(m, n) * std)
        self.ternary = ternary
        self.noise = None

    def forward(self, x):
        W = _T3.apply(self.w) if self.ternary else self.w
        y = F.linear(x, W)
        if self.noise is not None:
            y = self.noise(y, x, W)
        return y


class RMSNorm(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.g = nn.Parameter(torch.ones(d))

    def forward(self, x):
        return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * self.g


def rope_tables(T, hd, base=10000.0):
    f = 1.0 / (base ** (torch.arange(0, hd, 2).float() / hd))
    a = torch.outer(torch.arange(T).float(), f)
    return torch.cos(a), torch.sin(a)


def rope(x, c, s):
    """x [B, H, T, hd]; pairs (first half, second half)"""
    h = x.shape[-1] // 2
    a, b = x[..., :h], x[..., h:]
    return torch.cat((a * c - b * s, a * s + b * c), -1)


class Block(nn.Module):
    def __init__(self, D, H, FF, L, ternary, drop):
        super().__init__()
        self.H, self.hd = H, D // H
        std = 0.02 * (256 / D) ** 0.5
        out = std / math.sqrt(2 * L)
        self.n1, self.n2 = RMSNorm(D), RMSNorm(D)
        self.q, self.k, self.v = Lin(D, D, ternary, std), Lin(D, D, ternary, std), Lin(D, D, ternary, std)
        self.o = Lin(D, D, ternary, out)
        self.gate, self.up = Lin(D, FF, ternary, std), Lin(D, FF, ternary, std)
        self.down = Lin(FF, D, ternary, out)
        self.drop = drop
        self.b8 = _B8.apply if ternary else (lambda x: x)

    def forward(self, x, c, s):
        B, T, D = x.shape
        h = self.b8(self.n1(x))
        q = rope(self.q(h).view(B, T, self.H, self.hd).transpose(1, 2), c, s)
        k = rope(self.k(h).view(B, T, self.H, self.hd).transpose(1, 2), c, s)
        v = self.v(h).view(B, T, self.H, self.hd).transpose(1, 2)
        a = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        a = self.o(self.b8(a.transpose(1, 2).reshape(B, T, D)))
        x = x + F.dropout(a, self.drop, self.training)
        h = self.b8(self.n2(x))
        m = self.down(self.b8(F.silu(self.gate(h)) * self.up(h)))
        return x + F.dropout(m, self.drop, self.training)


class Net(nn.Module):
    def __init__(self, D=256, L=4, H=4, FF=512, ctx=256, ternary=True, drop=0.0):
        super().__init__()
        self.cfg = dict(D=D, L=L, H=H, FF=FF, ctx=ctx, ternary=ternary)
        self.emb = nn.Parameter(torch.randn(256, D) * 0.02 * (256 / D) ** 0.5)
        self.blocks = nn.ModuleList([Block(D, H, FF, L, ternary, drop) for _ in range(L)])
        self.nf = RMSNorm(D)
        self.head = Lin(D, 256, ternary, 0.02 * (256 / D) ** 0.5)
        self.drop = drop
        self.b8 = _B8.apply if ternary else (lambda x: x)
        c, s = rope_tables(ctx, D // H)
        self.register_buffer("c", c, persistent=False)
        self.register_buffer("s", s, persistent=False)

    def forward(self, idx, targets=None):
        T = idx.shape[1]
        x = F.dropout(F.embedding(idx, self.emb), self.drop, self.training)
        for b in self.blocks:
            x = b(x, self.c[:T], self.s[:T])
        z = self.head(self.b8(self.nf(x)))
        if targets is None:
            return z
        return z, F.cross_entropy(z.view(-1, 256), targets.reshape(-1))

    def lins(self):
        for i, b in enumerate(self.blocks):
            for n in ("q", "k", "v", "o", "gate", "up", "down"):
                yield "b%d.%s" % (i, n), getattr(b, n)
        yield "head", self.head


class Muon(torch.optim.Optimizer):
    """Momentum with an approximately orthogonal update for the matrices (Newton-Schulz, 5 steps); own short form."""

    def __init__(self, params, lr=0.02, momentum=0.95, weight_decay=0.0):
        super().__init__(params, dict(lr=lr, momentum=momentum, weight_decay=weight_decay))

    @torch.no_grad()
    def step(self):
        for g in self.param_groups:
            for p in g["params"]:
                if p.grad is None:
                    continue
                st = self.state[p]
                if "m" not in st:
                    st["m"] = torch.zeros_like(p)
                m = st["m"]
                m.mul_(g["momentum"]).add_(p.grad)
                u = p.grad.add(m, alpha=g["momentum"])
                X = u if u.shape[0] <= u.shape[1] else u.T
                X = X / (X.norm() + 1e-7)
                for _ in range(5):
                    A = X @ X.T
                    BX = A @ X
                    X = 3.4445 * X - 4.7750 * BX + 2.0315 * (A @ BX)
                u = X if u.shape[0] <= u.shape[1] else X.T
                if g["weight_decay"]:
                    p.mul_(1 - g["lr"] * g["weight_decay"])
                p.add_(u, alpha=-g["lr"] * max(1.0, p.shape[0] / p.shape[1]) ** 0.5)
