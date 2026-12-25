# -*- coding: utf-8 -*-
"""Second sitting: the best CLOSED cells of the late strict searches, checked and varied.
(1) rate on 84, 126, 168 cells per half with half.py and on 63 (84) cells with cell.py (power iteration, mirror geometry), with normal and a quarter of the artificial smoothing;
(2) what the rate depends on (half.py, 84 cells, both strengths): friction time, size of the voltages, single voltages left out, all three voltages with one phase, no levels, lengths, distances of the gates, side contacts of the plan with the exchange of electrons.
usage: s68_closed_final.py <out name> <search3 file> <island> [cell=3,4] [f=1.0]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange import half
import cell
import torch
from half import F0, TAU, rates
from onset import grow

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
name, fn, isl, tic = sys.argv[1], sys.argv[2], sys.argv[3], time.time()
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
fb = float(opt.get("f", 1.0))                                             # base frequency in THz: 0.5 for a cell whose bits have 0.5 THz (rate then per 2 ps)
f = lambda r: "fails" if r["dead"] else "%+.3f(%.2f)" % (r["rate"], r["urun"])
src = json.load(open(os.path.join(HERE, fn)))
b = [b for b in (src["best"] if isinstance(src, dict) else src) if b["island"] == isl][0]
w = dict(b["row"], stack=tuple(b["row"]["stack"]), len=tuple(b["row"]["len"]), dr=[tuple(d) for d in b["row"]["dr"]])
o = dict(file=fn, island=isl, generation=b.get("gen"), row=w, search=b.get("result"), grids={}, vary={})
l = w["lev"]
print("%s generation %s: stack %s nm, lengths %s nm, rest density Si %.3f gap %.3f So %.3f, %s" % (isl, b.get("gen"), "/".join("%.2f" % v for v in w["stack"]), "/".join("%.1f" % v for v in w["len"]), 1 + l["T"] + l["Si"], 1 + l["T"], 1 + l["T"] + l["So"], " ".join("%s:%d %.4f@%.1f" % d[:4] for d in w["dr"])), flush=True)
save = lambda: json.dump(o, open(os.path.join(HERE, "s68_%s.json" % name), "w"), indent=0)
for n in (84, 126, 168):
    for sm in (0.2, 0.05):
        r = o["grids"]["half n %d sm %.2f" % (n, sm)] = rates([w], nper=20, last=5, n=n, sm=sm, f0=F0 * fb)[0]
        print("   half.py %3d cells, smoothing %.2f: %s spread %.4f | %.0f s" % (n, sm, f(r), r["spread"], time.time() - tic), flush=True)
save()


def drop(e):
    return [d for d in w["dr"] if d[0] != e]


mean = sum(d[2] * d[3] for d in w["dr"]) / sum(d[2] for d in w["dr"])
V = [("as found", {})] + [("friction %.2f ps" % t, dict(tau=TAU * t / 0.85)) for t in (0.40, 0.60, 1.0, 1.2, 1.5, 2.0, 3.0)]
V += [("voltages x %.2f" % s, dict(dr=[(d[0], d[1], d[2] * s) + d[3:] for d in w["dr"]])) for s in (0.0, 0.25, 0.5, 0.75, 0.9, 1.1, 1.2)]
V += [("without %s" % e, dict(dr=drop(e))) for e in ("Si", "So", "T")] + [("only %s" % e, dict(dr=[d for d in w["dr"] if d[0] == e])) for e in ("Si", "So", "T")]
V += [("one phase", dict(dr=[d[:3] + (mean,) + d[4:] for d in w["dr"]])), ("no levels", dict(lev={"T": 0.0, "Si": 0.0, "So": 0.0})), ("levels: mean density everywhere", dict(lev={"T": l["T"], "Si": 0.0, "So": 0.0}))]
V += [("all lengths x %.2f" % s, dict(len=tuple(s * v for v in w["len"]))) for s in (0.90, 0.95, 1.05, 1.10)]
V += [("top gate distance x %.2f" % s, dict(stack=(w["stack"][0] * s,) + w["stack"][1:])) for s in (0.8, 1.25)] + [("S gate distance x %.2f" % s, dict(stack=(w["stack"][0], w["stack"][1] * s, w["stack"][2]))) for s in (0.8, 1.25)]
V += [("ground depth in the gap x %.2f" % s, dict(stack=w["stack"][:2] + (w["stack"][2] * s,))) for s in (0.5, 2.0)]
V += [("c50, exchange", dict(gc=0.1650, lc=50.0, mom="real", ex=1.0)), ("c220, exchange", dict(gc=0.7258, lc=220.0, mom="real", ex=1.0))]
for sm in (0.2, 0.05):
    r = rates([dict(w, **v) for _, v in V], nper=24, last=5, n=84, sm=sm, f0=F0 * fb)
    o["vary"]["sm %.2f" % sm] = {k: x for (k, _), x in zip(V, r)}
save()
for k, _ in V:
    print("   %-34s smoothing 0.20: %-14s 0.05: %s" % (k, f(o["vary"]["sm 0.20"][k]), f(o["vary"]["sm 0.05"][k])), flush=True)
print("%.0f s" % (time.time() - tic), flush=True)
if not w.get("gc"):
    for m in [int(v) for v in opt.get("cell", "3").split(",") if v]:
        for sm in (0.2, 0.05):
            cell.SMOOTH = sm
            r = o["grids"]["cell m %d sm %.2f" % (m, sm)] = grow([w], m, nper=20, last=5, f0=F0 * fb)[0]
            print("   cell.py %3d cells, smoothing %.2f: %s spread %.4f | %.0f s" % (21 * m, sm, f(r), r["spread"], time.time() - tic), flush=True)
            save()
