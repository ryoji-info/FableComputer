# -*- coding: utf-8 -*-
"""Electrostatics of a cell in two dimensions (extra of the checker, beyond the plan's model): how wide is the step of the stiffness at a gate edge, and what are the potentials of the gates along the sheet.
Mirrored cell -L..L; top gate plane at +dT, S gates (Si: |x| < b0, So: |x| > b1) as metal slabs of thickness tm at -dS, next metal plane at -(dS + dB); mirror planes at the walls.
Unit of D: nm of effective distance, i.e. potential of the sheet = e n / (eps0 epsz) x D[i, j] x (density change in cell j); parallel plates give 1 / (1/dT + 1/dS).
ax: in-plane over out-of-plane dielectric constant (1: isotropic; about 2 for hexagonal boron nitride, 6.9 / 3.3, my number from memory)"""
import os; import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sl

from model import *


def zlines(dT, dS, dB, tm, fine):
    def grow(a, first, q=1.18, big=4.0):
        s, z = [], 0.0
        d = first
        while z + d < a:
            s.append(d)
            z += d
            d = min(d * q, big)
        s = np.array(s) if s else np.array([a])
        return np.cumsum(s * a / s.sum())
    up = grow(dT, fine)
    n = max(3, int(math.ceil(dS / fine)))
    dn = dS * np.arange(1, n + 1) / n
    sl_ = dS + tm * np.arange(1, 3) / 2
    lo = dS + tm + grow(dB - tm, max(fine, 0.5))
    z = np.concatenate([-lo[::-1], -sl_[::-1], -dn[::-1], [0.0], up])
    return z, len(lo) + 2 + n                                                       # index of the sheet


def cell_kernel(row, N, sub=6, tm=2.0, ax=1.0, fine=0.4, uniform_only=False):
    dT, dS, dB = row["stack"]
    l1, l2, l3 = row["len"]
    b0, b1, L = l1, l1 + l2, l1 + l2 + l3
    nx = 2 * N * sub
    dx = 2 * L / nx
    x = -L + dx * (np.arange(nx) + 0.5)
    z, ks = zlines(dT, dS, dB, tm, fine)
    nz = len(z)
    dz = np.diff(z)
    vol = np.r_[dz[0] / 2, 0.5 * (dz[1:] + dz[:-1]), dz[-1] / 2]
    si, so = np.abs(x) < b0, np.abs(x) > b1
    metal = np.zeros((nx, nz), int)                                                 # 0 free, 1 top, 2 next metal, 3 Si, 4 So
    metal[:, -1], metal[:, 0] = 1, 2
    slab = (z <= -dS + 1e-9) & (z >= -dS - tm - 1e-9)
    metal[np.ix_(si, slab)] = 3
    metal[np.ix_(so, slab)] = 4
    idx = np.arange(nx * nz).reshape(nx, nz)
    I, J, A = [], [], []
    diag = np.zeros((nx, nz))
    cx = np.broadcast_to(ax * vol / dx, (nx - 1, nz))
    cz = np.broadcast_to(dx / dz, (nx, nz - 1))
    for a, b, c in ((idx[:-1], idx[1:], cx), (idx[:, :-1], idx[:, 1:], cz)):
        I += [a.ravel(), b.ravel()]
        J += [b.ravel(), a.ravel()]
        A += [c.ravel(), c.ravel()]
    M = sp.csr_matrix((np.concatenate(A), (np.concatenate(I), np.concatenate(J))), shape=(nx * nz, nx * nz))
    M = M - sp.diags(np.asarray(M.sum(1)).ravel())
    free = np.nonzero(metal.ravel() == 0)[0]
    lu = sl.splu(-M[free][:, free].tocsc())
    pos = np.full(nx * nz, -1)
    pos[free] = np.arange(len(free))
    sheet = pos[idx[:, ks]]
    vs = {}
    for name, k in (("T", 1), ("Si", 3), ("So", 4)):
        b = np.asarray(M[free][:, np.nonzero(metal.ravel() == k)[0]].sum(1)).ravel()
        vs[name] = lu.solve(b)[sheet].reshape(2 * N, sub).mean(1)
    one = np.zeros(len(free))
    one[sheet] = dx
    fine_d = lu.solve(one)[sheet]
    if uniform_only:
        return x, fine_d, vs
    rhs = np.zeros((len(free), 2 * N))
    for j in range(2 * N):
        rhs[sheet[j * sub:(j + 1) * sub], j] = dx
    D = np.empty((2 * N, 2 * N))
    for a in range(0, 2 * N, 40):
        D[:, a:a + 40] = lu.solve(rhs[:, a:a + 40])[sheet].reshape(2 * N, sub, -1).mean(1)
    return x, fine_d, vs, D


