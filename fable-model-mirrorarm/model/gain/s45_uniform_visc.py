# -*- coding: utf-8 -*-
"""Second sitting: the test of s41_uniform.py done properly.  s41 used steps of 5 percent in the detuning, but the resonance is only about s/4 wide, and 26 periods of iteration do not separate the growing from the decaying solution.
Here: the same small linear model (no code shared with cell.py or half.py), fine steps of the detuning, and the growth from the eigenvalues of the one-pump-period matrix (exact for the discrete model).
Half cell 0 < x < 1, wave speed 1, closed end at x = 1.  Density of the flow h(t) = 1 + s cos(2 w t) everywhere, flow u(x, t) = (h'/h)(1 - x), largest at the middle x = 0: U = pi s c to first order.
eta_t + (u eta + h v)_x = 0,   v_t + (u v + eta)_x = - v / tau.   Middle: head kept (u v + eta = 0) or density kept (eta = 0).  Viscosity as in the plan's cells (loss VLOSS per bit period of the wave f, nine times that of 3 f): without it (first runs, logs s44_uniform_fine_n16 and _n32) the pump carries the wave up into 3 f, 5 f, ..., and the ratio to the one-wave hand formula falls with a finer grid (0.75 on 16 cells, 0.67 on 32).
By hand (first-order perturbation theory, written down before this run): the gain per bit period at the best detuning is (pi/2) s = U/(2c) with the head kept and (3 pi/2) s = 3 U/(2c) with the density kept.
usage: s45_uniform_visc.py [n] [VLOSS]"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 32
S = [0.01, 0.02, 0.05, 0.10, 0.15, 0.20]
VLOSS = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2           # viscous loss of the wave per bit period
VI = 2 * VLOSS / (4.0 * (0.5 * math.pi) ** 2)
LOSS = 0.6                                                               # friction per bit period at zero detuning
xf, xc, dx = np.linspace(0, 1, n + 1)[:, None, None], ((np.arange(n) + 0.5) / n)[:, None, None], 1.0 / n


def growth(end, s, de):
    """growth per bit period (natural log), arrays of rows"""
    R, N = len(s), 2 * n
    end, s = np.asarray(end, float)[:, None], np.asarray(s, float)[:, None]
    w = 0.5 * math.pi * (1 + np.asarray(de, float)[:, None])
    T2, nu = math.pi / w, 2 * LOSS / 4.0                                 # pump period; 1/tau (bit period 4 at zero detuning)
    umax = float((2 * w * s / (1 - s)).max())
    steps = int(math.ceil(float(T2.max()) / (0.6 * dx / (1.25 + umax))))
    dt = T2 / steps
    e, v = np.zeros((n, R, N)), np.zeros((n + 1, R, N))
    for k in range(n):
        e[k, :, k] = 1.0
        v[k, :, n + k] = 1.0

    def f(e, v, t):
        h, r = 1 + s * np.cos(2 * w * t), -2 * w * s * np.sin(2 * w * t) / (1 + s * np.cos(2 * w * t))
        uf, uc = r * (1 - xf), r * (1 - xc)
        F = np.zeros_like(v)
        F[1:-1] = uf[1:-1] * 0.5 * (e[1:] + e[:-1]) + h * v[1:-1]
        F[0] = uf[0] * (-end * uf[0] * v[0]) + h * v[0]
        G = uc * 0.5 * (v[1:] + v[:-1]) + e
        dv = np.zeros_like(v)
        dv[1:-1] = -(G[1:] - G[:-1]) / dx - nu * v[1:-1]
        dv[0] = -(G[0] - (1 - end) * uf[0] * v[0]) / (dx / 2) - nu * v[0]
        dv[1:-1] += VI * (v[2:] - 2 * v[1:-1] + v[:-2]) / dx ** 2
        dv[0] += VI * 2 * (v[1] - v[0]) / dx ** 2
        return -(F[1:] - F[:-1]) / dx, dv

    for i in range(steps):
        t = i * dt
        a1, b1 = f(e, v, t)
        a2, b2 = f(e + 0.5 * dt * a1, v + 0.5 * dt * b1, t + 0.5 * dt)
        a3, b3 = f(e + 0.5 * dt * a2, v + 0.5 * dt * b2, t + 0.5 * dt)
        a4, b4 = f(e + dt * a3, v + dt * b3, t + dt)
        e, v = e + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4), v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
    M = np.concatenate([e, v[:-1]], 0).transpose(1, 0, 2)
    mu = np.linalg.eigvals(M)
    k = np.argmax(np.abs(mu), 1)
    mm = mu[np.arange(R), k]
    return 2 * np.log(np.abs(mm)), np.degrees(np.angle(mm)), steps


if __name__ == "__main__":
    tic, out = time.time(), []
    g0 = float(growth([1.0], [0.0], [0.0])[0][0])
    print("no swing: %.4f per bit period (friction %.2f and viscosity %.2f by hand)" % (g0, LOSS, VLOSS))
    for nm, end in (("head", 1.0), ("density", 0.0)):
        print("middle keeps the %s (%d cells)" % (nm, n), flush=True)
        for s in S:
            det = np.linspace(-0.8 * s, 0.8 * s + 3 * s * s, 41)
            if end == 0.0:
                det = np.linspace(-1.6 * s, 1.6 * s + 3 * s * s, 41)
            g, ph, st = growth([end] * len(det), [s] * len(det), det)
            gain = g - g0 / (1 + det)
            k = int(np.argmax(gain))
            hand = (0.5 if end else 1.5) * math.pi * s
            out.append(dict(end=nm, s=s, n=n, steps=st, detuning=[float(x) for x in det], growth_per_period=[float(x) for x in g], phase_deg=[float(x) for x in ph], best_gain=float(gain[k]), best_detuning=float(det[k]), hand=hand, flow_at_middle_over_c=math.pi * s))
            print("  swing %.2f (flow at the middle %.3f c): largest gain over the losses %.4f per period at detuning %+.4f | by hand %.4f | ratio %.3f" % (s, math.pi * s, gain[k], det[k], hand, gain[k] / hand), flush=True)
    json.dump(out, open(os.path.join(HERE, "s45_uniform_visc_n%d_v%.2f.json" % (n, VLOSS)), "w"), indent=0)
    print("%.0f s" % (time.time() - tic))
