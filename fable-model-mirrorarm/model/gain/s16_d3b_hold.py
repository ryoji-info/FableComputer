# -*- coding: utf-8 -*-
"""Second sitting, D3(b) in the ideal case: even 1-THz clock alone, the middle of the mirrored cell held (density kept, as Part V's source end) through R = 0, 10, 20, 30 ohm um.
Is Part V's gain there also when the 2-THz pump is replaced by the 1-THz clock?  Same clocks and lengths as s13_d3b.py, 0.85 ps.  usage: s16_d3b_hold.py"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *
from s13_clocks import A, CL, F
from search3 import judge, score

HERE = os.path.dirname(os.path.abspath(__file__))
np.seterr(all="ignore")
t0 = time.time()
rows, info = [], []
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for R in (0.0, 10.0, 20.0, 30.0):
        for cl, el in CL.items():
            for f in F:
                for a in A:
                    L = tuple(f * v for v in ln)
                    rows.append(dict(stack=st, len=L, form="V", tc=sum(L) / 2, hold=R, dr=[(e, 1, s * a, 0.0, "cw") for e, s in el]))
                    info.append(dict(stack="/".join(map(str, st)), R=R, clock=cl, f=f, A=a))
o = judge(rows, 2, 1.0)
fine = judge(rows, 3, 1.0)
for r, q in zip(o, fine):
    r["fine"] = q
json.dump([dict(info=i, coarse=r) for i, r in zip(info, o)], open(os.path.join(HERE, "s16_d3b_hold.json"), "w"), indent=0)
print("%d rows on two grids, %.0f s" % (len(rows), time.time() - t0), flush=True)
sc = lambda r, u: min(score(r, u), score(r["fine"], u))
for st in ("5/5/5", "2/2/2"):
    for R in (0.0, 10.0, 20.0, 30.0):
        for cl in CL:
            ii = [i for i, w in enumerate(info) if (w["stack"], w["R"], w["clock"]) == (st, R, cl)]
            k = max(ii, key=lambda i: sc(o[i], CEIL))
            r, w = o[k]["fine"], info[k]
            print("%s R %2.0f clock %-7s best inside the ceiling %+.3f (42 cells %+.3f) at A %.2f, lengths x %.2f, speed %.3f, hmin %.2f, density at the ends at 1 and 2 THz %.3f %.3f, current through the middle at 1 and 2 THz %.3f %.3f" % (
                st, R, cl, r["rate"], o[k]["rate"], w["A"], w["f"], r["urun"], r["hminrun"], r["L1"], r["L2"], r["Q1"], r["Q2"]))
grew = [i for i in range(len(rows)) if o[i]["rate"] > 0 and o[i]["fine"]["rate"] > 0 and not o[i]["dead"] and not o[i]["fine"]["dead"]]
print("rows that grow on both grids: %d of %d (inside the ceiling: %d, inside the design limit: %d)" % (len(grew), len(rows), sum(o[i]["fine"]["urun"] <= CEIL for i in grew), sum(o[i]["fine"]["urun"] <= LIM for i in grew)))
for i in sorted(grew, key=lambda i: o[i]["fine"]["urun"])[:12]:
    q = o[i]["fine"]
    print("   ", info[i], "rates %+.3f %+.3f speed %.3f hmin %.2f Q1 %.3f Q2 %.3f" % (o[i]["rate"], q["rate"], q["urun"], q["hminrun"], q["Q1"], q["Q2"]))
print("%.0f s" % (time.time() - t0))
