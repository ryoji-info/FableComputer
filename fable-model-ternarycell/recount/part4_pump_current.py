# From the second fact checker of the paper's text (27 December 2026), its program p4_pumpread.py.  Changed for the package: Part IV's modules are those of model/pump/p4pkg (copies of Part IV's released programs); one variant of the reading is left out.
# -*- coding: utf-8 -*-
"""part4_pump_current.py -- does Part IV's pair give 0.006 mW back to its pump (Part IV, Section 6.3) or take 0.022 mW from it (the paper's Appendix B.5)?  Part IV's released integrator, Part IV's own run (r1_pair: 0.94 V, 25 %, pump phase
pi, seed 0.05 mA for 6 model ps, twelve phases, step 0.0025), the current of the supply read (a) as Part IV reads it, from 109 to 120 ps, (b) over whole numbers of pump periods, (c) by least squares with a constant and 12 harmonics.

    python recount/part4_pump_current.py          needs numpy; about 10 s

The lane's own form of the same reading is model/pump/t_pumpread.py.
"""
import math
import os
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model", "pump", "p4pkg"))
import cellbase as cb                                                  # noqa: E402
import fdtd3 as fd                                                     # noqa: E402
import rtdiv as rt                                                     # noqa: E402

t_start = time.time()
FD, dt = 1.076, 0.0025
w, w2 = fd.W0 * FD, 2 * fd.W0 * FD
cases = [(0.94, 0.25), (0.88, 0.25), (0.88, 0.30), (0.91, 0.25), (0.94, 0.0)]
NP = 12
B = NP * len(cases)
fab = fd.PairFabric(B, 1, N=4, dt=dt, iv=rt.variant(*cb.IV), **cb.CELL_F)
half = np.array([1.0, -1.0]).reshape(1, 1, 2)
V = np.repeat([c[0] for c in cases], NP).reshape(B, 1)
pmp = np.repeat([c[1] for c in cases], NP).reshape(B, 1)
ph0 = np.tile(np.arange(NP) * 2 * math.pi / NP, len(cases)).reshape(B, 1, 1)
nst, n0 = int(120.0 / dt), int(109.0 / dt)
T, I = [], []
for i in range(nst):
    t = (i + 1) * dt
    ramp = 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0)))
    v = V * ramp * (1.0 + pmp * math.cos(w2 * t + math.pi))
    fab.step(v, 0.05 * half * np.cos(w * t + ph0) * (1.0 if t < 6.0 else 0.0))
    if i >= n0:
        T.append(t)
        I.append(np.asarray(fab.supply_current(v))[:, 0].copy())
T, I = np.array(T), np.array(I)
PP = 2 * math.pi / w2
print("Part IV's window: %.3f ps = %.2f periods of the pump" % (len(T) * dt, len(T) * dt / PP))
phasor = lambda m, x: 2 * (x[:m] * np.exp(-1j * w2 * T[:m])[:, None]).mean(0)
for a, (v0, p) in enumerate(cases):
    x = I[:, a * NP:(a + 1) * NP]
    Vp = v0 * p * np.exp(1j * math.pi)
    P = lambda z: 0.5 * np.real(Vp * np.conj(z))
    z = phasor(len(T), x)
    o = np.array([P(phasor(int(round(n * PP / dt)), x)).mean() for n in range(10, 24)])
    X = np.stack([np.ones_like(T)] + [f(k * w * T) for k in range(1, 13) for f in (np.cos, np.sin)], 1)
    c = np.linalg.lstsq(X, x, rcond=None)[0]
    print("supply %.2f V, pump %2.0f %%: power from the pump into the pair: (a) %+.4f mW; (b) %+.4f to %+.4f mW; (c) %+.4f mW" % (v0, 100 * p, P(z).mean(), o.min(), o.max(), P(c[3] - 1j * c[4]).mean()))
print("%.0f s" % (time.time() - t_start))
