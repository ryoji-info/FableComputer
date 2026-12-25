# -*- coding: utf-8 -*-
"""E0, second test: ghalf.py with law M, sharp step of K, round 1's contact rule against round 1's half.py itself (read from its frozen folder), same rows, 3 periods."""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "gain")
sys.path.insert(0, OLD)
sp = importlib.util.spec_from_file_location("half_round1", os.path.join(OLD, "half.py"))
O = importlib.util.module_from_spec(sp)
sp.loader.exec_module(O)
sys.path.remove(OLD)
sys.path.insert(0, HERE)
import gcell as G
import ghalf as N

B = dict(stack=(28.0, 6.0, 50.0), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0, "cw")])
P5 = dict(stack=(2, 2, 2), len=G.PART5, form="P")
cases = {
    "run B, form V and P": [B, dict(B, form="P")],
    "Part V's cell held through 0, 20, 57.2 ohm um, pump 0.13": [dict(P5, dr=N.pump(0.13), hold=R) for R in (0.0, 20.0, 57.2)],
    "Part V's cell with side contacts c50 and c220, two momentum rules": [dict(P5, dr=N.pump(0.10), gc=g, lc=l, mom=mo) for g, l in ((0.1650, 50.0), (0.7258, 220.0)) for mo in ("plan", "real")],
    "Part V's cell, node with the full head for the outflow": [dict(P5, dr=N.pump(0.10), hold=0.0, head=(0.0, 1.0))],
}
G.CONT, out = "old", {}
for name, rows in cases.items():
    a = O.Half(rows, 3)
    b = N.Half(rows, 3, npp=a.npp, law="M", kw=0.0)
    ga, gb = [a.period() for _ in range(3)], [b.period() for _ in range(3)]
    d = max(float(np.abs(x - y).max()) for x, y in zip(a.y, b.y))
    g = max(float(np.abs(x[0] - y[0]).max()) for x, y in zip(ga, gb))
    out[name] = dict(largest_difference_of_the_fields=d, of_the_log_growth=g, growth_old=ga[-1][0].tolist(), growth_new=gb[-1][0].tolist(), speeds=gb[-1][1].tolist())
    print("%-75s fields differ by %.1e, log growth by %.1e; growth of the 3rd period %s, speeds %s" % (name, d, g, np.round(gb[-1][0], 4), np.round(gb[-1][1], 4)), flush=True)
json.dump(out, open(os.path.join(HERE, "t1_half_bridge.json"), "w"), indent=1)
