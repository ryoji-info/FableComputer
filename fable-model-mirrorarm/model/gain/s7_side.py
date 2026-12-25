# -*- coding: utf-8 -*-
"""Second sitting: does a STRONG side contact at the middle do what the ideal source end of Part V does?  Shunt over l_c (20, 50 nm) with conductance g_c from 1 to 30 (170 to 6 ohm um), Part V's pump pattern, and the momentum of the
exchanged fluid by the plan's rule (none is exchanged) and by the 'real' rule (leaving fluid takes its velocity with it, entering fluid brings none).  Phase of the pump on the lead's side is that of the gates.
usage: s7_side.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
P = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
rows, tag = [], []
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    for mom in ("plan", "real"):
        for lc in (20.0, 50.0):
            for gc in (1.0, 3.0, 10.0, 30.0):
                for p in P:
                    rows.append(dict(stack=st, len=ln, form="P", gc=gc, lc=lc, mom=mom, dr=pump(p)))
                    tag.append((st, mom, lc, gc, p))
t = time.time()
r = rates(rows, m, nper=16, last=4, budget=True, dt_factor=1.3)
out = []
for i in range(0, len(rows), len(P)):
    q = r[i:i + len(P)]
    print("%s %s l_c %2.0f g_c %4.1f (%5.1f ohm um): %s | at p 0.15: side contact %+.2f pump work %+.2f loss %+.2f" % (tag[i][:4] + (ZU / tag[i][3],) + ("  ".join("%.2f:%+.3f(%.2f)%s" % (p, x["rate"], x["urun"], "D" if x["dead"] else "") for p, x in zip(P, q)),
          q[3]["budget"]["side contact"], q[3]["budget"]["pump work"], q[3]["budget"]["loss"])))
    out.append(dict(stack=tag[i][0], mom=tag[i][1], lc=tag[i][2], gc=tag[i][3], scan=[dict(p=p, **x) for p, x in zip(P, q)]))
json.dump(out, open(os.path.join(HERE, "s7_side_m%d.json" % m), "w"), indent=0)
print("%.0f s" % (time.time() - t))
