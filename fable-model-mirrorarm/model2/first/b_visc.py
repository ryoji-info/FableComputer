# -*- coding: utf-8 -*-
"""Stage B, part B3: the checker's own list of changes, run in this code (law M).  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_visc.json   (beyond the plan's list)
Round 1's checker (..\\..\\model\\gaincheck\\REPORT.md) changed one value at a time in run B's cell with an edge of the stiffness of 20 nm (its table "Attempts to break it", pump x 1.0) and changed the edge in cell W.
The same changes here show whether the difference between the two programs is a fixed offset."""
import json
import os
import time

import numpy as np

import b_card as C
import b_closed as Q
import card3
import cell3 as M
import pump3
from cell3 import HERE

out = []; t = time.time(); NU = M.NU0
# the checker's numbers: rate per ps, gain in one slot (None: not given)
RUN_B = [("20-nm edge (its base)", {}, -0.085, 4.95), ("viscosity x 0.5", dict(nu=0.5), -0.013, 6.45), ("viscosity x 2", dict(nu=2.0), -0.235, 3.15), ("all lengths x 0.98", dict(f=0.98), -0.147, 4.28), ("all lengths x 1.02", dict(f=1.02), -0.125, 4.48), ("10-nm edge", dict(edge=10.0), -0.081, 5.14), ("40-nm edge", dict(edge=40.0), -0.121, 4.25),
         ("friction time 1.0 ps", dict(ps=1.0), 0.020, 7.39), ("friction time 0.60 ps", dict(ps=0.60), -0.376, 2.21), ("form P of the voltages", dict(form="P", gain=False), -0.069, None)]
CELL_W = [("20-nm edge", dict(edge=20.0), "+0.058 to +0.068; +0.140 to +0.144"), ("10-nm edge", dict(edge=10.0), "+0.001 to +0.003; +0.088"), ("5-nm edge", dict(edge=5.0), "-0.030 to -0.035; +0.037 to +0.044")]


def one(name, scales, f=1.0, nu=1.0, edge=20.0, ps=0.85, form="V", gain=True):
    d = Q.block(name); ln = d["half_lengths_nm"]; c0 = Q.build(name)[0]; M.NU0 = card3.NU0 = NU * nu
    try:
        c = M.Cell("mirror", (ln["Si"] * f, ln["gap"] * f, ln["So"] * f), d["stack_nm"], N=c0.N, edge=edge); npp = pump3.steps_for(c); tau = M.TAU["85"] if ps == 0.85 else ps / M.PS
        row = lambda s: dict(form=form, lv0=dict(d["levels"]), fast=[dict(v, a=v["a"] * s) for v in d["voltages_at_scale_1"]], tau=tau)
        job = C.steady(c, [row(s) for s in scales], "M", npp); P = C.pumped(job, 0.0, "odd"); A, _ = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); w = [C.wave_rate(C.rates(x, 12)) for x in A]
        g = [None] * len(scales)
        if gain:
            g = pump3.one_slot(c, [row(s) for s in scales], "M", npp, a=0.01)
    finally:
        M.NU0 = card3.NU0 = NU
    return dict(cell=name, cells=c.N, npp=npp, scales=list(scales), rate_per_ps=[x[0] for x in w], umax=[float(x) for x in P["umax"]], residual=[float(x) for x in P["residual"]], gain_largest=[None if x is None else x.get("gain_largest") for x in g], gain_smallest=[None if x is None else x.get("gain_smallest") for x in g], umax_slot=[None if x is None else x["umax"] for x in g])


for lab, k, r, g in RUN_B:
    e = dict(change=lab, checker_rate=r, checker_gain=g, **one("run_B", (1.0,), **k)); out.append(e)
    print("run B's cell, x 1.0, %-26s | rate %+.4f (checker %+.3f, difference %+.3f) | %s | speed %.4f | residual %.0e" % (lab, e["rate_per_ps"][0], r, e["rate_per_ps"][0] - r, "no gain run" if g is None else "gain %.3f / %.3f (checker %.2f, ratio %.3f), speed in the slot %.4f" % (e["gain_largest"][0], e["gain_smallest"][0], g, e["gain_largest"][0] / g, e["umax_slot"][0]), e["umax"][0], e["residual"][0]), flush=True)
for lab, k, txt in CELL_W:
    e = dict(change=lab, checker=txt, **one("cell_W", (0.9, 1.0), gain=False, **k)); out.append(e)
    print("cell W, x 0.9 and 1.0, %-14s | rates %+.4f %+.4f (checker %s) | speeds %.4f %.4f | residuals %.0e %.0e" % (lab, *e["rate_per_ps"], txt, *e["umax"], *e["residual"]), flush=True)
json.dump(dict(what="law M: the checker's changes in this code", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_visc.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print("%.0f s" % (time.time() - t))
