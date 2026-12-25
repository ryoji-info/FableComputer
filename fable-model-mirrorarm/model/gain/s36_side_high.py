# -*- coding: utf-8 -*-
"""Second sitting: s7_side.py had one row that comes near zero: 5/5/5, side contact 50 nm, g_c 30 (5.7 ohm um), the plan's momentum rule, p 0.30: -0.045 at speed 0.36, and rising with p.  Does it cross zero below the ceiling?
Stronger pumps, stronger and wider contacts, both momentum rules, two grids.   usage: s36_side_high.py <m,m,...>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
P = [0.0, 0.20, 0.26, 0.30, 0.32, 0.34, 0.36, 0.38]
cases = [(st, ln, mom, lc, gc) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for mom in ("plan", "real") for lc, gc in ((50.0, 15.0), (50.0, 30.0), (50.0, 60.0), (100.0, 30.0), (200.0, 30.0))]
out = []
for m in [int(v) for v in sys.argv[1].split(",")]:
    t = time.time()
    q = rates([dict(stack=st, len=ln, form="P", gc=gc, lc=lc, mom=mom, dr=pump(p)) for st, ln, mom, lc, gc in cases for p in P], m, nper=20, last=5)
    for i, (st, ln, mom, lc, gc) in enumerate(cases):
        o = q[i * len(P):(i + 1) * len(P)]
        out.append(dict(m=m, stack=st, mom=mom, lc=lc, gc=gc, ohm_um=169.75 / gc, scan=[dict(p=p, **r) for p, r in zip(P, o)]))
        print("m %d %s %s rule, %3.0f nm, %4.1f ohm um: %s" % (m, "/".join(map(str, st)), mom, lc, 169.75 / gc, "  ".join("%.2f:%s" % (p, "fails" if r["dead"] else "%+.3f(%.2f)" % (r["rate"], r["urun"])) for p, r in zip(P, o))), flush=True)
    json.dump(out, open(os.path.join(HERE, "s36_side_high.json"), "w"), indent=0)
    print("%.0f s" % (time.time() - t), flush=True)
