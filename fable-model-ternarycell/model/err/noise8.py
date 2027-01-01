# -*- coding: utf-8 -*-
"""noise8.py: read errors switched on during training (PLAN8.md, Section 7, D3 (d)).
A function (y, x, W) -> y + error is hung into every ternary matrix of net8.Net.  x is already in 8-bit blocks (odd form), so the
block scale is d' = max|x| / 255; W = t * s, so the group scale is s = max|W| of the group.  The error is a constant for the
gradient (straight through).

  a8      level = sigma_cell in steps: normal noise as an unrounded read of the whole activation gives it (version A8)
  counts  level = rate p of wrong reads of rows of 16 (version D16, parity): every read off by one valid spacing with probability p
  chip    level = rms length error of the arms in per cent (0.85 ps): one fixed pattern of cell errors, the same in every step,
          taken by version A8 as wrong weights, together with the noise of hot arms (0.0208 steps)
  chips   as chip, but a new pattern in every step"""
import math
import torch
import torch.nn.functional as F

SLOPE = {"H": -0.03265340123718982, "L": -0.02430738074257282}      # arch\error_model.json, unequal_arms, 0.85 ps, steps per 1 %
HOT = 0.5 / 24


def _scales(x, W):
    N = x.shape[-1]
    d = x.view(-1, N // 32, 32).abs().amax(-1) / 255.0
    s = W.view(W.shape[0], -1, 128).abs().amax(-1)
    return d, s


def chip_pattern(shapes, seed):
    """length errors of the arms of one chip (in units of the rms): for every matrix in the order of net.lins(), first eP [M, N],
    then eN [M, N], from torch.Generator seeded with seed + 1"""
    g = torch.Generator(); g.manual_seed(int(seed) + 1)
    out = {}
    for name, shape in shapes:
        out[name] = (torch.randn(shape, generator=g), torch.randn(shape, generator=g))
    return out


def chip_offsets(trits, pattern, pct):
    """cell errors in steps from the trits [M, N] of a matrix and its pattern (0.85 ps slopes)"""
    t = trits
    zh = ((t == 0).cumsum(1) % 2 == 1)
    PH = (t == 1) | ((t == 0) & zh); NH = (t == -1) | ((t == 0) & zh)
    eP, eN = pattern
    return (torch.where(PH, SLOPE["H"], SLOPE["L"]) * eP - torch.where(NH, SLOPE["H"], SLOPE["L"]) * eN) * pct


def switch_on(net, kind, level, seed):
    gen = torch.Generator(); gen.manual_seed(int(seed))
    fixed = chip_pattern([(n, tuple(l.w.shape)) for n, l in net.lins()], seed) if kind == "chip" else {}

    def offsets(l, key, pct, g):
        w = l.w.detach()
        pat = key if key is not None else (torch.randn(w.shape, generator=g), torch.randn(w.shape, generator=g))
        return chip_offsets(net_ternarise(w), pat, pct)

    def make(name, l):
        def f(y, x, W):
            with torch.no_grad():
                d, s = _scales(x, W)
                sig = level if kind == "a8" else HOT if kind in ("chip", "chips") else 0.0
                e = 0
                if sig:
                    v = 255.0 * sig * math.sqrt(32) * torch.sqrt((d ** 2).view(d.shape[0], -1, 4).sum(-1) @ (s ** 2).T)
                    e = (torch.randn(v.shape, generator=gen) * v).view_as(y)
                if kind in ("chip", "chips"):
                    o = offsets(l, fixed.get(name), level, gen)
                    e = e + F.linear(x, o * s.repeat_interleave(128, 1))
                if kind == "counts":
                    P, B = d.shape; M = W.shape[0]
                    n = int(torch.poisson(torch.tensor(float(P * M * B * 2 * 8 * level), dtype=torch.float64), generator=gen))
                    e = torch.zeros(P * M)
                    i = torch.randint(0, P, (n,), generator=gen); m = torch.randint(0, M, (n,), generator=gen); b = torch.randint(0, B, (n,), generator=gen)
                    pl = 2.0 ** (1 + torch.randint(0, 8, (n,), generator=gen)) * (2.0 * torch.randint(0, 2, (n,), generator=gen) - 1)
                    e.index_add_(0, i * M + m, pl * d[i, b] * s[m, b // 4]); e = e.view_as(y)
            return y + e
        return f

    import net8

    def net_ternarise(w):
        return net8.ternarise(w)[0].view_as(w)

    for n, l in net.lins():
        l.noise = make(n, l)
