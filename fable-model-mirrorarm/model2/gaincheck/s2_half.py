# -*- coding: utf-8 -*-
"""Fast program for the search of claim 1 (second sitting): closed mirrored cells under law G, many cells at once.  Right half only:  the pumped even state (real fields) and, beside it, a small odd wave in the exact linearisation of the same differences.
The differences are those of my fd2.py (density and stress in the cells, momentum per carrier on the faces, energy kept in space), so the two programs must agree to rounding; the derivatives are worked out by hand:
   X^2 = p^2/(v^2 H),  s = sqrt(X^4 + 4) = G^2 + G^-2,  G^2 = (X^2 + s)/2
   u = p/(sqrt(H) G);   du/dp = 2/(sqrt(H) G^3 s);   du/dH = -u/(H G^2 s)
   q = H u;   dq/dp = H du/dp;   dq/dH = u G^2/s
   k = v^2 sqrt(H) (G - 1);   dk/dp = dq/dH;   dk/dH = v^2/(2 sqrt(H)) (2/(G s) - 1)
A cell is a row of numbers: dT, dS, dB (nm), l1, l2, l3 (nm: inner S gate, gap, outer S gate, per half), T (level of the top gate), aSi, phSi, aSo, phSo, aT, phT (voltages at 2 THz in form V, degrees), tau factor (1 = 0.85 ps)."""
import math
import sys
import time

import numpy as np

from model2 import *

NAMES = ("dT", "dS", "dB", "l1", "l2", "l3", "T", "aSi", "phSi", "aSo", "phSo", "aT", "phT", "ft")


