# -*- coding: utf-8 -*-
"""Second sitting: s8_mom.py again with the inner S stretch lengthened by d nm, because a strong side contact also pins the odd wave over its own length and so shortens the cell for it.
Best rate over d for every momentum rule.  usage: s9_mom2.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
P = [0.0, 0.05, 0.10, 0.15, 0.20]
D = [-10.0, 0.0, 10.0, 20.0, 30.0, 40.0]
t, out = time.time(), []
st, ln = (5, 5, 5), MAIN
for g in (30.0, 100.0):
    for mom in ((2, 2), (1, 1), (0, 1), (0, 0)):
        rows = [dict(stack=st, len=(ln[0] + d, ln[1], ln[2]), form="P", dr=pump(p), gc=g, lc=20.0, mom=mom) for d in D for p in P]
        r = rates(rows, m, nper=16, last=4, dt_factor=1.3)
        print("5/5/5, side contact %4.1f ohm um over 20 nm, u_s = %s u" % (ZU / g, mom), flush=True)
        for i, d in enumerate(D):
            q = r[i * len(P):(i + 1) * len(P)]
            print("    inner S %+3.0f nm: %s" % (d, "  ".join("%.2f:%+.3f(%.2f)%s" % (p, v["rate"], v["urun"], "D" if v["dead"] else "") for p, v in zip(P, q))), flush=True)
            out.append(dict(g=g, mom=mom, d=d, scan=[dict(p=p, **v) for p, v in zip(P, q)]))
json.dump(out, open(os.path.join(HERE, "s9_mom2_m%d.json" % m), "w"), indent=0)
print("%.0f s" % (time.time() - t))
