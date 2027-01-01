# -*- coding: utf-8 -*-
"""lin3.py (lane C, round 3): linear noise of the read at rest (lin2.py, unchanged copy) for the strip read of PLAN3 1.4 and for arms of another width (PLAN3 1.2).
Strip read: Y = half the difference of the two ends' means of h - h_s over the last strip nm; no stress term, no divisor.
Lin3(row, N, tau).noise(...) gives the rms per quadrature for a cell 1 um wide with the row's own g_c; for an arm W times as wide as W0 at noise scale s multiply by s / sqrt(0.686 W) (sigma_of)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import A85, A85S, TAUS, NOM, WID0, width, with_lam, Cells3, strip_weights, held   # noqa
from lin2 import Lin
import torch
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))


class Lin3(Lin):
    def __init__(self, row, N=400, **kw):
        Lin.__init__(self, row, N, "mirror", **kw)
        self.ws = None
        if row.get("strip"):
            c = Cells3([row], N, "mirror", 1, "soft", kw.get("kappa", 0.45), kw.get("tau", TAUS[0.85]))
            self.ws = strip_weights(c)[:, :, 0]

    def read_vector(self, s, be, nuh):
        if self.ws is None:
            return Lin.read_vector(self, s, be, nuh)
        A = np.repeat((0.5 * (self.ws[1] - self.ws[0]))[:, None], len(s), 1).astype(complex)
        return A, np.zeros_like(A)


def sigma_1um(d, lam, ps, N=400, X=40.0, W=1.0, parts=False):
    """linear noise of the read, 1 um, of the arm d held at the level lam (0 = bit 0, 1 = bit 1), with the contact of an arm W times as wide as W0"""
    r = with_lam(width(d, W), lam)
    r = dict(r, **{k: float(np.ravel(r[k])[0]) for k in ("Si", "SoL", "SoR")})
    return Lin3(r, N, tau=TAUS[ps]).noise((15.0,), X, parts=parts)[0]


def sigma_of(s1um, W=1.0, scale=1.0):
    return s1um * scale / math.sqrt(WID0 * W)


if __name__ == "__main__":
    import time
    t = time.time()
    for ps in (0.85, 0.40):
        for nm, d in (("A85 ", A85), ("A85S", A85S)):
            for N in (200, 400):
                v = [sigma_1um(d, b, ps, N, parts=True) for b in (0, 1)]
                r = math.sqrt((v[0][0] ** 2 + v[1][0] ** 2) / 2)
                print("%s %.2f ps %d cells: bit 0 %.6f (friction %.6f stress %.6f contact %.6f), bit 1 %.6f (%.6f %.6f %.6f), rms %.6f; two arms of W0 at scale 1: %.6f   %.0f s" % (nm, ps, N, v[0][0], *v[0][1], v[1][0], *v[1][1], r, r * math.sqrt(2 / WID0), time.time() - t), flush=True)
