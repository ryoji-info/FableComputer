# -*- coding: utf-8 -*-
"""Second sitting: as s66_slot_closed.py for a row of a search with f=0.5: the pump is the 1-THz clock, the bits have 0.5 THz (input 0.5 THz, output phasor over 2 ps).  From rest, voltages of the row x s and a weak odd input on the outer S gates (SoR +v, SoL -v), both inside the plan's window.
Output: odd part of the two ends (density minus what the gates ask for), phasor over the period that ends at 38.864 (and at 42.864).  From the inputs at 0 and 90 degrees: response at the best and the worst phase.  Opposite inputs: sum over difference.
usage: s71_slot_half.py <out name> <search3 file> <island> <m> [sm=0.2]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *
import cell
from s24_halfslot import phasor_half

name, fn, isl, m = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
opt = dict(a.split("=") for a in sys.argv[5:] if "=" in a)
cell.SMOOTH = float(opt.get("sm", 0.2))
src = json.load(open(os.path.join(HERE, fn)))
w = [b["row"] for b in (src["best"] if isinstance(src, dict) else src) if b["island"] == isl][0]
SC, INP = (0.0, 0.5, 0.8, 0.9, 1.0), [(0.01, 0.0), (0.01, 90.0), (-0.01, 0.0), (0.03, 0.0), (0.03, 90.0)]
cond = [(tps, con, s) for tps, con in ((0.85, {}), (0.85, dict(gc=0.1650, lc=50.0)), (0.40, {}), (1.2, {})) for s in SC]
rows = [dict(stack=tuple(w["stack"]), len=tuple(w["len"]), lev=w["lev"], form="V", tau=TAU * tps / 0.85, **con, dr=[(e, k * 0.5, a * s, ph, "win") for e, k, a, ph, _ in w["dr"]] + [("SoR", 0.5, v, q, "win"), ("SoL", 0.5, -v, q, "win")]) for tps, con, s in cond for v, q in INP]
t0 = time.time()
c = Run("mirror", rows, m, envs={"win": lambda t: window(t, 1)}, dt_factor=1.0)
r = c.go(12, keep=True)
y = 0.5 * (r["raw"]["R"] - r["raw"]["L"])
U, D = r["umax"].max(0).reshape(len(cond), -1), (~np.isnan(r["dead"])).reshape(len(cond), -1)
out = []
for tend in READS:
    Z = phasor_half(r["ts"], y, tend).reshape(len(cond), -1)
    for i, (tps, con, s) in enumerate(cond):
        g = []
        for j, v in ((0, 0.01), (3, 0.03)):
            a, b = Z[i, j] / v, Z[i, j + 1] / v
            g.append(np.linalg.svd(np.array([[a.real, b.real], [a.imag, b.imag]]), compute_uv=False))
        o = dict(tend=tend, tau_ps=tps, contact="c50" if con else "none", scale=s, best_001=float(g[0][0]), worst_001=float(g[0][1]), best_003=float(g[1][0]), worst_003=float(g[1][1]), opposite=float(abs(Z[i, 0] + Z[i, 2]) / abs(Z[i, 0] - Z[i, 2])), speed=float(U[i].max()), speed_001=float(U[i, :3].max()), dead=int(D[i].sum()))
        out.append(o)
        print("read end %.1f, %.2f ps, contact %-4s voltages x %.1f: output per input 0.01 best %.2f worst %.2f (speed %.2f); 0.03 best %.2f worst %.2f (speed %.2f); opposite inputs %.1e%s" % (tend, tps, o["contact"], s, *g[0], o["speed_001"], *g[1], o["speed"], o["opposite"], "  DEAD %d" % o["dead"] if o["dead"] else ""), flush=True)
json.dump(dict(row=w, file=fn, island=isl, m=m, sm=cell.SMOOTH, out=out), open(os.path.join(HERE, "s71_%s_m%d_sm%s.json" % (name, m, opt.get("sm", "0.2"))), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
