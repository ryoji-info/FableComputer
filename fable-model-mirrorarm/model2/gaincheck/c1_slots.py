# -*- coding: utf-8 -*-
"""One clock slot from rest under law G: run B's cell and cell W, without a load and with a gate of their own size behind 57.2 ohm um, and lane D's best closed cell.
usage: c1_slots.py <e|f> <group> <grid>   (grid as in c2_load.py);  groups: closed, loaded"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
from tdg2 import *

prog, grp, grid = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(",")]
PB = (("So", 2, A_B, 0.0),)
ld = lambda c: dict(c, load=dict(X=X_of(c["stack"][1], c["len"][2]), R=57.2))
jobs = []
for n, c, dr, ss in (("run B", RUN_B, PB, (0.0, 1.0, 1.3)), ("cell W", CELL_W, DR_W, (0.0, 1.0, 1.2))):
    for s in ss:
        jobs.append(("%s x %.1f%s" % (n, s, ", loaded" if grp == "loaded" else ""), driven(ld(c) if grp == "loaded" else c, dr, s, "win")))
if grp == "one":
    jobs = [jobs[1]]
tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), prog, grp, grid, flush=True)
if prog == "e":
    out, d = slot_gain(jobs, p=int(grid[0]), ne=tuple(int(a) for a in grid[1:4]))
    tail = "points %d, steps per period %d" % (d.h.shape[0] * d.h.shape[1], d.npp)
else:
    from fd2 import fd_slot
    N, filt = int(grid[0]), grid[1] if len(grid) > 1 else 0.0
    out = fd_slot(jobs, N=N, filt=filt)
    tail = "cells per half %d, steps per period %d" % (N, out[0]["npp"])
print("   %s, %.0f s" % (tail, time.time() - tic))
json.dump(dict(prog=prog, group=grp, grid=grid, out=out), open(os.path.join(HERE, "c1s_%s_%s_%s.json" % (prog, grp, sys.argv[3].replace(",", "-"))), "w"), indent=1, default=float)
