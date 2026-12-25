# -*- coding: utf-8 -*-
"""Tests of kin_arm.py and fluid_arm.py (question P1)."""
import os; import json
import math
import time

import numpy as np

import fluid_arm as fl
import kin_arm as ka

t0 = time.time()
MAIN = (136.056, 85.290, 136.056)
print("T1  main lengths, bit under the inner S gate only, no contact: density at the end per density that the lead asks for, against contact\\physics\\p1_bits_kin.out")
known = {(0.0, -0.2): 3.501, (0.0, 0.4): 4.655, (353.0, -0.2): 2.927, (353.0, 0.4): 4.143}
Dk = {0.0: 2.2440, 353.0: 1.9061}
for T in (0.0, 353.0):
    a = []
    for s in (-0.2, 0.4):
        r = ka.arm(MAIN, s, 0.0, T=T)
        # a feed at the lead = the same potential energy -1 of the gates at every point; made from the drives: 'V' has u1 over S and 4/3 u1 over the gap, so build it by hand
        for q in r:
            q["top"] = 1.0
        v, pr = ka.solve(r, 1.0, "odd", T=T, drives=("V",), full=True)
        k, G = pr["k"], pr["G"]
        k1 = ka.F_of(1.0, T)
        u1 = -(1 + ka.G_S * k1) / k1
        z = (v[0] - u1 * k[-1] / (1 + G[-1])) / (-u1) / (k[0] / (1 + G[0]))
        a.append(z)
        print("   T %3.0f level %+.1f: %.5f%+.5fi size %.3f   stored %.3f" % (T, s, z.real, z.imag, abs(z), known[T, s]))
    print("        D %.4f   stored %.4f" % (abs(a[1] - a[0]), Dk[T]))
print("T2  meshes and angles (MC1's levels and lengths, contact 250 nm, 353 K, 1 THz, form V)")
for si, so in ((-0.5, 1.0), (1.0, 0.1)):
    r = ka.arm((255.0, 50.0, 110.0), si, so, 250.0)
    for kw in (dict(nth=10, grade=4), dict(nth=16, grade=6), dict(nth=24, grade=8), dict(nth=32, grade=8, hmax=50.0)):
        t1 = time.time()
        v, pr = ka.solve(r, 1.0, full=True, **kw)
        print("   levels %+.1f %+.1f %-42s %.6f%+.6fi   sum of the weights %s  current at the end %.1e   %.1f s" % (si, so, kw, v[0].real, v[0].imag, np.array2string(pr["wsum"], precision=6), abs(pr["q"][-1, 0]), time.time() - t1), flush=True)
print("T3  very frequent collisions (tee 0.002 ps, T 0): kinetic against the fluid of kind 'hydro'")
for name, r in (("MC1 bit 0", ka.arm((255.0, 50.0, 110.0), -0.5, 1.0, 250.0, T=0.0)), ("MC1 bit 1", ka.arm((255.0, 50.0, 110.0), 1.0, 0.1, 250.0, T=0.0)), ("all levels 0", ka.arm((255.0, 50.0, 110.0), 0.0, 0.0, 250.0, T=0.0)), ("one density, no gap: ", [dict(L=415.0, n=1.0, GB=ka.G_S, top=1.0, si=1.0, so=0.0, gc=0.0)])):
    for left in ("odd", "even"):
        dr = ("V",) if left == "odd" else ("V", "Si")
        if len(r) == 1 and left == "even":
            continue
        for tee in (0.004, 0.002, 0.001):
            a = ka.solve(r, 1.0, left, T=0.0, tee=tee, grade=12, drives=dr)
            b = fl.solve(r, 1.0, left, T=0.0, kind="hydro", tee=tee, drives=dr, mom=True)
            print("   %-22s %-4s tee %.3f  " % (name, left, tee) + " | ".join("%s: %.4f%+.4fi ; %.4f%+.4fi (size %.4f, %.2f deg)" % (d, x.real, x.imag, y.real, y.imag, abs(x / y), math.degrees(np.angle(x / y))) for d, x, y in zip(dr, a, b)), flush=True)
print("T4  fluid of kind 'model' against lane C's linear program (mirror\\t10_modes.json; that program has 10-nm gate edges, this one abrupt ones)")
ref = {r["name"]: r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "t10_modes.json")))}
C = (255.0, 50.0, 110.0)
for nm, ln, si, so, lc in (("M0, none", MAIN, (-0.2, 0.4), (0.0, 0.0), 0.0), ("M0, c220", MAIN, (-0.2, 0.4), (0.0, 0.0), 220.0), ("MC1", C, (-0.5, 1.0), (1.0, 0.1), 250.0), ("MC2", C, (-0.3, 0.5), (0.5, 0.05), 250.0)):
    y = [fl.solve(ka.arm(ln, a, b, lc), 1.0)[0] for a, b in zip(si, so)]
    z = [complex(*v) for v in ref[nm]["linear_answer"]]
    print("   %-9s bit 0 %.3f at %.1f deg (lane C %.3f at %.1f), bit 1 %.3f at %.1f (%.3f at %.1f), D %.3f (%.3f)" % (nm, abs(y[0]), np.degrees(np.angle(y[0])), abs(z[0]), np.degrees(np.angle(z[0])), abs(y[1]), np.degrees(np.angle(y[1])), abs(z[1]), np.degrees(np.angle(z[1])), abs(y[1] - y[0]), ref[nm]["linear_unequal_per_clock"]))
print("speeds over v_F, levels 0: model %s ; frequent collisions 353 K %s" % (fl.speeds(ka.arm(MAIN, 0.0, 0.0), 353.0, "model").round(4), fl.speeds(ka.arm(MAIN, 0.0, 0.0), 353.0, "hydro").round(4)))
print("time %.0f s" % (time.time() - t0))
