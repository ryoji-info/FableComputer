# -*- coding: utf-8 -*-
"""Second sitting: the best cell of the search for endless chains (s93_T_085.json) as a row of five wired cells in one slot each (chain2.py: input gate of fixed length; the fifth cell is only the load of the fourth).
A weak 1-THz input drives the first cell.  Voltages along the chain per input voltage, each at the read time of its own window, for the input phase that is best for the last cell.  All 2-THz pumps in step.
usage: s102_bestchain.py [cells per half = 40]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chain2 import *
import s82_chain as S

S.ChainRun = Chain2
HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
m = {40: (20, 13, 7), 63: (32, 20, 11), 84: (42, 27, 15)}[n]
b = json.load(open(os.path.join(HERE, "s93_T_085.json")))["best"][0]["cand"]
t0, rows = time.time(), []
P = [(0.85, 0.0), (0.85, 1.0), (0.85, 1.1), (1.0, 1.0)]
for dl in (0.0, 0.1, 0.2, 0.3):
    C = [dict(stack=tuple(b["stack"]), len=tuple(b["len"]), lev=b["lev"], tau=TAU * tau / 0.85, Rc=b["Rc"], zeta=b["zeta"], pump=[(p[0], p[1] * s, p[2]) for p in b["pump"]], theta=0.0, delta=dl) for tau, s in P]
    O = S.run_chains(C, 5, m=m)
    for (tau, s), o in zip(P, O):
        a = o.get("along")
        rows.append(dict(tau_ps=tau, scale=s, delta=dl, cells=n, along=a, best_phase_each=[g[0] for g in o["gain"]] if a else None, speed=max(max(x) for x in o["speed"]), dead=o["dead"]))
        print("next window %.1f slot later, friction %.2f ps, pump voltage x %.1f: %s (speed %.2f)" % (dl, tau, s, "fails" if a is None else "/".join("%.2f" % v for v in a) + "; from cell to cell " + ", ".join("%.2f" % (a[k + 1] / a[k]) for k in range(3)), rows[-1]["speed"]), flush=True)
    json.dump(rows, open(os.path.join(HERE, "s102_bestchain_%d.json" % n), "w"), indent=0)
print("%.0f s" % (time.time() - t0))
