# -*- coding: utf-8 -*-
"""Lossless free waves of the mirrored cell from transfer matrices of three uniform stretches (sharp edges): a fast tool to choose lengths, and a scan of how far the third resonance can be moved off
three times the first while the second stays at twice the first.  Checked against the free waves of the full program (5/5/5: 1.0067, 2.0270, 3.1317, 4.2537; 2/2/2: 1.0140, 2.0799, 3.2057, 4.3382)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cell import F0, LU, MAIN, NU0, PART5, S0, TEE, speed, stack_g


def cz(stack, lev=(0.0, 0.0, 0.0)):
    """wave speeds and impedances (phi/q) of the three stretches (inner S, gap, outer S); lev: static density shift of each"""
    gS, gG, _, _ = stack_g(stack)
    h = 1 + np.array(lev, float)
    c = speed(np.array([gS, gG, gS]) * np.sqrt(h)) / S0
    return c, c / np.sqrt(h)


FG = np.linspace(0.3, 6.0, 1400)


def modes(c, Z, ln, n=2):
    """first n odd and even resonances in units of 1 THz; ln in nm (arrays allowed in ln: [3, k])"""
    ln = np.asarray(ln, float).reshape(3, -1)
    w = 2 * np.pi * F0 * FG[:, None]
    ve = NU0 * w * w * TEE / (1 + (w * TEE) ** 2)                      # stiffening by the relaxing viscous stress (real part), adds to c^2
    out = []
    for start in ((0.0, 1.0), (1.0, 0.0)):                               # odd: phi = 0 at the centre; even: q = 0 there
        phi, q = np.full((len(FG), ln.shape[1]), start[0]), np.full((len(FG), ln.shape[1]), start[1])
        for i in range(3):
            ce = np.sqrt(c[i] ** 2 + ve)
            Ze = Z[i] * ce / c[i]
            th = w * ln[i][None] / LU / ce
            phi, q = phi * np.cos(th) + Ze * q * np.sin(th), q * np.cos(th) - phi / Ze * np.sin(th)
        s = np.sign(q[1:]) != np.sign(q[:-1])
        fr = np.full((n, ln.shape[1]), np.nan)
        for j in range(ln.shape[1]):
            k = np.nonzero(s[:, j])[0][:n]
            fr[:len(k), j] = FG[k] - q[k, j] * (FG[k + 1] - FG[k]) / (q[k + 1, j] - q[k, j])
        out.append(fr)
    return out[0], out[1]


def family(stack, lev=(0, 0, 0), N=60):
    """cells with f1 = 1 and f2 = 2 f1: list of (lengths, f3, f4), one-parameter family found on a grid of travel-time fractions"""
    c, Z = cz(stack, lev)
    a = np.linspace(0.04, 0.92, N)
    fr = np.array([(x, y, 1 - x - y) for x in a for y in a if 1 - x - y >= 0.04]).T        # fractions of the travel time from the centre to the end
    ln = fr * c[:, None] * (1 / (4 * F0)) * LU
    o, e = modes(c, Z, ln)
    r2, r3, r4 = e[0] / o[0], o[1] / o[0], e[1] / o[0]
    ln = ln * o[0][None]                                                                   # all lengths scaled so that f1 = 1
    return ln, r2, r3, r4


if __name__ == "__main__":
    for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
        o, e = modes(*cz(st), ln)
        print("check %s: odd %.4f %.4f, even %.4f %.4f" % (st, o[0][0], o[1][0], e[0][0], e[1][0]))
    out = []
    for st, lev in (((5, 5, 5), (0, 0, 0)), ((5, 5, 5), (-0.5, 0, -0.5)), ((5, 5, 5), (0.5, -0.4, 0.5)), ((2, 2, 2), (0, 0, 0)), ((5, 2, 20), (0, 0, 0)), ((10, 2, 20), (0, 0, 0)), ((20, 2, 30), (0, 0, 0)),
                    ((10, 2, 20), (0.5, -0.4, 0.5)), ((20, 2, 30), (0.5, -0.4, 0.5)), ((20, 2, 30), (-0.5, 0, -0.5))):
        ln, r2, r3, r4 = family(st, lev)
        c, Z = cz(st, lev)
        ok = np.abs(r2 - 2) < 0.02
        line = "stack %s levels %s: impedance S %.3f gap %.3f" % (st, lev, Z[0], Z[1])
        for nm, k in (("lowest f3", np.argmin(np.where(ok, r3, 9))), ("highest f3", np.argmax(np.where(ok, r3, 0)))):
            line += " | %s %.3f (f2 %.3f, f4 %.3f) lengths %.0f/%.0f/%.0f" % (nm, r3[k], r2[k], r4[k], *ln[:, k])
            out.append(dict(stack=st, lev=lev, which=nm, f2=float(r2[k]), f3=float(r3[k]), f4=float(r4[k]), len=[float(v) for v in ln[:, k]]))
        print(line, flush=True)
    json.dump(out, open(os.path.join(HERE, "design_linear.json"), "w"), indent=0)
