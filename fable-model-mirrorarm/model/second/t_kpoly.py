# -*- coding: utf-8 -*-
"""The stiffness K in the time step (Part VI's polynomial Kpoly, 11 coefficients, fitted there on rest densities 0.5 to 1.5) against the closed form Kclosed, at the rest densities of all levels
of the plan's sets and of lane C's designs, and on the way between them (Part VI's edge passes through every density between two levels).  Processor, a second."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell2 as M
print("| rest density h_s | where it is used | K closed form, S gate | K polynomial, S gate | relative error | K closed form, gap | K polynomial, gap | relative error |\n|---|---|---|---|---|---|---|---|")
pc = {c: M.P.Kpoly(c)[0] for c in (M.CS, M.CG)}
use = {0.5: "MC1 inner, bit 0", 0.7: "MC2 inner, bit 0", 0.8: "M0 and quarter, bit 0", 1.0: "rest", 1.05: "MC2 outer, bit 1", 1.1: "MC1 outer, bit 1", 1.25: "", 1.4: "M0 and quarter, bit 1", 1.5: "MC2 inner bit 1, outer bit 0", 1.6: "", 1.75: "", 1.9: "", 2.0: "MC1 inner bit 1, outer bit 0"}
for h, w in use.items():
    v = [(M.P.Kclosed(h, c), float(np.polyval(pc[c], h - 1.0))) for c in (M.CS, M.CG)]
    print("| %.2f | %s | %s |" % (h, w, " | ".join("%.6f | %.6f | %+.2e" % (a, b, b / a - 1) for a, b in v)))
for lo, hi in ((0.5, 1.5), (0.5, 2.05)):
    x = np.linspace(lo, hi, 2001)
    for n, c in (("S gate", M.CS), ("gap", M.CG)):
        k = np.array([M.P.Kclosed(h, c) for h in x]); e = np.abs(np.polyval(pc[c], x - 1) / k - 1); print("largest relative error of the polynomial, %s, %.2f to %.2f: %.2e at %.3f" % (n, lo, hi, e.max(), x[e.argmax()]))
