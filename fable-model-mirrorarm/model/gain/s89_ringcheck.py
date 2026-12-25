# -*- coding: utf-8 -*-
"""Second sitting: checks of the endless wired chain (s86_ring.py, s87_ringsearch.py) and one-slot runs of four wired cells at longer friction times.
Cell: simple T cell of s70_u36_085.json, inner lengths x 0.95, input gate over 0.45 of the outer stretch, all pumps in step, 57.2 ohm um at each end.
part "ring":  rate of the whole odd wave per ps, ring of one and of four cells, two grids, two smoothings, with and without pump, friction 0.85, 1.0 and 1.2 ps
part "chain": four cells in a row, input on the first, one slot each, window of the next cell a part delta of a slot later; voltages along the chain and third over second cell
usage: s89_ringcheck.py ring|chain"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
part = sys.argv[1]
w = [r for r in json.load(open(os.path.join(HERE, "s70_u36_085.json")))["best"] if r["island"] == "28/6/50:T"][0]["row"]
gate, amp = w["dr"][0][0], w["dr"][0][2]
t0 = time.time()
if part == "ring":
    from s87_ringsearch import *
    torch.set_num_threads(2)
    C = [(tau, sc) for tau, sc in ((0.85, 0.9), (0.85, 1.0), (1.0, 0.75), (1.0, 0.9), (1.2, 0.6), (1.2, 0.75))]
    cand = [dict(stack=tuple(w["stack"]), len=(w["len"][0] * 0.95, w["len"][1] * 0.95, w["len"][2]), lev={"T": w["lev"]["T"]}, tau=TAU * tau / 0.85, Rc=57.2, zeta=0.45, pump=[(gate, amp * sc, 0.0)]) for tau, sc in C]
    out = {}
    for name, k in (("ring of 1, 40 cells per half", {}), ("ring of 4, 40 cells per half", dict(N=4)), ("ring of 1, 63 cells per half", dict(m=(32, 20, 11))), ("ring of 1, 63 cells, a quarter of the smoothing", dict(m=(32, 20, 11), sm=0.05)), ("ring of 1, no pump", dict(scale=0.0))):
        r = ring_rate(cand, **k)
        out[name] = r
        print("%s: %s | %.0f s" % (name, "  ".join("%.2f ps x %.2f: %.3f (%.2f)%s" % (c[0], c[1], o["rate"], o["speed"], " fails" if o["dead"] else "") for c, o in zip(C, r)), time.time() - t0), flush=True)
        json.dump(dict(cases=C, rows=out), open(os.path.join(HERE, "s89_ring.json"), "w"), indent=1)
else:
    from s82_chain import *
    torch.set_num_threads(2)
    P = [(tau, sc, dl) for tau, sc in ((0.85, 0.9), (1.0, 0.75), (1.0, 0.9), (1.2, 0.75)) for dl in (0.0, 0.25)]
    C = [dict(stack=tuple(w["stack"]), len=(w["len"][0] * 0.95, w["len"][1] * 0.95, w["len"][2]), lev={"T": w["lev"]["T"]}, tau=TAU * tau / 0.85, Rc=57.2, pump=[(gate, amp * sc, 0.0)], theta=0.0, delta=dl, zeta=0.45) for tau, sc, dl in P]
    O = run_chains(C, 4)
    rows = []
    for p, o in zip(P, O):
        a = o.get("along")
        rows.append(dict(tau_ps=p[0], scale=p[1], delta=p[2], along=a, speed=max(max(x) for x in o["speed"]), dead=o["dead"]))
        print("friction %.2f ps, voltage x %.2f, next window %.2f slot later: %s (speed %.2f)" % (p[0], p[1], p[2], "fails" if a is None else "/".join("%.2f" % v for v in a) + ", third over second %.2f" % (a[2] / a[1]), rows[-1]["speed"]), flush=True)
    json.dump(rows, open(os.path.join(HERE, "s89_chain.json"), "w"), indent=1)
print("%.0f s" % (time.time() - t0))
