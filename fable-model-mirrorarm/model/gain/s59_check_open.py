# -*- coding: utf-8 -*-
"""Second sitting: the best rows of the searches with the strict judge (s56_headsearch4.py), checked: half.py on n equal cells with normal and a quarter of the artificial smoothing; cell.py on 63 cells with both strengths; then what the rows depend on
(friction time, R, what the middle keeps, contacts), each with both strengths of smoothing.   usage: s59_check_open.py <out name> <search3 file> [cell] [only=<island>] """
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import cell
import torch
from half import TAU
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
name, fn, tic, out = sys.argv[1], sys.argv[2], time.time(), []
f = lambda r: ("chokes" if r.get("choked") else "fails ") if r["dead"] else "%+.3f" % r["rate"]
g = lambda r: "%s(%.2f)" % (f(r), r["urun"])
VAR = [("as found", {})] + [("friction %.2f ps" % t, dict(tau=TAU * t / 0.85)) for t in (0.40, 1.0, 1.2, 1.5, 2.0, 3.0)]
OPEN = [("R %.1f" % R, dict(hold=R)) for R in (0.0, 15.0, 28.6, 40.0, 57.2)] + [("density kept", dict(head=(0.0, 0.0))), ("head in, density out", dict(head=(1.0, 0.0))), ("closed", dict(hold=None)),
        ("c50 real", dict(hold=None, gc=0.1650, lc=50.0, mom="real")), ("c220 real", dict(hold=None, gc=0.7258, lc=220.0, mom="real")), ("57 ohm um, 50 nm, real", dict(hold=None, gc=169.75 / 57.2, lc=50.0, mom="real"))]
only = [a[5:] for a in sys.argv if a.startswith("only=")]
for b in json.load(open(os.path.join(HERE, fn)))["best"]:
    if only and b["island"] not in only:
        continue
    w, o = b["row"], dict(file=fn, island=b["island"], generation=b["gen"], row=b["row"], search=b["result"], grids={}, vary={})
    out.append(o)
    l = w["lev"]
    print("%s generation %d: search %+.3f speed %.2f | stack %s, lengths %s nm, rest density Si %.2f gap %.2f So %.2f, %s" % (b["island"], b["gen"], b["result"]["rate"], b["result"]["urun"], "/".join("%.1f" % v for v in w["stack"]), "/".join("%.0f" % v for v in w["len"]), 1 + l["T"] + l["Si"], 1 + l["T"], 1 + l["T"] + l["So"], " ".join("%s:%d %.3f@%.0f" % tuple(d[:4]) for d in w["dr"])), flush=True)
    for n in (84, 126, 168):
        for sm in (0.2, 0.05):
            o["grids"]["half n %d sm %.2f" % (n, sm)] = half.rates([w], nper=18, last=4, n=n, sm=sm)[0]
    print("   half.py: %s | %.0f s" % ("  ".join("%s %s" % (k[5:], g(r)) for k, r in o["grids"].items()), time.time() - tic), flush=True)
    if "cell" in sys.argv and w.get("hold") is not None:
        for sm in (0.2, 0.05):
            cell.SMOOTH = sm
            o["grids"]["cell m 3 sm %.2f" % sm] = pair_rates([quarter(w)], 3, nper=18, last=4)[0]
        cell.SMOOTH = 0.2
        print("   cell.py 63 cells: sm 0.20 %s  sm 0.05 %s | %.0f s" % (g(o["grids"]["cell m 3 sm 0.20"]), g(o["grids"]["cell m 3 sm 0.05"]), time.time() - tic), flush=True)
    V = VAR + (OPEN if w.get("hold") is not None else [])
    for sm in (0.2, 0.05):
        r = half.rates([dict(w, **v) for _, v in V], nper=26, last=5, n=126, sm=sm)
        o["vary"]["sm %.2f" % sm] = {k: x for (k, _), x in zip(V, r)}
        print("   126 cells, sm %.2f: %s | %.0f s" % (sm, "  ".join("%s %s" % (k, g(x)) for (k, _), x in zip(V, r)), time.time() - tic), flush=True)
    json.dump(out, open(os.path.join(HERE, "s59_%s.json" % name), "w"), indent=0)
