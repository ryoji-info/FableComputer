# -*- coding: utf-8 -*-
"""Q1/Q2, first step: linear kinetic answers of the final arm A85 against a common factor of all lengths (0 K and 353 K, both friction times), beside the fluid's (design subagent's lin2.py; laws M and G are the same for a small wave).
Written: q1_lin.json, q1_lin.out (redirected)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from a85 import A85, M220, deg, fluid_linear, ka, linear

t0 = time.time()
out = {}
for nm, d, taus in (("A85", A85, (0.85, 0.40)), ("M220", M220, (0.85,))):
    for tau in taus:
        A = fluid_linear(d, tau)
        am, dm = deg(A[1] / A[0]), abs(A[1] - A[0])
        print("%-5s friction time %.2f ps, fluid (lin2.py, 400 cells per half): sizes %.3f %.3f, apart %.1f deg, D per clock %.3f" % (nm, tau, abs(A[0]), abs(A[1]), am, dm), flush=True)
        for T in (0.0, 353.0):
            rows = []
            for s in np.arange(0.72, 1.001, 0.02):
                z = linear(d, float(s), T, tau)
                rows.append((float(s), abs(z[0]), abs(z[1]), deg(z[1] / z[0]), abs(z[1] - z[0])))
            r = np.array(rows)
            i = [k for k in range(len(r) - 1) if (r[k, 3] - am) * (r[k + 1, 3] - am) <= 0]
            sa = [float(r[k, 0] + (am - r[k, 3]) / (r[k + 1, 3] - r[k, 3]) * 0.02) for k in i]
            j = int(np.argmax(r[:, 4]))
            q = slice(max(0, j - 1), j + 2)
            p = np.polyfit(r[q, 0], r[q, 4], 2)
            best = float(-p[1] / 2 / p[0])
            Da = [float(np.interp(v, r[:, 0], r[:, 4])) for v in sa]
            out["%s tau%.2f T%.0f" % (nm, tau, T)] = dict(fluid=dict(z0=[A[0].real, A[0].imag], z1=[A[1].real, A[1].imag], angle=am, D=dm), rows=rows, factor_same_angle=sa, D_there=Da, best=[best, float(np.polyval(p, best))])
            print("      kinetic T %3.0f K: " % T + "  ".join("%.2f: %.2f/%.2f %.0f D %.2f" % v for v in rows))
            print("            fluid's angle at the factor " + ", ".join("%.3f (D %.3f, %.2f of the fluid's)" % (v, w, w / dm) for v, w in zip(sa, Da)) + " ; largest D %.3f at %.3f ; at 1.00 D %.3f (%.2f)   %.0f s" % (np.polyval(p, best), best, r[-1, 4], r[-1, 4] / dm, time.time() - t0), flush=True)
            json.dump(out, open(os.path.join(HERE, "q1_lin.json"), "w"), indent=1)
