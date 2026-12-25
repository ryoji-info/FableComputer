# -*- coding: utf-8 -*-
"""Closed mirrored cells with the electrostatics of two dimensions (extra of the checker, beyond the plan's local stiffness).
    phi_i = A sum_j D_ij (h - h_s)_j + c_i (h - h_s)_i - V(x_i, t),   A = g(1 nm) / (2 S0^2),   c = (3/4 + 1/(4 (1 + 2 g sqrt(h_s)))) / (S0^2 sqrt(h_s))
This is the plan's  m K (h - h_s)  with its part that grows with the distance of the gates (m K = [g sqrt(h_s)/2 + 3/4 + 1/(4 (1 + 2 g sqrt(h_s)))] / (S0^2 sqrt(h_s)), exact) replaced by the solution of the two-dimensional problem.
Gate voltages: the potential of each gate along the sheet from the same solution, scaled so that it equals the plan's form V in the middle of the S stretches.
Finite differences on a staggered grid as in fd.py; the odd wave is the imaginary part (complex step).  model 'nonlocal' | 'local' (the plan's, step of kw nm)"""
import os; import json
import math
import sys
import time

import numpy as np
import scipy.linalg as la

from es2d import cell_kernel
from model import *

AK = g_of(1.0) / (2 * S0 ** 2)
_cache = {}


def parts(row, N, sub=4, fine=0.5, tm=2.0, ax=1.0):
    """hs, m, matrix M (phi = M (h - hs)), potentials per unit amplitude on the 2 N cell centres"""
    L = sum(row["len"]) / LU
    x = ((np.arange(2 * N) + 0.5) - N) * L / N
    hs, m, K, pots = coefficients(dict(row, gates=("Si", "So", "T"), form="V", kw=row.get("kw", 10) or 10), x, np.zeros(2 * N))
    if row.get("model", "nonlocal") == "local":
        return x, hs, m, np.diag(m * K), pots
    key = (tuple(row["stack"]), tuple(row["len"]), N, sub, fine, tm, ax)
    if key not in _cache:
        _cache[key] = cell_kernel(row, N, sub=sub, fine=fine, tm=tm, ax=ax)
    _, d, vs, D = _cache[key]
    d1 = d.reshape(2 * N, sub).mean(1)
    g = g_of(d1)
    M = AK * D + np.diag((0.75 + 0.25 / (1 + 2 * g * np.sqrt(hs))) / (S0 ** 2 * np.sqrt(hs)))
    dT, dS, _ = row["stack"]
    tS = (1 / dT) / (1 / dT + 1 / dS)
    K1 = float(stiff(1.0, stack(row["stack"])[0]))
    return x, hs, m, M, dict(T=K1 * vs["T"] / tS, Si=K1 * vs["Si"] / (1 - tS), So=K1 * vs["So"] / (1 - tS))


def free_waves(row, N=90, **kw):
    """eigenvalues of the sheet at rest: [(f in THz, decay per unit, +1 even / -1 odd)] with 0.4 < f < 7"""
    x, hs, m, M, _ = parts(row, N, **kw)
    n = 2 * N
    dx = x[1] - x[0]
    tau, nu = row.get("tau", TAU), row.get("nu0", NU0)
    out = []
    G = (np.eye(n)[1:] - np.eye(n)[:-1]) / dx                                       # centres -> inner faces
    Dv = -G.T                                                                      # inner faces -> centres
    hf, imf = 0.5 * (hs[1:] + hs[:-1]), 2 / (m[1:] + m[:-1])
    A = np.zeros((3 * n - 1, 3 * n - 1))
    a, b = slice(0, n), slice(n, 2 * n - 1)
    c = slice(2 * n - 1, 3 * n - 1)
    A[a, b] = -Dv
    A[b, a] = -(hf * imf)[:, None] * (G @ M)
    A[b, b] = -np.eye(n - 1) / tau
    A[b, c] = G
    A[c, b] = (nu / TEE) * hs[:, None] * (Dv / hf[None])
    A[c, c] = -np.eye(n) / TEE
    w, v = la.eig(A)
    for i in np.nonzero((w.imag > 0.4 * W0) & (w.imag < 7 * W0) & (w.real > -1.2))[0]:
        h = v[:n, i]
        s = abs(h + h[::-1]).sum() - abs(h - h[::-1]).sum()
        out.append((w[i].imag / W0, -w[i].real, 1 if s > 0 else -1))
    return sorted(out)


