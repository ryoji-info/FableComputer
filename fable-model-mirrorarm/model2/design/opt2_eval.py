# -*- coding: utf-8 -*-
"""opt2_eval.py (lane C, round 2): the evaluation of opt2.py as functions (for near2.py and later), with the noise on a finer grid (150 cells per half, up to 14 THz) and the friction time as an argument."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import switch, arm, held
from lin2 import Lin
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
UL, HL = 0.36, 0.45
TAUS = {0.85: TAU, 0.40: 1.6169}


def tau_of(ps):
    return TAUS.get(round(ps, 4), ps / F0)


def design(x, **kw):
    a, g, o, lc, i0, i1, o0, o1 = x
    return arm(len_=(a, g, o), lc=min(lc, 2 * a), Si=(i0, i1), So=(o0, o1), **kw)


def noise(d, ps, cells=150, X=14.0, kappa=0.45):
    v = [Lin(held(d, b), cells, tau=tau_of(ps), kappa=kappa).noise((15.0,), X)[0] for b in (0, 1)]
    return math.sqrt((v[0] ** 2 + v[1] ** 2) / 2)


def evaluate(ds, A0, N, ps, dtype=torch.float32, w=0.08, law="G", cells=150):
    A = np.stack([A0 * (1 - w), A0 * (1 + w)])
    q = switch([dict(d, A=float(a)) for c in range(2) for d, a in zip(ds, A[c])], N=N, law=law, tau=tau_of(ps), dtype=dtype, start=0.0)
    n = len(ds)
    D, u, h = q["D"].reshape(2, n, -1)[:, :, 1], q["u"].reshape(2, n), q["h"].reshape(2, n)
    out = []
    for i, d in enumerate(ds):
        if not np.isfinite(D[:, i]).all():
            out.append(None)
            continue
        sl = lambda v: (v[1, i] - v[0, i]) / (A[1, i] - A[0, i])
        Au, Ah = A[1, i] + (UL - u[1, i]) / max(sl(u), 1e-3), A[1, i] + (HL - h[1, i]) / min(sl(h), -1e-3)
        Ac = min(Au, Ah)
        s = noise(d, ps, cells)
        Dc = D[1, i] + sl(D) * (Ac - A[1, i]) * (0.6 if Ac > A[1, i] else 1.0)
        out.append(dict(clock=float(Ac), clock_speed=float(Au), clock_density=float(Ah), D=float(Dc), noise=s, score=float(Dc / s), limit="speed" if Au < Ah else "density", D2=D[:, i].tolist(), u2=u[:, i].tolist(), h2=h[:, i].tolist(), A2=A[:, i].tolist(),
                        z0=[[float(v.real), float(v.imag)] for v in q["z0"].reshape(2, n, -1)[:, i, 1]], z1=[[float(v.real), float(v.imag)] for v in q["z1"].reshape(2, n, -1)[:, i, 1]]))
    return out
