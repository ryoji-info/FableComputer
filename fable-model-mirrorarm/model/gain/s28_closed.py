# -*- coding: utf-8 -*-
"""Second sitting: the best rows of search3 without a held middle (closed, or with the side contact c220) again on finer grids with both programs, and the contact rows also with the momentum rule 'real'.
usage: s28_closed.py <m,m,..> <search3 file> [<search3 file> ...]"""
import json
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *
from s6_best import load
from onset import grow

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
ms = [int(v) for v in sys.argv[1].split(",")]
L = []
for f in sys.argv[2:]:
    for fn, k, w, r in load(f):
        if w.get("hold") is not None:
            continue
        L.append((fn, k, w, r))
        if w.get("gc") and w.get("mom", "plan") == "plan":
            L.append((fn, k + " with the real rule", dict(w, mom="real"), r))
out = [dict(file=f, island=k, row=w, search=r["rate"]) for f, k, w, r in L]
for m in ms:
    t = time.time()
    a = rates([w for _, _, w, _ in L], m, nper=24, last=6)
    ii = [i for i, x in enumerate(L) if x[2].get("mom", "plan") == "plan"]
    b = dict(zip(ii, grow([L[i][2] for i in ii], m, nper=24, last=6)))
    for i, o in enumerate(out):
        o["half_m%d" % m] = a[i]
        if i in b:
            o["cell_m%d" % m] = b[i]
    json.dump(out, open(os.path.join(HERE, "s28_closed_%s.json" % "_".join(f.replace("search3_", "").replace(".json", "") for f in sys.argv[2:])), "w"), indent=0)
    for i, (f, k, w, r) in enumerate(L):
        print("m %d %s %-34s search %+.3f | half %+.4f (spread %.3f, speed %.3f, lock %.0f)%s" % (m, f.replace("search3_", "").replace(".json", ""), k, r["rate"], a[i]["rate"], a[i]["spread"], a[i]["urun"], a[i]["lock"],
              "  cell %+.4f (%.3f)" % (b[i]["rate"], b[i]["spread"]) if i in b else ""), flush=True)
    print("%.0f s" % (time.time() - t), flush=True)
