# -*- coding: utf-8 -*-
"""One slot from rest under law G for given cells: both programs, two grids each, chosen voltages and friction times, with or without the next gate as load.
usage: e1_slots.py <out name> <cells file> [load=1|0|both] [scales=0,0.8,0.9,1] [tps=0.85] [fine=1] [round=0] [law=G] [Rc=57.2]
cells file: a result of e1c_search2.py ("best") or a json dict name -> cell.  round=1: numbers rounded to what can be typed (0.1 nm, three digits, whole degrees)."""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
only = [a for a in sys.argv[3:] if "=" not in a]
d = json.load(open(os.path.join(HERE, sys.argv[2])))
cells = {b["island"]: b["cell"] for b in d["best"]} if "best" in d else d
S = tuple(float(v) for v in opt.get("scales", "0,0.8,0.9,1").split(","))
T = [float(v) for v in opt.get("tps", "0.85").split(",")]
law, Rc = opt.get("law", "G"), float(opt.get("Rc", 57.2))
t0, out = time.time(), {}


def tidy(c, rnd):
    r = (lambda v, k: round(float(v), k)) if rnd else (lambda v, k: float(v))
    return dict(stack=tuple(r(v, 1) for v in c["stack"]), len=tuple(r(v, 1) for v in c["len"]), lev={k: r(v, 3) for k, v in c["lev"].items() if abs(v) > 1e-9}, pump=[(p[0], int(p[1]), r(p[2], 3), r(p[3], 0) if rnd else float(p[3])) for p in c["pump"]])


use = {k: tidy(c, int(opt.get("round", 0))) for k, c in cells.items() if not only or k in only}
txt = lambda r: " ".join("%.2f/%.2f (%.3f, %.2f)%s" % (x["gain"], x["worst"], x["speed"], x["hmin"], " LOST" if x["dead"] else "") for x in r)
for k, c in use.items():
    print("%s: %s" % (k, json.dumps(c)), flush=True)
    out[k] = dict(cell=c, scales=S, runs=[])
for tps in T:
    for load in {"1": (1.0,), "0": (0.0,), "both": (1.0, 0.0)}[opt.get("load", "1")]:
        L = list(use.values())
        runs = [("first, 63 cells", lambda: slot1(L, S, v=0.002, m=3, load=load, law=law, tps=tps, Rc=Rc)), ("second, 63 cells", lambda: slot2(L, S, n=63, load=load, law=law, tps=tps, Rc=Rc))]
        if int(opt.get("fine", 1)):
            runs += [("first, 105 cells", lambda: slot1(L, S, v=0.002, m=5, load=load, law=law, tps=tps, Rc=Rc)), ("second, 126 cells, smoothing 0.05", lambda: slot2(L, S, n=126, sm=0.05, load=load, law=law, tps=tps, Rc=Rc))]
        for tag, fn in runs:
            for (k, o), r in zip(out.items(), fn()):
                o["runs"].append(dict(tps=tps, load=load, Rc=Rc, law=law, program=tag, result=r))
                print("%-10s %.2f ps, load %g, %-34s voltages x %s: %s | %.0f s" % (k, tps, load, tag, "/".join("%g" % s for s in S), txt(r), time.time() - t0), flush=True)
            dump(out, "e1_slots_%s.json" % sys.argv[1])
