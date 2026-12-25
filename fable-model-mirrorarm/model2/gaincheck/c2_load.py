# -*- coding: utf-8 -*-
"""Claim 2: the pumped cell with the next gate as load, one clock slot from rest, law G.  My two programs (e: spectral elements, f: finite differences).
usage: c2_load.py <e|f> <group> <grid>    grid for e: p,n1,n2,n3   for f: N[,filter[,cfl]]
groups: main   no pump, x 0.9, 1.0, 1.05 of lane D's loaded cell
        tau    0.40, 0.60, 1.0 ps;  150 ohm um;  law M;  without the load
        edge   edge of the stiffness 5 and 20 nm
        len    each of the three lengths plus and minus 2 %, all together plus and minus 2 %, levels and distances 2 %
        size   inputs 0.01, 0.03, 0.06, 0.10
        two    the cell with two 2-THz voltages
        lead   another rule for the load's end: whole head / density / force kept is a matter of my DG only ('stress' key)
        read   read ends 34.864 ... 46.864 (e only)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
from tdg2 import *

prog, grp, grid = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(",")]
X_IN = X_of(7.9, 94.3)
LD = dict(X=X_IN, R=57.2)
base = dict(LOADED, load=LD)
cell = lambda s=1.0, **kw: driven(dict(base, **kw), DR_LOADED, s, "win")
jobs, v, reads = [], 0.002, (38.864,)
if grp == "main":
    jobs = [("no pump", cell(0.0)), ("x 0.9", cell(0.9)), ("x 1.0", cell(1.0)), ("x 1.05", cell(1.05))]
elif grp == "tau":
    for n, t in (("0.40 ps", 1.6169), ("0.60 ps", TAU * 0.6 / 0.85), ("1.00 ps", TAU / 0.85)):
        jobs += [("no pump, " + n, cell(0.0, tau=t)), ("x 1.0, " + n, cell(1.0, tau=t))]
    L2 = dict(X=X_IN, R=150.0)
    jobs += [("no pump, 150 ohm um", cell(0.0, load=L2)), ("x 1.0, 150 ohm um", cell(1.0, load=L2))]
elif grp == "lawM":
    jobs = [("law M, no pump", cell(0.0, law="M")), ("law M, x 1.0", cell(1.0, law="M"))]
elif grp == "noload":
    c = dict(LOADED)
    jobs = [("without the load, no pump", driven(c, DR_LOADED, 0.0, "win")), ("without the load, x 1.0", driven(c, DR_LOADED, 1.0, "win"))]
elif grp == "edge":
    for k in (5.0, 10.0, 20.0):
        jobs += [("no pump, edge %g nm" % k, cell(0.0, kw=k)), ("x 1.0, edge %g nm" % k, cell(1.0, kw=k))]
elif grp == "len":
    l = LOADED["len"]
    for n, f in (("gate +2 %", (1.02, 1, 1)), ("gate -2 %", (0.98, 1, 1)), ("gap +2 %", (1, 1.02, 1)), ("gap -2 %", (1, 0.98, 1)), ("outer +2 %", (1, 1, 1.02)), ("outer -2 %", (1, 1, 0.98)), ("all +2 %", (1.02,) * 3), ("all -2 %", (0.98,) * 3)):
        ln = tuple(a * b for a, b in zip(l, f))
        jobs.append((n, cell(1.0, len=ln, load=dict(X=X_of(7.9, ln[2]), R=57.2))))
elif grp == "size":
    jobs = [("input %g" % a, cell(1.0)) for a in (0.01, 0.03, 0.06, 0.10)]
elif grp == "two":
    c2 = dict(stack=(80.0, 8.4, 76.2), len=(152.2, 177.9, 80.5), lev={"T": -0.145}, form="V", load=dict(X=X_of(8.4, 80.5), R=57.2))
    dr2 = (("Si", 2, 0.155, 0.0), ("So", 2, 0.399, 307.0))
    jobs = [("two voltages x %.2f" % s, driven(c2, dr2, s, "win")) for s in (0.0, 0.95, 1.0)]
elif grp == "read":
    jobs = [("no pump", cell(0.0)), ("x 1.0", cell(1.0))]
    reads = (22.864, 26.864, 30.864, 34.864, 38.864, 42.864, 46.864)
elif grp == "lead":
    for s in ("both", "density", "pressure"):
        jobs.append(("x 1.0, rule %s" % s, cell(1.0, load=dict(LD, stress=s))))
tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), prog, grp, grid, "X = %.6f" % X_IN, flush=True)
if prog == "e":
    kw = dict(p=int(grid[0]), ne=tuple(int(a) for a in grid[1:4]), reads=reads)
    if grp == "size":
        out = []
        for (n, r), a in zip(jobs, (0.01, 0.03, 0.06, 0.10)):
            o, d = slot_gain([(n, r)], v=a, **kw)
            out += o
    else:
        out, d = slot_gain(jobs, v=v, chunk=16, **kw)
    if len(reads) > 1:
        for o in out:
            print("   %-10s " % o["name"] + "; ".join("%.3f: %.3f / %.3f" % (t, *o["gain_%g" % t]) for t in reads))
    tail = "points %d, steps per period %d" % (d.h.shape[0] * d.h.shape[1], d.npp)
else:
    from fd2 import fd_slot
    N, filt = int(grid[0]), grid[1] if len(grid) > 1 else 0.0
    out = fd_slot(jobs, N=N, v=v, tend=reads[0], filt=filt, cfl=grid[2] if len(grid) > 2 else 0.9)
    tail = "cells per half %d, steps per period %d" % (N, out[0]["npp"])
print("   %s, %.0f s" % (tail, time.time() - tic))
json.dump(dict(prog=prog, group=grp, grid=grid, out=out, X=X_IN, seconds=time.time() - tic), open(os.path.join(HERE, "c2_%s_%s_%s.json" % (prog, grp, sys.argv[3].replace(",", "-"))), "w"), indent=1, default=float)
