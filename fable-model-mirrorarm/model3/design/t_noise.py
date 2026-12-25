# -*- coding: utf-8 -*-
"""t_noise.py (lane C, round 3): strength of the thermal noise in leap.py as it is used for D3 (100 cells per half, 32 bit, noise drawn every 4th step): arms at rest without a clock, both bits held, both friction times, scale 1; the noise of the read against the linear value on the same grid (lin3.py).
usage: t_noise.py <rows per bit and friction time> <slots> <seed>"""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import A85, TAUS, theta_of, WID0
from leap import runl
from lin3 import sigma_1um
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
m, S, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
ds, lam, nm = [], [], []
for ps in (0.85, 0.40):
    for b in (0, 1):
        for r in range(m):
            ds.append(dict(A85, A=0.0, tau=TAUS[ps]))
            lam.append([b] * S)
            nm.append((ps, b))
o = runl(ds, lam, N=100, theta=theta_of(1.0), seed=seed, hold=4, every=4)
nm = np.array(nm)
tot = []
for ps in (0.85, 0.40):
    for b in (0, 1):
        q = (np.abs(nm[:, 0] - ps) < 1e-9) & (nm[:, 1] == b)
        for j, r in enumerate((38.864, 42.864, 46.864)):
            y = o["y"][q][:, 1:, j]
            s = math.sqrt((np.abs(y) ** 2).mean() / 2)
            l1, l4 = [sigma_1um(A85, b, ps, N_) / math.sqrt(WID0) for N_ in (100, 400)]
            tot.append(s / l1)
            print("%.2f ps bit %d read end %.3f: %d reads, rms per quadrature %.6f, linear on this grid %.6f (400 cells %.6f), ratio %.4f (chance of one ratio %.3f)" % (ps, b, r, y.size, s, l1, l4, s / l1, 1 / math.sqrt(4 * y.size)))
print("mean ratio %.4f; %.0f s, done %s" % (np.mean(tot), o["seconds"], time.strftime("%H:%M:%S")))
