# -*- coding: utf-8 -*-
"""Test 2 (b): Part V's pump onset, stack 2/2/2, Part V's lengths, form P (Si +p, So -p at 2 THz), middle held ideally with density and stress 0 at x = 0 ('both').  Two quarter cells back to back; the odd wave is the wave of the quarter cell.
usage: t2_onset.py [p] [n1 n2 n3]"""
import json
import sys
import time

from tdg import *

p = int(sys.argv[1]) if len(sys.argv) > 1 else 4
ne = tuple(int(v) for v in sys.argv[2:5]) if len(sys.argv) > 4 else (4, 3, 4)
ps = (0.13, 0.14, 0.15, 0.16)
tic = time.time()
res = {}
for form in ("both", "density"):
    rows = [dict(stack=(2, 2, 2), len=PART5, form="P", dr=[("Si", 2, a, 0.0, "cw"), ("So", 2, -a, 0.0, "cw")], mid=dict(R=0.0, head=(0, 0), stress=form)) for a in ps]
    r, d = floquet(rows, nset=24, nkry=6, ne=ne, p=p, grade=0.6)
    g = [v["rate"] for v in r]
    on = [ps[i] - g[i] * (ps[i + 1] - ps[i]) / (g[i + 1] - g[i]) for i in range(len(ps) - 1) if g[i] < 0 <= g[i + 1]]
    print("%-8s onset %s   rates per ps %s  turn %s speed %s residual %s drift %s  steps per period %d, %.0f s" % (form, np.round(on, 5), np.round(g, 5), [round(v["turn"], 1) for v in r], [round(v["speed"], 4) for v in r], ["%.0e" % v["resid"] for v in r], ["%.0e" % v["drift"] for v in r], d.npp, time.time() - tic), flush=True)
    res[form] = dict(p=ps, rates=g, onset=on, speed=[v["speed"] for v in r])
json.dump(dict(ne=ne, p=p, npp=d.npp, **res), open("t2_onset_p%d_%d-%d-%d.json" % ((p,) + ne), "w"), indent=1)
