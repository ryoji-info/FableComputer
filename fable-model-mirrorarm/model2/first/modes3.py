# -*- coding: utf-8 -*-
"""Free waves of the scheme itself (extra to test T6): the matrix of two steps about the state at rest is taken from sim3.py by small changes of every number of the state, and its eigenvalues give the rate and the
frequency of every free wave of the discrete cell, without a fit.  Against lin3.py (another discretisation of the same equations) on finer and finer grids.  Written 24 December 2026.  Processor only.  writes modes3.json"""
import json
import math
import os
import time

import numpy as np

import cell3 as M
import sim3
from lin3 import Lin


def two_steps(cell, row, law, npp, eps=1e-6):
    n = 3 * cell.NN; job = M.Job(cell, [dict(row, bits=None)] * (2 * n), law, nslots=1, npp=npp, dec=1, env="steady", reads=[10.0], tend=20.0); s = job.start(); k = np.arange(n)
    s[k, k // cell.NN, k % cell.NN] += eps; s[n + k, k // cell.NN, k % cell.NN] -= eps
    e = sim3.Sim(job, s); e.go(2); r = np.stack([e.h, e.w, e.P], 1).reshape(2 * n, n)
    return ((r[:n] - r[n:]) / (2 * eps)).T, 2 * job.dt


def odd_wave(A, T, cell):
    """least damped odd free wave with a frequency between 0.3 and 2.5 THz: (rate per ps, THz)"""
    l, v = np.linalg.eig(A); s = np.log(l.astype(complex)) / T; out = []
    for i in np.argsort(-s.real):
        f = s[i].imag / (2 * math.pi) / M.F0
        if 0.3 < f < 2.5:
            h = v[:cell.NN, i]
            if np.abs(h + h[::-1]).max() < 1e-3 * np.abs(h).max():
                out.append((float(s[i].real / M.PS), float(f)))
    return out[0]


if __name__ == "__main__":
    out = []; C = dict(gc=0.7258, lc=220.0); t = time.time()
    for name, k in (("no contact", {}), ("c220, kappa 0", dict(C)), ("c220, kappa 0.45", dict(C, kappa=0.45)), ("c220, kappa 1", dict(C, kappa=1.0))):
        e = dict(contact=name, law="M", k_edge_nm=10, scheme={}, linear_program={})
        for f in (1, 2):
            c = M.Cell("mirror", N=198 * f); e["scheme"]["%d cells, %d steps" % (c.N, 400 * f)] = odd_wave(*two_steps(c, k, "M", 400 * f), c)
        e["scheme"]["198 cells, 800 steps"] = odd_wave(*two_steps(M.Cell("mirror", N=198), k, "M", 800), M.Cell("mirror", N=198))
        for n in (198, 396, 792):
            e["linear_program"]["%d cells" % n] = [x for x in Lin(M.Cell("mirror"), n, **k).modes(3) if x[2] == "odd"][0][:2]
        out.append(e); print(json.dumps(e), flush=True)
    json.dump(out, open(os.path.join(M.HERE, "modes3.json"), "w"), indent=1); print("%.0f s" % (time.time() - t))