class Half:
    def __init__(self, c, N=48, filt=0.004, ty=np.float32, npp=None, ramp=4.0, cfl=1.0, kw=10.0, nu0=NU0, harm=2):
        c = np.atleast_2d(np.asarray(c, float))
        if c.shape[1] == 13:
            c = np.concatenate([c, np.ones((len(c), 1))], 1)
        self.c, self.N, self.filt, self.ty, self.ramp, self.harm = c, N, ty(filt), ty, ramp, harm
        B = self.B = len(c)
        dT, dS, dB, l1, l2, l3, T = c.T[:7]
        L = (l1 + l2 + l3) / LU
        dx = self.dx = L / N
        b0, b1 = l1 / LU, (l1 + l2) / LU
        x = (np.arange(N) + 0.5)[:, None] * dx
        w = kw / LU / (2 * math.atanh(0.8))
        f = step(x - b0, w) - step(x - b1, w)                                       # as model2.gap_share for x > 0
        gS, gG = g_of(1 / (1 / dT + 1 / dS)), g_of(1 / (1 / dT + 1 / (dS + dB)))
        tS, tG = (1 / dT) / (1 / dT + 1 / dS), (1 / dT) / (1 / dT + 1 / (dS + dB))
        hs = np.repeat((1 + T)[None], N, 0)
        m = np.sqrt(hs)
        KS, KG = stiff(hs, gS), stiff(hs, gG)
        K = KS + (KG - KS) * f
        K1 = stiff(1.0, gS)
        rT = 1 + (tG / tS - 1) * f
        E_ = m * K - VF_ ** 2 / (2 * m)
        self.hs = hs
        self.E, self.c0 = E_.astype(ty), (-m * VF_ ** 2 - E_ * hs).astype(ty)
        WSi, WSo = step(x + b0) - step(x - b0), step(x - b1) + step(-x - b1)
        sn, cs = np.zeros((N, B)), np.zeros((N, B))
        for a, ph, W in ((c[:, 7], c[:, 8], WSi), (c[:, 9], c[:, 10], WSo), (c[:, 11], c[:, 12], rT)):
            sn += K1 * a * np.cos(np.radians(ph)) * W
            cs += K1 * a * np.sin(np.radians(ph)) * W
        self.Vs, self.Vc = sn.astype(ty), cs.astype(ty)
        self.idx = (1 / dx).astype(ty)
        self.mdx = (m[0] / dx).astype(ty)                                           # uniform rest density: m is one number per cell
        self.it = (1 / (TAU * c[:, 13])).astype(ty)
        self.nup = nu0 / TEE
        self.nx = (self.nup / dx).astype(ty)
        cmax = 0.30 + np.sqrt((K * hs * 1.5).max(0) + self.nup)
        self.npp = npp or 8 * int(math.ceil(T0 / (cfl * (dx / cmax).min() * 1.25) / 8))
        self.dt = T0 / self.npp
        z = lambda k: np.zeros((k, B), ty)
        self.y = [hs.astype(ty), z(N - 1), z(N)]
        xf = np.arange(N)[:, None] * dx
        self.w1, self.w2 = np.sin(0.5 * np.pi * x / L), np.cos(0.5 * np.pi * xf / L)
        self.w3, self.w4 = np.sin(1.5 * np.pi * x / L), np.cos(1.5 * np.pi * xf / L)
        self.o = [(self.w1 / K).astype(ty), (0.3 * self.w2).astype(ty), z(N)]
        self.n = 0
        self.dead = np.zeros(B, bool)

    def rates(self, y, o, t):
        ty = self.ty
        h, p, P = y
        a, b, c = o                                                                # odd wave: density, momentum (faces 0 ... N-1), stress
        v2, half, idx = ty(VF_ ** 2), ty(0.5), self.idx
        H = half * (h[1:] + h[:-1])
        rH = np.sqrt(H)
        X2 = p * p / (v2 * H)
        s = np.sqrt(X2 * X2 + ty(4))
        G2 = half * (X2 + s)
        G = np.sqrt(G2)
        u = p / (rH * G)
        k = v2 * rH * (G - ty(1))
        env = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
        th = self.harm * W0 * t
        rh = np.sqrt(h)
        Bc = v2 * rh + self.E * h + self.c0 - ty(env * math.sin(th)) * self.Vs - ty(env * math.cos(th)) * self.Vc
        Bc[:-1] += half * k
        Bc[1:] += half * k
        q = H * u
        mH = self.mdx / H
        dPf = P[1:] - P[:-1]
        dp = (Bc[:-1] - Bc[1:]) * idx + mH * dPf - p * self.it
        q = q * idx
        dh = np.empty_like(h)
        dh[0], dh[-1] = -q[0], q[-1]
        np.subtract(q[:-1], q[1:], out=dh[1:-1])
        du = np.empty_like(h)
        du[0], du[-1] = u[0], -u[-1]
        np.subtract(u[1:], u[:-1], out=du[1:-1])
        dP = self.nx * h * du - P * ty(1 / TEE)
        # ---- odd wave
        Ho = half * (a[1:] + a[:-1])
        bi = b[1:]
        iGs = ty(1) / (G2 * s)
        uo = ty(2) / (rH * G) * iGs * bi - u / H * iGs * Ho
        qH = u * G2 / s
        qo = H * uo + u * Ho
        ko = qH * bi + half * v2 / rH * (ty(2) / (G * s) - ty(1)) * Ho
        Bo = (half * v2 / rh + self.E) * a
        Bo[:-1] += half * ko
        Bo[1:] += half * ko
        u0 = b[0] / rh[0]                                                          # face at x = 0: no even flow there, the density of the odd wave is zero
        q0 = b[0] * rh[0]
        db = np.empty_like(b)
        db[1:] = (Bo[:-1] - Bo[1:]) * idx + mH * (c[1:] - c[:-1]) - mH / H * Ho * dPf - bi * self.it
        db[0] = -ty(2) * Bo[0] * idx + ty(2) * self.mdx / h[0] * c[0] - b[0] * self.it
        da = np.empty_like(a)
        da[0], da[-1] = (q0 - qo[0]) * idx, qo[-1] * idx
        np.multiply(qo[:-1] - qo[1:], idx, out=da[1:-1])
        duo = np.empty_like(a)
        duo[0], duo[-1] = uo[0] - u0, -uo[-1]
        np.subtract(uo[1:], uo[:-1], out=duo[1:-1])
        dc = self.nx * (a * du + h * duo) - c * ty(1 / TEE)
        self.u = u
        return [dh, dp, dP], [da, db, dc]

    @staticmethod
    def d4(g):
        return g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:]

    def smooth(self):
        f, (h, p, P), (a, b, c) = self.filt, self.y, self.o
        z = np.zeros((1, self.B), self.ty)
        h -= f * self.d4(np.concatenate([h[1::-1], h, h[:-3:-1]]))                     # even at both walls
        q = np.concatenate([z, p, z])
        p -= f * self.d4(np.concatenate([-q[2:0:-1], q, -q[-2:-4:-1]]))[1:-1]          # p: odd at both walls (on the faces: p(-j) = -p(j))
        a -= f * self.d4(np.concatenate([-a[1::-1], a, a[:-3:-1]]))                    # odd at the middle, even at the wall
        q = np.concatenate([b, z])
        b -= f * self.d4(np.concatenate([q[2:0:-1], q, -q[-2:-4:-1]]))[:-1]

    def step1(self):
        dt, ty = self.dt, self.ty
        t = self.n * dt
        y, o = self.y, self.o
        ky, ko = self.rates(y, o, t)
        self.u1 = self.u
        sy, so = [a.copy() for a in ky], [a.copy() for a in ko]
        for f, w in ((0.5, 2), (0.5, 2), (1.0, 1)):
            ky, ko = self.rates([a + ty(f * dt) * b for a, b in zip(y, ky)], [a + ty(f * dt) * b for a, b in zip(o, ko)], t + f * dt)
            for a, b in zip(sy, ky):
                a += ty(w) * b
            for a, b in zip(so, ko):
                a += ty(w) * b
        for a, b in zip(y, sy):
            a += ty(dt / 6) * b
        for a, b in zip(o, so):
            a += ty(dt / 6) * b
        if self.filt:
            self.smooth()
        self.n += 1

    def check(self):
        bad = ~np.isfinite(self.y[1]).all(0) | ~(self.y[0].min(0) > 0.02) | ~np.isfinite(self.o[0]).all(0) | (np.abs(self.o[0]).max(0) > 1e12)
        if bad.any():
            self.dead |= bad
            for i, a in enumerate(self.y):
                a[:, bad] = self.hs[:, bad] if i == 0 else 0
            for a in self.o:
                a[:, bad] = 1e-3
            self.Vs[:, bad], self.Vc[:, bad] = 0, 0

    def run(self, nset=22, nmes=10, scale=True):
        """growth of the odd wave per period: rate (largest multiplier of a two-term recursion over the last nmes periods), mean (plain mean over them), turn; largest steady speed and lowest density over the last 3 periods, largest speed while switching on"""
        seq, lg = [], np.zeros(self.B)
        um, hm, urun = np.zeros(self.B), np.full(self.B, 9.0), np.zeros(self.B)
        tot = nset + nmes
        for per in range(tot):
            if per == tot - 3:
                um[:], hm[:] = 0, 9
            for i in range(self.npp):
                self.step1()
                if i % 2 == 0:
                    v = np.abs(self.u1).max(0)
                    um = np.fmax(um, v)
                    hm = np.fmin(hm, self.y[0].min(0))
                if i % 16 == 0:
                    self.check()
            urun = np.fmax(urun, um)
            a, b = self.o[0].astype(float), self.o[1].astype(float)
            x = np.stack([(self.w1 * a).sum(0), (self.w2 * b).sum(0), (self.w3 * a).sum(0), (self.w4 * b).sum(0)]) / self.N
            nn = np.maximum(np.sqrt((x[:2] ** 2).sum(0)), 1e-30)
            seq.append(x / nn)
            lg = lg + np.log(nn)
            seq[-1] = (seq[-1], lg.copy())
            for q in self.o:
                q /= nn.astype(self.ty)
        rate, turn, mean = np.full(self.B, np.nan), np.full(self.B, np.nan), np.full(self.B, np.nan)
        S = np.array([s[0] for s in seq[-nmes - 1:]])                                  # [periods, 4, B]
        LG = np.array([s[1] for s in seq[-nmes - 1:]])
        for b in range(self.B):
            if self.dead[b]:
                continue
            y = S[:, :, b] * np.exp(LG[:, b] - LG[0, b])[:, None]
            A, r = [], []
            for n in range(len(y) - 2):
                s = np.abs(y[n:n + 3]).max()
                for j in range(4):
                    A.append([y[n + 1, j] / s, y[n, j] / s]), r.append(y[n + 2, j] / s)
            co = np.linalg.lstsq(np.array(A), np.array(r), rcond=None)[0]
            z = np.roots([1, -co[0], -co[1]])
            k = np.argmax(np.abs(z))
            rate[b], turn[b] = math.log(max(abs(z[k]), 1e-9)), math.degrees(math.atan2(z[k].imag, z[k].real))
            mean[b] = (LG[-1, b] - LG[0, b]) / nmes
            # a wave in step with the pump: one real multiplier; the second root of the recursion is then undetermined and can come out large and false (seen once, turn 180 degrees). Then the plain mean counts.
            sgn = np.sign(S[-nmes:, 0, b])
            if min(abs(turn[b]), 180 - abs(turn[b])) < 2 and (np.all(sgn == sgn[0]) or np.all(sgn[1:] == -sgn[:-1])):
                rate[b], turn[b] = mean[b], 0.0 if np.all(sgn == sgn[0]) else 180.0
        return dict(rate=rate, turn=turn, mean=mean, speed=um, hmin=hm, speed_run=urun, dead=self.dead.copy())


