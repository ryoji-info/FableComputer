# -*- coding: utf-8 -*-
"""why are the rows of the quarter cell with a contact lost? short runs at rest with noise, 100 cells: where does the density fall? (lane C)"""
import os, sys
import numpy as np
import torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mir5 as mir3
from par import *
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
T = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
rows, th, tag = [], [], []
for R in (0.0, 150.0):
    for sc in (1.0, 2.0):
        for r in range(4):
            rows.append(dict(A=0.0, form="P", R=R, clock=dict(T=1.0)))
            th.append(THETA1 / 0.686 * sc * sc); tag.append((R, sc))
rec = []
def trace(t, h, q, P, s0, c0):
    rec.append((t, h.min(1).values.numpy().copy(), h.argmin(1).numpy().copy(), h[:, 0].numpy().copy(), q[:, 0].numpy().copy(), P[:, 0].numpy().copy(), h.numpy().var(1)))
o = mir3.run(rows, N=N, geom="quarter", nslot=1, theta=np.array(th), seed=11, dtype=torch.float64, every=1, quiet_nm=15.0, avg_fs=40.0, trace=trace, stop_after=T, reads=(T,))
t = np.array([r[0] for r in rec]); hm = np.array([r[1] for r in rec]); ia = np.array([r[2] for r in rec]); h0 = np.array([r[3] for r in rec]); q0 = np.array([r[4] for r in rec]); P0 = np.array([r[5] for r in rec])
print("steps per period", o["npp"], "dt %.5f" % o["dt"])
for g in ((0.0, 1.0), (0.0, 2.0), (150.0, 1.0), (150.0, 2.0)):
    i = [k for k, v in enumerate(tag) if v == g]
    d = o["dead"][i]
    print("R %g noise %g: lost at %s | std over time of h in the first cell %.3f, of q at x = 0 %.3f, of P in the first cell %.4f, of h over the cells %.4f | cell of the lowest density just before the end:" % (g[0], g[1], np.round(d, 3), h0[: len(t) // 1][:, i].std(), q0[:, i].std(), P0[:, i].std(), np.sqrt(np.array([r[6][i] for r in rec])[len(rec) // 2:].mean())), end=" ")
    for k in i:
        n = np.searchsorted(t, d[i.index(k)]) - 1 if np.isfinite(d[i.index(k)]) else len(t) - 1
        print("(h %.3f, cell %d)" % (hm[max(n, 0), k], ia[max(n, 0), k]), end=" ")
    print()
    k = i[0]
    n = np.searchsorted(t, o["dead"][k]) if np.isfinite(o["dead"][k]) else min(400, len(t) - 1)
    for m in range(max(0, n - 8), n + 1):
        print("     t %.4f h0 %.3f q0 %+.3f P0 %+.4f lowest %.3f in cell %d" % (t[m], h0[m, k], q0[m, k], P0[m, k], hm[m, k], ia[m, k]))
