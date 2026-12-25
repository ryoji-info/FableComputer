# -*- coding: utf-8 -*-
"""Case with a known answer.  Uniform K, no friction, no viscosity, no pump, walls at both ends.  Start: free even standing wave A2 cos(2kx) at rest plus a small odd wave, in both quadratures.
Theory (Riemann invariants, Burgers equation on the unfolded ring): the growing quadrature of the odd wave grows like exp(g t), g = (3/8) w1 A2 for small A2, w1 = k s, k = pi/2L.
Reverse case: a free odd wave A1 makes an even wave of (3/8) w1 A1^2 t.  Both are tested in cell.py in the mirror geometry."""
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
Ls = np.array(MAIN) / LU
L = Ls.sum()
K = float(K_of(1.0, stack_g((5, 5, 5))[0]))
f1 = math.sqrt(K) / (4 * L)                     # frequency of the free odd wave of the uniform cell
w1 = 2 * math.pi * f1
print("uniform cell: f1 %.6f (model units), %.4f of 1 THz" % (f1, f1 / F0))
A2s = [0.0, 0.01, 0.02, 0.04]
base = dict(stack=(5, 5, 0), len=MAIN, tau=1e9, nu0=0.0)

for m in (3, 6):
    # parametric growth of a small odd wave on a free even wave
    rows = [dict(base) for A in A2s for ph in (0, 1)]
    c = Run("mirror", rows, m, f0=f1)
    x = c.g.xc
    k = np.pi / (2 * L)
    for i, (A, ph) in enumerate([(A, ph) for A in A2s for ph in (0, 1)]):
        c.h[:, i] += torch.tensor(A * np.cos(2 * k * x[:, i]) + (1e-6 * np.sin(k * x[:, i]) if ph == 0 else 0.0))
        if ph == 1:
            xf = c.g.xf[:, i]
            c.q[:, i] += torch.tensor(1e-6 * math.sqrt(K) * np.cos(k * xf))
            c.q[0, i] = c.q[-1, i] = 0.0
    r = c.go(16)
    a = np.abs(r["odd"][1])
    for j, A in enumerate(A2s):
        tot = np.sqrt((a[:, 2 * j] ** 2 + a[:, 2 * j + 1] ** 2))
        g = np.polyfit(np.arange(4, 12), np.log(tot[4:12]), 1)[0] * f1
        print("m %d A2 %.2f: odd wave (both starts together) grows %+.5f per time unit, theory (3/8) w1 A2 = %.5f, ratio %s; even 2nd harmonic at the end wall, first and last period %.4f %.4f; series %s" % (
            m, A, g, 0.375 * w1 * A, "%.3f" % (g / (0.375 * w1 * A)) if A else "-", abs(r["even"][2][0, 2 * j]), abs(r["even"][2][-1, 2 * j]), " ".join("%.2e" % v for v in tot[::3])))
    # second harmonic made by a free odd wave
    A1s = [0.01, 0.02, 0.04]
    c = Run("mirror", [dict(base) for _ in A1s], m, f0=f1)
    for i, A in enumerate(A1s):
        c.h[:, i] += torch.tensor(A * np.sin(k * c.g.xc[:, i]))
    r = c.go(6)
    for i, A in enumerate(A1s):
        z = np.abs(r["even"][2][:, i])
        g = np.polyfit((np.arange(6) + 0.5) / f1, z, 1)[0]
        print("m %d A1 %.2f: even 2nd harmonic grows %.3e per time unit, theory (3/8) w1 A1^2 = %.3e, ratio %.3f" % (m, A, g, 0.375 * w1 * A * A, g / (0.375 * w1 * A * A)))
