# -*- coding: utf-8 -*-
"""Check: power balance of the third program in a driven steady state without drift, over one carrier period.

Exact balance of the model's equations (multiply the momentum equation by m u and integrate; phi = m K (h - h_ref), P the viscous stress, q(L) = 0):
    clock  =  friction  +  viscous loss  +  contact  +  rest
      clock      - < integral phi d(h_ref)/dt dx >
      friction     < integral m u q / tau dx >
      viscous loss < integral m P du/dx dx >
      contact      Zs < q(0)^2 >
      rest       = step stress       < integral P u dm/dx dx >                  (the model writes the viscous force as dP/dx; where m varies it is not a pure loss)
                 + stress at x = 0   < m u P >(0)                               (while fluid flows out the stress there is that of the inside)
                 - carried in        < m q u^2 / 2 >(0)                         (kinetic energy that the flow carries through the end; third order)
                 - carried over the step < integral (dm/dx) q u^2 / 2 dx >
                 + pressure held         - < [phi(0) + Zs q(0)] q(0) >          (pressure form only: while fluid flows out the contact holds the pressure, not the density alone)
At a small clock and level 0 the rest is zero but for the stress at x = 0 in the density form.
usage: third_power.py [cells ...]"""
import json
import math
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

out = []
for N in [int(a) for a in sys.argv[1:]] or [100, 200]:
    rows = [dict(J=0.0, A=a, sig=s, R=r, form=f) for a, f in ((0.002, "density"), (0.002, "pressure"), (0.140, "density"), (0.140, "pressure")) for s in (0.0, -0.20, 0.40) for r in (0.0, 57.2, 200.0)]
    rows += [dict(J=0.0, A=0.400, sig=s, R=r, form="density") for s in (-0.20, 0.40) for r in (57.2, 200.0)]
    dx = T3.L / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N + 1) * dx
    sg = np.array([[r["sig"]] for r in rows])
    hs = lambda x: 1 + sg * 0.5 * (1 - np.tanh((x[None] - T3.B0) / T3.W))
    dhs = lambda x: -sg * 0.5 / T3.W / np.cosh((x[None] - T3.B0) / T3.W) ** 2
    T = lambda a: torch.tensor(a, dtype=torch.float64)
    mc, mf = T(np.sqrt(hs(xc))), T(np.sqrt(hs(xf)))
    mxc, mxf = T(dhs(xc) / (2 * np.sqrt(hs(xc)))), T(dhs(xf) / (2 * np.sqrt(hs(xf))))
    mK = T(np.sqrt(hs(xc)) * T3.stiffness(xc[None], hs(xc)))
    hc = T(hs(xc))
    A = T(np.array([[r["A"]] for r in rows]))
    Zs = T(np.array([r["R"] for r in rows]) / T3.ZU)
    wf = torch.full((N + 1,), dx, dtype=torch.float64)
    wf[0] = wf[-1] = dx / 2
    LEN = 100.0
    npp = int(math.ceil(T3.T0 / (0.75 * dx / 1.1)))
    dt = T3.T0 / npp
    k0 = int(round(T3.SETTLE / dt))
    k1 = int(round((k0 * dt + LEN) / dt))
    acc, n = torch.zeros(len(rows), 9, dtype=torch.float64), [0]
    mK0 = mf[:, 0] * T(T3.stiffness(xf[None, :1], hs(xf)[:, :1]))[:, 0]
    hf0 = T(hs(xf))[:, 0]

    def see(t, h, q, P, r):
        k = int(round(t / dt))
        if not (k1 - npp <= k < k1):
            return
        _, _, _, u, H, h0, P0, s = r
        sd = A * T3.W0 * math.cos(T3.W0 * t)
        phi = mK * (h - hc - s)
        uc = 0.5 * (u[:, 1:] + u[:, :-1])
        ux = (u[:, 1:] - u[:, :-1]) / dx
        q0, u0 = q[:, 0], u[:, 0]
        acc.add_(torch.stack([-(phi * sd).sum(1) * dx, (mf * u * q * wf).sum(1) / T3.TAU, (mc * P * ux).sum(1) * dx, Zs * q0 ** 2, (mxc * P * uc).sum(1) * dx, mf[:, 0] * u0 * P0[:, 0],
                              -0.5 * mf[:, 0] * q0 * u0 ** 2, -0.5 * (mxf * q * u * u * wf).sum(1), -(mK0 * (h0[:, 0] - hf0 - s[:, 0]) + Zs * q0) * q0], 1))
        n[0] += 1
    r = T3.run(rows, N, cw=LEN, dt_factor=0.75, pause=("held_D_400_published.json",), every=1, observer=see)
    a = (acc / n[0]).numpy()
    print("%d cells, %d looks in the last period, %.0f s" % (N, n[0], r["seconds"]))
    for i, w in enumerate(rows):
        v = a[i]
        left = v[0] - v[1:].sum()
        three = (v[0] - v[1:4].sum()) / v[0]
        out.append(dict(w, cells=N, clock=v[0], friction=v[1], viscous=v[2], contact=v[3], step_stress=v[4], stress_at_source=v[5], carried_in=v[6], carried_over_step=v[7], pressure_held=v[8], left_over=left / v[0], without_rest=three))
        print("   clock %.3f %-8s level %+.1f R %5.1f: shares of the clock's power (%.3e): friction %.4f viscous %.4f contact %.4f | step stress %+.4f, stress at x = 0 %+.4f, carried in %+.4f, over the step %+.4f, pressure held %+.4f | left over %+.1e; without the rest %+.4f"
              % (w["A"], w["form"], w["sig"], w["R"], v[0], *(v[1:] / v[0]), left / v[0], three), flush=True)
    json.dump(out, open(os.path.join(HERE, "third_power.json"), "w"), indent=1, default=float)