def _part(a):
    c, kw, nset, nmes = a
    return Half(c, **kw).run(nset, nmes)


def evaluate(c, block=128, nset=22, nmes=10, pool=None, parts=2, **kw):
    """growth rates and the rest of many cells;  pool: a multiprocessing pool (each process takes its share), else one block after the other"""
    c = np.atleast_2d(c)
    n = parts if pool is not None and len(c) >= parts else max(1, int(math.ceil(len(c) / block)))
    jobs = [(q, kw, nset, nmes) for q in np.array_split(c, n)]
    out = list(pool.map(_part, jobs)) if pool is not None else [_part(j) for j in jobs]
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}

BEST_D = [68.5, 5.4, 81.0, 287.8, 414.7, 20.3, -0.031, 0.283, 0.0, 0.232, 274.0, 0.0, 0.0]          # lane D's best closed cell
RUN_B_ = [28, 6, 50, 339.50314133528735, 201.97824595939963, 57.79712706354892, 0.224178726536608, 0, 0, 0.3512137769964725, 0, 0, 0]


def scaled(c, s, ft=1.0):
    c = list(c)[:13] + [ft]
    for k in (7, 9, 11):
        c[k] *= s
    return c


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "test":                                                              # against fd2.py (same differences, complex step) with the same steps, and against the spectral elements
        from fd2 import FD, fd_rates
        from tdg2 import A_B, BEST, DR_BEST, RUN_B, driven
        N = 60
        cells = [scaled(BEST_D, 1.0), scaled(RUN_B_, 1.0), scaled(BEST_D, 0.0)]
        rows = [driven(BEST, DR_BEST, 1.0), driven(RUN_B, (("So", 2, A_B, 0.0),), 1.0), driven(BEST, DR_BEST, 0.0)]
        env = {"cw": lambda t: 1.0 if t >= 4 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 4))}
        A = Half(cells, N=N, filt=0.004, ty=np.float64, npp=480)
        F = FD(rows, N=N, cplx=True, filt=0.004, envs=env)
        F.npp, F.dt = 480, T0 / 480
        F.y[0] = F.y[0] + 1e-30j * np.concatenate([-A.o[0][::-1], A.o[0]])
        F.y[1] = F.y[1] + 1e-30j * np.concatenate([A.o[1][:0:-1], A.o[1]])
        for i in range(3 * 480):
            A.step1(), F.step1()
        e = [np.abs(A.y[0] - F.y[0].real[N:]).max(0), np.abs(A.y[1] - F.y[1].real[N:]).max(0), np.abs(A.o[0] - F.y[0].imag[N:] / 1e-30).max(0) / np.abs(A.o[0]).max(0), np.abs(A.o[1] - F.y[1].imag[N - 1:] / 1e-30).max(0) / np.abs(A.o[1]).max(0)]
        print("half program against fd2.py after 3 periods, 60 cells: largest difference of density %s, momentum %s; odd wave (relative) %s, %s" % tuple(np.array2string(x, precision=1) for x in e), flush=True)
        for ty in (np.float64, np.float32):
            for N in (48, 84):
                tic = time.time()
                r = evaluate([scaled(BEST_D, s) for s in (0, 0.95, 1.0)] + [scaled(RUN_B_, 1.0)] + [scaled(BEST_D, 1.0, f) for f in (0.4 / 0.85, 0.6 / 0.85)], N=N, ty=ty)
                print("%s N %d: rate %s | speed %s | density %s | %.1f s" % (ty.__name__, N, np.round(r["rate"], 4), np.round(r["speed"], 4), np.round(r["hmin"], 3), time.time() - tic), flush=True)
        c = np.repeat([scaled(BEST_D, 1.0)], 128, 0)
        A = Half(c, N=48)
        tic = time.time()
        for _ in range(100):
            A.step1()
        print("128 cells, N 48, float32: %.2f ms per step, %d steps per period" % (10 * (time.time() - tic), A.npp))
