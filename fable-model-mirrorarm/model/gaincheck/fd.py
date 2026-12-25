# -*- coding: utf-8 -*-
"""Checker's third way for closed mirrored cells: plain finite differences on a staggered grid (density and stress at the cell centres, flow at the faces), central, second order, Runge-Kutta 4.
The weak odd wave is carried as the imaginary part of the fields (complex step, 1e-30): that is the exact linearisation of the scheme itself.  Written from the equations; no line from another program.
filt: strength of a fourth-difference filter on h and q (0: none), per time step."""
import json
import sys
import time

import numpy as np

from model import *


def fd_rates(rows, N=120, nper=30, last=6, filt=0.0, cfl=0.9, every=4):
    B = len(rows)
    L = np.array([sum(r["len"]) / LU for r in rows])
    dx = L / N
    xc = ((np.arange(2 * N) + 0.5) - N)[:, None] * dx
    xf = (np.arange(1, 2 * N) - N)[:, None] * dx                                # inner faces
    cs, names = [], []
    for b, r in enumerate(rows):
        r = dict(r, gates=sorted({d[0] for d in r["dr"]}))
        assert r.get("kw", 0) > 0
        cs.append(coefficients(r, xc[:, b], np.zeros(2 * N)))
    hs, m, K = [np.stack([c[i] for c in cs], 1) for i in range(3)]
    mK = m * K
    imf = 2 / (m[1:] + m[:-1])
    ch = {}
    for b, r in enumerate(rows):
        for e, k, a, ph, *_ in r["dr"]:
            if a:
                ch.setdefault((k, "s"), np.zeros_like(hs))[:, b] += a * math.cos(math.radians(ph)) * cs[b][3][e]
                ch.setdefault((k, "c"), np.zeros_like(hs))[:, b] += a * math.sin(math.radians(ph)) * cs[b][3][e]
    it = np.array([1 / r.get("tau", TAU) for r in rows])
    nup = np.array([r.get("nu0", NU0) for r in rows]) / TEE
    cmax = 0.45 + np.sqrt((K * hs * 1.5).max(0) + nup)
    npp = 16 * int(math.ceil(T0 / (cfl * (dx / cmax).min() * 1.2) / 16))
    dt = T0 / npp

    def V(t):
        env = 1.0 if t >= 6 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 6))
        s = 0.0
        for (k, q), v in ch.items():
            s = s + v * (env * (math.sin(k * W0 * t) if q == "s" else math.cos(k * W0 * t)))
        return s

    def f(h, q, P, t):
        qq = np.concatenate([np.zeros((1, B)), q, np.zeros((1, B))])
        phi = mK * (h - hs) - V(t)
        hf = 0.5 * (h[1:] + h[:-1])
        u = q / hf
        uu = np.concatenate([np.zeros((1, B)), u, np.zeros((1, B))])
        qc = 0.5 * (qq[1:] + qq[:-1])
        T = qc * qc / h - P
        return -(qq[1:] - qq[:-1]) / dx, -(T[1:] - T[:-1]) / dx - hf * imf * (phi[1:] - phi[:-1]) / dx - q * it, nup * h * (uu[1:] - uu[:-1]) / dx - P / TEE, None

    def d4(a, sym):
        g = np.concatenate([sym * a[1::-1], a, sym * a[:-3:-1]])
        return g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:]
    xi = xc / L
    h = hs + 1e-30j * np.sin(0.5 * np.pi * xi) / K
    q = 1e-30j * 0.3 * np.cos(0.5 * np.pi * xf / L)
    P = np.zeros_like(h)
    y = [h.astype(complex), q.astype(complex), P.astype(complex)]
    g, um, hm = [], np.zeros(B), np.full(B, 9.0)
    n = 0
    w1, w2 = np.sin(0.5 * np.pi * xi), np.cos(0.5 * np.pi * xf / L)                # smooth parts of the odd wave: ripples of the grid do not count
    norm = lambda y: np.sqrt((w1 * y[0].imag).sum(0) ** 2 + (w2 * y[1].imag).sum(0) ** 2)
    n0 = norm(y)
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
                y[1] = y[1] - filt * d4(np.concatenate([np.zeros((1, B)), y[1], np.zeros((1, B))]), -1)[1:-1]
            n += 1
            if i % every == 0:
                um = np.maximum(um, np.abs(y[1].real / (0.5 * (y[0][1:] + y[0][:-1]).real)).max(0))
                hm = np.minimum(hm, y[0].real.min(0))
        n1 = norm(y)
        g.append(np.log(n1 / n0))
        n0 = n1
        bad = ~np.isfinite(n1) | (hm < 0.02)
        for b in np.where(bad)[0]:
            y[0][:, b], y[1][:, b], y[2][:, b] = hs[:, b], 0, 0
            for v in ch.values():
                v[:, b] = 0
    g = np.array(g)
    return dict(rate=g[-last:].mean(0), spread=np.ptp(g[-last:], 0), speed=um, hmin=hm, npp=npp)


if __name__ == "__main__":
    src = sys.argv[1]
    if src == "B":
        base = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0)])
    else:
        base = json.load(open(src))["best"]["row"]
    fac = [float(v) for v in sys.argv[2:]] or [1.0, 0.9]
    import os
    KWS = [float(v) for v in os.environ.get('FD_KW', '20').split(',')]
    rows = [dict(base, kw=k, dr=[(d[0], d[1], d[2] * s, d[3]) for d in base["dr"]]) for k in KWS for s in fac]
    fac = [(k, s) for k in KWS for s in fac]
    for N, filt in ((120, 0.002), (180, 0.0005), (180, 0.002), (240, 0.001)):
        t = time.time()
        r = fd_rates(rows, N=N, filt=filt)
        print("N %d per half, filter %g, %d steps per period, %.0f s: " % (N, filt, r["npp"], time.time() - t) + "; ".join("step %g nm x %.2f rate %.4f (spread %.4f) speed %.3f lowest density %.2f" % (*s, r["rate"][i], r["spread"][i], r["speed"][i], r["hmin"][i]) for i, s in enumerate(fac)), flush=True)
