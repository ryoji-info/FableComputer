# -*- coding: utf-8 -*-
"""Growth of a small odd wave on top of the even periodic state that a set of even voltages makes (mirrored cell), and the onset of it.

grow(rows, ...): every row starts with a small odd wave.  After every carrier period the state is split into its even and its odd part (x -> -x) and the odd part is scaled back to a fixed small
size, so it stays linear and never comes near rounding (power iteration for the leading Floquet multiplier of the odd waves).  The natural log of the scale factor is the growth in that period.
    rate   mean growth per period over the last `last` periods;  spread  largest minus smallest of them (a converged row has a small spread)
    u      largest fluid speed of the last period (the odd part is too small to matter), urun the largest of the whole run, hmin lowest density of the last period
    C1, C2 1-THz and 2-THz parts of the density at x = 0;  E1, E2 the same for the even part at the ends (density minus what the gates ask for)
    odd    sizes of the odd wave at the ends at 0, 1, 2 and 3 times the base frequency (which harmonic carries it)
    phase  phase of the odd 1-THz wave (degrees); lock: change of it in the last period (0: the odd wave is locked to the pump)
(The first version of this file fitted log|Z| from a seed of 1e-6; at 0.40 ps that fell below rounding inside the fit window.  Its results are kept as invalid_d2_onset_m3.json and not used.)"""
import json
import math
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cell import *

CON = {"none": {}, "c50": dict(gc=0.1650, lc=50.0), "c220": dict(gc=0.7258, lc=220.0)}


def split(c):
    """even and odd part of the state under x -> -x (h and P: value; q: a current, so its odd-wave part is the one that keeps its sign)"""
    hf, qf, Pf = c.h.flip(0), c.q.flip(0), c.P.flip(0)
    return (0.5 * (c.h + hf), 0.5 * (c.q - qf), 0.5 * (c.P + Pf)), (0.5 * (c.h - hf), 0.5 * (c.q + qf), 0.5 * (c.P - Pf))


def odd_norm(c, o):
    dx = torch.tensor(c.g.dx)
    return torch.sqrt((dx * (c.mK * o[0] ** 2 + (0.5 * (o[1][1:] + o[1][:-1])) ** 2)).sum(0))


def grow(rows, m=3, nper=18, last=5, ramp=6.0, dt_factor=1.0, f0=F0, block=256, envs=None, size=1e-6, npp=None):
    out = []
    for a in range(0, len(rows), block):
        rr = [dict(r, seed=size) for r in rows[a:a + block]]
        c = Run("mirror", rr, m, f0=f0, dt_factor=dt_factor, envs=envs or {"cw": cw(ramp)}, npp=npp)
        logs, before = [], [odd_norm(c, split(c)[1])]
        first = before[0].clone()

        def hook(per, Z, umax):
            e, o = split(c)
            nn = odd_norm(c, o)
            logs.append(torch.log(nn / before[0]).numpy().copy())
            f = first / torch.clamp(nn, min=1e-300)
            for full, ev, od in zip((c.h, c.q, c.P), e, o):
                full.copy_(ev + f * od)
            before[0] = first
            return False
        r = c.go(nper, stop=hook)
        G = np.array(logs)
        z = r["odd"][1]
        for i in range(len(rr)):
            dead = not np.isnan(r["dead"][i])
            g = G[-last:, i]
            p1, p2 = np.degrees(np.angle(z[-1, i])), np.degrees(np.angle(z[-2, i]))
            out.append(dict(rate=float("nan") if dead else float(g.mean()), spread=float("nan") if dead else float(np.ptp(g)), phase=float(p1), lock=float((p1 - p2 + 180) % 360 - 180),
                            u=float(r["umax"][-1, i]), urun=float(r["umax"][:, i].max()), hmin=float(r["hmin"][-1, i]), hminrun=float(r["hmin"][:, i].min()), dead=dead,
                            C1=float(abs(r["Z"]["C"][1][-1, i])), C2=float(abs(r["Z"]["C"][2][-1, i])), E1=float(abs(r["even"][1][-1, i])), E2=float(abs(r["even"][2][-1, i])),
                            settled=float(abs(r["Z"]["C"][2][-1, i] - r["Z"]["C"][2][-2, i])), odd=[float(abs(r["odd"][k][-1, i])) for k in range(4)]))
    return out


def zero(x, g):
    """first crossing from decay to growth, by a straight line"""
    for i in range(len(x) - 1):
        if g[i] < 0 <= g[i + 1]:
            return x[i] - g[i] * (x[i + 1] - x[i]) / (g[i + 1] - g[i])
    return None


def at(x, y, x0):
    return float(np.interp(x0, x, y))
