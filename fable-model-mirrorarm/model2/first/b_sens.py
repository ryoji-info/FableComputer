# -*- coding: utf-8 -*-
"""Stage B, part B3: how sensitive are the numbers of run B's cell (law M)?  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_sens.json   (beyond the plan's list)
Rate of the small odd wave (matrix) and gain of one slot at the scales 0.9 and 1.0 for one change at a time: all lengths, pump, level, edge of the stiffness, grid, viscosity, friction, size of the input."""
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

d = Q.block("run_B"); ln = d["half_lengths_nm"]; out = []; t = time.time()


def one(lab, f=1.0, pump=1.0, level=None, edge=10.0, k=1, tau=None, a=0.01, stiff=1.0):
    c = M.Cell("mirror", (ln["Si"] * f, ln["gap"] * f, ln["So"] * f), d["stack_nm"], N=332 * k, edge=edge); lv = dict(d["levels"]) if level is None else {"T": level}
    if stiff != 1.0:
        c.cS *= stiff; c.cG *= stiff; c.KS1 = float(c.K1(1.0, c.gS, c.cS))
    row = lambda s: dict(form="V", lv0=lv, fast=[dict(v, a=v["a"] * s * pump) for v in d["voltages_at_scale_1"]], **({} if tau is None else dict(tau=tau))); npp = pump3.steps_for(c); S = (0.9, 1.0)
    job = C.steady(c, [row(s) for s in S], "M", npp); P = C.pumped(job, 0.0, "odd"); A, _ = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); w = [C.wave_rate(C.rates(x, 12)) for x in A]; g = pump3.one_slot(c, [row(s) for s in S], "M", npp, a=a)
    e = dict(change=lab, cells=c.N, npp=npp, scales=S, rate_per_ps=[x[0] for x in w], umax=[float(x) for x in P["umax"]], gain_largest=[x.get("gain_largest") for x in g], gain_smallest=[x.get("gain_smallest") for x in g], umax_slot=[x["umax"] for x in g]); out.append(e)
    print("%-42s | rates %+.4f %+.4f | gains %.3f %.3f (smallest %.3f %.3f) | speed of the pumped state %.4f %.4f, in the slot %.4f %.4f" % (lab, *e["rate_per_ps"], *e["gain_largest"], *e["gain_smallest"], *e["umax"], *e["umax_slot"]), flush=True)


print("expected by round 1's checker, law M: rates -0.11 to -0.13 and -0.07 to -0.08; gains 4.66 and 5.30; speeds 0.305 and 0.359")
one("as the plan gives it"); one("twice the cells", k=2); one("sharp edge of K", edge=1e-4); one("5-nm edge of K", edge=5.0)
for f in (0.98, 0.99, 1.01, 1.02):
    one("all lengths x %.2f" % f, f=f)
for f in (0.98, 1.02, 1.05):
    one("pump x %.2f" % f, pump=f)
for f in (0.98, 0.99, 1.01, 1.02):
    one("stiffness x %.2f" % f, stiff=f)
one("level T 0.20 in place of 0.2242", level=0.20); one("friction time x 1.05", tau=M.TAU["85"] * 1.05); one("input 0.002 in place of 0.01", a=0.002)
json.dump(dict(what="run B's cell, law M: one change at a time", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_sens.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print("%.0f s" % (time.time() - t))
