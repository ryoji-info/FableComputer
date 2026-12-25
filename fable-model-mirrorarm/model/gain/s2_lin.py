# -*- coding: utf-8 -*-
"""Second sitting: is the odd part of half.py the exact derivative of its even part?  Central difference of the nonlinear rates at a pumped state against the linear rates, away from x = 0."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

rows = [dict(stack=(2, 2, 2), len=PART5, form="P", dr=pump(0.16)), dict(stack=(5, 5, 5), len=MAIN, form="V", lev={"Si": 0.4, "So": -0.2, "T": 0.1}, dr=pump(0.1), gc=0.7258, lc=220.0),
        dict(stack=(5, 5, 5), len=MAIN, form="V", dr=pump(0.1), gc=0.7258, lc=220.0, mom="real"), dict(stack=(2, 2, 2), len=PART5, form="P", dr=pump(0.12), hold=20.0)]
c = Half(rows, 3)
for i in range(6):
    c.period()
c.dead[:] = False
y = [v.copy() for v in c.y]
t = c.t + 0.37
e = 1e-6
hi, lo = [v.copy() for v in y], [v.copy() for v in y]
for k in range(3):
    hi[k] += e * y[k + 3]
    lo[k] -= e * y[k + 3]
a, b, l = c.f(hi, t), c.f(lo, t), c.f(y, t)
for k, nm in enumerate(("h", "q", "P")):
    num = (a[k] - b[k]) / (2 * e)
    d = np.abs(num - l[k + 3])
    print(nm, "largest linear rate per row", np.abs(l[k + 3]).max(0), "largest difference from cell 4 on", d[4:].max(0), "at", d[4:].argmax(0) + 4)
