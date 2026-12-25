# -*- coding: utf-8 -*-
"""Claim 1, second half (second sitting): the two other cells in which lane D finds a growing wave when the middle is held through 57.2 ohm um, with a side contact of the same resistance that follows the momentum (plan 1.2) instead.
Spectral elements (tdg2.py), law G, 0.85 ps.   A: Part V's lengths on the stack 5/5/5, volts +p on the inner and -p on the outer S gate (form V), p = 0.28.   B: lane D's best cell with the middle held: 6.5/6.8/5.3 nm, 113/97/136 nm, top level +0.32, Si 0.605 at 0, So 0.382 at 105 deg.
usage: s2_side.py [n1 n2 n3]"""
import json
import os
import sys

from tdg2 import *

ne = tuple(int(v) for v in sys.argv[1:4]) if len(sys.argv) > 3 else (4, 3, 4)
A = dict(stack=(5, 5, 5), len=PART5, form="V")
dA = (("Si", 2, 0.28, 0.0), ("So", 2, 0.28, 180.0))
B = dict(stack=(6.5, 6.8, 5.3), len=(113.0, 97.0, 136.0), lev={"T": 0.32}, form="V")
dB = (("Si", 2, 0.605, 0.0), ("So", 2, 0.382, 105.0))
rows, names = [], []
for n, c, d in (("A 5/5/5", A, dA), ("B 6.5/6.8/5.3", B, dB)):
    for lc in (50.0, 150.0) if n[0] == "B" else (50.0,):
        for k in (0.0, 0.45):
            for s in (0.0, 0.5, 1.0):
                rows.append(driven(c, d, s, gc=ZU / 57.2, lc=lc, kappa=k)), names.append("%s, side contact %g nm, kappa %.2f, voltages x %.1f" % (n, lc, k, s))
tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), "elements %s, degree 5" % (ne,), flush=True)
r, d = floquet(rows, nset=20, nkry=6, ne=ne, p=5)
for n, v in zip(names, r):
    print("   %-62s rate %8.4f per ps, turn %6.1f, speed %.4f, density %.3f %s" % (n, v["rate"], v["turn"], v["speed"], v["hmin"], "DEAD" if v["dead"] else ""), flush=True)
json.dump(dict(names=names, out=r, ne=ne, npp=d.npp), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2_side_%d-%d-%d.json" % ne), "w"), indent=1, default=float)
print("%d steps per period, %.0f s" % (d.npp, time.time() - tic))
