# -*- coding: utf-8 -*-
"""Second sitting: one evaluation of the rates of cell.py (full mirrored cell, state = pumped even state + small odd wave) against half.py's even and odd rates on the same state."""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
from onset import *

torch.set_num_threads(1)
rows = [dict(stack=(2, 2, 2), len=PART5, form="P", dr=[("Si", 2, 0.16, 0.0, "cw"), ("So", 2, -0.16, 0.0, "cw")]), dict(stack=(5, 5, 5), len=MAIN, form="V", lev={"Si": 0.4, "So": -0.2}, dr=[("Si", 2, 0.1, 0.0, "cw"), ("So", 2, -0.1, 0.0, "cw")]),
        dict(stack=(5, 5, 5), len=MAIN, form="V", dr=[("Si", 2, 0.1, 0.0, "cw"), ("So", 2, -0.1, 0.0, "cw")], gc=0.7258, lc=220.0)]
m = 3
c = Run("mirror", [dict(r, seed=1e-4) for r in rows], m, envs={"cw": cw(6.0)})
c.go(5)
g = half.Half(rows, m, npp=c.npp)
n = g.n
t = c.t0 + c.step_no * c.dt + 0.3
e, o = split(c)
F = lambda h, q, P: (lambda out: [v.numpy().copy() for v in out if c.rates(h.clone(), q.clone(), P.clone(), t, out) is None])(tuple(torch.zeros_like(v) for v in (c.h, c.q, c.P)))


def rat(h, q, P):
    out = tuple(torch.zeros_like(v) for v in (c.h, c.q, c.P))
    c.rates(h.clone(), q.clone(), P.clone(), t, out)
    return [v.numpy().copy() for v in out]


s = 1e-3
up, dn = rat(*[a + s * b for a, b in zip(e, o)]), rat(*[a - s * b for a, b in zip(e, o)])
ev = rat(*e)
cut = lambda v: v[n:]                                     # right half: cells n .. 2n-1, faces n .. 2n
y = [cut(v.numpy()).copy() for v in e] + [cut(v.numpy()).copy() for v in o]
r = g.f(y, t)
for k, nm in enumerate(("h", "q", "P")):
    d = np.abs(cut(ev[k]) - r[k])
    odd = cut((up[k] - dn[k]) / (2 * s))
    d1 = np.abs(odd - r[k + 3])
    print("%s: even rates, size %s, largest difference %s at %s | odd rates, size %s, largest difference %s at %s" % (nm, np.abs(cut(ev[k])).max(0), d.max(0), d.argmax(0), np.abs(odd).max(0), d1.max(0), d1.argmax(0)))
