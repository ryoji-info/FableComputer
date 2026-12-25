# -*- coding: utf-8 -*-
"""check of search2.volts: voltages computed for a target largest speed U must give that speed in the full program when U is small (linear), at 1 and at 2 THz; and the top gate is redundant in a closed cell:
the drive (Si a, So b, T c) must equal the drive (Si a + c - r c, So b + c - r c) with r the top gate's share ratio over the gap (potential steps only)"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from search2 import *

torch.set_num_threads(1)
rng = np.random.default_rng(3)
rows, tgt = [], []
for hh in (1, 2):
    for i in range(5):
        st = [(5, 5, 5), (2, 2, 2), (10, 2, 20), (5, 2, 20), (3, 6, 10)][i]
        ln = tuple(float(v) for v in rng.uniform(60, 250, 3))
        U = 0.02
        vi, vo = volts(st, ln, U, rng.uniform(0.2, 1.4), rng.uniform(0, 6.28), hh * 2 * math.pi * F0, TAU)
        rows.append(dict(stack=st, len=ln, form="V", dr=drive(vi, vo, hh)))
        tgt.append(U)
o = grow(rows, 5, nper=14)
print("target speed 0.02; program:", " ".join("%.4f" % r["u"] for r in o))
_, _, tS, tG = stack_g((5, 5, 5))
r = tG / tS
a, b, c = 0.10, 0.06, 0.08
two = [dict(form="V", dr=[("Si", 2, a, 0.0, "cw"), ("So", 2, -b, 0.0, "cw"), ("T", 2, c, 0.0, "cw")]), dict(form="V", dr=[("Si", 2, a + c - r * c, 0.0, "cw"), ("So", 2, -b + c - r * c, 0.0, "cw")])]
q = grow(two, 5, nper=16)
print("top gate redundant: rates %.5f and %.5f, speeds %.5f and %.5f" % (q[0]["rate"], q[1]["rate"], q[0]["u"], q[1]["u"]))