def rates(rows, N=100, nper=30, last=6, filt=0.002, cfl=0.9, every=4, log=False, **kw):
    B = len(rows)
    dx = np.array([sum(r["len"]) / LU for r in rows]) / N
    ps = [parts(r, N, **kw) for r in rows]
    x, hs, m = [np.stack([p[i] for p in ps], 1) for i in range(3)]
    G = np.stack([p[3] for p in ps])                                               # [B, n, n]
    imf = 2 / (m[1:] + m[:-1])
    L = np.array([sum(r["len"]) / LU for r in rows])
    ch = {}
    for b, r in enumerate(rows):
        for e, k, a, ph, *_ in r["dr"]:
            if a:
                ch.setdefault((k, "s"), np.zeros_like(hs))[:, b] += a * math.cos(math.radians(ph)) * ps[b][4][e]
                ch.setdefault((k, "c"), np.zeros_like(hs))[:, b] += a * math.sin(math.radians(ph)) * ps[b][4][e]
    it = np.array([1 / r.get("tau", TAU) for r in rows])
    nup = np.array([r.get("nu0", NU0) for r in rows]) / TEE
    kmax = np.array([(p[3].sum(1) / p[2] * p[1]).max() for p in ps])
    cmax = 0.45 + np.sqrt(1.5 * kmax + nup)
    npp = 16 * int(math.ceil(T0 / (cfl * (dx / cmax).min() * 1.2) / 16))
    dt = T0 / npp

    def V(t):
        env = 1.0 if t >= 6 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 6))
        s = 0.0
        for (k, q), v in ch.items():
            s = s + v * (env * (math.sin(k * W0 * t) if q == "s" else math.cos(k * W0 * t)))
        return s
    z1 = np.zeros((1, B))

    def f(h, q, P, t):
        qq = np.concatenate([z1, q, z1])
        dh = h - hs
        two = np.matmul(G, np.stack([dh.real.T, dh.imag.T], 2))                    # [B, n, 2]
        phi = two[:, :, 0].T + 1j * two[:, :, 1].T - V(t)
        hf = 0.5 * (h[1:] + h[:-1])
        uu = np.concatenate([z1, q / hf, z1])
        qc = 0.5 * (qq[1:] + qq[:-1])
        T = qc * qc / h - P
        return -(qq[1:] - qq[:-1]) / dx, -(T[1:] - T[:-1]) / dx - hf * imf * (phi[1:] - phi[:-1]) / dx - q * it, nup * h * (uu[1:] - uu[:-1]) / dx - P / TEE

    def d4(a, sym):
        g = np.concatenate([sym * a[1::-1], a, sym * a[:-3:-1]])
        return g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:]
    xf = 0.5 * (x[1:] + x[:-1])
    w1, w2 = np.sin(0.5 * np.pi * x / L), np.cos(0.5 * np.pi * xf / L)
    y = [hs + 1e-30j * w1, 0.3e-30j * w2, np.zeros_like(hs, complex)]
    norm = lambda y: np.array([(w1 * y[0].imag).sum(0), (w2 * y[1].imag).sum(0)])
    g, um, hm, where, n = [], np.zeros(B), np.full(B, 9.0), np.zeros(B), 0
    n0 = np.hypot(*norm(y))
    for per in range(nper):
        if per == nper - last:
            um[:], hm[:] = 0, 9
        for i in range(npp):
            t = n * dt
            k1 = f(*y, t)
            k2 = f(*[a + 0.5 * dt * b for a, b in zip(y, k1)], t + 0.5 * dt)
            k3 = f(*[a + 0.5 * dt * b for a, b in zip(y, k2)], t + 0.5 * dt)
            k4 = f(*[a + dt * b for a, b in zip(y, k3)], t + dt)
            y = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4)]
            if filt:
                y[0] = y[0] - filt * d4(y[0], 1)
                y[1] = y[1] - filt * d4(np.concatenate([z1, y[1], z1]), -1)[1:-1]
            n += 1
            if i % every == 0:
                um = np.maximum(um, np.abs(y[1].real / (0.5 * (y[0][1:] + y[0][:-1]).real)).max(0))
                hm = np.minimum(hm, y[0].real.min(0))
        n1 = np.hypot(*norm(y))
        g.append(np.log(n1 / n0))
        n0 = n1
        for b in np.where(~np.isfinite(n1) | (hm < 0.02))[0]:
            y[0][:, b], y[1][:, b], y[2][:, b] = hs[:, b], 0, 0
            for v in ch.values():
                v[:, b] = 0
    g = np.array(g)
    return dict(rate=g[-last:].mean(0), spread=np.ptp(g[-last:], 0), speed=um, hmin=hm, npp=npp)


