# -*- coding: utf-8 -*-
"""Second sitting: s11_head.py on 63 cells shows one row with growth although the middle keeps the head: 5/5/5, R = 20, (1, 1), p 0.26: +0.12 at speed 0.39, between -0.52 at p 0.22 and a failed row at 0.30.  Is it real?
Fine steps of p, R 0 to 40, both head rules, several grids, both programs.   usage: s30_head_edge.py <half|cell> <m,m,...> [R,R,..]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
which, ms = sys.argv[1], [int(v) for v in sys.argv[2].split(",")]
RR = [float(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else [0.0, 10.0, 20.0, 30.0, 40.0]
P = [0.20, 0.22, 0.23, 0.24, 0.25, 0.26, 0.27, 0.28]
cases = [(st, ln, R, hd) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for R in RR for hd in ((1.0, 1.0), (1.0, 0.0))]
if which == "cell":
    import torch
    import mid
    from s12_headcheck import HeadPair
    torch.set_num_threads(2)
    mid.Pair = HeadPair
for m in ms:
    t = time.time()
    if which == "half":
        q = rates([dict(stack=st, len=ln, form="P", hold=R, head=hd, dr=pump(p)) for st, ln, R, hd in cases for p in P], m, nper=24, last=6)
    else:
        q = mid.grow_pair([dict(stack=st, len=ln, form="P", src="both", Rm=R, head=hd, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")]) for st, ln, R, hd in cases for p in P], m, nper=24, last=6)
    json.dump([dict(stack=st, R=R, head=hd, p=p, **r) for (st, ln, R, hd, p), r in zip([c + (p,) for c in cases for p in P], q)], open(os.path.join(HERE, "s30_head_edge_%s_m%d.json" % (which, m)), "w"), indent=0)
    for i, (st, ln, R, hd) in enumerate(cases):
        o = q[i * len(P):(i + 1) * len(P)]
        print("%s m %d %s R %2.0f head %s: %s" % (which, m, "/".join(map(str, st)), R, hd, "  ".join("%.2f:%+.3f(%.2f,s%.2f,h%.2f)%s" % (p, r["rate"], r["urun"], r["spread"], r["hminrun"], "D" if r["dead"] else "") for p, r in zip(P, o))), flush=True)
    print("%.0f s" % (time.time() - t), flush=True)
