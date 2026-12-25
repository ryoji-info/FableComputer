# -*- coding: utf-8 -*-
"""own2_diag2.py - my own program with the damping of short ripples: does the result still depend on the time step, the damping, the cells?"""
import sys

import numpy as np

import own2 as O
import own2_nf as N
import reader2 as R

for name in sys.argv[1:]:
    c = N.NOM[name]
    S = np.array([q["Z"] for q in N.stored(name, c)])
    un = lambda Z: abs(Z[0][1, 2] - Z[1][1, 2])
    print("%-10s first code: wave of slot 2 at 42.864: %.4f, phasors bit 0 %s bit 1 %s" % (name, un(S), np.round(S[0][1, 2], 4), np.round(S[1][1, 2], 4)), flush=True)
    n0 = N.values(name)["N"]
    for f, npp, eps in ((1, 400, 0.05), (1, 400, 0.1), (1, 800, 0.1), (1, 400, 0.3), (2, 800, 0.1), (2, 800, 0.3), (3, 1200, 0.1)):
        v = N.values(name)
        v["N"] = n0 * f
        r = O.run(rows=[(0, c, 0), (1, c, 0)], bits=(R.A_BITS, R.B_BITS), npp=npp, nslots=3, dec=max(1, npp // 100), eps=eps, **v)
        Z = r["Z"]
        print("   %4d cells, %4d steps, damping %.2f: wave %.4f  bit 0 %s  bit 1 %s  | umax %.4f hmin %.4f  %.0f s"
              % (v["N"], npp, eps, un(Z), np.round(Z[0][1, 2], 4), np.round(Z[1][1, 2], 4), r["umax"].max(), r["hmin"].min(), r["seconds"]), flush=True)
