# -*- coding: utf-8 -*-
"""Test of the thermal noise in time (random forces at the places of loss) against the linear values of lin.py, at rest (lane C).
Read: phasor over one carrier period of the terminal potential over m K, times |1/(1 + nu^ s/K)| at the carrier, which turns it into the density at the wall that belongs to the wave (exact at the carrier only).
usage: t1_noise.py <cells> <rows> <slots>"""
import json
import os
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa

N, B, S = [int(v) for v in sys.argv[1:4]]
W = 1.0
s = 1j * W0
cf = abs(1 / (1 + NU0 * s / (1 + s * TEE) / MK1))
out = []
for name, geom, r, kw in (("quarter R 0", "quarter", dict(A=0.0, R=0.0), dict(R=0.0)), ("quarter R 57.2", "quarter", dict(A=0.0, R=57.2), dict(R=57.2)), ("quarter R 150", "quarter", dict(A=0.0, R=150.0), dict(R=150.0)),
                          ("mirror none", "mirror", dict(A=0.0), {}), ("mirror c50", "mirror", dict(A=0.0, gc=0.1650, lc=50.0), dict(gc=0.1650, lc=50.0)), ("mirror c220", "mirror", dict(A=0.0, gc=0.7258, lc=220.0), dict(gc=0.7258, lc=220.0)),
                          ("mirror c220 bit 0", "mirror", dict(A=0.0, gc=0.7258, lc=220.0, Si=-0.2), dict(gc=0.7258, lc=220.0, sig_i=-0.2)), ("mirror c220 bit 1", "mirror", dict(A=0.0, gc=0.7258, lc=220.0, Si=0.4), dict(gc=0.7258, lc=220.0, sig_i=0.4))):
    wide = 25.0                                                          # run as a wide cell, so that the answer is linear; scaled back
    o = run([dict(r) for _ in range(B)], N=N, geom=geom, nslot=S, theta=THETA1 / wide, seed=20261223 + len(out), reads=(30.864, 34.864, 38.864, 42.864, 46.864, 50.864, 54.864))
    z, zw = o["Zt"].reshape(B, -1) * cf * np.sqrt(wide), o["Z"].reshape(B, -1) * np.sqrt(wide)
    v = (np.abs(z) ** 2).mean(1) / 2                                     # per row
    rms, err = np.sqrt(v.mean()), v.std(ddof=1) / np.sqrt(B) / (2 * np.sqrt(v.mean()))
    kw = dict(kw)
    R = kw.pop("R", 0.0)
    ref = lin.sigma(geom, R=R, **kw)
    out.append(dict(case=name, time=rms, error=err, linear=ref, ratio=rms / ref, wall_density=float(np.sqrt((np.abs(zw) ** 2).mean() / 2)), reads=int(z.size), cells=N))
    print("%-20s in time %.6f +- %.6f, linear %.6f, ratio %.3f +- %.3f; density of the last half cell read as it stands %.6f; %d reads, %.0f s" % (name, rms, err, ref, rms / ref, err / ref, out[-1]["wall_density"], z.size, o["seconds"]), flush=True)
json.dump(out, open(__file__.replace(".py", "_%d.json" % N), "w"), indent=1)
