# -*- coding: utf-8 -*-
"""q_c_inner.py (lane design, PLAN8 Section 4, 3 (c)): the weight on the inner S gate alone.  Both outer S gates of both arms are held at one level o; the inner gates stand at +1.00 (weight side "high") or -0.20 ("low").
Step of a +1 cell, its axis, F to first order in the noise (adj8.py), speed and density, for o from -0.2 to 1.2; also wider swings of the inner gate (-0.30 to 1.10, -0.40 to 1.20) at the best o.   100 cells per half.
Usage: python q_c_inner.py <friction time> <out.json> [threads]"""
import json
import math
import sys
import time

import numpy as np
import torch

ps, out = float(sys.argv[1]), sys.argv[2]
torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
from adj8 import along, noise8
from leap8 import H, L, row, run8

t0 = time.time()
OS = [-0.2, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2]
cases = [("Part VII's levels", H, L)] + [("outer %.1f" % o, (1.0, o, o), (-0.2, o, o)) for o in OS] + [("inner -0.30 to 1.10, outer %.1f" % o, (1.10, o, o), (-0.30, o, o)) for o in (0.2, 0.4, 0.6)] + [("inner -0.40 to 1.20, outer %.1f" % o, (1.20, o, o), (-0.40, o, o)) for o in (0.2, 0.4, 0.6)] + [
    ("inner 0.00 to 1.00, outer %.1f" % o, (1.00, o, o), (0.0, o, o)) for o in (0.2, 0.6)]
rows = [row(ps, lv, [1.0, 1.0]) for _, a, b in cases for lv in (a, b)]
r = run8(rows, reads=((42.864, 1),), dtype=torch.float64)
y = r["y"][:, 1, 0]
res = dict(friction_ps=ps, rows=[])
S0 = y[0] - y[1]
n = noise8([row(ps, lv, [1.0]) for _, a, b in cases for lv in (a, b)], back=25.0)
for i, (nm, a, b) in enumerate(cases):
    S = y[2 * i] - y[2 * i + 1]
    th, s = float(np.angle(S)), float(abs(S))
    na, nb = along(n["C"][2 * i, 0], th)[0], along(n["C"][2 * i + 1, 0], th)[0]
    q = dict(name=nm, high=list(a), low=list(b), step=s, step_fraction=s / abs(S0), angle_deg=float(np.degrees(np.angle(S / S0))), noise_high=na, noise_low=nb, F_plain=0.5 * s / math.hypot(na, nb), speed=float(r["umax"][2 * i:2 * i + 2].max()), density_min=float(r["hmin"][2 * i:2 * i + 2].min()))
    res["rows"].append(q)
    print("%.2f ps %-34s step %.4f = %.4f of the full step, %+.2f deg; F_plain(1) %.2f; speed %.3f, density %.3f" % (ps, nm, s, q["step_fraction"], q["angle_deg"], q["F_plain"], q["speed"], q["density_min"]), flush=True)
json.dump(res, open(out, "w"), indent=1)
print("%.0f s" % (time.time() - t0))
