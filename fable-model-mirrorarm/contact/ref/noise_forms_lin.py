# -*- coding: utf-8 -*-
"""The third program's scheme at rest, linear, with random forces in the fluid: what does the treatment of the stress at the source wall do to the noise?  (reference subagent, 23 December 2026)
P0 = alpha (1.5 P1 - 0.5 P2) at x = 0:  alpha = 0 is the plan's rule while fluid flows in, and also the pressure form in both directions;  alpha = 1 is the plan's rule while fluid flows out.
Printed: slowest decay rate, energy per degree of freedom over its equilibrium value, noise of V/K at the drain (rms per quadrature of the phasor over one period), on 50, 100, 200 cells."""
import json, os, sys
import numpy as np
import scipy.linalg as sl
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3
th = json.load(open(os.path.join(HERE, "noise_ref.json")))["theta_1um"]
W0, T0, TAU, NU0, TEE, L = T3.W0, T3.T0, T3.TAU, T3.NU0, T3.TEE, T3.L
f = np.concatenate([np.linspace(0.002, 3, 1500), np.geomspace(3, 60, 500)[1:]])
w = np.sinc(f - 1) ** 2 + np.sinc(f + 1) ** 2
out = []
for R in (0.0, 57.2):
    for s in (-0.20, 0.40):
        for al in (0.0, 1.0):
            for N in (50, 100, 200):
                dx = L / N
                xc, xf = (np.arange(N) + .5) * dx, np.arange(N) * dx
                rest = lambda x: 1 + s * .5 * (1 - np.tanh((x - T3.B0) / T3.W))
                hc, hf = rest(xc), rest(xf)
                mK, mf = np.sqrt(hc) * T3.stiffness(xc[None], hc[None])[0], np.sqrt(hf)
                mK0 = mf[0] * T3.stiffness(xf[None, :1], hf[None, :1])[0, 0]
                Zs = R / T3.ZU
                A = np.zeros((3 * N, 3 * N)); h, q, p = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)
                A[h, q] += 1 / dx; A[h[:-1], q[1:]] -= 1 / dx
                g = hf / mf / dx
                A[q[1:], h[1:]] -= g[1:] * mK[1:]; A[q[1:], h[:-1]] += g[1:] * mK[:-1]
                A[q[1:], p[1:]] += 1 / dx; A[q[1:], p[:-1]] -= 1 / dx
                A[q[0], h[0]] -= 2 * g[0] * mK[0]; A[q[0], q[0]] -= 2 * g[0] * Zs
                A[q[0], p[0]] += 2 / dx * (1 - 1.5 * al); A[q[0], p[1]] += 2 / dx * .5 * al
                A[q, q] -= 1 / TAU
                A[p, p] -= 1 / TEE
                A[p, q] -= NU0 / TEE * hc / hf / dx; A[p[:-1], q[1:]] += NU0 / TEE * hc[:-1] / hf[1:] / dx
                dxf = np.full(N, dx); dxf[0] = dx / 2
                Q = np.zeros(3 * N)
                Q[q] = 2 * th * hf / mf / TAU / dxf
                Q[q[0]] += 2 * th * Zs * (2 * g[0]) ** 2
                Q[p] = 2 * th * NU0 * hc / np.sqrt(hc) / TEE ** 2 / dx
                lam = np.linalg.eigvals(A)
                C = sl.solve_continuous_lyapunov(A, -np.diag(Q))
                en = np.concatenate([mK / hc ** 1 * hc / hc * dx, mf / hf * dxf, TEE * np.sqrt(hc) / NU0 / hc * dx])           # stiffness of each degree of freedom: energy = 1/2 en x^2
                en[:N] = mK * dx                                                                                              # potential energy 1/2 m K h'^2 per length
                ratio = np.diag(C) * en / th
                c = np.zeros(3 * N); c[h[-1]], c[h[-2]] = 1.5, -.5
                kk = mK[-1] / np.sqrt(hc[-1])
                c[p[-1]], c[p[-2]] = -1.5 / kk / hc[-1], .5 / kk / hc[-1]
                lam_, V = np.linalg.eig(A.T)
                cv = np.linalg.solve(V, c)
                S = np.array([2 * np.sum(np.abs(V @ (cv / (2j * np.pi * T3.F0 * x - lam_))) ** 2 * Q) for x in f])            # one-sided spectral density of y, per unit frequency
                sig = np.sqrt(np.trapezoid(S * w, f * T3.F0)) if hasattr(np, "trapezoid") else np.sqrt(np.trapz(S * w, f * T3.F0))
                rec = dict(R=R, level=s, alpha=al, cells=N, slowest=float(lam.real.max()), energy_mean=float(ratio.mean()), energy_first=[float(ratio[0]), float(ratio[N]), float(ratio[2 * N])], noise=float(sig))
                out.append(rec)
                print("R %5.1f level %+.1f, stress at the wall %s, %3d cells: slowest rate %+.3f; energy over equilibrium: mean %.3f, first cell h %.2f q %.2f P %.2f; noise of V/K %.5f" % (R, s, "zero          " if al == 0 else "from inside   ", N, rec["slowest"], rec["energy_mean"], *rec["energy_first"], sig), flush=True)
json.dump(out, open(os.path.join(HERE, "noise_forms_lin.json"), "w"), indent=1)
