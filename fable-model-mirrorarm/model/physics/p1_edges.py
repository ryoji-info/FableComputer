# -*- coding: utf-8 -*-
"""Does lane C's linear program go over into my line with abrupt edges when its 10-nm edges are made narrow?  (test of fluid_arm.py, question P1)
The two modules of lane C are read from mirror\\ and changed in memory only (width of the edges)."""
import os; import math
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror"))
import par

import fluid_arm as fl
import kin_arm as ka

C = (255.0, 50.0, 110.0)
MAIN = (136.056, 85.290, 136.056)
CASES = (("M0 none", MAIN, (-0.2, 0.4), (0.0, 0.0), 0.0, 0.0), ("MC1", C, (-0.5, 1.0), (1.0, 0.1), 250.0, 0.8248), ("MC2", C, (-0.3, 0.5), (0.5, 0.05), 250.0, 0.8248))
for edge, dx in ((10.0, 0.0008), (5.0, 0.0004), (2.0, 0.0002), (1.0, 0.0001)):
    par.WE = edge / par.LU / (2 * math.atanh(0.8))
    sys.modules.pop("lin", None)
    import lin
    for f in (lin, par):
        f.WE = par.WE
    par.edge_i.__globals__["WE"] = par.WE
    for nm, ln, si, so, lc, gc in CASES:
        y = [np.conj(lin.Half(a, b, ln, gc, lc, dx=dx).answer(1j * par.W0, "odd")["y"][0]) for a, b in zip(si, so)]
        z = [fl.solve(ka.arm(ln, a, b, lc), 1.0)[0] for a, b in zip(si, so)]
        print("edge %4.1f nm %-8s lane C's program: %.3f at %.1f deg, %.3f at %.1f, D %.3f | my line, abrupt: %.3f at %.1f, %.3f at %.1f, D %.3f" % (
            edge, nm, abs(y[0]), np.degrees(np.angle(y[0])), abs(y[1]), np.degrees(np.angle(y[1])), abs(y[1] - y[0]), abs(z[0]), np.degrees(np.angle(z[0])), abs(z[1]), np.degrees(np.angle(z[1])), abs(z[1] - z[0])), flush=True)
