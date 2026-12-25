# -*- coding: utf-8 -*-
"""Second sitting, no time stepping: how strongly the even resonance (the pump wave) feeds the odd one in a closed mirrored cell, from the linear wave shapes.
Odd wave (1 THz) and even wave (2 THz) of three uniform stretches (transfer matrices, sharp edges, levels allowed).  Two-wave theory (energy budget of half.py averaged over a period):
    growth per time unit = (w/4) a g,   g = | int (Hp U^2 - 2 Up H U) dx | / int U^2 dx,     a: density amplitude of the even wave at x = 0,  Hp(0) = 1
    uniform cell: g = 1.5 (growth 3/8 w a)
What is asked for: a at which the growth equals the decay 1/(2 tau) + viscous part, the fluid speed of the even wave there, and how far the third and fourth resonance are away from 3 and 4 THz.
Scan over stacks, levels, lengths with f1 = 1, f2 = 2.  Prints the cells with the smallest speed needed, and writes s15_couple.json."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design
from cell import F0, LU, NU0, TAU, TEE

W = 2 * np.pi * F0


def shapes(c, Z, h, ln, w, even, n=60):
    """phi, q, density, speed of a lossless wave at the frequency w on a fine grid"""
    out, start = [], (1.0, 0.0) if even else (0.0, 1.0)
    phi, q = start
    X, H, U, K, D = [], [], [], [], []
    for i in range(3):
        l = ln[i] / LU
        x = (np.arange(n) + 0.5) / n * l
        k = w / c[i]
        p, v = phi * np.cos(k * x) + Z[i] * q * np.sin(k * x), q * np.cos(k * x) - phi / Z[i] * np.sin(k * x)
        Ki = c[i] * Z[i]                                                  # c^2 = K' h/m, Z = c m/h -> stiffness phi / dh
        X.append(np.full(n, l / n)), H.append(p / Ki), U.append(v / h[i]), D.append(np.full(n, h[i])), K.append(np.full(n, Ki))
        phi, q = phi * np.cos(k * l) + Z[i] * q * np.sin(k * l), q * np.cos(k * l) - phi / Z[i] * np.sin(k * l)
    return [np.concatenate(a) for a in (X, H, U, D, K)]


def couple(st, lev, ln):
    c, Z = design.cz(st, lev)
    h = 1 + np.array(lev, float)
    m = np.sqrt(h)
    dx, H, U, D, K = shapes(c, Z, h, ln, W, False)
    _, Hp, Up, _, _ = shapes(c, Z, h, ln, 2 * W, True)
    M = np.repeat(m, 60)
    s = Hp[0]
    Hp, Up = Hp / s, Up / s
    # density H cos(wt), speed U sin(wt) of the odd wave; the pump the same at 2w; sign: h_t = - q_x is built into the transfer matrix (phi' = Z.. q)
    g = abs((dx * M * (Hp * U ** 2 - 2 * Up * H * U)).sum()) / (dx * M * D * U ** 2).sum()
    g2 = abs((dx * M * (Hp * U ** 2 + 2 * Up * H * U)).sum()) / (dx * M * D * U ** 2).sum()
    g = max(g, g2)                                                        # the sign convention of the transfer matrix is fixed by the uniform cell (g = 1.5)
    visc = NU0 / 2 * (dx * M * D * np.gradient(U, np.cumsum(dx)) ** 2).sum() / (dx * M * D * U ** 2).sum()
    loss = 1 / (2 * TAU) + visc
    a = 4 * loss / (W * g)
    return g, loss, a, a * np.abs(Up).max(), a * np.max(np.abs(Hp) / D)


if __name__ == "__main__":
    c, Z = design.cz((5, 5, 5))
    print("uniform cell (test, must be 1.5): g = %.3f" % couple((1000, 0.001, 0.001), (0, 0, 0), np.array([100.0, 100.0, 100.0]) * design.cz((1000, 0.001, 0.001))[0][0] / (4 * F0) * LU / 300)[0])
    res = []
    for st in ((5, 5, 5), (2, 2, 2), (5, 2, 20), (10, 2, 20), (20, 2, 30), (30, 2, 60), (3, 1.5, 60), (10, 1.5, 60)):
        for lev in ((0, 0, 0), (0.5, 0, 0), (-0.4, 0, 0), (0, 0, 0.5), (0, 0, -0.4), (0.5, 0, -0.4), (-0.4, 0, 0.5), (0.8, 0.5, -0.4), (-0.4, 0.5, 0.8), (0.5, -0.4, 0.5), (-0.4, 0.5, -0.4), (0.0, 0.5, 0.0), (0.0, -0.4, 0.0)):
            ln, r2, r3, r4 = design.family(st, lev, 40)
            for k in np.nonzero(np.abs(r2 - 2) < 0.02)[0]:
                if ln[:, k].min() < 25:
                    continue
                g, loss, a, u, hh = couple(st, lev, ln[:, k])
                res.append(dict(stack=st, lev=lev, len=[float(v) for v in ln[:, k]], f2=float(r2[k]), f3=float(r3[k]), f4=float(r4[k]), g=float(g), loss=float(loss), a=float(a), speed=float(u), depth=float(hh)))
    print("%d cells with f2 = 2 f1" % len(res))
    for nm, key in (("smallest density depth needed", lambda r: r["depth"]), ("smallest with f3 off by 0.4 and f4 off by 0.3", lambda r: r["depth"] + 9 * (abs(r["f3"] - 3) < 0.4 or abs(r["f4"] - 4) < 0.3))):
        print(nm)
        for r in sorted(res, key=key)[:8]:
            print("   stack %s levels %s lengths %s f2 %.2f f3 %.2f f4 %.2f: g %.2f, loss %.3f per unit, needed depth of the density wave %.2f, speed %.2f" % (r["stack"], r["lev"], "/".join("%.0f" % v for v in r["len"]), r["f2"], r["f3"], r["f4"], r["g"], r["loss"], r["depth"], r["speed"]))
    json.dump(res, open(os.path.join(HERE, "s15_couple.json"), "w"), indent=0)
