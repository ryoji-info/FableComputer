# -*- coding: utf-8 -*-
"""Stage B, part B2: the second program (b_indep2.py, not changed) for the rows that it had not been run for: law G with all four source ends, law M with 57.2 and 150 ohm um.  Written 24 December 2026 by the third subagent.
Processor only.   writes b_indep2g.json   (b_indep2.json is not touched)
Same measure as b_indep2.py: pumped state by 40 means over half a carrier period, then a small wave (imaginary part 1e-30) for 40 carrier periods, rate = slope of ln|Z| over the periods 20 to 39.  For waves that are not in step with the
pump |Z| swings: there two powers per period are fitted to the periods 4 to 39 as well (pump3.powers).
usage: b_indep2g.py G|M"""
import json
import os
import sys
import time

import numpy as np

import b_indep2 as I
from pump3 import powers

HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "b_indep2g_%s.json" % sys.argv[1]); LAW = sys.argv[1]; r = lambda R, end, ps, *p: [dict(p=x, R=R, end=end, ps=ps) for x in p]
if LAW == "G":
    rows = r(0.0, "density", 0.85, 0.0, 0.10, 0.20, 0.24, 0.26, 0.28, 0.32) + r(0.0, "both", 0.85, 0.24, 0.26, 0.28) + r(20.0, "density", 0.85, 0.20, 0.32, 0.36, 0.40, 0.43) + r(20.0, "both", 0.85, 0.36, 0.43) + r(0.0, "density", 0.40, 0.36, 0.38, 0.40) + r(0.0, "both", 0.40, 0.38, 0.40, 0.42) + r(57.2, "density", 0.85, 0.24, 0.36) + r(150.0, "density", 0.85, 0.24, 0.36)
else:
    rows = r(57.2, "both", 0.85, 0.10, 0.24, 0.28, 0.32, 0.36) + r(57.2, "density", 0.85, 0.10, 0.24, 0.28, 0.32, 0.36) + r(150.0, "density", 0.85, 0.10, 0.28)
mine = {(x["law"], x["source_end"], x["R_ohm_um"], x["friction_ps"], round(x["p"], 3)): x["rates"][0][0] for x in json.load(open(os.path.join(HERE, "b_B2.json"), encoding="utf-8"))["rows"] if x.get("rates")}; out = []
for N, per, filt in ((80, 800, 0.002), (160, 1600, 0.002)):
    t = time.time(); a = I.Prog(rows, LAW, N, per, filt).rate()
    for x in a:
        z = np.array([np.nan if v is None else v for v in x["Z"][0]], float) + 1j * np.array([np.nan if v is None else v for v in x["Z"][1]], float); w = None
        if np.isfinite(z).all() and (np.abs(z) > 0).all():
            q = powers(z[4:], 2); big = max(v[1] * abs(v[0]) ** 18 for v in q); w = max(float(np.log(abs(v[0])) / (I.TC * I.PS)) for v in q if v[1] * abs(v[0]) ** 18 > 1e-3 * big)
        x["rate_two_powers"] = w
    out += a; json.dump(dict(what="second program for B2, rows of law " + LAW, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(F, "w", encoding="utf-8")); print("law %s, %d cells, %d steps per period, filter %g, %.0f s" % (LAW, N, per, filt, time.time() - t), flush=True)
    for x in a:
        m = mine.get((LAW, x["end"], x["R"], x["ps"], round(x["p"], 3))); f = lambda v, s="%+.4f": "-" if v is None else s % v
        print("   R %5.1f %-7s %.2f ps p %.2f: slope %s, two powers %s (speed %s, density %s, largest step from cell to cell %s, repeats within %s) | this lane's matrix %s" % (x["R"], x["end"], x["ps"], x["p"], f(x["rate_per_ps"]), f(x["rate_two_powers"]), f(x["umax"], "%.3f"), f(x["density_min"], "%.3f"), f(x["largest_jump"], "%.3f"), f(x["repeats_within"], "%.0e"), f(m)), flush=True)
