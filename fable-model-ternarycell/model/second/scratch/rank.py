# -*- coding: utf-8 -*-
"""How many independent random numbers the smoothed noise of the arm really holds: eigenvalues of Sm Sm^T (519 faces, 601 lanes, Gaussian of 15 nm cut at 4 sigma)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import cell4 as C, cell8 as E
geo = E.geometry(); w = C.weights(15.0, geo.dx); EE = len(w) - 1; wt = np.concatenate([w[:0:-1], w]); n = geo.n
for name, m in (("all faces", n + 1), ("cells under the contact", 192)):
    S = np.zeros((m, m + 2 * EE))
    for i in range(m):
        S[i, i:i + 2 * EE + 1] = wt
    ev, U = np.linalg.eigh(S @ S.T); ev, U = ev[::-1], U[:, ::-1]; tot = ev.sum()
    print(name, m, "variance per face", tot / m)
    for r in (20, 30, 40, 50, 60, 70, 80, 90, 100, 120, 150):
        if r < m:
            F = U[:, :r] * np.sqrt(ev[:r]); D = F @ F.T - S @ S.T; print("   rank %3d: variance left out %.1e of all; largest error of a variance or covariance over the variance of a face %.1e" % (r, ev[r:].sum() / tot, np.abs(D).max() / (tot / m)))
