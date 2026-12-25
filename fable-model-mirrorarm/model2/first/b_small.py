# -*- coding: utf-8 -*-
"""Stage B, part B3: the one-slot gains with an input of 0.002 (lane D's) beside the plan's 0.01, for the three closed cells and both laws; and the free waves of the cells without a pump.  Written 24 December 2026.
Only through common\\with_gpu.py.   writes b_small.json   (beyond the plan's list: it separates the size of the input from the difference between programs)"""
import json
import os
import time

import b_card as C
import b_closed as Q
from cell3 import HERE

out = []; t = time.time()
for name in ("run_B", "cell_W", "law_G_closed"):
    c, row, d, npp = Q.build(name); job = C.steady(c, [row(0.0)], "M", npp); P = C.pumped(job, 0.0, "odd"); w = {}
    for par in ("odd", "even"):
        A, _ = C.matrix(job, P["S"], P["n0"], 0.0, par); w[par] = [x for x in C.rates(A[0], 10)][::2]
    print(name, "free waves without a pump (rate per ps, frequency folded to 0 ... 1 THz):", {k: [("%.3f" % a, "%.3f" % b) for a, b in v] for k, v in w.items()}, flush=True); e = dict(cell=name, cells=c.N, npp=npp, free_waves=w, one_slot=[]); out.append(e)
    for law in "MG":
        for a in (0.002, 0.01):
            for s in Q.slots(c, row, d["slot_scales"], law, npp, a):
                e["one_slot"].append(dict(law=law, **{k: s[k] for k in ("scale", "input_a", "gain_largest", "gain_smallest", "umax", "density_min", "response")})); print("%s law %s scale %.2f input %.3f: gain %.3f, %.3f; speed %.4f, density %.3f" % (name, law, s["scale"], a, s["gain_largest"], s["gain_smallest"], s["umax"], s["density_min"]), flush=True)
json.dump(dict(what="B3: input 0.002 beside 0.01", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_small.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print("%.0f s" % (time.time() - t))
