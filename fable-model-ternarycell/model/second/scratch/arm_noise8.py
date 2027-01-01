# -*- coding: utf-8 -*-
"""A look at the noise of single arms (stored test rows, no run): spread along the read axis by level set and burst, and the largest deviations of one cell with the density of their arms."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP); sys.dont_write_bytecode = True
import numpy as np
import drive8 as D, reader8 as R, arms8 as A
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"):
    c = D.frozen(n); a = {k: complex(*v) for k, v in c["a"].items()}
    for part in ("test1", "test2"):
        X = R.Set(D.files(n, part)); g = X.g[:, :, None, 1:].repeat(2, 2); st = X.state[..., 1:]; m = np.zeros(st.shape, complex)
        for i, k in enumerate("PN"):
            for s in "HL":
                m[:, :, i][st[:, :, i] == s] = a[k + s]
        d = R.turn(X.Y[..., 1:, A.MAIN] - m * g, c)[0]; out = []
        for s in "HL":
            for on in (1, 0):
                q = d[(st == s) & ((g != 0) == bool(on)) & np.isfinite(d)]
                if q.size:
                    v = q.std(); out.append("%s burst %d: %d, %.5f (%.5f), excess %+.2f (%.2f), mean %+.5f (%.5f)" % (s, on, q.size, np.sqrt((q ** 2).mean()), v / math.sqrt(2 * q.size), (q ** 4).mean() / (q ** 2).mean() ** 2 - 3, math.sqrt(24 / q.size), q.mean(), v / math.sqrt(q.size)))
        print(n, part, "groups", len(X.groups)); print("   " + "\n   ".join(out)); z = d.sum(2); z = np.where(np.isfinite(z), z, 0); sp = np.sqrt((z ** 2).mean())
        for i in np.argsort(-np.abs(z).ravel())[:4]:
            gi, ce, k = np.unravel_index(i, z.shape); print("   deviation %+.2f spreads: group %d cell %d slot %d, trit %d, states %s%s, g %+d, arms %+.4f %+.4f steps, lowest density of the rows %.3f %.3f, engine %s" % (z[gi, ce, k] / sp, X.groups[gi], ce + 1, k + 1, X.trit[gi, ce, k + 1], st[gi, ce, 0, k], st[gi, ce, 1, k], X.g[gi, ce, k + 1], d[gi, ce, 0, k], d[gi, ce, 1, k], X.low[gi, ce, 0], X.low[gi, ce, 1], X.device[gi, ce, 0]))