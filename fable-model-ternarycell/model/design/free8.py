# -*- coding: utf-8 -*-
"""free8.py (lane design): all rows without noise that the predictions need (PLAN8 2.1, 2.3, 2.5, 2.6), in the design program (leap8.py, 64 bit).
Usage: python free8.py <friction time> <cells per half> <out.npz> [threads]
Rows of 4 slots: slot 0 (g = +1, levels of slot 1) and three counted slots.  Only arms of kind P are run where the mirror gives the others exactly (t1_leap8.log: y_N = -y_P to 6e-16, y(-g) = -y(g) to 0); the four states are run once here as a check."""
import sys
import time

import numpy as np
import torch

ps, N, out = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
from leap8 import H, L, READS3, row, run8

LV = {"H": H, "L": L}
rows, meta = [], []


def add(group, lv_, g, kind="P", eps=0.0, **kw):
    rows.append(row(ps, lv_, g, kind, eps))
    meta.append(dict(group=group, kind=kind, eps=eps, g=list(map(float, g)), **kw))


ones = [1.0] * 4
for kind in "PN":
    for k in "HL":
        add("held", LV[k], ones, kind, lev=k)
for name, vals in (("on_off", (0, 1)), ("sign", (-1, 1))):
    for i in range(8):
        g = [1.0] + [float(vals[(i >> j) & 1]) for j in (2, 1, 0)]
        for k in "HL":
            add("hist_" + name, LV[k], g, lev=k)
for a, b in (("H", "L"), ("L", "H")):
    for s in (1.0, -1.0):
        add("change", [LV[a], LV[a], LV[b], LV[b]], [1.0, s, s, s], lev=a + b, sg=s)
sizes = np.round(np.arange(0, 1.0001, 0.05), 10)
for c in sizes[1:-1]:
    for k in "HL":
        add("size", LV[k], [1.0] + [c] * 3, lev=k, c=float(c))
for o in (0.2, 0.6, 1.0):
    for si in (1.0, -0.2):
        add("inner", (si, o, o), ones, o=o, si=si)
n0 = len(rows)
t = time.time()
r0 = run8(rows, N=N, dtype=torch.float64)
print("%.2f ps, %d cells: %d rows of equal arms, %.0f s, lost %d" % (ps, N, n0, r0["seconds"], int(np.isfinite(r0["dead"]).sum())), flush=True)
rng = np.random.Generator(np.random.PCG64([20261227, 100]))
gr = np.r_[1.0, rng.permutation(np.r_[sizes, sizes])[:16]]
rr = run8([row(ps, H, gr), row(ps, L, gr)], N=N, dtype=torch.float64)
rows = []
meta1 = meta
meta = []
for e in (0.0, -0.02, -0.01, 0.01, 0.02):
    for k in "HL":
        add("eps", LV[k], ones, eps=e, lev=k)
DS = np.round(np.arange(-0.25, 0.2501, 0.05), 10)
for e in (-0.02, -0.01, 0.01, 0.02):
    for k in "HL":
        for d in DS:
            if d:
                add("trim", (LV[k][0] + d, LV[k][1], LV[k][2]), ones, eps=e, lev=k, d=float(d))
r1 = run8(rows, N=N, dtype=torch.float64)
print("   %d rows of unequal arms, %.0f s, lost %d; all %.0f s" % (len(rows), r1["seconds"], int(np.isfinite(r1["dead"]).sum()), time.time() - t), flush=True)
import json
np.savez(out, y0=r0["y"], u0=r0["umax"], h0=r0["hmin"], y1=r1["y"], u1=r1["umax"], h1=r1["hmin"], yr=rr["y"], gr=gr, meta0=json.dumps(meta1), meta1=json.dumps(meta), ps=ps, N=N, reads=np.array([r[0] for r in READS3]))
