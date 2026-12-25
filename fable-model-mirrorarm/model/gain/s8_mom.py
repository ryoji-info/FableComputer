# -*- coding: utf-8 -*-
"""Second sitting: which momentum must the fluid from the middle contact bring, so that Part V's onset appears?  Strong short side contact (l_c 20 nm, 5.7 and 1.7 ohm um), Part V's pump pattern,
u_s = (a, b) times the local velocity for entering / leaving fluid, against the node with the density held (hold 0 = Part V's source end).  usage: s8_mom.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
P = [0.0, 0.05, 0.10, 0.13, 0.15, 0.17, 0.20, 0.25]
kinds = [("Part V's end (density held)", dict(hold=0.0))] + [("side, u_s = %.0f u in, %.0f u out, %4.1f ohm um" % (a, b, ZU / g), dict(gc=g, lc=20.0, mom=(a, b))) for g in (30.0, 100.0) for a, b in ((2, 2), (1, 1), (0, 1), (0, 0), (2, 0), (0, 2))]
t, out = time.time(), []
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    r = rates([dict(stack=st, len=ln, form="P", dr=pump(p), **kw) for _, kw in kinds for p in P], m, nper=16, last=4, budget=True, dt_factor=1.3)
    for i, (nm, kw) in enumerate(kinds):
        q = r[i * len(P):(i + 1) * len(P)]
        ok = [j for j in range(len(P)) if not q[j]["dead"]]
        x = next((P[a] - q[a]["rate"] * (P[b] - P[a]) / (q[b]["rate"] - q[a]["rate"]) for a, b in zip(ok[:-1], ok[1:]) if q[a]["rate"] < 0 <= q[b]["rate"]), None)
        g = q[4]["budget"]
        print("%s %-44s onset %-7s %s | p 0.15: middle %+.2f side %+.2f pump work %+.2f loss %+.2f" % (st, nm, "%.4f" % x if x else "none", "  ".join("%.2f:%+.3f(%.2f)%s" % (p, v["rate"], v["urun"], "D" if v["dead"] else "") for p, v in zip(P, q)),
              g["middle"], g["side contact"], g["pump work"], g["loss"]), flush=True)
        out.append(dict(stack=st, kind=nm, onset=x, scan=[dict(p=p, **v) for p, v in zip(P, q)]))
json.dump(out, open(os.path.join(HERE, "s8_mom_m%d.json" % m), "w"), indent=0)
print("%.0f s" % (time.time() - t))
