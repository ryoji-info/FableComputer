# -*- coding: utf-8 -*-
"""Test 1b: free odd wave near 1 THz of closed cells: Arnoldi on the period map of the DG program, against the exact transfer matrices."""
import time
from exactlin import *
import tdg

CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608})
rows = [dict(stack=(5, 5, 5), len=MAIN), dict(stack=(2, 2, 2), len=PART5), CB]
ex = [free(dict(lev={}, **r) if "lev" not in r else r, 1.0) for r in rows]
print("exact:", ["%.5f THz, rate %.5f, turn %.2f" % (a, -b * T0, (a - 1) * 360) for a, b, _ in ex])
for ne, p in (((4, 3, 2), 3), ((4, 3, 2), 4), ((6, 4, 3), 5)):
    t = time.time()
    r, d = tdg.floquet(rows, nset=2, nkry=6, ne=ne, p=p)
    print("DG", ne, "p", p, "steps per period", d.npp, "%.0f s" % (time.time() - t), ["rate %.5f turn %.2f res %.0e" % (v["rate"], v["turn"], v["resid"]) for v in r], flush=True)
