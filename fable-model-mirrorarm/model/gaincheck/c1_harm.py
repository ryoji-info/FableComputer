# -*- coding: utf-8 -*-
"""Harmonics of the pumped steady state of run B's cell in the DG program (no odd wave): size of the density at 2, 4, 6 ... THz (largest over x), for two element sizes."""
import sys
import time
from tdg import *

CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V")
for ne, p in (((5, 4, 2), 4), ((8, 6, 3), 5)):
    rows = [dict(CB, kw=20, dr=[("So", 2, 0.3512137769964725 * s, 0.0, "cw")]) for s in (0.4, 0.6, 1.0)] + [dict(CB, kw=0, dr=[("So", 2, 0.3512137769964725, 0.0, "cw")])]
    t0 = time.time()
    d = DG(rows, ne=ne, p=p)
    for _ in range(14 * d.npp):
        d.step1()
    H, um = [], np.zeros(d.B)
    m = max(1, d.npp // 128)
    ts = []
    for i in range(d.npp):
        if i % m == 0:
            H.append(d.h.copy()), ts.append(d.t)
            um = np.maximum(um, np.abs(d.q / d.h).max((0, 1)))
        d.step1()
    H, ts = np.array(H), np.array(ts)
    A = [np.abs(2 * (H * np.exp(-1j * k * d.w0 * ts)[:, None, None, None]).mean(0)).max((0, 1)) for k in range(1, 17)]
    print(ne, p, "npp", d.npp, "%.0f s" % (time.time() - t0))
    for b, n in enumerate(("kw 20 x 0.4", "kw 20 x 0.6", "kw 20 x 1.0", "sharp x 1.0")):
        print("  %-12s speed %.4f  even harmonics 2..16 THz: %s   odd: %.0e" % (n, um[b], " ".join("%.4f" % A[k - 1][b] for k in range(2, 17, 2)), max(A[k - 1][b] for k in range(1, 17, 2))), flush=True)
