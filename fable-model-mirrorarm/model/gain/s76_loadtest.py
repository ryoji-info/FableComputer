# -*- coding: utf-8 -*-
"""Second sitting: test of the load at the ends (load.py): rate of the small odd wave by power iteration in both programs.  (The first test, s75_load.py test, read cell.py's rate from the 1-THz phasor at the ends; that is wrong for a wave whose frequency is not 1 THz.)
Also: a load is worth so many nm of extra sheet:  X m K x LU;  a cell without load whose outer stretch is longer by that much."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import LoadRun, X_of, half
from half import LU, rates
import onset

HERE = os.path.dirname(os.path.abspath(__file__))
onset.Run = LoadRun
w = {b["island"]: b["row"] for b in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"]}["28/6/50:So"]
w = dict(w, stack=tuple(w["stack"]), dr=[tuple(d) for d in w["dr"]])
So = w["len"][2]
mKe = half.Half([w], n=42).mK[-1, 0]
extra = X_of(w["stack"][1], So) * mKe * LU
print("load of one own outer S gate (%.1f nm): worth %.1f nm of sheet" % (So, extra), flush=True)
rows = [dict(w, load=f * So) for f in (0.0, 0.5, 1.0)] + [dict(w, load=So, len=(w["len"][0] * f, w["len"][1] * f, So)) for f in (0.90, 0.86, 0.82)] + [dict(w, load=So, dr=[]), dict(w, len=(w["len"][0], w["len"][1], So + extra), dr=[]), dict(w, load=So, len=(w["len"][0] * 0.86, w["len"][1] * 0.86, So), dr=[])]
t0 = time.time()
A = rates(rows, nper=24, last=4, n=84)
A2 = rates(rows, nper=24, last=4, n=168)
B = onset.grow(rows, 4, nper=24, last=4)
B3 = onset.grow(rows, 3, nper=24, last=4)
out = []
for r, a, a2, b, b3 in zip(rows, A, A2, B, B3):
    out.append(dict(load=r.get("load", 0.0), len=r["len"], pump=bool(r["dr"]), half84=a, half168=a2, cell84=b, cell63=b3))
    print("load %.1f nm, lengths %s, %-7s: half.py 84; 168 cells %.3f (spread %.3f, turn %.0f deg); %.3f; cell.py 63; 84 cells %.3f; %.3f (spread %.3f)" % (r.get("load", 0.0), "/".join("%.1f" % v for v in r["len"]), "pump" if r["dr"] else "no pump", a["rate"], a["spread"], a["lock"], a2["rate"], b3["rate"], b["rate"], b["spread"]), flush=True)
json.dump(out, open(os.path.join(HERE, "s76_loadtest.json"), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
