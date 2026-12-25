# -*- coding: utf-8 -*-
"""Second sitting: which friction time would a pumped mirrored cell with a PASSIVE middle need?  (2-THz pump of Part V on the plan's lengths; middle closed, head kept through R 0 and 20 ohm um, side contacts c50 and c220 with the balance of momentum.)
Hand estimate made before this run: a density that swings at 2 THz by s everywhere in the cell adds (pi/2) s per period to the rate.  The charge for it must run through the middle at a speed of about pi c s (c: wave speed of the cell, 0.617 on 5/5/5, 0.503 on 2/2/2).
At the ceiling 0.429 this allows s = 0.22 and 0.27, a gain of 0.35 and 0.43 per ps, against a loss of 0.76 and 0.87 at 0.85 ps.  Prediction: no onset below a friction time of about 3 ps.
usage: s38_tau.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *
from search3 import SIDE

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
TAUS = [0.85, 1.2, 1.7, 2.4, 3.4, 4.8]
P = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20, 0.24, 0.28]
MID = [("closed", {}), ("head kept, R 0", dict(hold=0.0, head=(1.0, 1.0))), ("head kept, R 20", dict(hold=20.0, head=(1.0, 1.0))), ("c50, balance of momentum", SIDE["c50r"]), ("c220, balance of momentum", SIDE["c220r"])]
t, out = time.time(), []
for tps in TAUS:
    n = 18 if tps < 1.5 else 28 if tps < 3 else 40
    cases = [(st, ln, nm, kw) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for nm, kw in MID]
    q = rates([dict(stack=st, len=ln, form="P", tau=TAU * tps / 0.85, dr=pump(p), **kw) for st, ln, nm, kw in cases for p in P], m, nper=n, last=6)
    for i, (st, ln, nm, kw) in enumerate(cases):
        o = q[i * len(P):(i + 1) * len(P)]
        ok = [j for j in range(len(P)) if not o[j]["dead"]]
        x = next(((a, b) for a, b in zip(ok[:-1], ok[1:]) if o[a]["rate"] < 0 <= o[b]["rate"]), None)
        on = u = None
        if x:
            w = -o[x[0]]["rate"] / (o[x[1]]["rate"] - o[x[0]]["rate"])
            on, u = P[x[0]] + w * (P[x[1]] - P[x[0]]), o[x[0]]["urun"] + w * (o[x[1]]["urun"] - o[x[0]]["urun"])
        ins = [j for j in ok if o[j]["urun"] <= CEIL]
        b = max(ins, key=lambda j: o[j]["rate"])
        out.append(dict(m=m, tau_ps=tps, stack=st, middle=nm, onset=on, speed=u, best=dict(p=P[b], rate=o[b]["rate"], speed=o[b]["urun"]), scan=[dict(p=p, rate=r["rate"], spread=r["spread"], urun=r["urun"], lock=r["lock"], dead=bool(r["dead"])) for p, r in zip(P, o)]))
        print("tau %.2f ps %s %-26s onset %s | best inside the ceiling %+.3f at p %.2f (speed %.2f) | %s" % (tps, "/".join(map(str, st)), nm, "%.3f (speed %.2f)" % (on, u) if on else "none", o[b]["rate"], P[b], o[b]["urun"], " ".join("%.2f:%s" % (p, "fails" if r["dead"] else "%+.2f(%.2f,s%.2f)" % (r["rate"], r["urun"], r["spread"])) for p, r in zip(P, o))), flush=True)
    json.dump(out, open(os.path.join(HERE, "s38_tau_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - t), flush=True)
