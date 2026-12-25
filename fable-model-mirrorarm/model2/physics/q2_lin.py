# -*- coding: utf-8 -*-
"""Q2: linear kinetic answers of the final arm at 353 K with the thermal part (electrons of different mass that collide with each other: round 1's p1_thermal.py, formula of Sun, Basov, Fogler 2018).
Part 1: check of the nonlinear finite-temperature program (kin_ft.py, weak clock, x 0.92) against this linear one.
Part 2: scan of one common length factor; free waves; hot electrons (T_e given).
Written: q2_lin.json, printed lines to q2_lin.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85, deg, fluid_linear, linear

T0 = time.time()
_W = {}


def weights(n, T):
    """D_k (no collisions), D_h (many collisions) at density n and temperature T: round 1's p1_thermal.weights"""
    if (n, T) not in _W:
        from scipy.integrate import quad
        if T == 0:
            _W[n, T] = (1.0, 1.0)
        else:
            EF = ka.HBAR * 1e6 * math.sqrt(math.pi * n * 1e16)
            b = ka.KB * T / EF
            m = ka.mu_of(n, T) / b
            f = lambda x, s: x * x / (1 + math.exp(min(700.0, x - s)))
            en = 2 * b ** 3 * (quad(f, 0, 80, args=(m,), limit=400)[0] + quad(f, 0, 80, args=(-m,), limit=400)[0])
            _W[n, T] = (ka.F_of(n, T), 1 / (1.5 * en))
    return _W[n, T]


def X(n, T, f=1.0, tau=ka.TAU, tee=ka.TEE):
    dk, dh = weights(n, T)
    w = 2 * math.pi * f
    gd, ge = 1 / tau, 1 / tee
    s = dh / (gd - 1j * w) + (dk - dh) / (gd + ge - 1j * w)
    return dk / s - (gd - 1j * w)


def row(s, T, tau, tee=ka.TEE, th=True, **kw):
    z = linear(A85, s, T, tau, tee, extra=X if th else None, nth=10, grade=4, **kw)
    return z, abs(z[1] - z[0])


if __name__ == "__main__":
    out = {}
    print("part 1: x 0.92, friction 0.85 ps, 353 K, weak clock.  kin_ft.py (q3_test_lin.out): sizes 3.048 4.694 per clock, apart -56.1, D/clock 3.918, phases 154.6 and 98.5 deg")
    for th in (False, True):
        z, d = row(0.92, 353.0, 0.85, th=th)
        print("   linear, thermal part %s: sizes %.3f %.3f, apart %.1f, D %.3f, phases %.1f %.1f" % ("in " if th else "out", abs(z[0]), abs(z[1]), deg(z[1] / z[0]), d, deg(z[0]), deg(z[1])), flush=True)
    print("part 2: scan of the common length factor, thermal part in   (%.0f s)" % (time.time() - T0))
    for tau in (0.85, 0.40):
        fl = fluid_linear(A85, tau)
        df = abs(fl[1] - fl[0])
        print("friction %.2f ps, fluid: sizes %.3f %.3f, apart %.1f, D %.3f" % (tau, abs(fl[0]), abs(fl[1]), deg(fl[1] / fl[0]), df))
        for T in (295.0, 353.0, 450.0, 550.0):
            tee = ka.TEE * (353.0 / T) ** 2 if T > 353 else ka.TEE
            R = []
            for s in np.arange(0.66, 1.0001, 0.02):
                z, d = row(float(s), T, tau, tee)
                R.append((float(s), abs(z[0]), abs(z[1]), deg(z[1] / z[0]), d, deg(z[1] - z[0])))
            R = np.array(R)
            i = int(np.argmax(R[:, 4]))
            i = min(max(i, 1), len(R) - 2)
            p = np.polyfit(R[i - 1:i + 2, 0], R[i - 1:i + 2, 4], 2)
            sb = -p[1] / 2 / p[0]
            out["%.2f %.0f" % (tau, T)] = dict(rows=R.tolist(), best=[float(sb), float(np.polyval(p, sb))], fluid=df)
            print("   %.0f K (collisions %.3f ps): " % (T, tee) + "  ".join("%.2f: %.2f/%.2f %.0f D %.2f" % tuple(r[:5]) for r in R))
            print("        largest D %.3f at %.3f (%.2f of the fluid's)   %.0f s" % (np.polyval(p, sb), sb, np.polyval(p, sb) / df, time.time() - T0), flush=True)
            json.dump(out, open(os.path.join(HERE, "q2_lin.json"), "w"), indent=1)
