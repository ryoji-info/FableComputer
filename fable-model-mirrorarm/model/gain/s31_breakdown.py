# -*- coding: utf-8 -*-
"""Second sitting: how do rows with a held middle and a strong pump fail?  The even state alone (the odd wave is switched off, so that it cannot be the reason), step by step; steepest density step between neighbouring cells, where and when it breaks.
usage: s31_breakdown.py <m,m,..>"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from half import *

ROWS = [("5/5/5 R 20 head p 0.25", (5, 5, 5), MAIN, 20.0, (1.0, 1.0), 0.25), ("5/5/5 R 20 head p 0.26", (5, 5, 5), MAIN, 20.0, (1.0, 1.0), 0.26), ("5/5/5 R 40 head p 0.22", (5, 5, 5), MAIN, 40.0, (1.0, 1.0), 0.22), ("5/5/5 R 40 head p 0.23", (5, 5, 5), MAIN, 40.0, (1.0, 1.0), 0.23),
        ("2/2/2 R 40 head p 0.25", (2, 2, 2), PART5, 40.0, (1.0, 1.0), 0.25), ("2/2/2 R 40 head p 0.26", (2, 2, 2), PART5, 40.0, (1.0, 1.0), 0.26), ("5/5/5 R 57 density p 0.22", (5, 5, 5), MAIN, 57.2, (0.0, 0.0), 0.22)]
np.seterr(all="ignore")
for m in [int(v) for v in sys.argv[1].split(",")]:
    for nm, st, ln, R, hd, p in ROWS:
        for dtf in (1.0, 0.5):
            c = Half([dict(stack=st, len=ln, form="P", hold=R, head=hd, dr=pump(p))], m, dt_factor=dtf)
            c.y[3][:], c.y[4][:], c.y[5][:] = 0.0, 0.0, 0.0
            y, dt, out, worst, when = c.y, c.dt, None, (0.0, 0, 0.0), None
            for i in range(20 * c.npp):
                t = i * dt
                a = c.f(y, t)
                b = c.f([u + 0.5 * dt * k for u, k in zip(y, a)], t + 0.5 * dt)
                d = c.f([u + 0.5 * dt * k for u, k in zip(y, b)], t + 0.5 * dt)
                e = c.f([u + dt * k for u, k in zip(y, d)], t + dt)
                y = [u + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4) for u, k1, k2, k3, k4 in zip(y, a, b, d, e)]
                h = y[0][:, 0]
                if not (np.isfinite(h).all() and h.min() > 1e-3 and np.abs(y[1]).max() < 3):
                    out = "breaks at %.2f periods" % (t * F0)
                    break
                s = np.abs(np.diff(h))
                j = int(np.argmax(s))
                if t * F0 > 4 and s[j] > worst[0]:
                    worst = (float(s[j]), j, float(c.xf[j + 1, 0] * LU))
                    prof = h.copy()
            print("m %d %-26s time step x %.1f: %s; largest density step between two cells %.3f at x = %.0f nm (cell %d of %d)" % (m, nm, dtf, out or "runs through 20 periods", worst[0], worst[2], worst[1], c.n), flush=True)
