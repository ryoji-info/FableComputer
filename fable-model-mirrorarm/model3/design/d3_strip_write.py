# -*- coding: utf-8 -*-
"""d3_strip_write.py (lane C, round 3): predictions3_strip.json, the last set of PLAN3 2.4 (Q3 with the strip read, arms A85S, w 0.7, corrected, 25 points), from d3_strip_read.json."""
import hashlib
import json
import os
import time

import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from d3_ana import tables, cases_of
import numpy as np

o = json.load(open(os.path.join(H, "d3_strip_read.json"), encoding="utf-8"))
tab = tables()
tb = []
for ps in (0.85, 0.40):
    c = cases_of(tab, ps)["s7A"][0]
    for W, t in zip(c.W, c.t):
        tb.append(dict(arm="A85S", W_over_W0=W, friction_ps=ps, P0=[t.P0.real, t.P0.imag], P1=[t.P1.real, t.P1.imag], theta_deg=float(np.degrees(t.theta)), M=t.M, u_rises_everywhere=t.rises, u=[round(float(q), 5) for q in t.u], Lambda_of_x={"%g" % x: round(float(t.L(x)), 5) for x in np.round(np.arange(-1, 1.01, 0.5), 2)}))
out = dict(status="READY", code="design", made_by="design (lane C)", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", stored_before="any count of the two codes of round 3 (their folders did not exist at this time)", set="Q3 with the strip read: grid of 25 points, w = 0.7, corrected, arms A85S at the nominal clocks of strip_choice.json (0.267 at 0.85 ps, 0.380 at 0.40 ps)",
           how="as in predictions3.json; leapfrog program, 100 cells per half, tables of the same grid; read = mean of h - h_ref over the last 60 nm; read end 42.864", tables=tb, Q3=o["Q3"], spread=o["arms"])
p = os.path.join(H, "predictions3_strip.json")
assert not os.path.exists(p)
json.dump(out, open(p + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
os.rename(p + ".tmp", p)
print(hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
for t in tb:
    print(t["friction_ps"], t["W_over_W0"], "M %.5f theta %.2f rises %s" % (t["M"], t["theta_deg"], t["u_rises_everywhere"]), t["Lambda_of_x"])
