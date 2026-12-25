# -*- coding: utf-8 -*-
"""Second sitting: do the results depend on the weak artificial smoothing (fourth differences, strength sm, normal value 0.2)?  Where the even state has fronts that the model's own viscosity does not smooth, the smoothing sets their width, and a rate
that changes with it is no result of the model.  half.py with the exact head relation, sm = 0.4, 0.2, 0.1, 0.05 on the same grid.
usage: s55_smoothing.py <m> <group,group,...>      groups: onset (Part V's onset, plan's cells, head kept), half (0.5-THz cells), closed (best closed rows), open (best rows with the head kept)"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half
from half import MAIN, PART5, pump

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda fn: json.load(open(os.path.join(HERE, fn)))
m, tic, out = int(sys.argv[1]), time.time(), []
SM = [0.4, 0.2, 0.1, 0.05]
x19, x20 = tuple(1.9 * v for v in PART5), tuple(2.0 * v for v in MAIN)
hp = lambda p: [("Si", 1, p, 0.0, "cw"), ("So", 1, -p, 0.0, "cw")]
G = {"onset": [("2/2/2 density R 0 p %.2f" % p, dict(stack=(2, 2, 2), len=PART5, form="P", hold=0.0, dr=pump(p))) for p in (0.14, 0.15)]
     + [("2/2/2 density R 20 p %.2f" % p, dict(stack=(2, 2, 2), len=PART5, form="P", hold=20.0, dr=pump(p))) for p in (0.13, 0.14, 0.20, 0.26)]
     + [("5/5/5 density R 20 p %.2f" % p, dict(stack=(5, 5, 5), len=MAIN, form="P", hold=20.0, dr=pump(p))) for p in (0.11, 0.18, 0.23)]
     + [("%s closed p %.2f" % ("/".join(map(str, st)), p), dict(stack=st, len=ln, form="P", dr=pump(p))) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for p in (0.02, 0.13)]
     + [("%s head R %d p %.2f" % ("/".join(map(str, st)), R, p), dict(stack=st, len=ln, form="P", hold=float(R), head=(1.0, 1.0), dr=pump(p))) for st, ln, R, p in (((5, 5, 5), MAIN, 0, 0.28), ((5, 5, 5), MAIN, 20, 0.20), ((5, 5, 5), MAIN, 20, 0.24), ((2, 2, 2), PART5, 20, 0.24))],
     "half": [("2/2/2 x 1.9 density R %d p %.2f" % (R, p), dict(stack=(2, 2, 2), len=x19, form="P", hold=float(R), dr=hp(p))) for R, p in ((10, 0.20), (10, 0.22), (10, 0.30), (15, 0.30))]
     + [("5/5/5 x 2.0 density R %d p %.2f" % (R, p), dict(stack=(5, 5, 5), len=x20, form="P", hold=float(R), dr=hp(p))) for R, p in ((10, 0.18), (10, 0.20), (30, 0.25))]
     + [("search " + o["island"], o["row"]) for o in J("s20_search3_p1_085_early.json")],
     "closed": [(o["file"][8:14] + " " + o["island"], o["row"]) for o in J("s28_closed_p1_085_p2_085_gen25.json") if "c220" not in o["island"]],
     "open": [(t + " " + b["island"], b["row"]) for t in ("x2_085", "x1_085") for b in J("search3_%s.json" % t)["best"]]}
f = lambda r: ("chokes" if r.get("choked") else "fails ") if r["dead"] else "%+.3f" % r["rate"]
for g in sys.argv[2].split(","):
    res = {s: half.rates([w for _, w in G[g]], m, nper=22 if g in ("half",) else 18, last=6 if g == "half" else 4, sm=s) for s in SM}
    for i, (nm, w) in enumerate(G[g]):
        r = [res[s][i] for s in SM]
        out.append(dict(group=g, name=nm, m=m, row=w, rates={str(s): x["rate"] for s, x in zip(SM, r)}, dead={str(s): bool(x["dead"]) for s, x in zip(SM, r)}, speed=r[1]["urun"]))
        print("m %d %-7s %-34s %s | speed %.2f" % (m, g, nm, "  ".join("sm %.2f %s" % (s, f(x)) for s, x in zip(SM, r)), r[1]["urun"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "s55_smoothing_m%d_%s.json" % (m, sys.argv[2].replace(",", "_"))), "w"), indent=0)
    print("%.0f s" % (time.time() - tic), flush=True)
