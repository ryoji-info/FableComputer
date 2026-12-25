# -*- coding: utf-8 -*-
"""An inference for design N: what would the counts at the noise x 1 be if the noise at the drain were the full thermal noise of the cell also while the clock is on?  Rule B gives the noise at rest; with
the clock on my test rows show the factor f of it (noise_factor.py).  The reference found (PLAN.md, point 8) that the thermal noise does not change with the clock.  So the spread is divided by f, F is
multiplied by f, and the expected number of wrong outputs follows as in expected.py.  Not for design D: rule B's noise there is the value without drift.  usage: full_noise.py [result file]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import expected as E, noise_factor as NF
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "result_first.json"), encoding="utf-8")); f = {n: x[0] for n, c, m, x in NF.table("test")[1] if m == 1}; OUT = {}
print("| design | contact | clock | factor f in the test rows | F of SUM / CARRY / OR in the test rows | F with the full thermal noise | expected wrong SUM / CARRY / OR of 1,024, as run | with the full thermal noise |\n|---|---|---|---|---|---|---|---|")
for s in R["sets"]:
    if s["design"] == "N" and s["test"]:
        t = s["test"][0]; k = f[s["name"]]; u = dict(t, more=dict(t["more"], spread={a: b / k for a, b in t["more"]["spread"].items()})); e0, e1 = E.expected(E.ch[s["name"]], t), E.expected(E.ch[s["name"]], u); F2 = {a: b * k for a, b in t["F"].items()}; OUT[s["name"]] = (k, F2, e0, e1)
        print("| N | %s | %.3f | %.2f | %s | %s | %s | %s |" % ("none" if s["R"] == 0 else "%g" % s["R"] + (", law %g" % s["law"] if s["law"] else ""), s["chosen_clock"], k, E.T3(t["F"].values(), "%.2f"), E.T3(F2.values(), "%.2f"), " / ".join(E.fm(x) for x in e0), " / ".join(E.fm(x) for x in e1)))
