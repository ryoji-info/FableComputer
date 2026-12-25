# -*- coding: utf-8 -*-
"""Second sitting, test (3) with half.py: the middle of a mirrored cell held by a node of R ohm um (R shared by both halves), Part V's pump pattern (S gate at the middle +p, outer S gates -p, the lead follows the gate at the middle).
Onset, fluid speed and energy budget at the onset against R; stacks 2/2/2 and 5/5/5; friction 0.85 and 0.40 ps; then the side contacts of the plan with both momentum rules.  usage: s5_holdscan.py <m>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

HERE = os.path.dirname(os.path.abspath(__file__))
m = int(sys.argv[1])
P = {0.85: [0.0, 0.03, 0.06, 0.09, 0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.18, 0.20, 0.23, 0.26], 0.40: [0.0, 0.06, 0.12, 0.16, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.33, 0.36, 0.40]}
RS = [0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 57.2, 75.0, 100.0, 150.0]
CON = [("c220 plan", dict(gc=0.7258, lc=220.0)), ("c220 real", dict(gc=0.7258, lc=220.0, mom="real")), ("c50 plan", dict(gc=0.1650, lc=50.0)), ("c50 real", dict(gc=0.1650, lc=50.0, mom="real")), ("none", {})]
out, t0 = [], time.time()
for tps in (0.85, 0.40):
    for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
        for nm, kw in [("node %.1f" % R, dict(hold=R)) for R in RS] + CON:
            base = dict(stack=st, len=ln, form="P", tau=TAU * tps / 0.85, **kw)
            p = P[tps]
            r = rates([dict(base, dr=pump(v)) for v in p], m, nper=16, last=4)
            ok = [i for i in range(len(p)) if not r[i]["dead"]]
            x = None
            for i, j in zip(ok[:-1], ok[1:]):
                if r[i]["rate"] < 0 <= r[j]["rate"]:
                    x = p[i] - r[i]["rate"] * (p[j] - p[i]) / (r[j]["rate"] - r[i]["rate"])
                    break
            ins = [i for i in ok if r[i]["urun"] <= CEIL]
            b = max(ins, key=lambda i: r[i]["rate"])
            e = dict(stack=st, tau_ps=tps, contact=nm, onset=x, best_rate_inside=r[b]["rate"], best_p=p[b], best_speed=r[b]["urun"], scan=[dict(p=v, **q) for v, q in zip(p, r)])
            q = rates([dict(base, dr=pump(x if x else 0.14 if tps == 0.85 else 0.25))], m, nper=20, last=4, budget=True)[0]
            e["at"] = dict(p=x if x else 0.14 if tps == 0.85 else 0.25, **q)
            out.append(e)
            g = q["budget"]
            print("%s %.2f ps %-10s onset %s | at p %.4f: rate %+.4f speed %.3f hmin %.2f q(0) at 2 THz %.3f; budget middle %+.2f side %+.2f pump work %+.2f loss %+.2f | best inside the ceiling %+.3f at %.2f (speed %.2f) | %.0f s" % (
                st, tps, nm, "%.4f" % x if x else "none  ", e["at"]["p"], q["rate"], q["urun"], q["hmin"], q["Q2"], g["middle"], g["side contact"], g["pump work"], g["loss"], e["best_rate_inside"], e["best_p"], e["best_speed"], time.time() - t0), flush=True)
            json.dump(out, open(os.path.join(HERE, "s5_holdscan_m%d.json" % m), "w"), indent=0)
