# -*- coding: utf-8 -*-
"""Second sitting: which friction time would the best searched cells with a PASSIVE middle need to grow?  The best rows of the searches at 0.85 ps, run again with longer friction times and with all voltages x 0.7, 0.85, 1.0, 1.15.
Rows: closed cells and cells with c220 whose leaving fluid keeps its velocity (s28_closed_p1_085_p2_085_gen25.json), and the rows of the searches with a middle that keeps the head (files given; exact head relation, exacthead.py).
Not optimised again at the longer friction times: a cell made for them could do a little better.   usage: s50_tau_best.py <m> [<search3 file> ...]"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half
from half import CEIL, TAU

HERE = os.path.dirname(os.path.abspath(__file__))
m, tic, out = int(sys.argv[1]), time.time(), []
L = []
for o in json.load(open(os.path.join(HERE, "s28_closed_p1_085_p2_085_gen25.json"))):
    if "c220:" in o["island"]:                                            # the plan's momentum rule pushes: not passive
        continue
    L.append((("2 THz" if "p2" in o["file"] else "1 THz") + " " + o["island"], o["row"]))
for fn in sys.argv[2:]:
    for b in json.load(open(os.path.join(HERE, fn)))["best"]:
        L.append((("2 THz" if "2_085" in fn else "1 THz") + " " + b["island"], b["row"]))
G, res = [0.7, 0.85, 1.0, 1.15], {}
for tps in (0.85, 1.2, 1.7, 2.4, 3.4, 4.8):
    n = 18 if tps < 1.5 else 28 if tps < 3 else 40
    q = half.rates([dict(w, tau=TAU * tps / 0.85, dr=[(e, k, a * g, ph, env) for e, k, a, ph, env in w["dr"]]) for _, w in L for g in G], m, nper=n, last=6)
    print("friction time %.2f ps (friction alone %+.3f)" % (tps, -1 / (2 * tps)))
    for i, (nm, w) in enumerate(L):
        o = q[i * len(G):(i + 1) * len(G)]
        for g, r in zip(G, o):
            out.append(dict(name=nm, tau_ps=tps, voltages=g, rate=r["rate"], spread=r["spread"], speed=r["urun"], dead=bool(r["dead"]), M2=r.get("M2")))
        ins = [j for j in range(len(G)) if not o[j]["dead"] and o[j]["urun"] <= CEIL]
        b = max(ins, key=lambda j: o[j]["rate"]) if ins else None
        res[nm, tps] = o[b]["rate"] if ins else None
        print("  %-34s best inside the ceiling %s | %s" % (nm, "%+.3f (voltages x %.2f, speed %.2f): %+.3f above friction alone" % (o[b]["rate"], G[b], o[b]["urun"], o[b]["rate"] + 1 / (2 * tps)) if ins else "none", "  ".join("x%.2f %s" % (g, "fails" if r["dead"] else "%+.3f (%.2f, s %.2f)" % (r["rate"], r["urun"], r["spread"])) for g, r in zip(G, o))), flush=True)
    json.dump(out, open(os.path.join(HERE, "s50_tau_best_m%d.json" % m), "w"), indent=0)
    print("%.0f s" % (time.time() - tic), flush=True)
