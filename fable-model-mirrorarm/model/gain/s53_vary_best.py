# -*- coding: utf-8 -*-
"""Second sitting: the best rows of the searches with a middle that keeps the head: what do they depend on?  half.py with the exact head relation, n equal cells per half.
Varied one at a time: friction time; resistance R of the middle; what the middle keeps (whole head / density / head for entering only); middle closed or side contacts whose leaving fluid keeps its velocity; all voltages.
usage: s53_vary_best.py <n> <out name> <search3 file> [<search3 file> ...]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half
from half import TAU

HERE = os.path.dirname(os.path.abspath(__file__))
n, name, tic, out = int(sys.argv[1]), sys.argv[2], time.time(), []
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.3f(%.2f)" % (r["rate"], r["urun"])
VAR = [("as found", {})]
VAR += [("friction %.2f ps" % t, dict(tau=TAU * t / 0.85)) for t in (0.40, 1.0, 1.2, 1.5, 2.0, 3.0)]
VAR += [("R %.1f" % R, dict(hold=R)) for R in (0.0, 15.0, 28.6, 40.0, 57.2, 100.0)]
VAR += [("density kept", dict(head=(0.0, 0.0))), ("head in, density out", dict(head=(1.0, 0.0))), ("closed", dict(hold=None)),
        ("c50 real", dict(hold=None, gc=0.1650, lc=50.0, mom="real")), ("c220 real", dict(hold=None, gc=0.7258, lc=220.0, mom="real")), ("57 ohm um, 50 nm, real", dict(hold=None, gc=169.75 / 57.2, lc=50.0, mom="real"))]
VAR += [("voltages x %.1f" % g, g) for g in (0.6, 0.8, 0.9, 1.1)]
for fn in sys.argv[3:]:
    for b in json.load(open(os.path.join(HERE, fn)))["best"]:
        w = b["row"]
        rows = [dict(w, **v) if isinstance(v, dict) else dict(w, dr=[(e, k, a * v, ph, env) for e, k, a, ph, env in w["dr"]]) for _, v in VAR]
        r = half.rates(rows, nper=22, last=5, n=n)
        out.append(dict(file=fn, island=b["island"], row=w, n=n, results={k: x for (k, _), x in zip(VAR, r)}))
        print("%s %s (search %+.3f), %d cells: %s | %.0f s" % (fn.replace("search3_", "").replace(".json", ""), b["island"], b["result"]["rate"], n, "  ".join("%s %s" % (k, f(x)) for (k, _), x in zip(VAR, r)), time.time() - tic), flush=True)
        json.dump(out, open(os.path.join(HERE, "s53_%s.json" % name), "w"), indent=0)
