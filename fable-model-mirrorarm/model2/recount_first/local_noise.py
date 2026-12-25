# -*- coding: utf-8 -*-
"""local_noise.py - thermal noise of the density at single places, first code's module (sim3.Sim, imported, not changed) and my own program (own2.py),
against the formula for a sheet at rest:  <dh^2> = theta/(m_s K) / (2 sqrt(pi) sigma)   (sigma = 15 nm, width 0.686 um).
Arm A40 (= A85), law G, 0.40 ps, all bits 0 (no switching), noise scale 1, usual grid. First with the clock off, then with the clock 0.255 on.
With the clock on: spread between the rows at the same moment, averaged over the last carrier periods of the window.
usage: local_noise.py <rows>"""
import math
import sys
import time

import numpy as np

import own2 as O
import own2_nf as N
import rerun_nf as D

B = int(sys.argv[1])
name, clock = "A40-G-40", 0.255
v = N.values(name)
NC = v["N"]
a = O.Arm(v["lengths"], NC)
hs = a.hs(np.array([v["lv0"]["Si"]]), np.array([v["lv0"]["SoL"]]), a.xc)[0]
mK = np.sqrt(hs) * a.K(hs, a.xc)
sig = 15.0 / O.LU
formula = np.sqrt(O.THETA1 / 0.686 / mK / (2 * math.sqrt(math.pi) * sig))
xn = np.linspace(-a.l, a.l, NC + 1)                                                    # the driver's nodes
formula_n = np.interp(xn, a.xc, formula)
zones = {"inner S (|x| < 190 nm)": lambda x: abs(x) < 190, "gap (|x| 262 to 278 nm)": lambda x: (abs(x) > 262) & (abs(x) < 278), "outer S (|x| 330 to 370 nm)": lambda x: (abs(x) > 330) & (abs(x) < 370)}
bits0 = [0, 0, 0]


def own(c, t0, t1, seed):
    acc = dict(s=0.0, n=0, lo=np.full(B, 9.0), mean=[], var=[])

    def probe(t, h, m, P):
        if t0 <= t - O.TSET < t1:
            acc["s"] = acc["s"] + h.var(0, ddof=1)
            acc["n"] += 1
            acc["lo"] = np.minimum(acc["lo"], h.min(1))
    r = O.run(rows=[(0, c, 1.0)] * B, bits=(bits0, bits0), npp=400, nslots=2, seed=seed, dec=20, probe=probe, **{k: x for k, x in v.items()})
    return np.sqrt(acc["s"] / acc["n"]), acc["lo"], r["seconds"]


def first(c, t0, t1, seed):
    s = D.SETS[name]
    cell = D.M.Cell(s["kind"], s["lengths"], (5.0, 5.0, 5.0), None, 10.0)
    rows = [dict(s["row"], fast=s["fast"](c), bits=[0, 0, 0], noise=1.0, W=0.686, seed=seed + b) for b in range(B)]
    job = D.M.Job(cell, rows, s["law"], npp=400, nslots=3, dec=2, carry=True)
    n0 = int(120.0 / job.dt) // 16 * 16
    S = D.sim3.Sim(job, None, n0)
    t = time.time()
    k0, k1 = int((O.TSET + t0) / job.dt), int((O.TSET + t1) / job.dt)
    S.go(k0 - n0)
    acc, n, lo = 0.0, 0, np.full(B, 9.0)
    while S.n < k1:
        S.go(20)
        acc = acc + S.h.var(0, ddof=1)
        n += 1
        lo = np.minimum(lo, S.h.min(1))
    return np.sqrt(acc / n), lo, time.time() - t


print("arm A40, law G, 0.40 ps, bit 0, %d rows; formula at rest: h_s 0.8 %.5f, gap %.5f, outer S %.5f" % (B, formula[NC // 2], formula[int(np.argmin(abs(a.xc - 270)))], formula[int(np.argmin(abs(a.xc - 350)))]), flush=True)
for lab, c, t0, t1 in (("clock off", 0.0, 0.0, 46.0), ("clock 0.255 on, 8 periods of the full window", clock, 10.0, 10.0 + 8 * O.T1)):
    so, lo_o, to = own(c, t0, t1, 4711)
    sf, lo_f, tf = first(c, t0, t1, 910000)
    print("== " + lab + "  (%.0f s, %.0f s) %s" % (to, tf, time.strftime("%H:%M:%S")))
    for z, f in zones.items():
        i, j = f(a.xc), f(xn)
        q = lambda s, m: math.sqrt((s[m] ** 2).mean())
        print("   %-28s rms of the density: own %.5f, first code %.5f, formula at rest %.5f | own/formula %.3f, first/formula %.3f, first/own %.3f"
              % (z, q(so, i), q(sf, j), q(formula, i), q(so, i) / q(formula, i), q(sf, j) / q(formula_n, j), q(sf, j) / q(so, i)))
    print("   lowest density of a row, median: own %.4f, first code %.4f" % (np.median(lo_o), np.median(lo_f)), flush=True)
