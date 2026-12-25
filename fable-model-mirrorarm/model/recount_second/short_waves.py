# -*- coding: utf-8 -*-
"""Step 5, extra: do the short waves of the second code hold their thermal energy?  A mirrored arm (main lengths, contact 220 nm, all levels 0) at REST with the thermal noise of W = 0.686 um, run with the
driver's time step (cell2b.py, array version) on the processor.  At rest the theorem asks for  <dh(x) dh(x')> = theta / (m K) delta(x - x'),  so every cosine mode of u = sqrt(m K) dh over the length l has
the same mean square 2 theta / l, for every wave length.  Printed: measured over asked, by wave length; and the scatter of the density of one grid cell.
usage: short_waves.py <cells of the whole arm> <steps per half carrier period> <rows> [<width W in um>]   (no W: 0.686; a wider arm has weaker noise, which shows what is linear and what is not)"""
import json, math, os, sys, time
import numpy as np
import torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "second"))
import cell2b as B                                                          # the driver's module
M = B.M; n, m, nr = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); W = float(sys.argv[4]) if len(sys.argv) > 4 else 0.686; t0 = time.time(); g = M.mirror(n)
rows = [M.row({"Si": [0.0]}, [("TL", 1, 0.0), ("TR", 1, 0.0)], "V", gc=0.7258, lc=220.0, W=W, seed=990000000 + i) for i in range(nr)]
k = B.Cell2B(g, rows, "cpu", m=m, nslot=1); k.noise = True; k._coef(0, 0, 0.0); blk = M.BLK // M.PK; every = max(1, int(round(0.25 / (M.PK * k.dt)))); start, end = 20.0, 58.0
snap, snq = [], []; nb = int(end / (M.PK * k.dt))
for i in range(nb):
    k._draw(i % blk == 0)
    for s in range(M.PK):
        k.step(0.0, 0.0, True)
    if (i + 1) * M.PK * k.dt >= start and i % every == 0:
        snap.append(k.h.numpy().copy()); snq.append(k.q.numpy().copy())
h = np.array(snap); q = np.array(snq); hs, K = g.rest({}); mK = np.sqrt(hs) * K; th = M.THETA1 / W; l = g.length / M.LU
u = (h - hs) * np.sqrt(mK); v = q * np.sqrt(np.sqrt(hs) / hs); N = n; j = np.arange(N); C = np.cos(math.pi * np.arange(N)[:, None] * (j + 0.5) / N) * (2.0 / N); S = np.sin(math.pi * np.arange(N)[:, None] * (j + 0.5) / N) * (2.0 / N)
a2 = ((u @ C.T) ** 2).mean((0, 1)) * l / (2 * th); b2 = ((v @ S.T) ** 2).mean((0, 1)) * l / (2 * th); lam = 2 * g.length / np.maximum(np.arange(N), 1e-9)
out = dict(W=W, cells=n, m=m, rows=nr, snapshots=len(snap), cell_nm=g.length / n, theta=th, bands=[])
print("W = %g um: " % W, end=""); print("%d cells of %.2f nm, %d steps per half period, %d rows, %d snapshots from t = %.0f to %.0f, %.0f s" % (n, g.length / n, m, nr, len(snap), start, end, time.time() - t0))
print("wave length (nm)      density: measured / thermal     current: measured / thermal     modes")
for lo, hi in ((200, 800), (100, 200), (60, 100), (40, 60), (30, 40), (24, 30), (20, 24), (16, 20), (13, 16), (10, 13), (8, 10), (6, 8), (4, 6), (3, 4)):
    s = (lam >= lo) & (lam < hi) & (np.arange(N) > 0)
    if s.any():
        out["bands"].append((lo, hi, float(a2[s].mean()), float(b2[s].mean()), int(s.sum()))); print("%4d to %4d            %.3f                          %.3f                       %d" % (lo, hi, a2[s].mean(), b2[s].mean(), s.sum()))
sc = float(np.sqrt(((h - hs) ** 2)[:, :, 5:-5].mean())); ex = float(np.sqrt(np.mean(th / (mK * g.dx)))); out.update(cell_scatter=sc, cell_scatter_thermal=ex); print("scatter of the density of one grid cell: %.4f, thermal value on this grid %.4f, ratio %.3f" % (sc, ex, sc / ex))
json.dump(out, open(os.path.join(H, "short_waves_%d%s.json" % (n, "" if len(sys.argv) < 5 else "_W%g" % W)), "w"), indent=1)
