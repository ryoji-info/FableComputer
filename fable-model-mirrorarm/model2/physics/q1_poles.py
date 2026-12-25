# -*- coding: utf-8 -*-
"""Q1/Q2: free waves (odd and even) of the cell of test T4 and of the final arm, fluid (design's lin2.py) and kinetic (kin_arm.py), as complex frequencies.  Gives the factor of the lengths at which the kinetic cell rings where the fluid's does.
Written: q1_poles.json / .out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85, DESIGN, M0, loss

sys.path.insert(1, DESIGN)
import core
import lin2
import par

T0 = time.time()
TU = 0.24735


def fluid_pole(d, b, tau, even=False, start=None, N=200):
    row = dict(A=1.0, form="V", len=d["len"], lc=d["lc"], gc=d["gc"], Si=d["si"][b], SoL=d["so"][b], SoR=d["so"][b])
    L = lin2.Lin(row, N, kappa=0.45, tau=tau / TU)
    F = np.exp(-((L.c.xf[:, 0] - 0.45 * L.c.L[0]) / (0.2 * L.c.L[0])) ** 2)
    F = F - F[::-1] if even else F + F[::-1]
    F[0] = F[-1] = 0

    def g(s):
        lo, di, up, be, nuh = L.tri(np.array([s]))
        return 1 / complex((L.solve(lo, di, up, F[:, None].astype(complex))[:, 0] * F).sum())
    a = complex(-0.2, par.W0 * (start or (2.0 if even else 1.0)))
    b_ = a * (1 + 1e-3)
    fa, fb = g(a), g(b_)
    for _ in range(80):
        c = b_ - fb * (b_ - a) / (fb - fa)
        if abs(c - b_) > 0.2:
            c = b_ + 0.2 * (c - b_) / abs(c - b_)
        a, fa, b_ = b_, fb, c
        if abs(b_ - a) < 1e-11:
            break
        fb = g(b_)
    return b_.imag / par.W0, b_.real / par.F0                              # THz, rate per ps


def kin_pole(d, b, s, T, tau, tee, even=False, start=None, extra=None):
    r = ka.arm(d["len"], d["si"][b], d["so"][b], d["lc"], T=T, scale=s)
    ex = [extra(q["n"], T, 1.0, tau, tee) if extra else 0.0 for q in r]
    if d["lc"]:
        ex[0] += loss(1 + d["si"][b], T=T, tau=tau, tee=tee)
    fun = lambda f: complex(ka.solve(r, f, "even" if even else "odd", T=T, tau=tau, tee=tee, iso=True, extra=ex, nth=10, grade=4, drives=("Si",) if even else ("V",))[0])
    f0 = start or (1.9 if even else 0.95)
    best = None
    for q in (0.13, 0.2, 0.08):
        for m in (1.0, 0.95, 1.05):
            try:
                z = ka.pole(fun, f0 * m - 1j * q)
            except (ZeroDivisionError, OverflowError, FloatingPointError, np.linalg.LinAlgError):
                continue
            if np.isfinite(z) and abs(z.real / f0 - 1) < 0.3 and -1.0 < z.imag < 0 and (best is None or abs(z.real - f0) < abs(best.real - f0) - 1e-4):
                best = z
            if best is not None and abs(best.real / f0 - 1) < 0.12:
                return best.real, 2 * math.pi * best.imag
    return (best.real, 2 * math.pi * best.imag) if best is not None else (float("nan"), float("nan"))


if __name__ == "__main__":
    out = {}
    fo, fe = fluid_pole(M0, 0, 0.85), fluid_pole(M0, 0, 0.85, True)
    out["T4 fluid"] = dict(odd=fo, even=fe)
    print("cell of T4 (no contact, level 0), fluid of the plan: odd %.4f THz, %.3f per ps ; even %.4f THz, %.3f per ps" % (*fo, *fe), flush=True)
    for T in (0.0, 353.0):
        for tee in (0.083009, 0.0083):
            if T and tee < 0.05:
                continue
            o, e = kin_pole(M0, 0, 1.0, T, 0.85, tee), kin_pole(M0, 0, 1.0, T, 0.85, tee, True)
            out["T4 kinetic T%.0f tee%.4f" % (T, tee)] = dict(odd=o, even=e)
            print("   kinetic %3.0f K, collisions %.4f ps, same lengths: odd %.4f THz (%.4f of the fluid), %.3f per ps ; even %.4f THz (%.4f), %.3f per ps   %.0f s" % (T, tee, o[0], o[0] / fo[0], o[1], e[0], e[0] / fe[0], e[1], time.time() - T0), flush=True)
    for tau in (0.85, 0.40):
        for b in (0, 1):
            fo, fe = fluid_pole(A85, b, tau, start=(0.88, 1.08)[b]), fluid_pole(A85, b, tau, True)
            out["A85 fluid tau%.2f bit%d" % (tau, b)] = dict(odd=fo, even=fe)
            print("A85 bit %d, friction %.2f ps, fluid: odd %.4f THz, %.3f per ps ; even %.4f THz, %.3f per ps" % (b, tau, *fo, *fe), flush=True)
            for T in (0.0, 353.0):
                o, e = kin_pole(A85, b, 1.0, T, tau, 0.083009, start=fo[0] * 0.89), kin_pole(A85, b, 1.0, T, tau, 0.083009, True, start=fe[0] * 0.89)
                out["A85 kinetic T%.0f tau%.2f bit%d" % (T, tau, b)] = dict(odd=o, even=e)
                print("   kinetic %3.0f K, same lengths: odd %.4f THz (%.4f of the fluid), %.3f per ps ; even %.4f THz (%.4f), %.3f per ps   %.0f s" % (T, o[0], o[0] / fo[0], o[1], e[0], e[0] / fe[0], e[1], time.time() - T0), flush=True)
            json.dump(out, open(os.path.join(HERE, "q1_poles.json"), "w"), indent=1)
