# -*- coding: utf-8 -*-
"""Claim 1: rate of run B's cell with the DG program on several grids.  usage: c1_grid.py <out> <nset> <p>:<n1>-<n2>-<n3> ..."""
import json
import sys
import time
from tdg import *

out, nset = sys.argv[1], int(sys.argv[2])
CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V")
A = 0.3512137769964725
rows, names = [], []
for kw in (0, 20):
    for s in (0.5, 0.9, 1.0, 1.1):
        rows.append(dict(CB, kw=kw, dr=[("So", 2, A * s, 0.0, "cw")]))
        names.append("kw %g x %.2f" % (kw, s))
res = {}
for g in sys.argv[3:]:
    p, ne = g.split(":")
    ne = tuple(int(v) for v in ne.split("-"))
    t = time.time()
    r, d = floquet(rows, nset=nset, nkry=6, ne=ne, p=int(p))
    print("elements %s degree %s, steps per period %d, %.0f s" % (ne, p, d.npp, time.time() - t))
    for n, v in zip(names, r):
        print("   %-14s rate %.4f turn %.1f (next %.3f) speed %.4f lowest density %.3f drift %.1e%s" % (n, v["rate"], v["turn"], v["all"][1][0] if v["all"] else float("nan"), v["speed"], v["hmin"], v["drift"], " DEAD" if v["dead"] else ""), flush=True)
    res[g] = dict(npp=d.npp, rows=dict(zip(names, r)))
    json.dump(res, open(out + ".json", "w"), indent=1)
