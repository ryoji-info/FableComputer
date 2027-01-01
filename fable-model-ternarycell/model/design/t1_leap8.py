# -*- coding: utf-8 -*-
"""t1_leap8.py (lane design, Part VIII round 1): does leap8.py give Part VII's leap.py to the digit (g = 1, kind P), with and without noise; is an arm of kind N minus the arm of kind P; is g = -1 on P the same as N; how long does a step take."""
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
import leap8 as l8
from leap8 import H, L, row, run8
import leap                                                                       # Part VII's program, copy in p7\

ps = 0.85
lam = np.array([[1, 1, 0], [0, 0, 1]], float)
for scale, dt_ in ((0.0, torch.float64), (1.0, torch.float32)):
    A = dict(l8.A85S, A=l8.CLK[ps], tau=l8.TAUS[ps])
    a = leap.runl([A, A], lam, N=100, theta=l8.theta_of(scale) if scale else 0.0, seed=5, dtype=dt_)
    lv = [np.array([H if q else L for q in lam[i]]) for i in range(2)]
    b = run8([row(ps, lv[i], [1, 1, 1], scale=scale) for i in range(2)], seed=5, dtype=dt_)
    print("noise scale %g: largest |leap8 - leap| of y %.3e (|y| up to %.3f); speed %.4f %.4f, density %.4f %.4f; %d steps per period; %.1f and %.1f s" % (
        scale, np.abs(a["y"] - b["y"]).max(), np.abs(a["y"]).max(), a["umax"].max(), b["umax"].max(), a["hmin"].min(), b["hmin"].min(), b["npp"], a["seconds"], b["seconds"]), flush=True)
g = [1.0, -1.0, 0.0, 0.5]
for ps in (0.85, 0.40):
    r = run8([row(ps, H, g, "P"), row(ps, H, g, "N"), row(ps, H, [-x for x in g], "P"), row(ps, L, g, "P"), row(ps, L, g, "N")], dtype=torch.float64)
    y = r["y"][:, :, 1]
    step = abs(y[0, 0] - y[3, 0])
    print("%.2f ps: |y_N + y_P| / step at H %.2e, at L %.2e; g reversed on P against N %.2e; |y| at g = 0 / step %.2e %.2e; step in slot 0 %.5f; y_PH %s y_PL %s" % (
        ps, np.abs(y[0] + y[1]).max() / step, np.abs(y[3] + y[4]).max() / step, np.abs(y[2] - y[1]).max() / step, abs(y[0, 2]) / step, abs(y[3, 2]) / step, step, np.round(y[0], 5), np.round(y[3], 5)), flush=True)
for B, nt in ((32, 1), (96, 1), (32, 3), (96, 3), (192, 3)):
    torch.set_num_threads(nt)
    rows = [row(0.85, H if i % 2 else L, [1.0], scale=1.0) for i in range(B)]
    r = run8(rows, reads=((8.0, 1),), seed=1)
    print("%d rows, %d threads: %.2f ms per step, %.2f us per row and step" % (B, nt, 1e3 * r["seconds"] / r["steps"], 1e6 * r["seconds"] / r["steps"] / B), flush=True)
