# -*- coding: utf-8 -*-
"""t_noise_rest.py: test of the thermal noise in kin8 at rest (353 K, clock off): the variance of the density's cosine waves against thermodynamics (equipartition), which knows nothing of the collision terms.
Energy of a density swing a cos(m pi (x + L) / 2L) in the model's field and gas: 1/2 n0 W L E_F (dmu/dn + G/2) a^2, so <a^2> = kT / (n0 W L E_F (dmu/dn + G/2)), times the smoothing exp(-(k sigma)^2) of the random numbers (15 nm; for the longest waves about 1).
Uniform sheet (levels 0, 0) with S stretches and gaps (G differs a little along the arm: mean over cos^2).  With the side contact and without it.
usage: python t_noise_rest.py [T_end ps] [rows]"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
T_end = float(sys.argv[1]) if len(sys.argv) > 1 else 9.0
B = int(sys.argv[2]) if len(sys.argv) > 2 else 8
out = []
for tau, grid in ((0.85, dict(dt=0.005, dp=1 / 3, dx=7.3)), (0.40, dict(dt=0.005, dp=1 / 3, dx=7.3))):
    a = k8.Arm8([dict(lam=(0.0, 0.0), A=0.0) for _ in range(B)], tau=tau, noise=1.0, seed=11, **grid)
    a.env, a.om = (lambda t: np.zeros(B)), 2 * math.pi
    n0WL = 1e16 * a.W * 1e-9 * a.L * 1e-9
    mu = lambda n: float(k8.Gas.mu(np.array([n]), a.th0)[0])
    mup = (mu(1.01) - mu(0.99)) / 0.02
    ph = np.array([np.cos(m * math.pi * (a.x + a.L) / (2 * a.L)) for m in range(1, 7)])
    k = np.arange(1, 7) * math.pi / (2 * a.L)
    Gm = (ph ** 2 * a.G).sum(1) / (ph ** 2).sum(1)
    th = a.th0 / (n0WL * (mup + Gm / 2 * np.exp(-(k / 0.2) ** 2))) * np.exp(-(k * 15.0) ** 2)
    ns, burn = int(round(T_end / a.dt)), int(round(3.0 / a.dt))
    fl = a.fly(a.f, a.ph2)
    acc, cnt, e_, p_ = np.zeros((B, 6)), 0, [], []
    t0 = time.time()
    zs = []
    for s in range(ns):
        tm = (s + 0.5) * a.dt
        n = a.dens(fl)
        fl = a.push(fl, a.force(n, tm) * a.dt / 2)
        fl, q = a.collide(fl, tm, a.dt)
        n2 = a.dens(fl)
        fl = a.push(fl, a.force(n2, tm) * a.dt / 2)
        fl = a.fly(fl, a.ph1)
        if s >= burn and s % 10 == 0:
            z = ((n - a.neq) @ ph.T) * a.dx / a.L                              # amplitudes of the waves
            acc += z * z
            cnt += 1
            zs.append(z)
            e_.append(q["T"].mean() * k8.EF / k8.KB)
    zs = np.array(zs)                                                          # [time, row, wave]
    # chance error from the spread between rows and halves of the time
    blocks = np.concatenate([(v ** 2).mean(0) for v in np.array_split(zs, 3)], 0)   # 3 B values per wave
    v, se = blocks.mean(0), blocks.std(0, ddof=1) / math.sqrt(len(blocks))
    print("friction %.2f ps, N %d, dt %.4f, %d rows, %.1f ps counted, %.0f s: mean temperature of the electrons %.1f K (lattice 353)" % (tau, a.N, a.dt, B, T_end - 3.0, time.time() - t0, np.mean(e_)))
    for m in range(6):
        print("   wave %d: rms %.5f, thermodynamics %.5f ; ratio of the variances %.3f +- %.3f" % (m + 1, math.sqrt(v[m]), math.sqrt(th[m]), v[m] / th[m], se[m] / th[m]))
    out.append(dict(tau=tau, ratio=(v / th).tolist(), error=(se / th).tolist(), rms=np.sqrt(v).tolist(), theory_rms=np.sqrt(th).tolist(), T_mean=float(np.mean(e_))))
json.dump(out, open(os.path.join(HERE, "t_noise_rest.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
