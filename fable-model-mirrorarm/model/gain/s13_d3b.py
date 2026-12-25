# -*- coding: utf-8 -*-
"""Second sitting, D3(b): an even 1-THz clock alone on the plan's mirrored cells.  Does its second harmonic pump the odd 1-THz wave?
Clocks (form V, amplitude A as the plan defines it): T = TL and TR in phase; So+Si- = SoL and SoR in phase, Si in antiphase (charge-neutral); Si alone; So alone; TC+TO- = centre of the top gate against the rest (cut at half the arm);
TC alone.  Stacks 5/5/5 and 2/2/2, all lengths times f, contacts none / c50 / c220, 0.85 and 0.40 ps.
Judge: half.py, 42 cells per half, better half of the rows again on 61 cells, the worse result counts; the best row of every group again on 63 and 84 cells in double precision with half.py and with cell.py.
usage: s13_d3b.py"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *
from search3 import SIDE, judge, score

HERE = os.path.dirname(os.path.abspath(__file__))
np.seterr(all="ignore")
CL = {"T": [("T", 1.0)], "So+Si-": [("So", 1.0), ("Si", -1.0)], "Si": [("Si", 1.0)], "So": [("So", 1.0)], "TC+TO-": [("TC", 1.0), ("TO", -1.0)], "TC": [("TC", 1.0)]}
A = [0.05, 0.10, 0.15, 0.20, 0.27, 0.35, 0.45, 0.60]
F = [0.80, 0.86, 0.92, 0.97, 1.00, 1.04, 1.10, 1.20]
t0 = time.time()
rows, info = [], []
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for tps in (0.85, 0.40):
        for con in ("none", "c50", "c220"):
            for cl, el in CL.items():
                for f in F:
                    for a in A:
                        L = tuple(f * v for v in ln)
                        rows.append(dict(stack=st, len=L, form="V", tau=TAU * tps / 0.85, tc=sum(L) / 2, dr=[(e, 1, s * a, 0.0, "cw") for e, s in el], **SIDE[con]))
                        info.append(dict(stack="/".join(map(str, st)), tau_ps=tps, contact=con, clock=cl, f=f, A=a))
o = judge(rows, 2, 1.0)
fine = judge(rows, 3, 1.0)
for r, q in zip(o, fine):
    r["fine"] = q
json.dump([dict(info=i, coarse=r) for i, r in zip(info, o)], open(os.path.join(HERE, "s13_d3b.json"), "w"), indent=0)
print("%d rows on two grids, %.0f s" % (len(rows), time.time() - t0), flush=True)
sc = lambda r, u: min(score(r, u), score(r["fine"], u))
keep = []
for st in ("5/5/5", "2/2/2"):
    for tps in (0.85, 0.40):
        print("stack %s, friction %.2f ps (bound of friction alone %.3f per period)" % (st, tps, -0.5 / (TAU * tps / 0.85) / F0))
        for con in ("none", "c50", "c220"):
            for cl in CL:
                ii = [i for i, w in enumerate(info) if (w["stack"], w["tau_ps"], w["contact"], w["clock"]) == (st, tps, con, cl)]
                k = max(ii, key=lambda i: sc(o[i], CEIL))
                r, w = o[k]["fine"], info[k]
                at1 = [i for i in ii if info[i]["f"] == 1.0 and not o[i]["fine"]["dead"] and o[i]["fine"]["urun"] <= CEIL]
                j = max(at1, key=lambda i: info[i]["A"]) if at1 else ii[0]
                q = o[j]["fine"]
                keep.append(k)
                print("  %-5s clock %-7s best inside the ceiling %+.3f (42 cells %+.3f) at A %.2f, lengths x %.2f, speed %.3f, hmin %.2f, density at 1 and 2 THz: x=0 %.3f %.3f, ends %.3f %.3f | plan's lengths, largest A inside the ceiling %.2f: rate %+.3f speed %.3f, x=0 %.3f %.3f, ends %.3f %.3f" % (
                    con, cl, r["rate"], o[k]["rate"], w["A"], w["f"], r["urun"], r["hminrun"], r["C1"], r["C2"], r["L1"], r["L2"], info[j]["A"], q["rate"], q["urun"], q["C1"], q["C2"], q["L1"], q["L2"]), flush=True)
grew = [i for i in range(len(rows)) if o[i]["rate"] > 0 and o[i]["fine"]["rate"] > 0 and not o[i]["dead"] and not o[i]["fine"]["dead"]]
print("rows that grow on both grids, at any speed: %d of %d; dead on the finer grid: %d" % (len(grew), len(rows), sum(r["fine"]["dead"] for r in o)))
for i in grew[:20]:
    print("   ", info[i], "rates %+.3f %+.3f speed %.3f hmin %.2f" % (o[i]["rate"], o[i]["fine"]["rate"], o[i]["fine"]["urun"], o[i]["fine"]["hminrun"]))
import torch
from onset import grow
torch.set_num_threads(2)
res = {}
for m in (3, 4):
    res["half%d" % m] = rates([rows[k] for k in keep], m, nper=18, last=4)
    res["cell%d" % m] = grow([rows[k] for k in keep], m, nper=18, last=4)
    print("best rows again, %d cells: half.py %s" % (21 * m, " ".join("%+.3f" % r["rate"] for r in res["half%d" % m])))
    print("                     cell.py %s | %.0f s" % (" ".join("%+.3f" % r["rate"] for r in res["cell%d" % m]), time.time() - t0), flush=True)
json.dump(dict(rows=[dict(info=i, coarse=r) for i, r in zip(info, o)], best=[dict(info=info[k], row=rows[k], **{a: v[n] for a, v in res.items()}) for n, k in enumerate(keep)]), open(os.path.join(HERE, "s13_d3b.json"), "w"), indent=0)
print("end, %.0f s" % (time.time() - t0))
