# -*- coding: utf-8 -*-
"""Second sitting: scan of a chain of four wired cells (s82_chain.py): lengths of the inner stretches x f, pump phase from cell to cell theta, part zeta of the outer stretch under the input gate.  Prints the stage gain (third cell over second) and the voltages along the chain.
usage: s85_chainscan.py <file> <kind> <delta> <zeta,...> <f,...> <theta,...> [scale=1.0] [tau=0.85]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s82_chain import *

torch.set_num_threads(2)
fn, kind, dl = sys.argv[1], sys.argv[2], float(sys.argv[3])
ZE, FF, TH = ([float(v) for v in a.split(",")] for a in sys.argv[4:7])
opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
q = json.load(open(os.path.join(HERE, fn)))["best"]
b = [r for r in q if r["island"] == kind][0] if isinstance(q, list) else q
b = b["cand"] if "cand" in b else dict(b["row"], pump=b["row"]["dr"])
gate, amp = b["pump"][0][0], b["pump"][0][2] if len(b["pump"][0]) > 3 else b["pump"][0][1]
t0, out = time.time(), []
for ze in ZE:
    C = [dict(stack=tuple(b["stack"]), len=(b["len"][0] * f, b["len"][1] * f, b["len"][2]), lev={"T": b["lev"]["T"]}, tau=TAU * float(opt.get("tau", 0.85)) / 0.85, Rc=57.2, pump=[(gate, amp * float(opt.get("scale", 1.0)), 0.0)], theta=th, delta=dl, zeta=ze) for f in FF for th in TH]
    O = run_chains(C, 4)
    for i, f in enumerate(FF):
        s = []
        for j, th in enumerate(TH):
            o = O[i * len(TH) + j]
            a = o.get("along")
            out.append(dict(zeta=ze, f=f, theta=th, along=a, speed=max(max(x) for x in o["speed"]), dead=o["dead"]))
            s.append("fails" if a is None else "%.2f/%.2f/%.2f=%.2f(%.2f)" % (a[0], a[1], a[2], a[2] / a[1], out[-1]["speed"]))
        print("zeta %.2f, inner lengths x %.2f, theta %s: %s" % (ze, f, "/".join("%d" % t for t in TH), "  ".join(s)), flush=True)
    print("%.0f s" % (time.time() - t0), flush=True)
json.dump(dict(file=fn, kind=kind, delta=dl, rows=out), open(os.path.join(HERE, "s85_%s_%s_d%.2f.json" % (os.path.basename(fn).replace(".json", ""), gate, dl)), "w"), indent=0)
