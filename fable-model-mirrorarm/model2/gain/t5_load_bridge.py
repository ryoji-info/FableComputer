# -*- coding: utf-8 -*-
"""E0: the load at the ends.  LoadRun (gtools.py) under law M with the sharp step against round 1's ChainRun (chain.py, read from its frozen folder), same rows, same steps: round 1's loaded cell on the fixed stack."""
import os; import importlib.util
import sys

OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "gain")
sys.path.insert(0, OLD)
import chain as C1
sys.path.remove(OLD)
from gtools import *

rows = [dict(stack=c["stack"], len=c["len"], lev=c["lev"], form="V", load=1.0, Rc=57.2, dr=[(e, k, a * s, p, "win") for e, k, a, p in c["pump"]] + [("SoR", 1, 0.002, ph, "win"), ("SoL", 1, -0.002, ph, "win")]) for c in (FIXED, FREE) for s in (0.0, 1.0) for ph in (0.0, 90.0)]
win = {"win": lambda t: window(t, 1)}
a = C1.ChainRun("mirror", rows, 3, envs=win)
b = LoadRun("mirror", rows, 3, envs=win, law="M", kw=0.0, npp=a.npp)
for n in (1, 9):
    ra, rb = a.go(n), b.go(n)
    d = max(float((x - y).abs().max()) for x, y in zip((a.h, a.q, a.P), (b.h, b.q, b.P)))
    print("after %d periods: fields differ by %.1e; steps per period %d" % (n if n == 1 else 10, d, a.npp), flush=True)
(ta, ya), (tb, yb) = a.odd(), b.odd()
for t, y, r, nm in ((ta, ya, ra, "round 1's chain.py"), (tb, yb, rb, "gtools.LoadRun")):
    Z = phasor(t, y, 38.864) / 0.002
    print(nm, ["%.3f/%.3f (speed %.3f)" % (*[v * shift_factor(rows[2 * i]["stack"]) for v in svd2(Z[2 * i], Z[2 * i + 1])], float(r["umax"][:, 2 * i].max())) for i in range(4)])
