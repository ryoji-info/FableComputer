# -*- coding: utf-8 -*-
"""R3, second method: thermal noise of the drain phasor from equipartition (reference subagent, 23 December 2026).  Imports nothing from the first method.

The linear cell without drift on a staggered grid (N equal cells: h and P in the middles, q on the faces, q = 0 at the drain end):
    dh_i/dt  = -(q_{i+1} - q_i)/dx
    dq_f/dt  = -(hs_f/m_f)(phi_f - phi_{f-1})/dx + F_f - q_f/tau,                       phi = m K (h - h_s)
    dP_i/dt  = [-P_i + nu0 hs_i (q_{i+1}/hs_{i+1} - q_i/hs_i)/dx]/tau_ee
    F_f      = (m_i P_i - m_{i-1} P_{i-1})/(m_f dx)  ('passive')   or  (P_i - P_{i-1})/dx  (as Part VI writes it, 'model')
    source end (a half cell):  phi(0) = - Zs q_0, P(0) = 0:  the contact holds the whole pressure
Energy  E = sum m K h'^2/2 dx + sum (m/(2 h_s)) q^2 dx + sum (m tau_ee/(2 nu0 h_s)) P^2 dx.  In the passive form dE/dt = - friction - viscous loss - Zs q_0^2 exactly, for the grid as for the
equations, so in equilibrium every degree of freedom holds k T/2:  covariance = theta / (matrix of the energy).  Nothing about the losses enters there; they enter only through the motion.

Correlation function of the terminal value V = phi - (m/h_s) P of the last cell:  C(t) = c exp(M t) Sigma c'.  With the eigenvalues of M the mean square per quadrature of the phasor
    <|Z|^2>/2 = (4/T0^2) * integral_0^T0 (T0 - t) C(t) cos(w0 t) dt
is a closed sum: no sampling, no frequency integral, no impedance.

'model' form: no equilibrium; random forces of the local strength (friction, viscous stress, contact) and the covariance from  M Sigma + Sigma M' + Q = 0.
Also: the density of the last cell itself (right at the wall) and averages over the last 10, 20 and 50 nm."""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.linalg import eig, solve_continuous_lyapunov

HERE = os.path.dirname(os.path.abspath(__file__))
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62
T0, W0 = 1 / F0, 2 * math.pi * F0
QE, EPS0, HB, KB = 1.602176634e-19, 8.8541878128e-12, 1.054571817e-34, 1.380649e-23
KF = math.sqrt(math.pi * 1.0e16)
MS = HB * KF / 1.0e6                                                 # kg, carriers' mass at 1e12 per cm^2
SPEED = LU * 1e-9 / (F0 * 1e-12)
THETA = KB * 353.0 / (1.0e16 * LU * 1e-9 * 1e-6 * MS * SPEED ** 2)    # cell 1 um wide
OHM = 169.75
CONTACTS = [0, 10, 20, 30, 45, 57.2, 100, 150, 200]


def stiff(x, hs):
    """K at the density hs over (S) or beside (gap) the S gates, Part I's Eq. (1)"""
    gap = (x > 136.056 / LU) & (x < 221.346 / LU)
    d = np.where(gap, 1 / (1 / 5 + 1 / 10), 2.5) * 1e-9
    g = 2 * QE ** 2 * KF * np.sqrt(hs) * d / (math.pi * EPS0 * 3.32 * HB * 1.0e6)
    g10 = 2 * QE ** 2 * KF * 10e-9 / (math.pi * EPS0 * 3.32 * HB * 1.0e6)
    return (1 + g) ** 2 / (1 + 2 * g) / ((1 + g10) ** 2 / (1 + 2 * g10)) / hs


def rest(x, sig):
    w = 10 / LU / (2 * math.atanh(0.8))
    return 1 + sig * 0.5 * (1 - np.tanh((x - 136.056 / LU) / w))


