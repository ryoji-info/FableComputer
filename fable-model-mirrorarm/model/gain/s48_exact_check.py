# -*- coding: utf-8 -*-
"""Second sitting: both programs with the exact head relation (exacthead.py).
(a) the plan's pumped cells with a middle that keeps the head (R 0 and 20 ohm um), 0.85 ps: against the stored rates with three substitutions (s38_tau_m2.json);
(b) the best rows of the stopped searches.   usage: s48_exact_check.py <m> <a|b|ab>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import torch
from half import MAIN, PART5, pump
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
m, what, tic, out = int(sys.argv[1]), sys.argv[2], time.time(), []
f = lambda r: ("chokes" if r.get("choked") else "fails ") if r["dead"] else "%+.3f" % r["rate"]
if "a" in what:
    P = [0.04, 0.10, 0.16, 0.20, 0.24, 0.28]
    old = {(tuple(o["stack"]), o["middle"], s["p"]): s for o in json.load(open(os.path.join(HERE, "s38_tau_m2.json"))) if o["tau_ps"] == 0.85 for s in o["scan"]}
    for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
        for R in (0.0, 20.0):
            rows = [dict(stack=st, len=ln, form="P", hold=R, head=(1.0, 1.0), lev={}, dr=pump(p)) for p in P]
            a, b = half.rates(rows, m, nper=18, last=6), pair_rates([quarter(w) for w in rows], m, nper=18, last=6)
            for p, x, y in zip(P, a, b):
                o = old[st, "head kept, R %d" % R, p]
                out.append(dict(part="a", stack=st, R=R, p=p, half=x, cell=y, stored=o))
            print("%s R %2.0f  %s" % ("/".join(map(str, st)), R, "  ".join("p %.2f: stored %s exact %s cell.py %s (speed %.2f, M^2 %.2f)" % (p, "fails" if old[st, "head kept, R %d" % R, p]["dead"] else "%+.3f" % old[st, "head kept, R %d" % R, p]["rate"], f(x), f(y), x["urun"], x["M2"]) for p, x, y in zip(P, a, b))), flush=True)
if "b" in what:
    L = []
    for fn in ("stopped_gen10_search3_h2_085", "stopped_gen10_search3_h1_085", "stopped_gen5_search3_g2_085", "stopped_gen5_search3_g1_085"):
        for b in json.load(open(os.path.join(HERE, fn + ".json")))["best"]:
            L.append((fn[8:] + " " + b["island"], b["row"], b["result"]["rate"]))
    a, b = half.rates([w for _, w, _ in L], m, nper=14, last=4), pair_rates([quarter(w) for _, w, _ in L], m, nper=14, last=4)
    for (k, w, r), x, y in zip(L, a, b):
        out.append(dict(part="b", name=k, row=w, search=r, half=x, cell=y))
        print("%-40s search %+8.3f | half.py %s (speed %.2f, M^2 %.2f) | cell.py %s (speed %.2f, M^2 %.2f)" % (k, r, f(x), x["urun"], x["M2"], f(y), y["urun"], y["M2"]), flush=True)
json.dump(out, open(os.path.join(HERE, "s48_exact_check_m%d_%s.json" % (m, what)), "w"), indent=0)
print("%.0f s" % (time.time() - tic))
