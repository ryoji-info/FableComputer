# -*- coding: utf-8 -*-
"""Second sitting: free resonances (frequency in THz, odd or even, decay in 1/ps) of the closed cells found late, beside the plan's cells.  From the linearised first program (cell.rate_matrix, mirror geometry, 63 cells per half)."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import *
from cell import rate_matrix


def modes(row, m=3):
    A = rate_matrix("mirror", row, m)
    A = np.asarray(A[0] if isinstance(A, tuple) else A)
    w, V = np.linalg.eig(A)
    n, out = 21 * m * 2, []
    for i in np.argsort(np.abs(w.imag)):
        f, g = w[i].imag / (2 * math.pi * F0), -w[i].real / F0
        if 0.2 < f < 7.0 and g < 9.0:
            v = V[:n, i]
            out.append((round(float(f), 3), "odd" if np.abs(v - v[::-1]).sum() > np.abs(v + v[::-1]).sum() else "even", round(float(g), 2)))
    return out[:7]


H = os.path.dirname(os.path.abspath(__file__))
row = lambda b: dict(stack=tuple(b["row"]["stack"]), len=tuple(b["row"]["len"]), lev=b["row"]["lev"])
R = {"5/5/5, plan": dict(stack=(5, 5, 5), len=MAIN), "2/2/2, plan": dict(stack=(2, 2, 2), len=PART5), "closed free cell (v2)": row(json.load(open(os.path.join(H, "search3_v2_085.json")))["best"][0]),
     "closed cell for 0.5 THz (t2)": row(json.load(open(os.path.join(H, "search3_t2_085_f05.json")))["best"][0])}
for b in json.load(open(os.path.join(H, "s70_u36_085.json")))["best"]:
    R["simple " + b["kind"]] = row(b)
o = {}
for k, r in R.items():
    o[k] = modes(r)
    print("%-30s %s" % (k, "  ".join("%.2f %s (%.2f)" % x for x in o[k])), flush=True)
json.dump(o, open(os.path.join(H, "s72_modes.json"), "w"), indent=0)
