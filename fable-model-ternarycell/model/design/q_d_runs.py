# -*- coding: utf-8 -*-
"""q_d_runs.py (lane design, PLAN8 Section 4, 3 (d)): arms without noise for "how exact things must be": small changes of every held level, of the clock's size, of the arm's width, and arms of other lengths with a shifted inner S gate.  100 cells per half, 64 bit; two slots, the second is read at 42.864.
Usage: python q_d_runs.py <friction time> <out.npz> [threads]"""
import json
import sys
import time

import numpy as np
import torch

ps, out = float(sys.argv[1]), sys.argv[2]
torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
from leap8 import CLK, H, L, row, run8

LV = {"H": H, "L": L}
rows, meta = [], []


def add(lev, name, d, lv=None, g=1.0, eps=0.0, width=0.0, A=None):
    rows.append(row(ps, LV[lev] if lv is None else lv, [g, g], eps=eps, width=width, A=A))
    meta.append(dict(lev=lev, name=name, d=d, eps=eps))


for k in "HL":
    a, b, c = LV[k]
    add(k, "base", 0.0)
    for d in (-0.02, -0.01, 0.01, 0.02):
        add(k, "inner", d, (a + d, b, c))
        add(k, "outer_both", d, (a, b + d, c + d))
        add(k, "outer_left", d, (a, b + d, c))
        add(k, "outer_right", d, (a, b, c + d))
        add(k, "all_three", d, (a + d, b + d, c + d))
    for d in (-0.03, -0.02, -0.01, 0.01, 0.02, 0.03):
        add(k, "clock", d, g=1 + d)
    for d in (-0.02, -0.01, 0.01, 0.02):
        add(k, "width", d, width=d)
for e in np.round(np.arange(-0.06, 0.0601, 0.01), 10):
    for k in "HL":
        for d in (0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4):
            add(k, "eps", float(d), (LV[k][0] + d, LV[k][1], LV[k][2]), eps=float(e))
t = time.time()
r = run8(rows, reads=((42.864, 1),), dtype=torch.float64)
np.savez(out, y=r["y"][:, 1, 0], umax=r["umax"].max(1), hmin=r["hmin"].min(1), meta=json.dumps(meta), ps=ps)
print("%.2f ps: %d rows, %.0f s, lost %d" % (ps, len(rows), time.time() - t, int(np.isfinite(r["dead"]).sum())))
