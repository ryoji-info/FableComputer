# -*- coding: utf-8 -*-
"""Cell W with the next equal cell's S gate as load behind 57.2 ohm um at each end, step 10 nm; and small-signal rates of the closed cell at the voltages for the next round.  usage: w_load.py"""
import os; import json
import time
import warnings

from c1_slot import *
from search_load import load_of

warnings.filterwarnings("ignore")
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_c2_W.json")))["best"]["row"]
t = time.time()
mk = lambda s, env="win", **kw: dict(R, dr=[(d[0], d[1], d[2] * s, d[3], env) for d in R["dr"]], **kw)
L = load_of(R)
print("load of cell W", L)
cells = [("wired, 10 nm, lengths x %.2f, pump x %.2f" % (a, s), mk(s, load=L, len=[v * a for v in R["len"]])) if False else ("wired, 10 nm, lengths x %.2f, pump x %.2f" % (a, s), dict(mk(s), load=L, len=[v * a for v in R["len"]])) for a in (0.9, 1.0) for s in (0.0, 0.85, 1.0)]
g, d = slot_gain(cells, ne=(5, 4, 2), p=4, grade=0.8)
rows = [mk(s, "cw") for s in (0.8, 0.85, 0.9, 0.92, 0.95, 1.0)] + [dict(mk(s, "cw"), kw=20) for s in (0.8, 0.85, 0.95)]
r, d = floquet(rows, nset=16, nkry=5, ne=(7, 6, 3), p=5, grade=0.9)
for n, v in zip(["10 nm x %.2f" % s for s in (0.8, 0.85, 0.9, 0.92, 0.95, 1.0)] + ["20 nm x %.2f" % s for s in (0.8, 0.85, 0.95)], r):
    print("   %-14s rate %8.4f speed %.3f lowest density %.2f" % (n, v["rate"], v["speed"], v["hmin"]), flush=True)
json.dump(dict(load=L, slot=g, rates=r), open("w_load.json", "w"), indent=1)
print("%.0f s" % (time.time() - t))
