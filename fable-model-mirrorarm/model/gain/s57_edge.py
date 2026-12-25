# -*- coding: utf-8 -*-
"""Second sitting: up to which resistance R at the middle is there an onset, and does that edge depend on the artificial smoothing?  Density kept.  Scan of p for R near the edge with sm = 0.2 (as before), 0.1 and 0.05.
Cells: 2/2/2 and 5/5/5 with the 2-THz pump at 0.85 and 0.40 ps; the simple 0.5-THz cells (2/2/2 x 1.9, 5/5/5 x 2.0) with the 1-THz clock at 0.85 ps.   usage: s57_edge.py <m> <group,..>    groups: a (0.85 ps), b (0.40 ps), c (0.5 THz)"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half
from half import CEIL, MAIN, PART5, TAU, pump

HERE = os.path.dirname(os.path.abspath(__file__))
m, tic, out = int(sys.argv[1]), time.time(), []
x19, x20 = tuple(1.9 * v for v in PART5), tuple(2.0 * v for v in MAIN)
S2, S5 = (2, 2, 2), (5, 5, 5)
G = {"a": [(S2, PART5, 0.85, 2, R, (0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.19, 0.20, 0.21, 0.22)) for R in (20, 25, 30, 35, 40, 45)] + [(S5, MAIN, 0.85, 2, R, (0.10, 0.11, 0.12, 0.13, 0.14, 0.15, 0.16, 0.17, 0.18, 0.20)) for R in (20, 30, 35, 40, 45, 50, 57.2)],
     "b": [(S2, PART5, 0.40, 2, R, (0.24, 0.25, 0.26, 0.27, 0.28, 0.29, 0.30, 0.31, 0.32)) for R in (10, 15, 20, 25)] + [(S5, MAIN, 0.40, 2, R, (0.20, 0.21, 0.22, 0.23, 0.24, 0.25, 0.26, 0.27, 0.28)) for R in (10, 15, 20, 25, 30)],
     "c": [(S2, x19, 0.85, 1, R, (0.18, 0.19, 0.20, 0.21, 0.22, 0.23, 0.25, 0.27, 0.30)) for R in (10, 15, 20, 25)] + [(S5, x20, 0.85, 1, R, (0.16, 0.17, 0.18, 0.19, 0.20, 0.21, 0.22, 0.23, 0.25)) for R in (5, 10, 15, 20, 25, 30)]}
for g in sys.argv[2].split(","):
    for sm in (0.2, 0.1, 0.05):
        C = G[g]
        rows = [dict(stack=st, len=ln, form="P", tau=TAU * t / 0.85, hold=float(R), dr=[("Si", h, p, 0.0, "cw"), ("So", h, -p, 0.0, "cw")]) for st, ln, t, h, R, P in C for p in P]
        q = half.rates(rows, m, nper=24 if g == "c" else 18, last=6 if g == "c" else 4, sm=sm)
        i = 0
        for st, ln, t, h, R, P in C:
            o = q[i:i + len(P)]
            i += len(P)
            on = u = None
            for a in range(len(P) - 1):
                if not o[a]["dead"] and not o[a + 1]["dead"] and o[a]["rate"] < 0 <= o[a + 1]["rate"]:
                    k = -o[a]["rate"] / (o[a + 1]["rate"] - o[a]["rate"])
                    on, u = P[a] + k * (P[a + 1] - P[a]), o[a]["urun"] + k * (o[a + 1]["urun"] - o[a]["urun"])
                    break
            ins = [(x["rate"], p) for p, x in zip(P, o) if not x["dead"] and x["urun"] <= CEIL]
            b = max(ins) if ins else (None, None)
            out.append(dict(group=g, stack="/".join(map(str, st)), tau_ps=t, harmonic=h, R=R, sm=sm, m=m, onset=on, speed=u, below_first=bool(not o[0]["dead"] and o[0]["rate"] >= 0), best=b[0], best_p=b[1], scan=[dict(p=p, rate=x["rate"], speed=x["urun"], dead=bool(x["dead"])) for p, x in zip(P, o)]))
            print("m %d %s %s %.2f ps R %4.1f sm %.2f: onset %s, best inside the ceiling %s | %s" % (m, g, "/".join(map(str, st)), t, R, sm, "%.4f (speed %.2f)" % (on, u) if on else "none", "%+.3f at p %.2f" % b if ins else "-", " ".join("fails" if x["dead"] else "%+.2f" % x["rate"] for x in o)), flush=True)
        json.dump(out, open(os.path.join(HERE, "s57_edge_m%d_%s.json" % (m, sys.argv[2].replace(",", ""))), "w"), indent=0)
    print("%.0f s" % (time.time() - tic), flush=True)
