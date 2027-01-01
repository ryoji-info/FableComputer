# -*- coding: utf-8 -*-
"""g_noise.py: read errors switched on during training, on the graphics card (PLAN8.md, Section 7, D3 (d)).

A port of the first sitting's noise8.py: the same four kinds and sizes, the same chip patterns for the same seed (drawn on the
processor, then moved to the card); the per-step random numbers come from a generator on the card.
  a8      level = sigma_cell in steps: normal noise as an unrounded read of the whole activation gives it (version A8)
  counts  level = rate p of wrong reads of rows of 16 (version D16, parity): every read off by one valid spacing with probability p
  chip    level = rms length error of the arms in per cent (0.85 ps): one fixed pattern of cell errors, the same in every step,
          taken by version A8 as wrong weights, together with the noise of hot arms (0.0208 steps)
  chips   as chip, but a new pattern in every step
The error is a constant for the gradient (straight through).  Label: a small ternary network (one program)."""
import math
import numpy as np
import torch
import torch.nn.functional as F
import net8

SLOPE = {"H": -0.03265340123718982, "L": -0.02430738074257282}      # as noise8.py: arch\error_model.json, unequal_arms, 0.85 ps, steps per 1 %
HOT = 0.5 / 24


def _scales(x, W):
    N = x.shape[-1]
    d = x.reshape(-1, N // 32, 32).abs().amax(-1) / 255.0
    s = W.view(W.shape[0], -1, 128).abs().amax(-1)
    return d, s


def chip_pattern(shapes, seed, device):
    """as noise8.chip_pattern (processor generator seeded with seed + 1), moved to the device"""
    g = torch.Generator(); g.manual_seed(int(seed) + 1)
    return {name: (torch.randn(shape, generator=g).to(device), torch.randn(shape, generator=g).to(device)) for name, shape in shapes}


def chip_offsets(trits, pattern, pct):
    t = trits
    zh = ((t == 0).cumsum(1) % 2 == 1)
    PH = (t == 1) | ((t == 0) & zh); NH = (t == -1) | ((t == 0) & zh)
    eP, eN = pattern
    return (torch.where(PH, SLOPE["H"], SLOPE["L"]) * eP - torch.where(NH, SLOPE["H"], SLOPE["L"]) * eN) * pct


def switch_on(net, kind, level, seed):
    dev = next(net.parameters()).device
    gen = torch.Generator(device=dev); gen.manual_seed(int(seed))
    rng = np.random.default_rng(int(seed))
    fixed = chip_pattern([(n, tuple(l.w.shape)) for n, l in net.lins()], seed, dev) if kind == "chip" else {}

    def offsets(l, key, pct):
        w = l.w.detach()
        pat = key if key is not None else (torch.randn(w.shape, generator=gen, device=dev), torch.randn(w.shape, generator=gen, device=dev))
        return chip_offsets(net8.ternarise(w)[0].view_as(w), pat, pct)

    def make(name, l):
        def f(y, x, W):
            with torch.no_grad():
                d, s = _scales(x, W)
                sig = level if kind == "a8" else HOT if kind in ("chip", "chips") else 0.0
                e = 0
                if sig:
                    v = 255.0 * sig * math.sqrt(32) * torch.sqrt((d ** 2).view(d.shape[0], -1, 4).sum(-1) @ (s ** 2).T)
                    e = (torch.randn(v.shape, generator=gen, device=dev) * v).view_as(y)
                if kind in ("chip", "chips"):
                    o = offsets(l, fixed.get(name), level)
                    e = e + F.linear(x, o * s.repeat_interleave(128, 1))
                if kind == "counts":
                    P, B = d.shape; M = W.shape[0]
                    n = int(rng.poisson(float(P * M * B * 2 * 8 * level)))
                    ee = torch.zeros(P * M, device=dev)
                    if n:
                        i = torch.randint(0, P, (n,), generator=gen, device=dev); m = torch.randint(0, M, (n,), generator=gen, device=dev)
                        b = torch.randint(0, B, (n,), generator=gen, device=dev)
                        pl = 2.0 ** (1 + torch.randint(0, 8, (n,), generator=gen, device=dev)) * (2.0 * torch.randint(0, 2, (n,), generator=gen, device=dev) - 1)
                        ee.index_add_(0, i * M + m, pl * d[i, b] * s[m, b // 4])
                    e = ee.view_as(y)
            return y + e
        return f

    for n, l in net.lins():
        l.noise = make(n, l)