def slot(rows, N=100, tread=38.864, filt=0.002, cfl=0.9, every=4, **kw):
    """one slot from rest, pump in the clock window; the weak odd 1-THz input on So is the imaginary part (complex step), phases 0 and 90 degrees.
    -> per row: largest and smallest output per input of the odd density wave at the walls (last period before tread), largest speed, lowest density"""
    n0, B = len(rows), 2 * len(rows)
    ps = [parts(r, N, **kw) for r in rows for _ in range(2)]
    rr = [r for r in rows for _ in range(2)]
    dx = np.array([sum(r["len"]) / LU for r in rr]) / N
    x, hs, m = [np.stack([p[i] for p in ps], 1) for i in range(3)]
    G = np.stack([p[3] for p in ps])
    imf = 2 / (m[1:] + m[:-1])
    ch = {}
    for b, r in enumerate(rr):
        for e, k, a, ph, *_ in r["dr"]:
            if a:
                ch.setdefault((k, "s"), np.zeros(hs.shape, complex))[:, b] += a * math.cos(math.radians(ph)) * ps[b][4][e]
                ch.setdefault((k, "c"), np.zeros(hs.shape, complex))[:, b] += a * math.sin(math.radians(ph)) * ps[b][4][e]
        ch.setdefault((1, "s" if b % 2 == 0 else "c"), np.zeros(hs.shape, complex))[:, b] += 1e-30j * np.sign(x[:, b]) * ps[b][4]["So"]
    it = np.array([1 / r.get("tau", TAU) for r in rr])
    nup = np.array([r.get("nu0", NU0) for r in rr]) / TEE
    kmax = np.array([(p[3].sum(1) / p[2] * p[1]).max() for p in ps])
    npp = 16 * int(math.ceil(T0 / (cfl * (dx / (0.45 + np.sqrt(1.5 * kmax + nup))).min() * 1.2) / 16))
    dt = T0 / npp
    z1 = np.zeros((1, B))

    def V(t):
        env = window(t)
        s = 0.0
        for (k, q), v in ch.items():
            s = s + v * (env * (math.sin(k * W0 * t) if q == "s" else math.cos(k * W0 * t)))
        return s

    def f(h, q, P, t):
        qq = np.concatenate([z1, q, z1])
        dh = h - hs
        two = np.matmul(G, np.stack([dh.real.T, dh.imag.T], 2))
        phi = two[:, :, 0].T + 1j * two[:, :, 1].T - V(t)
        hf = 0.5 * (h[1:] + h[:-1])
        uu = np.concatenate([z1, q / hf, z1])
        qc = 0.5 * (qq[1:] + qq[:-1])
        T = qc * qc / h - P
        return -(qq[1:] - qq[:-1]) / dx, -(T[1:] - T[:-1]) / dx - hf * imf * (phi[1:] - phi[:-1]) / dx - q * it, nup * h * (uu[1:] - uu[:-1]) / dx - P / TEE

    def d4(a, sym):
        g = np.concatenate([sym * a[1::-1], a, sym * a[:-3:-1]])
        return g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:]
    y = [hs.astype(complex), np.zeros((2 * N - 1, B), complex), np.zeros(hs.shape, complex)]
    um, hm, acc = np.zeros(B), np.full(B, 9.0), np.zeros(B, complex)
    n1 = int(round(tread / dt))
    for n in range(n1):
        t = n * dt
        if n >= n1 - npp:
            w = 1.5 * y[0].imag[-1] - 0.5 * y[0].imag[-2] - 1.5 * y[0].imag[0] + 0.5 * y[0].imag[1]
            acc += 0.5 * w * 1e30 * np.exp(-1j * W0 * t) * 2j / npp
        k1 = f(*y, t)
        k2 = f(*[a + 0.5 * dt * b for a, b in zip(y, k1)], t + 0.5 * dt)
        k3 = f(*[a + 0.5 * dt * b for a, b in zip(y, k2)], t + 0.5 * dt)
        k4 = f(*[a + dt * b for a, b in zip(y, k3)], t + dt)
        y = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4)]
        if filt:
            y[0] = y[0] - filt * d4(y[0], 1)
            y[1] = y[1] - filt * d4(np.concatenate([z1, y[1], z1]), -1)[1:-1]
        if n % every == 0:
            um = np.maximum(um, np.abs(y[1].real / (0.5 * (y[0][1:] + y[0][:-1]).real)).max(0))
            hm = np.minimum(hm, y[0].real.min(0))
    out = []
    for i in range(n0):
        a, b = acc[2 * i], acc[2 * i + 1]
        M = np.array([[a.real, b.real], [a.imag, b.imag]])
        sv = np.linalg.svd(M, compute_uv=False) if np.isfinite(M).all() else [np.nan, np.nan]
        out.append((float(sv[0]), float(sv[1]), float(um[2 * i]), float(hm[2 * i])))
    return out, npp


H = os.path.dirname(os.path.abspath(__file__))
RUNB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0)])


def cell(name):
    return RUNB if name == "B" else json.load(open(H + "\\" + name))["best"]["row"]


if __name__ == "__main__":
    base = cell(sys.argv[1])
    t = time.time()
    print("free waves (THz, decay per unit, parity) of", sys.argv[1], base["len"])
    fw = lambda r, **kw: "  ".join("%s%.3f (%.3f)" % ("+" if s > 0 else "-", f, d) for f, d, s in free_waves(r, **kw)[:5])
    print("  local, 10 nm:", fw(dict(base, model="local", kw=10)))
    print("  local, 60 nm:", fw(dict(base, model="local", kw=60)))
    print("  nonlocal    :", fw(dict(base, model="nonlocal")), " finer:", fw(dict(base, model="nonlocal"), N=120, sub=6, fine=0.4), " slab 10 nm:", fw(dict(base, model="nonlocal"), tm=10.0), " eps ratio 2.1:", fw(dict(base, model="nonlocal"), ax=2.1))
    print("%.0f s" % (time.time() - t))
