# -*- coding: utf-8 -*-
"""How much does the density of one grid cell scatter at rest in THIS lane's program (its numerical smoothing included), and what does a smoothing of the random forces along x do to the noise of the read?
Linear: the discretised equations of mir6.py about the rest state without a clock, as a matrix.  Scatter: Lyapunov equation.  Read: phasor of V at the wall over one carrier period, spectral integral as lin.sigma. (lane C, second sitting, 20:36)
usage: cellnoise2.py <cells per half> [X]"""
import json, math, os, sys, time
import numpy as np
from scipy.linalg import solve_continuous_lyapunov
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *            # noqa
import mir6, lin

N, X = int(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 12.0
TH = THETA1 / 0.686
C = (255.0, 50.0, 110.0)
CASES = [("MC1 bit 0", (-0.5, 1.0), C, 0.8248, 250.0), ("MC1 bit 1", (1.0, 0.1), C, 0.8248, 250.0), ("MC2 bit 0", (-0.3, 0.5), C, 0.8248, 250.0), ("M220 bit 0", (-0.2, 0.0), MAIN, 0.7258, 220.0), ("M50 bit 0", (-0.2, 0.0), MAIN, 0.1650, 50.0)]


def system(lev, ln, gc, lc, smooth=mir6.SM):
    row = dict(A=0.0, form="V", Si=lev[0], SoL=lev[1], SoR=lev[1], len=ln, gc=gc, lc=lc)
    import torch
    cl = mir6.Cells([row], N, "mirror", 1, torch.float64)
    r = {k: v.numpy()[0] for k, v in cl.rest(cl.lev[:, :, 0]).items()}
    M, dx = cl.M, float(cl.dx[0, 0])
    n = M + (M - 1) + M                                                # h, q on the inner faces, P
    ih, iq, ip = np.arange(M), M + np.arange(M - 1), M + (M - 1) + np.arange(M)
    A = np.zeros((n, n))
    hc, mK, mf = r["hc"], r["mK"], r["mf"]
    H = 0.5 * (hc[1:] + hc[:-1])
    # dh/dt
    A[ih[:-1], iq] -= 1 / dx
    A[ih[1:], iq] += 1 / dx
    A[ih, ih] -= cl.G[0] * mK
    # dq/dt
    k = H / (mf[1:-1] * dx)
    A[iq, ih[1:]] -= k * mK[1:]
    A[iq, ih[:-1]] += k * mK[:-1]
    A[iq, ip[1:]] += 1 / dx
    A[iq, ip[:-1]] -= 1 / dx
    A[iq, iq] -= 1 / TAU
    # dP/dt
    n0 = NU0 / TEE
    A[ip[:-1], iq] += hc[:-1] * n0 / dx / H
    A[ip[1:], iq] -= hc[1:] * n0 / dx / H
    A[ip, ip] -= 1 / TEE
    # numerical smoothing by fourth differences, as smooth_into
    def d4(m):
        d2 = np.zeros((m + 2, m))
        for i in range(m - 2):
            d2[i + 2, i:i + 3] = 1, -2, 1
        return d2[2:] + d2[:-2] - 2 * d2[1:-1]
    sm = -smooth * mir6.CMAX / (16 * dx)
    A[np.ix_(ih, ih)] += sm * d4(M)
    A[np.ix_(iq, iq)] += sm * d4(M + 1)[1:-1, 1:-1]
    # noise amplitudes (white, intensity 1)
    aq = np.sqrt(2 * TH / (TAU * dx) * H / mf[1:-1])
    aP = np.sqrt(2 * TH * NU0 / (TEE ** 2 * dx) * np.sqrt(hc))
    aG = np.sqrt(2 * TH * cl.G[0] / dx)
    return A, (ih, iq, ip), (aG, aq, aP), hc, mK, dx, cl, r


def filt(m, dx, L, nm, faces):
    """matrix FM of mir6 (new_j = sum_i raw_i FM[i, j])"""
    x = (np.arange(m) + (0.0 if faces else 0.5)) * dx * LU
    g = sum(np.exp(-0.5 * ((x[:, None] - y) / nm) ** 2) for y in (x[None], -x[None], 2 * L - x[None]))
    return g / g.sum(0, keepdims=True)


out = []
for name, lev, ln, gc, lc in CASES:
    A, (ih, iq, ip), (aG, aq, aP), hc, mK, dx, cl, r = system(lev, ln, gc, lc)
    M = len(ih)
    L = 2 * sum(ln)
    n = len(A)
    nuh = lambda s: NU0 / (1 + s * TEE)
    # read: half the difference of V/(m K + (m/h) nu^ s) at the two ends
    c = np.zeros(n)
    m_e, K_e, h_e = r["mf"][-1], r["eK"][-1], r["hf"][-1]
    for e, sg in ((-1, 0.5), (0, -0.5)):
        a, b = (ih[-1], ih[-2]) if e == -1 else (ih[0], ih[1])
        c[a] += 1.5 * sg * m_e * K_e
        c[b] -= 0.5 * sg * m_e * K_e
        a, b = (ip[-1], ip[-2]) if e == -1 else (ip[0], ip[1])
        c[a] -= 1.5 * sg * m_e / h_e
        c[b] += 0.5 * sg * m_e / h_e
    xs, ws = lin.fgrid(X)
    g = np.array([np.linalg.solve((1j * W0 * x * np.eye(n) - A).T, c) / (m_e * K_e + m_e / h_e * nuh(1j * W0 * x) * 1j * W0 * x) for x in xs])
    rows = {}
    for f in (0.0, 15.0, 30.0):
        Fq = filt(M + 1, dx, L, f, True)[:, 1:-1] if f else np.eye(M + 1)[:, 1:-1]
        FP = filt(M, dx, L, f, False) if f else np.eye(M)
        S = (np.abs(g[:, ih] * aG) ** 2).sum(1) + (np.abs((g[:, iq] * aq) @ Fq.T) ** 2).sum(1) + (np.abs((g[:, ip] * aP) @ FP.T) ** 2).sum(1)
        sig = math.sqrt(2 * F0 * float((ws * S * lin.w_read(xs)).sum()))
        Q = np.zeros((n, n))
        Q[ih, ih] = aG ** 2
        Q[np.ix_(iq, iq)] = (aq[:, None] * (Fq.T @ Fq) * aq)
        Q[np.ix_(ip, ip)] = (aP[:, None] * (FP.T @ FP) * aP)
        Cv = solve_continuous_lyapunov(A, -Q)
        sd = np.sqrt(np.diag(Cv)[ih])
        rows[f] = dict(read=sig, scatter_max=float(sd.max()), scatter_over_inner_S=float(sd[np.abs(cl.xc[0]) * LU < ln[0] - 20].mean()))
    eq = math.sqrt(TH / (mK[M // 2] * dx))
    fdt = lin.sigma("mirror", lev[0], lev[1], ln, gc, lc) / math.sqrt(0.686)
    out.append(dict(name=name, cells_per_half=N, equipartition=eq, lin_sigma=fdt, rows={"%g" % k: v for k, v in rows.items()}))
    print("%-11s %d cells: scatter of one cell over the inner S stretch: %.4f (equipartition without the numerical smoothing %.4f); forces smoothed 15 nm %.4f, 30 nm %.4f | read, noise 1: %.5f (lin.sigma %.5f, passive form, X 40); 15 nm: %.3f of it, 30 nm: %.3f of it" % (
        name, N, rows[0.0]["scatter_over_inner_S"], eq, rows[15.0]["scatter_over_inner_S"], rows[30.0]["scatter_over_inner_S"], rows[0.0]["read"], fdt, rows[15.0]["read"] / rows[0.0]["read"], rows[30.0]["read"] / rows[0.0]["read"]), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cellnoise2_%d.json" % N), "w"), indent=1)
