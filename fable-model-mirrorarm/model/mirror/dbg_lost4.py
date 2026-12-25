# -*- coding: utf-8 -*-
"""where and how are rows lost? one slot, held bits, thermal noise at 0.686 um (lane C)
usage: dbg_lost.py <quarter0|mc1|m220> <noise scale> <clock> <rows per bit> <cells> [filter_nm]"""
import os, sys
import numpy as np
import torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mir5
from des import row_of
from par import *
what, sc, A, NR, N = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
FILT = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
DTF = float(sys.argv[7]) if len(sys.argv) > 7 else 1.5
import importlib
if len(sys.argv) > 8: mir5 = importlib.import_module(sys.argv[8])
rows, tag = [], []
for b in (0, 1):
    for r in range(NR):
        if what == "quarter0":
            rows.append(dict(A=A, form="P", R=0.0, clock=dict(T=1.0), Si=(-0.2, 0.4)[b]))
        else:
            C = dict(mc1=([255.0, 50.0, 110.0], (-0.5, 1.0), (1.0, 0.1), 0.8248, 250.0), m220=(list(MAIN), (-0.2, 0.4), (0.0, 0.0), 0.7258, 220.0))[what]
            x = row_of(dict(A=A, clock=dict(T=1.0), Si=[C[1][b]] * 2, So=[C[2][b]] * 2, len=C[0], gc=C[3], lc=C[4], form="V"))
            x.update(Si=C[1][b], SoL=C[2][b], SoR=C[2][b])
            rows.append(x)
        tag.append(b)
geom = "quarter" if what == "quarter0" else "mirror"
buf = []
def trace(t, h, q, P, s0, c0):
    # the program puts a lost row back to rest before it calls this function: a row that sits exactly at rest has just been lost; the states before are in buf
    if t > 0:
        r = (h == s0["hc"]).all(1)
        for k in torch.nonzero(r)[:, 0].tolist():
            if k not in done and buf:
                done[k] = [(a, float(b[k].min()), int(b[k].argmin()), float(c[k].abs().max()), int(c[k].abs().argmax()), float(e[k])) for a, b, c, e in buf]
    u = (0.5 * (q[:, 1:] + q[:, :-1]) / h)
    buf.append((t, h.clone(), u.clone(), q[:, 0].clone()))
    if len(buf) > 12: buf.pop(0)
done = {}
o = mir5.run(rows, N=N, geom=geom, nslot=1, theta=np.full(len(rows), THETA1 / 0.686 * sc * sc), seed=int(os.environ.get("SEED","21")), dtype=torch.float32, every=1, quiet_nm=15.0 if geom == "quarter" else 0.0, trace=trace, dt_factor=DTF, **(dict(filter_nm=FILT) if FILT else {}))
L = sum(rows[0]["len"]) if "len" in rows[0] else sum(MAIN)
M = N if geom == "quarter" else 2 * N
pos = lambda i: (i + 0.5) / N * L - (0 if geom == "quarter" else L)
print("%s noise %g clock %g, %d cells, filter %g, dt factor " % (what, sc, A, N, FILT) + "%g:" % DTF + " lost %d of %d (bit 0: %d, bit 1: %d); lowest density of the rows that lived %.3f; largest speed %.3f; %.0f s" % (len(done), len(rows), sum(tag[k] == 0 for k in done), sum(tag[k] == 1 for k in done),
      min([float(v) for k, v in enumerate(o["hmin"]) if k not in done] or [9]), max([float(v) for k, v in enumerate(o["umax"]) if k not in done] or [0]), o["seconds"]))
import collections
print("  places of the lowest density one step before the loss (nm):", " ".join("%.0f" % pos(v[-1][2]) for v in done.values()), "| lowest density then:", " ".join("%.2f" % v[-1][1] for v in done.values()), "| by the program:", int(np.isfinite(o["dead"]).sum()))
for k, v in list(done.items())[:6]:
    print("  row %d bit %d lost at %.2f slots, phase of the clock %.2f:" % (k, tag[k], v[-1][0] / SLOT, (v[-1][0] * W0 / 2 / np.pi) % 1), " | ".join("h %.3f at %.0f nm, u %.2f at %.0f nm, q0 %+.2f" % (a[1], pos(a[2]), a[3], pos(a[4]), a[5]) for a in (v[0], v[-6] if len(v) > 5 else v[0], v[-3] if len(v) > 2 else v[0], v[-2] if len(v) > 1 else v[0], v[-1])))


