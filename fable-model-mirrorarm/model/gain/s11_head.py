# -*- coding: utf-8 -*-
"""Second sitting: how much of Part V's gain comes from what its ideal source end does.  Quarter cell = held middle (hold 0).  The end holds phi/m + a u^2/2 while fluid enters and phi/m + b u^2/2 while it leaves:
(0, 0) the density, Part V's end;  (1, 1) the whole head: the end then does no work on the wave (energy budget: q1 b1 = 0);  (1, 0) a large reservoir at rest: the entering fluid is accelerated out of it, the leaving fluid
loses its motion in it.  Onset, speed, budget.  usage: s11_head.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
P = [0.0, 0.05, 0.10, 0.13, 0.16, 0.19, 0.22, 0.26, 0.30, 0.35, 0.40]
t, out = time.time(), []
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    for R in (0.0, 20.0):
        for hd in ((0.0, 0.0), (0.25, 0.25), (0.5, 0.5), (1.0, 1.0), (1.0, 0.0)):
            q = rates([dict(stack=st, len=ln, form="P", hold=R, head=hd, dr=pump(p)) for p in P], m, nper=16, last=4, budget=True, dt_factor=1.3)
            ok = [j for j in range(len(P)) if not q[j]["dead"]]
            x = next(((a, b) for a, b in zip(ok[:-1], ok[1:]) if q[a]["rate"] < 0 <= q[b]["rate"]), None)
            on = P[x[0]] - q[x[0]]["rate"] * (P[x[1]] - P[x[0]]) / (q[x[1]]["rate"] - q[x[0]]["rate"]) if x else None
            u = float(np.interp(on, [P[j] for j in ok], [q[j]["urun"] for j in ok])) if x else None
            g = q[3]["budget"]
            print("%s hold %4.0f ohm um, head held (in, out) %s: onset %s%s | %s | p 0.13: middle %+.2f pump work %+.2f loss %+.2f" % (st, R, hd, "%.4f" % on if on else "none", " at speed %.3f" % u if on else "",
                  "  ".join("%.2f:%+.3f(%.2f)%s" % (p, v["rate"], v["urun"], "D" if v["dead"] else "") for p, v in zip(P, q)), g["middle"], g["pump work"], g["loss"]), flush=True)
            out.append(dict(stack=st, hold=R, head=hd, onset=on, speed=u, scan=[dict(p=p, **v) for p, v in zip(P, q)]))
            json.dump(out, open(os.path.join(HERE, "s11_head_m%d.json" % m), "w"), indent=0)
print("%.0f s" % (time.time() - t))