def cell(N, sig, R, passive=True):
    L = 357.402 / LU
    dx = L / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N) * dx            # the face at the drain end carries no current
    hc, hf = rest(xc, sig), np.append(rest(xf, sig), rest(np.array([L]), sig))
    mc, mf = np.sqrt(hc), np.sqrt(hf[:-1])
    mK = mc * stiff(xc, hc)
    n = 3 * N
    M = np.zeros((n, n))
    ih, iq, ip = np.arange(N), N + np.arange(N), 2 * N + np.arange(N)
    dxf = np.full(N, dx)
    dxf[0] = dx / 2
    M[ih, iq] += 1 / dx
    M[ih[:-1], iq[1:]] -= 1 / dx
    a = hf[:-1] / mf / dxf
    M[iq, ih] -= a * mK
    M[iq[1:], ih[:-1]] += (a[1:] * mK[:-1])
    M[iq[0], iq[0]] -= a[0] * R / OHM                                # phi(0) = - Zs q_0
    wt_r = mc / mf if passive else np.ones(N)
    wt_l = mc[:-1] / mf[1:] if passive else np.ones(N - 1)
    M[iq, ip] += wt_r / dxf
    M[iq[1:], ip[:-1]] -= wt_l / dxf[1:]
    M[iq, iq] -= 1 / TAU
    M[ip, ip] -= 1 / TEE
    M[ip[:-1], iq[1:]] += NU0 * hc[:-1] / hf[1:-1] / dx / TEE
    M[ip, iq] -= NU0 * hc / hf[:-1] / dx / TEE
    E = np.concatenate([mK * dx, mf / hf[:-1] * dxf, mc * TEE / (NU0 * hc) * dx])
    Q = np.concatenate([np.zeros(N), 2 * THETA * hf[:-1] / (mf * dxf * TAU), 2 * THETA * NU0 * hc / (mc * TEE ** 2 * dx)])
    Q[N] += 2 * THETA * (R / OHM) * a[0] ** 2
    c = np.zeros(n)
    c[N - 1], c[n - 1] = 1.0, -mc[-1] / hc[-1] / mK[-1]              # V / K of the last cell
    return M, E, Q, c, dx


def read(M, S, cs):
    """rms per quadrature of the phasor for the outputs cs (rows), from the eigenvalues of M; and the rms of the output itself"""
    lam, U = eig(M)
    Ui = np.linalg.solve(U, S @ cs.T)
    left = cs @ U
    out = []
    for k in range(cs.shape[0]):
        r = left[k] * Ui[:, k]                                      # C(t) = sum r exp(lam t)
        J = 0
        for sg in (1, -1):
            a = lam + sg * 1j * W0
            J = J + 0.5 * np.sum(r * (np.exp(a * T0) - 1 - a * T0) / a ** 2)
        out.append(math.sqrt(4 / T0 ** 2 * J.real))
    return np.array(out), np.sqrt(np.einsum("ki,ij,kj->k", cs, S, cs)), float(lam.real.max())


if __name__ == "__main__":
    t0 = time.time()
    print("theta %.6e" % THETA)
    M, E, Q, c, dx = cell(60, 0.4, 57.2)
    S = np.diag(THETA / E)
    res = np.abs(M @ S + S @ M.T + np.diag(Q)).max() / np.abs(M @ S).max()
    M2, _, _, _, _ = cell(60, 0.4, 57.2, False)
    res2 = np.abs(M2 @ S + S @ M2.T + np.diag(Q)).max() / np.abs(M2 @ S).max()
    print("covariance theta/E against the balance of motion and random forces, level +0.40, 57.2 ohm um: relative rest %.1e with the passive stress, %.1e with the model's stress" % (res, res2))
    out = dict(theta_1um=THETA, contacts_ohm_um=CONTACTS, balance_rest=[res, res2], rows=[])
    for N in (60, 120, 240):
        for sig in (0.0, -0.20, 0.40):
            for R in CONTACTS:
                M, E, Q, c, dx = cell(N, sig, R)
                cs = [c]
                names = ["terminal", "density_last_cell"]
                e = np.zeros(3 * N)
                e[N - 1] = 1
                cs.append(e)
                for l in (10.0, 20.0, 50.0):
                    k = l / LU / dx
                    if N * 10.0 / 357.402 < 1:
                        continue
                    e = np.zeros(3 * N)
                    whole = int(k + 1e-9)
                    e[N - whole:N] = 1 / k
                    e[N - whole - 1] = (k - whole) / k
                    cs.append(e)
                    names.append("density_last_%d_nm" % l)
                v, inst, slow = read(M, np.diag(THETA / E), np.array(cs))
                row = dict(N=N, level=sig, R=R, slowest_rate=slow, **dict(zip(names, v.tolist())), density_last_cell_total_rms=float(inst[1]))
                if N == 120:
                    M2, _, Q2, c2, _ = cell(N, sig, R, False)
                    S2 = solve_continuous_lyapunov(M2, -np.diag(Q2))
                    row["terminal_model_stress"] = float(read(M2, S2, c2[None])[0][0])
                out["rows"].append(row)
            r = [x for x in out["rows"] if x["N"] == N and x["level"] == sig]
            print("N %3d level %+.2f terminal V/K, passive  %s" % (N, sig, np.round([x["terminal"] for x in r], 6)))
            if N == 120:
                print("                terminal V/K, model's stress with random forces %s" % np.round([x["terminal_model_stress"] for x in r], 6))
            print("                density of the last cell %s | last 10 nm %s | 20 nm %s | 50 nm %s   %.0f s"
                  % tuple([np.round([x[k] for x in r][::4], 5) for k in names[1:]] + [time.time() - t0]), flush=True)
            json.dump(out, open(os.path.join(HERE, "noise_equi.json"), "w"), indent=1)
