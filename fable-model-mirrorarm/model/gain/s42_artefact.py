# -*- coding: utf-8 -*-
"""Second sitting: the rows of the stopped searches with a head-keeping middle that seem to grow by +2 to +22 per ps.  Real or not?
half.py on several grids, in double precision, with normal and half time steps; cell.py (pair of halves, HeadPair) on the same grids; steepest step of the density between two neighbouring cells of the even state in cell.py.
usage: s42_artefact.py <m,m>"""
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
import mid
from s12_headcheck import HeadPair
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
mid.Pair = HeadPair
L = []
for tag in ("h2_085", "h1_085"):
    for b in json.load(open(os.path.join(HERE, "stopped_gen10_search3_%s.json" % tag)))["best"]:
        L.append((tag + " " + b["island"], b["row"], b["result"]))
out = [dict(name=k, row=w, search=r) for k, w, r in L]
f = lambda r: "fails" if r["dead"] else "%+8.3f (%.2f)" % (r["rate"], r["urun"])
for m in [int(v) for v in sys.argv[1].split(",")]:
    t = time.time()
    a = half.rates([w for _, w, _ in L], m, nper=16, last=4)
    a2 = half.rates([w for _, w, _ in L], m, nper=16, last=4, dt_factor=0.5)
    b = mid.grow_pair([quarter(w) for _, w, _ in L], m, nper=16, last=4)
    for o, x, x2, y in zip(out, a, a2, b):
        o["half_m%d" % m], o["half_dt2_m%d" % m], o["cell_m%d" % m] = x, x2, y
        print("m %d %-24s search %+8.3f | half.py %s | half the time step %s | cell.py %s" % (m, o["name"], o["search"]["rate"], f(x), f(x2), f(y)), flush=True)
    print("%.0f s" % (time.time() - t), flush=True)
    json.dump(out, open(os.path.join(HERE, "s42_artefact.json"), "w"), indent=0)
