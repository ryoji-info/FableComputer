# -*- coding: utf-8 -*-
"""Second sitting, D3(c): the 1-THz clock itself as the pump, for a bit wave at HALF the clock frequency (0.5 THz).  Part V's cell with all lengths about twice as long; clock at 1 THz on Si (+p) and So (-p), form P (form V beside it).
Mirrored cell, middle held at the density through R ohm um, or the head held, or the side contacts of the plan, or closed.  Rates per clock period (1 ps); lock 180 degrees = the odd wave repeats after two clock periods, that is 0.5 THz.
usage: s22_half.py <m>"""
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
P = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45]
clock = lambda p: [("Si", 1, p, 0.0, "cw"), ("So", 1, -p, 0.0, "cw")]
t, out = time.time(), []


def scan(name, st, ln, **kw):
    q = rates([dict(stack=st, len=ln, dr=clock(p), **dict(dict(form="P"), **kw)) for p in P], m, nper=24, last=6, budget=kw.get("hold") is not None, dt_factor=1.3)
    ok = [j for j in range(len(P)) if not q[j]["dead"]]
    x = next(((a, b) for a, b in zip(ok[:-1], ok[1:]) if q[a]["rate"] < 0 <= q[b]["rate"]), None)
    on = P[x[0]] - q[x[0]]["rate"] * (P[x[1]] - P[x[0]]) / (q[x[1]]["rate"] - q[x[0]]["rate"]) if x else None
    u = float(np.interp(on, [P[j] for j in ok], [q[j]["urun"] for j in ok])) if x else None
    ins = max((j for j in ok if q[j]["urun"] <= CEIL), key=lambda j: q[j]["rate"])
    lim = max((j for j in ok if q[j]["urun"] <= LIM), key=lambda j: q[j]["rate"])
    print("%-52s onset %s | best inside the ceiling %+.3f at p %.2f (speed %.2f, lock %.0f), inside the design limit %+.3f at %.2f | %s" % (name, "%.3f (speed %.3f)" % (on, u) if on else "none", q[ins]["rate"], P[ins], q[ins]["urun"], q[ins]["lock"], q[lim]["rate"], P[lim],
          " ".join("%.2f:%+.2f(%.2f)%s" % (p, v["rate"], v["urun"], "D" if v["dead"] else "") for p, v in zip(P, q))), flush=True)
    out.append(dict(name=name, stack=st, len=ln, kw={k: v for k, v in kw.items()}, onset=on, speed=u, scan=[dict(p=p, **v) for p, v in zip(P, q)]))
    json.dump(out, open(os.path.join(HERE, "s22_half_m%d.json" % m), "w"), indent=0)
    return on


for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    s = "/".join(map(str, st))
    best = None
    for f in (1.8, 1.9, 2.0, 2.1, 2.2):
        on = scan("%s x %.1f, density kept, R 0" % (s, f), st, tuple(f * v for v in ln), hold=0.0)
        if on and (best is None or on < best[0]):
            best = (on, f)
    f = best[1] if best else 2.0
    L = tuple(f * v for v in ln)
    for R in (10.0, 15.0, 20.0, 30.0, 40.0, 57.2, 100.0):
        scan("%s x %.1f, density kept, R %.1f" % (s, f, R), st, L, hold=R)
    scan("%s x %.1f, form V, R 0" % (s, f), st, L, hold=0.0, form="V")
    scan("%s x %.1f, head kept, R 0" % (s, f), st, L, hold=0.0, head=(1.0, 1.0))
    scan("%s x %.1f, head in, density out, R 0" % (s, f), st, L, hold=0.0, head=(1.0, 0.0))
    scan("%s x %.1f, head kept, R 15" % (s, f), st, L, hold=15.0, head=(1.0, 1.0))
    scan("%s x %.1f, closed" % (s, f), st, L)
    scan("%s x %.1f, side contact c220, plan's rule" % (s, f), st, L, **SIDE["c220"])
    scan("%s x %.1f, side contact c220, real rule" % (s, f), st, L, **SIDE["c220r"])
    scan("%s x %.1f, density kept, R 0, 0.40 ps" % (s, f), st, L, hold=0.0, tau=TAU * 0.40 / 0.85)
    scan("%s x %.1f, density kept, R 15, 0.40 ps" % (s, f), st, L, hold=15.0, tau=TAU * 0.40 / 0.85)
print("%.0f s" % (time.time() - t))
