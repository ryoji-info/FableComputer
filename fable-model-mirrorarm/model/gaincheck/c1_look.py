# -*- coding: utf-8 -*-
"""Claim 1, first look: run B's cell (closed, 28/6/50 nm, one 2-THz voltage on both outer S gates, form V) with the DG program: rates, sharp and smooth step of K."""
import json
import sys
import time
from tdg import *

ne = tuple(int(v) for v in sys.argv[1:4])
p = int(sys.argv[4])
nset = int(sys.argv[5]) if len(sys.argv) > 5 else 14
CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V")
rows, names = [], []
for kw in (0, 10, 20):
    for s in (0.75, 1.0):
        rows.append(dict(CB, kw=kw, dr=[("So", 2, 0.3512137769964725 * s, 0.0, "cw")]))
        names.append("kw %g x %.2f" % (kw, s))
t = time.time()
r, d = floquet(rows, nset=nset, nkry=6, ne=ne, p=p)
for n, v in zip(names, r):
    print("%-14s rate %.4f turn %.1f (next %s) speed %.4f lowest density %.3f drift %.1e residual %.0e %s" % (n, v["rate"], v["turn"], [(round(a, 3), round(b)) for a, b in v["all"][1:3]], v["speed"], v["hmin"], v["drift"], v["resid"], "DEAD" if v["dead"] else ""), flush=True)
print("steps per period", d.npp, "%.0f s" % (time.time() - t))
json.dump(dict(ne=ne, p=p, npp=d.npp, names=names, rows=r), open("c1_look_p%d_%d-%d-%d.json" % ((p,) + ne), "w"), indent=1)
