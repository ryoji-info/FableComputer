# -*- coding: utf-8 -*-
"""t_line8.py: test of p3_line8.py's closed formula by a network of small pieces solved node by node (charge injected under every arm, voltage at the tap), K = 4, 8, 16 cells."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
L3 = json.load(open(os.path.join(HERE, "p3_line8.json")))
w = 2 * math.pi * 1e12
W, GAP = 0.686, 0.2
P = 2 * (W + GAP)
worst = 0
for s in ("plain", "head A", "head B, 300"):
    for tap in ("middle", "end"):
        for K in (4, 8, 16):
            r = [q for q in L3["rows"] if q["strip"].startswith(s) and q["tap"] == tap and q["K"] == K][0]
            L = K * P - GAP
            n = 4000
            dx = L / n
            x = (np.arange(n) + 0.5) * dx
            z = (r["r"] + 1j * w * r["l"] * 1e-12) * dx
            y = 1j * w * r["c"] * 1e-15 * dx
            it = n // 2 if tap == "middle" else 0
            # reciprocity: a unit current into the tap gives V(x); a unit current at x gives the same voltage at the tap.  Tridiagonal solve
            d = np.full(n, y + 2 / z, complex)
            d[0] = d[-1] = y + 1 / z
            e = np.full(n - 1, -1 / z, complex)
            b = np.zeros(n, complex)
            b[it] = 1
            c_, d_ = np.zeros(n - 1, complex), np.zeros(n, complex)
            c_[0], d_[0] = e[0] / d[0], b[0] / d[0]
            for i in range(1, n):
                m = d[i] - e[i - 1] * c_[i - 1]
                if i < n - 1:
                    c_[i] = e[i] / m
                d_[i] = (b[i] - e[i - 1] * d_[i - 1]) / m
            v = np.zeros(n, complex)
            v[-1] = d_[-1]
            for i in range(n - 2, -1, -1):
                v[i] = d_[i] - c_[i] * v[i + 1]
            cell = np.array([np.mean([v[(x > j * P + a * (W + GAP)) & (x < j * P + a * (W + GAP) + W)].mean() for a in (0, 1)]) for j in range(K)])
            al = (cell / cell.mean()).real
            sz = np.abs(cell) / np.abs(cell).mean()
            e1, e2 = math.sqrt(2 / 3 * ((al - 1) ** 2).sum()), math.sqrt(2 / 3 * ((sz - 1) ** 2).sum())
            mw = abs(cell.mean() / v[it])                                      # tap held at a fixed voltage (current read): by reciprocity V(x) / V(tap)
            mo = abs(cell.mean() * (1j * w * r["c"] * 1e-15 * L))              # open tap (voltage read): 1, because the charge is kept
            dv = max(abs(e1 - r["rms_error_as_it_is_steps"]), abs(e2 - r["rms_error_phases_set_steps"]), abs(mw - r["mean_weight"]))
            worst = max(worst, dv / max(1, e1))
            print("%-12s tap %-6s K %2d: error %.4f, %.4f steps, mean weight held tap %.4f (open tap %.4f) ; formula %.4f, %.4f, %.4f" % (s, tap, K, e1, e2, mw, mo, r["rms_error_as_it_is_steps"], r["rms_error_phases_set_steps"], r["mean_weight"]))
print("largest difference %.1e : %s" % (worst, "passed" if worst < 0.01 else "FAILED"))
