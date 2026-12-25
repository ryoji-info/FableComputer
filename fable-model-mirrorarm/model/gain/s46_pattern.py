# -*- coding: utf-8 -*-
"""Second sitting: why does a strong 2f pump not make the bit wave grow when the middle is passive?  Small linear model (no code shared with cell.py or half.py), growth from the eigenvalues of the one-pump-period matrix.
Half cell 0 < x < 1, wave speed 1 at rest, closed end at x = 1, bit wave: quarter wave of frequency f (k = w = pi/2 at zero detuning).
Given even flow at 2f, exact in the charge:  q_e = U s(x) cos(2wt),  h = 1 - (U/(2w)) s'(x) sin(2wt),  u = q_e / h, with three patterns
   closed : s = sin(pi x)       the standing 2f wave of a closed half cell (its own resonance);   middle: density of the ODD wave zero by symmetry, no even flow there
   head   : s = 1 - x           uniform swing, charge through the middle, middle keeps the head
   density: s = 1 - x           uniform swing, middle keeps the density (it pushes)
Odd wave:  eta_t + (u eta + h v)_x = 0,   v_t + (u v + eta)_x = - v / tau + visc v_xx.
By hand, first order in U, one wave only (written down before this run): gain per bit period at the best phase and detuning
   passive middle : | 3 k int U sin(2kx) dx - U0 | / c  =  2.356 U/c (closed), 0.5 U/c (head);     density kept: 3 | k int U sin(2kx) dx - U0 | / c = 1.5 U/c
usage: s46_pattern.py <n>"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 16
UU = [0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50]
FR = 0.6                                                                 # friction per bit period at zero detuning (0.588 at 0.85 ps and 1 THz)
xf, xc, dx = np.linspace(0, 1, n + 1)[:, None, None], ((np.arange(n) + 0.5) / n)[:, None, None], 1.0 / n
PAT = {"closed": (lambda x: np.sin(np.pi * x), lambda x: np.pi * np.cos(np.pi * x), 0.0, 3 * 0.5 * math.pi * 0.5),
       "head": (lambda x: 1 - x, lambda x: -np.ones_like(x), 1.0, 0.5),
       "density": (lambda x: 1 - x, lambda x: -np.ones_like(x), 0.0, 1.5)}


def growth(pat, U, de, visc):
    """growth per bit period and angle of the eigenvalue of the fastest growing odd wave with an angle near +-90 degrees per pump period (wave at f), arrays of rows"""
    s, ds, end, _ = PAT[pat]
    R, N = len(U), 2 * n
    U = np.asarray(U, float)[:, None]
    w = 0.5 * math.pi * (1 + np.asarray(de, float)[:, None])
    T2, nu, vi = math.pi / w, 2 * FR / 4.0, 2 * visc / (4.0 * (0.5 * math.pi) ** 2)
    um = float(U.max() / max(0.2, 1 - U.max() * math.pi / math.pi))
    steps = int(math.ceil(float(T2.max()) / min(0.6 * dx / (1.25 + um), 0.5 * dx * dx / max(vi, 1e-9))))
    dt = T2 / steps
    e, v = np.zeros((n, R, N)), np.zeros((n + 1, R, N))
    for k in range(n):
        e[k, :, k] = 1.0
        v[k, :, n + k] = 1.0

    def f(e, v, t):
        hf = 1 - U / (2 * w) * ds(xf) * np.sin(2 * w * t)
        hc = 1 - U / (2 * w) * ds(xc) * np.sin(2 * w * t)
        uf, uc = U * s(xf) * np.cos(2 * w * t) / hf, U * s(xc) * np.cos(2 * w * t) / hc
        F = np.zeros_like(v)
        F[1:-1] = uf[1:-1] * 0.5 * (e[1:] + e[:-1]) + hf[1:-1] * v[1:-1]
        F[0] = uf[0] * (-end * uf[0] * v[0]) + hf[0] * v[0]
        G = uc * 0.5 * (v[1:] + v[:-1]) + e
        dv = np.zeros_like(v)
        dv[1:-1] = -(G[1:] - G[:-1]) / dx - nu * v[1:-1] + vi * (v[2:] - 2 * v[1:-1] + v[:-2]) / dx ** 2
        dv[0] = -(G[0] - (1 - end) * uf[0] * v[0]) / (dx / 2) - nu * v[0] + vi * 2 * (v[1] - v[0]) / dx ** 2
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
    for visc in (0.0, 0.05, 0.1, 0.2, 0.3):
        for pat in PAT:
            g0 = float(growth(pat, [0.0], [0.0], visc)[0][0])
            line = []
            for U in UU:
                w1 = PAT[pat][3] * U / (2 * math.pi)                      # width of the resonance by hand
                det = np.linspace(-1.5 * w1 - 0.02 - 0.6 * U * U, 1.5 * w1 + 0.01 + 0.8 * U * U, 41)
                g, ph, st = growth(pat, [U] * len(det), det, visc)
                gain = g - g0 / (1 + det)
                k = int(np.argmax(np.where(np.isfinite(gain), gain, -99)))
                out.append(dict(pattern=pat, viscous_loss=visc, U=U, n=n, passive=g0, detuning=[float(x) for x in det], growth_per_period=[float(x) for x in g], phase_deg=[float(x) for x in ph], best_gain=float(gain[k]), best_detuning=float(det[k]), best_phase=float(ph[k]), hand=PAT[pat][3] * U))
                line.append("U %.2f: %+.3f (hand %.3f)" % (U, gain[k], PAT[pat][3] * U))
            print("viscous loss %.2f, %-7s no pump %+.3f | gain %s" % (visc, pat, g0, "  ".join(line)), flush=True)
    json.dump(out, open(os.path.join(HERE, "s46_pattern_n%d.json" % n), "w"), indent=0)
    print("%.0f s" % (time.time() - tic))
