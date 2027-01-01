import os; import math, sys
import numpy as np
# own formula of PLAN2 1.4: white numbers smoothed with a Gaussian of 15 nm, cut at 4 sigma, normalised so that long waves keep their strength (sum of weights = 1)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine"))
import cell4 as C, cell8 as E, noise8 as N
for eps in (0.0,):
    geo = E.geometry(eps); dx = geo.dx * C.LU; n = geo.n
    L = int(math.ceil(4 * 15.0 / dx)); k = np.arange(-L, L + 1); 
    w_code = C.weights(15.0, geo.dx); Lc = len(w_code) - 1
    w = np.exp(-0.5 * (np.arange(-Lc, Lc + 1) * dx / 15.0) ** 2); w /= w.sum()
    wc = np.concatenate([w_code[:0:-1], w_code])
    print("cells", n, "dx %.4f nm" % dx, "lanes", n + 1 + 2 * Lc, "half width of the code's weights", Lc, "cells =", round(Lc * dx, 1), "nm; sum of the code's weights %.12f; largest difference to my Gaussian weights %.1e" % (wc.sum(), np.abs(w - wc).max()))
    def cov(m):
        S = np.zeros((m, m + 2 * Lc))
        for i in range(m): S[i, i:i + 2 * Lc + 1] = w
        return S @ S.T
    for m, r in ((n + 1, N.RANK), (None, N.RANK_C)):
        if m is None:
            Gc = C.Tables(geo, [E.model_row(dict(Si=[1.0], SoL=[0.2], SoR=[0.2]), 0.26, "P", 3.4359, 0.686, 1, eps)]); m = Gc.i1 - Gc.i0
        F, err = N.factor(15.0, geo.dx, m, r); A = cov(m)
        print("   field of", m, "faces from", r, "numbers: largest error of a covariance over a variance %.1e (program says %.1e)" % (np.abs(F @ F.T - A).max() / A.diagonal().max(), err))
