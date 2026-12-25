# -*- coding: utf-8 -*-
"""Which fit of a free wave gives the rate that the matrix of the scheme has (modes3.py)?  Extra to test T6.  Written 24 December 2026.  Processor only."""
import json
import math
import os

import numpy as np

import cell3 as M
import sim3
from tests3_fit import pencil

C = dict(gc=0.7258, lc=220.0); cases = (("no contact", {}), ("c220, kappa 0", dict(C)), ("c220, kappa 0.45", dict(C, kappa=0.45)), ("c220, kappa 1", dict(C, kappa=1.0)))
f = os.path.join(M.HERE, "modes3.json"); ref = {e["contact"]: e["scheme"] for e in json.load(open(f))} if os.path.exists(f) else {}
for fac in (1, 2):
    c = M.Cell("mirror", N=198 * fac); job = M.Job(c, [dict(k) for _, k in cases], "M", nslots=1, npp=400 * fac, dec=4 * fac, env="steady", reads=[10.0], tend=45.0); s = job.start(); s[:, 0] += 1e-5 * np.sin(math.pi / 2 * c.x / c.L)
    r = sim3.run(job, state=s, keep=True); t = np.concatenate([x[0] for x in r["rec"]]); y = np.concatenate([(x[1][:, :, 2] - x[1][:, :, 3]) / 2 for x in r["rec"]])
    np.savez(os.path.join(M.HERE, "fit_check_%d.npz" % c.N), t=t, y=y)
    for t0 in (4.0, 14.0, 24.0):
        for step in (10, 25):
            use = (t > t0) & (t < 44)
            for keep in (2, 4, 6, 8, 12, 16):
                print("%d cells, t > %g, every %d records, %2d powers:" % (c.N, t0, step, keep), "  ".join("%.4f" % (pencil(t[use][::step], y[use, k][::step], keep)[0][0] / M.PS) for k in range(4)), flush=True)
    w = np.exp(-1j * M.W0 * t)                                         # phasor over one carrier period, every period, slope of the log of its size
    n = int(round(M.TC / (t[1] - t[0]))); z = np.array([(y[i:i + n] * w[i:i + n, None]).mean(0) for i in range(0, len(t) - n, n)]); tt = t[0:len(t) - n:n]
    for t0 in (4.0, 14.0, 24.0):
        u = tt > t0; print("%d cells, slope of the log of the phasor, t > %g:" % (c.N, t0), "  ".join("%.4f" % (np.polyfit(tt[u], np.log(np.abs(z[u, k])), 1)[0] / M.PS) for k in range(4)))
print("matrix of the scheme:", {k: v for k, v in ref.items()})
