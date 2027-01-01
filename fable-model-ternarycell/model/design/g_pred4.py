# -*- coding: utf-8 -*-
"""g_pred4.py (lane design, second sitting, part G4): what to expect of the chosen unit BEFORE its rows are made: the noise to first order (adj8.py, processor) for the weight on the inner gate alone (outer gates at +0.20) and reads over 3, 2 and 1 carrier periods that end at 42.864,
and the budget's middle class (q_d_budget.json, fixed errors added in squares) with that noise.  Writes card\\g_pred4.json with its time.   Usage: python g_pred4.py"""
import json
import math
import os
import time

import numpy as np
import torch

torch.set_num_threads(1)
from adj8 import along, noise8
from leap8 import T0, row

HERE = os.path.dirname(os.path.abspath(__file__))
HU, LU = (1.00, 0.20, 0.20), (-0.20, 0.20, 0.20)
B = json.load(open(os.path.join(HERE, "q_d_budget.json")))
out = dict(what=__doc__, label="in-model, one program (design program, noise to first order); the budget is arithmetic", started=time.strftime("%Y-%m-%d %H:%M:%S"), rows=[])
for ps in (0.85, 0.40):
    r = noise8([row(ps, HU, [1.0]), row(ps, LU, [1.0])], reads=((42.864, 3), (42.864, 2), (42.864, 1)), back=3 * T0 + 25.0)
    for j, n in enumerate((3, 2, 1)):
        S = r["y"][0, j] - r["y"][1, j]
        s, th = abs(S), float(np.angle(S))
        a, b = along(r["C"][0, j], th)[0], along(r["C"][1, j], th)[0]
        cell = math.hypot(a, b) / s
        q = dict(friction_ps=ps, periods=n, step=float(s), theta=th, spread_cell=cell, F_plain_cell=0.5 / cell, F_parity_K16=0.25 / cell)
        for trim in ("trimmed", "no trim"):
            fx = [x for x in B if abs(x["friction_ps"] - ps) < 1e-9 and x["tolerances"] == "middle" and x["trim"] == trim][0]["fixed_errors"]
            q["middle, " + trim] = dict(fixed_error_budget=fx, F_parity_K16=1 / math.hypot(fx, 4 * cell))
        out["rows"].append(q)
        print("%.2f ps, %d periods: step %.4f, F_plain of a cell %.2f, F_parity of a row of 16: equal arms %.2f, middle class trimmed %.2f, not trimmed %.2f" % (ps, n, s, q["F_plain_cell"], q["F_parity_K16"], q["middle, trimmed"]["F_parity_K16"], q["middle, no trim"]["F_parity_K16"]), flush=True)
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(out, open(os.path.join(HERE, "card", "g_pred4.json"), "w"), indent=1)
print("done", out["written"])
