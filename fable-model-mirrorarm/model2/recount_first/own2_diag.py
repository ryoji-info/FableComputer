# -*- coding: utf-8 -*-
"""own2_diag.py - why does my own program give another wave for M220-M-85 on twice the cells?  Cells and time steps changed one at a time."""
import sys

import numpy as np

import own2 as O
import own2_nf as N
import reader2 as R

name = sys.argv[1]
c = N.NOM[name]
S = np.array([q["Z"] for q in N.stored(name, c)])
np.set_printoptions(precision=5, suppress=True, linewidth=200)
print(name, "first code, slots 1 and 2, read end 42.864: arm A", np.round(S[0][1, 1:3], 5), "arm B", np.round(S[1][1, 1:3], 5), flush=True)
for cells, npp in ((198, 400), (198, 800), (396, 800), (396, 1200), (298, 800)):
    v = N.values(name)
    v["N"] = cells
    r = O.run(rows=[(0, c, 0), (1, c, 0)], bits=(R.A_BITS, R.B_BITS), npp=npp, nslots=3, dec=max(1, npp // 100), **v)
    Z = r["Z"]
    print("%4d cells, %4d steps: arm A slot 1, 2 %s  arm B %s  | read end 38.864: %s %s | umax %s hmin %s  %.0f s"
          % (cells, npp, np.round(Z[0][1, 1:], 5), np.round(Z[1][1, 1:], 5), np.round(Z[0][0, 1:], 5), np.round(Z[1][0, 1:], 5), r["umax"], r["hmin"], r["seconds"]), flush=True)
