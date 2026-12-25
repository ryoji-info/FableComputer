# -*- coding: utf-8 -*-
"""Threshold of the drift at level 0 from the matrix of two steps about the uniform flow (extra to test T3, no fit; see modes3.py).  Quarter cell, ideal source end, density kept.  Written 24 December 2026.  Processor only.  writes threshold3.json"""
import json
import math
import os
import time

import numpy as np

import cell3 as M
import sim3


def rate(cell, J, law, npp, eps=1e-7):
    """largest rate per ps of a wave with a frequency between 0.3 and 2.5 THz about the uniform flow J"""
    n = 3 * cell.NN; job = M.Job(cell, [dict(J=J)] * (2 * n), law, nslots=1, npp=npp, dec=1, env="steady", reads=[10.0], tend=20.0); s = job.start(); k = np.arange(n)
    s[k, k // cell.NN, k % cell.NN] += eps; s[n + k, k // cell.NN, k % cell.NN] -= eps; e = sim3.Sim(job, s); e.go(2); r = np.stack([e.h, e.w, e.P], 1).reshape(2 * n, n)
    l = np.linalg.eigvals(((r[:n] - r[n:]) / (2 * eps)).T); z = np.log(l[np.abs(l) > 1e-12].astype(complex)) / (2 * job.dt); f = z.imag / 2 / math.pi / M.F0; z = z[(f > 0.3) & (f < 2.5)]; i = np.argmax(z.real)
    return float(z[i].real / M.PS), float(z[i].imag / 2 / math.pi / M.F0)


out = []; t = time.time()
for law, a, b, ref in (("M", 0.115, 0.123, 0.11899), ("G", 0.200, 0.212, 0.2060)):
    for edge in (10.0, 0.0):
        for f in (1, 2):
            c = M.Cell("quarter", N=99 * f, edge=edge); x, y = a, b; rx, ry = rate(c, x, law, 400 * f)[0], rate(c, y, law, 400 * f)[0]
            for _ in range(4):
                x, rx, y = y, ry, y - ry * (y - x) / (ry - rx); ry, th = rate(c, y, law, 400 * f)
                if abs(ry) < 1e-7:
                    break
            out.append(dict(law=law, k_edge_nm=edge, cells=c.N, threshold=y, THz=th, rate_left=ry, reference=ref, rate_without_drift=rate(c, 1e-6, law, 400 * f)[0])); print(json.dumps(out[-1]), flush=True)
json.dump(out, open(os.path.join(M.HERE, "threshold3.json"), "w"), indent=1); print("%.0f s" % (time.time() - t))
