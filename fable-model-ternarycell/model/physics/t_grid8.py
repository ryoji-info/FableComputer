# -*- coding: utf-8 -*-
"""t_grid8.py: kin8 on coarser grids (for the runs with noise) against the standard grid: the two levels, strips held, read end 10.60 ps, 2.5 ps of cooling."""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
REF = {0.85: (0.5031, 140.9, 0.4727, 71.6, 0.5556), 0.40: (0.5245, 148.2, 0.5311, 106.6, 0.3747)}
for kw in (dict(dt=0.01, dp=1 / 3, dx=7.3), dict(dt=0.01, dp=0.25, dx=4.9), dict(dt=0.005, dp=1 / 3, dx=7.3), dict(dt=0.005, dp=0.25, dx=4.9)):
    for tau in (0.85, 0.40):
        a = k8.Arm8([dict(lam=l, A=k8.NOMS[tau]) for l in (0.0, 1.0)], tau=tau, **kw)
        o = a.go(k8.bursts(np.ones((2, 1))), 10.6, reads=[10.6, 9.6, 8.6])
        S = o["S"][:, 0]
        r = REF[tau]
        print("%s N %d, %d x %d momenta, tau %.2f: bit 0 %.4f at %.1f, bit 1 %.4f at %.1f, step %.4f at %.1f ; standard %.4f %.1f %.4f %.1f %.4f ; T %.0f %.0f K ; %.1f %.1f uW ; %.1f s, %.2f ms per row and step" % (
            kw, a.N, a.npx, a.npy, tau, abs(S[0]), k8.deg(S[0]), abs(S[1]), k8.deg(S[1]), abs(S[1] - S[0]), k8.deg(S[1] - S[0]), *r, *o["T"][:, 0], *(o["P"][:, 0] * 1e6), o["seconds"], 1e3 * o["seconds"] / o["steps"] / 2), flush=True)