def width(x, f, lo, hi):
    """10 to 90 % width of f between the levels lo and hi on a rising flank"""
    a, b = lo + 0.1 * (hi - lo), lo + 0.9 * (hi - lo)
    i, j = np.argmax(f > a), np.argmax(f > b)
    if not (f > b).any():
        return float("nan")
    xi = np.interp(a, [f[i - 1], f[i]], [x[i - 1], x[i]])
    xj = np.interp(b, [f[j - 1], f[j]], [x[j - 1], x[j]])
    return xj - xi


if __name__ == "__main__":
    import json
    import time
    H = os.path.dirname(os.path.abspath(__file__))
    W = json.load(open(H + r"\search_c2_W.json"))["best"]["row"]
    U = json.load(open(H + r"\search_c2_U.json"))["best"]["row"]
    B = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608})
    M5 = dict(stack=(5, 5, 5), len=MAIN, lev={})
    M2 = dict(stack=(2, 2, 2), len=PART5, lev={})
    for n, r in (("W", W), ("U", U), ("run B", B), ("5/5/5", M5), ("2/2/2", M2)):
        for tm, ax in ((2.0, 1.0), (10.0, 1.0), (2.0, 2.1)):
            t = time.time()
            if tm >= r["stack"][2]:
                continue
            x, d, vs = cell_kernel(r, 120, sub=12 if n in ("5/5/5", "2/2/2") else 8, tm=tm, ax=ax, uniform_only=True)
            dT, dS, dB = r["stack"]
            pS, pG = 1 / (1 / dT + 1 / dS), 1 / (1 / dT + 1 / (dS + dB))
            hs = 1 + r["lev"].get("T", 0)
            K = stiff(hs, g_of(d))
            right = x > 0
            xr, Kr, dr = x[right], K[right], d[right]
            b0, b1 = r["len"][0], r["len"][0] + r["len"][1]
            mid = (xr > b0 - 60) & (xr < 0.5 * (b0 + b1))
            Kmax = Kr[np.argmin(abs(xr - 0.5 * (b0 + b1)))]
            KS, KG = float(stiff(hs, g_of(pS))), float(stiff(hs, g_of(pG)))
            w1 = width(xr[mid], Kr[mid], Kr[np.argmin(abs(xr - b0 + 40))], Kmax)
            e = np.interp(0.0, [0, 1], [0, 1])
            half = xr[mid][np.argmax(Kr[mid] > 0.5 * (KS + Kmax))] - b0
            print("%-6s slab %4.1f nm, eps ratio %.1f: effective distance over S %.2f (plates %.2f), middle of the gap %.2f (plates %.2f) nm; stiffness: S %.3f (%.3f), gap %.3f (%.3f); 10 to 90 %% of the step %.1f nm, half height %.1f nm inside the gap; at the edge itself %.2f of the step; %.0f s" % (
                n, tm, ax, dr[np.argmin(abs(xr - b0 / 2))], pS, dr[np.argmin(abs(xr - 0.5 * (b0 + b1)))], pG, Kr[np.argmin(abs(xr - b0 / 2))], KS, Kmax, KG, w1, half, (np.interp(b0, xr, Kr) - KS) / (Kmax - KS), time.time() - t), flush=True)
