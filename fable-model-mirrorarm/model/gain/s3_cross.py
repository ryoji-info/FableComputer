# -*- coding: utf-8 -*-
"""Second sitting: half.py against cell.py (onset.grow) on random mirrored cells: random stacks, lengths, static levels, voltages on Si, So, T at 1 or 2 THz with phases, forms P and V, side contacts
none / c50 / c220 (momentum rule of the plan), friction 0.85 or 0.40 ps.  usage: s3_cross.py <m> <number> <seed>"""
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
from onset import CON, HERE, MAIN, PART5, TAU, grow

torch.set_num_threads(1)
m, N, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = np.random.default_rng(seed)
rows = []
for i in range(N):
    st = [(5, 5, 5), (2, 2, 2), tuple(float(v) for v in np.exp(rng.uniform(np.log([2, 2, 2]), np.log([20, 8, 30]))))][i % 3]
    ln = tuple(float(v) for v in rng.uniform([70, 50, 70], [200, 200, 200]))
    k = int(rng.integers(1, 3))
    lev = {e: float(rng.uniform(-0.3, 0.4)) for e in ("Si", "So")} if rng.random() < 0.6 else {}
    if lev and rng.random() < 0.5:
        lev["T"] = float(rng.uniform(-0.2, 0.3))
    con = ["none", "c50", "c220"][int(rng.integers(0, 3))]
    s = rng.uniform(0.2, 1.0)
    dr = [(e, k, float(s * rng.uniform(0.02, 0.22)), float(rng.uniform(0, 360)), "cw") for e in ("Si", "So", "T")]
    rows.append(dict(stack=st, len=ln, lev=lev, form="PV"[int(rng.integers(0, 2))], tau=TAU * [1.0, 0.40 / 0.85][int(rng.random() < 0.3)], dr=dr, con=con, **CON[con]))
t0 = time.time()
a = half.rates(rows, m, nper=16, last=4)
t1 = time.time()
b = grow(rows, m, nper=16, last=4)
t2 = time.time()
d = []
for r, x, y in zip(rows, a, b):
    d.append(x["rate"] - y["rate"])
    print("%s %-4s form %s harm %d lev %-3s | half %+.4f (%.3f) u %.4f hmin %.3f | cell %+.4f (%.3f) u %.4f hmin %.3f | diff %+.4f%s" % ("/".join("%.1f" % v for v in r["stack"]), r["con"], r["form"], r["dr"][0][1], "yes" if r["lev"] else "no",
          x["rate"], x["spread"], x["urun"], x["hminrun"], y["rate"], y["spread"], y["urun"], y["hminrun"], d[-1], " DEAD" if x["dead"] or y["dead"] else ""))
d = np.array(d)
ok = np.isfinite(d) & np.array([x["spread"] < 0.02 and y["spread"] < 0.02 for x, y in zip(a, b)])
print("settled rows %d of %d: largest difference of the rates %.4f, median %.4f; half.py %.0f s, cell.py %.0f s" % (ok.sum(), N, np.abs(d[ok]).max(), np.median(np.abs(d[ok])), t1 - t0, t2 - t1))
json.dump([dict(row=r, half=x, cell=y) for r, x, y in zip(rows, a, b)], open(os.path.join(HERE, "s3_cross_m%d_%d.json" % (m, seed)), "w"), indent=0)
