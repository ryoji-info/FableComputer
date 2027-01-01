# -*- coding: utf-8 -*-
"""u3_linear3.py (lane pump, U3): the F of the reader's decision without counting, a second way beside the counts at raised noise.
A run that ends exactly on the border between the two phases stays small all the time, whatever the seed is.  So the noise that turns a decision is the linear noise at the time of the READ, not at the time when an ordinary run has reached 90 mV (that was the estimate of u4_points3.py; it is too large for strong seeds).
For the points that were counted (u3_raised_scan_*.json): 4,000 runs with every noise 10^-6 as large, read at the time at which the counted runs are read ; F = one count / root(pair^2 + arms^2).
usage: python u3_linear3.py <friction> ; written: u3_linear3_<friction>.json, printed: u3_linear3_<friction>.out.  In-model, one program (Part IV's circuit, my integrator with the stub)."""
import json
import math
import os
import sys
import time

import numpy as np

import pumplib as pl
import u3_counts as u3
import u4_points3 as up

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
f = sys.argv[1]
PT = json.load(open(os.path.join(HERE, "u4_points3.json")))["points"]
CN = json.load(open(os.path.join(HERE, "u3_raised_scan_%s.json" % f[2:])))["rows"]
out = dict(what=__doc__.split("\n")[0], rows=[])
for r in CN:
    K, m = r["K"], r["m"]
    kw = up.reader_cell(f, K)[0]
    V = [q for q in PT if q["friction_ps"] == f and q["K"] == K][0]["V"]
    tr = 3.0 + r["slots"] * 14.49 - 2.55 - 1.25                                   # edge from 3.0 to 4.5 ps, read as in the counted runs
    a = pl.linear(pl.case(V=V, p=r["pump"], E=1.5, tc=3.75, tr=tr), B=4000, eps=1e-6, seed=61, **kw)
    sp = u3.HOT[f] * math.sqrt(K)
    F = 1 / math.hypot(a["sigma_uA"] / math.sqrt(m) / (u3.IC[f] * 1e3), sp)
    e = dict(friction_ps=f, K=K, m=m, pump=r["pump"], slots=r["slots"], sigma_uA=a["sigma_uA"], phi0_deg=a["phi0_deg"], F_linear_at_the_read=F, F_counted=r["F"], F_low=r["F_low"], F_high=r["F_high"], F_linear_at_90_mV=r["F_linear_method"])
    out["rows"].append(e)
    print("%s ps, %d cells, %2.0f %%, %d slot(s): noise at the read %.2f uA (circuit), F %.2f ; counted at raised noise %.2f (%.2f to %.2f) ; linear at 90 mV %.2f ; %.0f s" % (f, K, 100 * r["pump"], r["slots"], a["sigma_uA"], F, r["F"], r["F_low"], r["F_high"], r["F_linear_method"], time.time() - T0), flush=True)
    json.dump(out, open(os.path.join(HERE, "u3_linear3_%s.json" % f[2:]), "w"), indent=1)
x = np.array([e["F_linear_at_the_read"] / e["F_counted"] for e in out["rows"]])
print("linear at the read over counted: mean %.3f, from %.3f to %.3f ; inside the interval of 95 %%: %d of %d" % (x.mean(), x.min(), x.max(), sum(e["F_low"] <= e["F_linear_at_the_read"] <= e["F_high"] for e in out["rows"]), len(x)))
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
