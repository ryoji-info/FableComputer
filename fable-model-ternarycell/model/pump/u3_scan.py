# -*- coding: utf-8 -*-
"""u3_scan.py (lane pump): the pair as a reader of a seed that lasts (held weights, a clock that stays on): its own noise as a current at the input, against supply level, pump and the length of the rising edge.
Linear receiver method (pumplib.linear, noise power times 1e-12, 2,000 runs, chance error 1.6 %), my integrator; the read is taken when a seed of 54 uA has brought the pair to 100 mV.
Also: when that is, the level 6 ps later, and the 54-uA level at the end of the scan.  m = 1; for a smaller pair the current is divided by the root of m.
written: u3_scan.json, printed: u3_scan.out"""
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
rows = []
print("  V     pump   edge | 100 mV after the edge's start | level at the end | sigma (uA, m = 1) | best phase | F at 80.4 / 54.2 uA, m = 1")
for E in (1.5, 3.0, 6.0, 12.0, 25.0, 45.0, 100.0):
    for V in (0.88, 0.91, 0.94, 0.97):
        for p in (0.20, 0.25, 0.30, 0.35, 0.40):
            c = pl.case(V=V, p=p, E=E, tc=3.0 + E / 2, tr=3.0 + E + 25.0)
            # noise-free trace of a 54-uA seed
            P = pf.Pair(2, dt=0.005)
            n = int(c["tr"] / 0.005)
            lev = []
            acc = np.zeros(2, complex)
            per = int(round(1 / pf.FD / 0.005))
            t100 = None
            for k in range(n):
                tm = (k + 0.5) * 0.005
                P.step(pl.supply(c, tm), 0.0542 * np.array([-1.0, 1.0]) * math.cos(pf.W * tm))
                t = (k + 1) * 0.005
                acc += P.odd() * np.exp(-1j * pf.W * t)
                if (k + 1) % per == 0:
                    a = float(np.abs(acc[0]) * 2 / per)
                    lev.append((t, a))
                    acc[:] = 0
                    if t100 is None and a > 0.1:
                        t100 = t
            end = lev[-1][1]
            if t100 is None:
                rows.append(dict(V=V, p=p, E=E, t100=None, end_mV=end * 1e3))
                continue
            c["tr"] = t100
            r = pl.linear(c, B=2000, eps=1e-6, seed=int(1000 * V + 100 * p + E))
            q = dict(V=V, p=p, E=E, t100=t100 - 3.0, end_mV=end * 1e3, **r)
            q["F"] = [80.38 / r["sigma_uA"], 54.21 / r["sigma_uA"]]
            rows.append(q)
            print(" %.2f  %.2f  %6.1f | %6.1f ps | %4.0f mV | %5.2f | %7.1f | %.2f / %.2f   (axes %.0f : 1) %4.0f s" % (V, p, E, t100 - 3.0, end * 1e3, r["sigma_uA"], r["phi0_deg"], q["F"][0], q["F"][1], r["ratio_of_axes"], time.time() - T0), flush=True)
    json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u3_scan.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
