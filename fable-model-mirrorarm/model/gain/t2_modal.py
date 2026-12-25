# -*- coding: utf-8 -*-
"""Independent check of cell.py for the pumped mirrored cell: a modal (cosine/sine collocation) solver of the same equations in the variables (h, u, P); no code shared with cell.py's rates.
Closed cell of length 2L with walls at both ends, uniform K (stack 5/5/0: the gap has the same K as the S stretches).
    h_t = -(h u)_x,   u_t = -(u^2/2 + K (h - 1) - D(x) sin(2 w0 t))_x + P_x/h - u/tau,   tee P_t = nu0 h u_x - P
Second version.  The first one had no filter and was unstable with the pump.  Now: N modes, the highest ones damped by exp(-36 (j/N)^16) per step, and the odd part scaled back after every period, as in
onset.grow.  Printed for two resolutions of the modal solver, against onset.grow on the same case: rate of the odd wave per period, its spread over the last 5 periods, largest speed, even 2-THz wave."""
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
w0, T0 = 2 * math.pi * F0, 1 / F0
Ls = np.array(MAIN) / LU
L = Ls.sum()
K = float(K_of(1.0, stack_g((5, 5, 5))[0]))
PS = [0.0, 0.01, 0.02, 0.05, 0.08, 0.13]


def modal(ps, N, npp, nper=18, size=1e-6, ramp=6.0):
    X = (np.arange(N) + 0.5) * 2 * L / N                      # 0 .. 2L, walls at both ends
    j = np.arange(N)
    kc, ks = j * np.pi / (2 * L), (j + 1) * np.pi / (2 * L)
    C, S = np.cos(np.outer(X, kc)), np.sin(np.outer(X, ks))
    iC, iS = np.linalg.inv(C), np.linalg.inv(S)
    dC, dS = -(np.sin(np.outer(X, kc)) * kc) @ iC, (np.cos(np.outer(X, ks)) * ks) @ iS
    FC, FS = (C * np.exp(-36 * (j / N) ** 16)) @ iC, (S * np.exp(-36 * ((j + 1) / N) ** 16)) @ iS
    x = X - L
    st = lambda y: 0.5 * (1 + np.tanh(y / WID))
    b0, b1 = Ls[0], Ls[0] + Ls[1]
    W = (st(x + b0) - st(x - b0)) - (st(x - b1) + st(-x - b1))
    D = K * W[:, None] * np.array(ps)[None]
    h = 1 + size * np.sin(np.pi * x / (2 * L))[:, None] * np.ones(len(ps))
    u, P = np.zeros_like(h), np.zeros_like(h)

    def f(h, u, P, t):
        E = 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * t / ramp))
        B = u * u / 2 + K * (h - 1) - D * (E * math.sin(2 * w0 * t))
        return -dS @ (h * u), -dC @ B + (dC @ P) / h - u / TAU, (NU0 * h * (dS @ u) - P) / TEE
    norm = lambda h, u: np.sqrt((K * (0.5 * (h - h[::-1])) ** 2 + (0.5 * (h * u + (h * u)[::-1])) ** 2).sum(0))
    dt, t = T0 / npp, 0.0
    logs, n0 = [], norm(h, u)
    ref = n0.copy()
    wall = np.cos(np.outer([0.0, 2 * L], kc)) @ iC
    for per in range(nper):
        um, z2 = np.zeros(len(ps)), np.zeros(len(ps), complex)
        for i in range(npp):
            um = np.maximum(um, np.abs(u).max(0))
            z2 += 2j * 0.5 * (wall @ h).sum(0) * np.exp(-2j * w0 * t) / npp
            a = f(h, u, P, t)
            b = f(h + dt / 2 * a[0], u + dt / 2 * a[1], P + dt / 2 * a[2], t + dt / 2)
            c = f(h + dt / 2 * b[0], u + dt / 2 * b[1], P + dt / 2 * b[2], t + dt / 2)
            d = f(h + dt * c[0], u + dt * c[1], P + dt * c[2], t + dt)
            h, u, P = [FF @ (y + dt / 6 * (a[k] + 2 * b[k] + 2 * c[k] + d[k])) for k, (y, FF) in enumerate(((h, FC), (u, FS), (P, FC)))]
            t += dt
        n1 = norm(h, u)
        logs.append(np.log(n1 / n0))
        s = ref / n1
        n0 = ref
        h = 0.5 * (h + h[::-1]) + s * 0.5 * (h - h[::-1])
        u = 0.5 * (u - u[::-1]) + s * 0.5 * (u + u[::-1])
        P = 0.5 * (P + P[::-1]) + s * 0.5 * (P - P[::-1])
    G = np.array(logs)[-5:]
    return G.mean(0), np.ptp(G, axis=0), um, np.abs(z2)


if __name__ == "__main__":
    rows = [dict(stack=(5, 5, 0), len=MAIN, form="V", dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")]) for p in PS]
    res = {"cell.py 126 cells": grow(rows, 3), "cell.py 252 cells": grow(rows, 6)}
    A = {"modal 64": modal(PS, 64, 900), "modal 96": modal(PS, 96, 1400)}
    out = []
    for i, p in enumerate(PS):
        print("p %.2f" % p)
        for k, r in res.items():
            print("   %-18s rate %+.4f (spread %.4f), speed %.4f, even 2 THz at the ends, minus the gates' own %.4f, lock %.2f" % (k, r[i]["rate"], r[i]["spread"], r[i]["u"], r[i]["E2"], r[i]["lock"]))
        for k, (g, s, um, z2) in A.items():
            print("   %-18s rate %+.4f (spread %.4f), speed %.4f, even 2 THz at the ends %.4f" % (k, g[i], s[i], um[i], z2[i]))
        out.append(dict(p=p, cell=[r[i] for r in res.values()], modal=[dict(rate=float(g[i]), spread=float(s[i]), u=float(um[i]), E2=float(z2[i])) for g, s, um, z2 in A.values()]))
    json.dump(out, open(os.path.join(HERE, "t2_modal.json"), "w"), indent=1)
