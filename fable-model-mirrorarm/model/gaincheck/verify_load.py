# -*- coding: utf-8 -*-
"""The best cell of a load search on finer grids.  usage: verify_load.py <loadsearch json>"""
import json
import sys
import time
import warnings
from c1_slot import *
warnings.filterwarnings("ignore")
R = json.load(open(sys.argv[1]))["best"]["row"]
mk = lambda s, **kw: dict(R, dr=[(d[0], d[1], d[2] * s, d[3], "win") for d in R["dr"]], **kw)
cells = [("20 nm, pump x %.2f" % s, mk(s)) for s in (0.0, 0.9, 1.0)] + [("10 nm, pump x %.2f" % s, mk(s, kw=10)) for s in (0.0, 0.9, 1.0)] + [("sharp, pump x %.2f" % s, mk(s, kw=0)) for s in (0.0, 0.9, 1.0)]
out = {}
for ne, p in (((5, 4, 2), 4), ((9, 7, 4), 4)):
    t = time.time()
    print("elements", ne, "degree", p, flush=True)
    g, d = slot_gain(cells, ne=ne, p=p)
    print("   steps per period %d, %.0f s" % (d.npp, time.time() - t), flush=True)
    out["%d:%d-%d-%d" % ((p,) + ne)] = g
    json.dump(dict(row=R, runs=out), open("verify_" + sys.argv[1], "w"), indent=1)
