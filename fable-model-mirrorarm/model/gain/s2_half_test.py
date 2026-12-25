# -*- coding: utf-8 -*-
"""Second sitting: half.py against cell.py.  Closed cell and hold, stack 2/2/2 and 5/5/5; budget of the odd wave.  usage: s2_half_test.py <m> [dt_factor]"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

m = int(sys.argv[1])
dtf = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
t0 = time.time()
rows, tag = [], []
for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
    for hold in (0.0, 20.0, None):
        for p in (0.0, 0.02, 0.08, 0.14, 0.15, 0.16):
            rows.append(dict(stack=st, len=ln, form="P", hold=hold, dr=pump(p)))
            tag.append((st, hold, p))
r = rates(rows, m, nper=18, last=5, dt_factor=dtf, budget=True)
for (st, hold, p), q in zip(tag, r):
    b = q["budget"]
    print("%s hold %-5s p %.2f rate %+.4f (spread %.4f) u %.3f hmin %.2f | u(0) at 2 THz %.3f | budget: middle %+.3f pump work %+.3f loss %+.3f (friction %+.3f) sum %+.3f" % (
        st, hold, p, q["rate"], q["spread"], q["urun"], q["hminrun"], q["Q2"], b["middle"], b["pump work"], b["loss"], b["friction"], b["middle"] + b["pump work"] + b["loss"]))
print("%d cells per half, %.0f s" % (21 * m, time.time() - t0))
