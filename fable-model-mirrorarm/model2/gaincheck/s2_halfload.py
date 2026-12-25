# -*- coding: utf-8 -*-
"""Closed pumped cell with the next gate as load, in my fast program (second sitting): right half, pumped even state and exactly linearised odd wave, law G.
At the end x = L the sheet goes through R (57.2 ohm um) into a wire with the capacitance X of an S gate as large as the cell's own outer S gate (other plate at rest), as in claim 2; the whole head is kept:
     U + z x = B_N - (m/h_N) P_N ,   B_N = static part + (k(inner face) + k_w)/2 ,   k_w = v^2 sqrt(h_N) (G_w - 1) ,  G_w = (1 - (x/(h_N v))^2)^(-1/4) ;   dU/dt = x/X ;   x: flow out of the sheet
Linearised for the odd wave:  z dx = dB_N(inner) + (dk_w/dh dh + dk_w/dx dx)/2 - m dP/h + m P dh/h^2 - dU .
The merit of a search is the growth rate of the odd wave of the loaded cell under a steady pump."""
from s2_half import *


class HalfLoad(Half):
    def __init__(self, c, R=57.2, load=1.0, **kw):
        super().__init__(c, **kw)
        c = self.c
        self.z = np.broadcast_to(np.asarray(R / ZU, float), (self.B,)).astype(self.ty)
        X = load * EPS0 * EPSZ / (c[:, 1] * 1e-9) * V0 / (E * 1e16) * c[:, 5] / LU
        self.iX = (1 / X).astype(self.ty)
        self.m1 = np.sqrt(self.hs[-1]).astype(self.ty)
        self.y.append(np.zeros((1, self.B), self.ty))                                  # potential of the wire, even state
        self.o.append(np.zeros((1, self.B), self.ty))                                  # the same, odd wave
        self.x = np.zeros(self.B, self.ty)

    def rates(self, y, o, t):
        ty = self.ty
        h, p, P, U = y
        a, b, c, Uo = o
        v2, half, idx, one = ty(VF_ ** 2), ty(0.5), self.idx, ty(1)
        H = half * (h[1:] + h[:-1])
        rH = np.sqrt(H)
        X2 = p * p / (v2 * H)
        s = np.sqrt(X2 * X2 + ty(4))
        G2 = half * (X2 + s)
        G = np.sqrt(G2)
        u = p / (rH * G)
        k = v2 * rH * (G - one)
        env = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
        th = self.harm * W0 * t
        rh = np.sqrt(h)
        Bc = v2 * rh + self.E * h + self.c0 - ty(env * math.sin(th)) * self.Vs - ty(env * math.cos(th)) * self.Vc
        Bc[:-1] += half * k
        Bc[1:] += half * k
        # the end: flow x into the wire
        hN, rN, PN = h[-1], rh[-1], P[-1]
        st = Bc[-1] - self.m1 / hN * PN - U[0]
        x = self.x
        for _ in range(3):
            w = np.clip(x / hN / ty(VF_), ty(-0.985), ty(0.985))
            Gw = (one - w * w) ** ty(-0.25)
            kw, kx = v2 * rN * (Gw - one), half * w * ty(VF_) * Gw ** 5 / rN
            x = x - (self.z * x - st - half * kw) / (self.z - half * kx)
        self.x = x
        w = np.clip(x / hN / ty(VF_), ty(-0.985), ty(0.985))
        Gw = (one - w * w) ** ty(-0.25)
        G5 = Gw ** 5
        kw, kx, kh = v2 * rN * (Gw - one), half * w * ty(VF_) * G5 / rN, v2 / (ty(2) * rN) * (Gw - one - w * w * G5)
        Bc[-1] += half * kw
        q = H * u
        mH = self.mdx / H
        dPf = P[1:] - P[:-1]
        dp = (Bc[:-1] - Bc[1:]) * idx + mH * dPf - p * self.it
        dh = np.empty_like(h)
        dh[0], dh[-1] = -q[0] * idx, (q[-1] - x) * idx
        dh[1:-1] = (q[:-1] - q[1:]) * idx
        uw = x / hN
        du = np.empty_like(h)
        du[0], du[-1] = u[0], uw - u[-1]
        np.subtract(u[1:], u[:-1], out=du[1:-1])
        dP = self.nx * h * du - P * ty(1 / TEE)
        # ---- odd wave
        Ho = half * (a[1:] + a[:-1])
        bi = b[1:]
        iGs = one / (G2 * s)
        uo = ty(2) / (rH * G) * iGs * bi - u / H * iGs * Ho
        qH = u * G2 / s
        qo = H * uo + u * Ho
        ko = qH * bi + half * v2 / rH * (ty(2) / (G * s) - one) * Ho
        Bo = (half * v2 / rh + self.E) * a
        Bo[:-1] += half * ko
        Bo[1:] += half * ko
        aN = a[-1]
        xo = (Bo[-1] - self.m1 / hN * c[-1] + self.m1 * PN / (hN * hN) * aN - Uo[0] + half * kh * aN) / (self.z - half * kx)
        Bo[-1] += half * (kx * xo + kh * aN)
        u0, q0 = b[0] / rh[0], b[0] * rh[0]
        db = np.empty_like(b)
        db[1:] = (Bo[:-1] - Bo[1:]) * idx + mH * (c[1:] - c[:-1]) - mH / H * Ho * dPf - bi * self.it
        db[0] = -ty(2) * Bo[0] * idx + ty(2) * self.mdx / h[0] * c[0] - b[0] * self.it
        da = np.empty_like(a)
        da[0], da[-1] = (q0 - qo[0]) * idx, (qo[-1] - xo) * idx
        da[1:-1] = (qo[:-1] - qo[1:]) * idx
        duo = np.empty_like(a)
        duo[0], duo[-1] = uo[0] - u0, xo / hN - x / (hN * hN) * aN - uo[-1]
        np.subtract(uo[1:], uo[:-1], out=duo[1:-1])
        dc = self.nx * (a * du + h * duo) - c * ty(1 / TEE)
        self.u = np.concatenate([u, uw[None]])
        return [dh, dp, dP, (x * self.iX)[None]], [da, db, dc, (xo * self.iX)[None]]

    def smooth(self):
        """as s2_fd3.py: D2'D2; mirror image at the middle, nothing beyond the end"""
        f, (h, p, P, U), (a, b, c, Uo) = self.filt, self.y, self.o
        z = np.zeros((1, self.B), self.ty)

        def d4(g2, g):                                                                 # g2: two ghost points to the left; second differences at -1 ... n-2, zero at the last point
            e = np.concatenate([g2, g])
            s = e[2:] - ty2 * e[1:-1] + e[:-2]                                          # at the points -1, 0, ..., n-2
            s = np.concatenate([s, z, z])                                              # n-1, n
            return s[2:] - ty2 * s[1:-1] + s[:-2]
        ty2 = self.ty(2)
        dh = d4(h[1::-1], h)
        q = np.concatenate([z, p])                                                     # faces 0 ... N-1
        dp = d4(-q[2:0:-1], q)[1:]
        da = d4(-a[1::-1], a)
        db = d4(b[2:0:-1], b)
        h -= f * dh
        p -= f * dp
        a -= f * da
        b -= f * db


def _partl(a):
    c, kw, nset, nmes = a
    return HalfLoad(c, **kw).run(nset, nmes)


def evaluate_load(c, block=128, nset=22, nmes=10, pool=None, parts=2, **kw):
    c = np.atleast_2d(c)
    n = parts if pool is not None and len(c) >= parts else max(1, int(math.ceil(len(c) / block)))
    jobs = [(q, kw, nset, nmes) for q in np.array_split(c, n)]
    out = list(pool.map(_partl, jobs)) if pool is not None else [_partl(j) for j in jobs]
    return {k: np.concatenate([o[k] for o in out]) for k in out[0]}


LOADED_ = [77.0, 7.9, 99.7, 179.5, 153.9, 94.3, 0.309, 0.172, 0, 0, 0, 0, 0]

if __name__ == "__main__":
    # test: lane D's loaded cell under a steady pump against the whole-cell program s2_fd3.py (complex step), and a vanishing load against the closed cell
    from s2_fd3 import FD3, rates3
    from tdg2 import DR_LOADED, LOADED, X_of, driven
    tic = time.time()
    ss = (0.0, 0.8, 1.0)
    r = evaluate_load([scaled(LOADED_, s) for s in ss], N=100, ty=np.float64, ramp=6.0, nset=24)
    print("fast program with load, 100 cells: rate %s, turn %s, speed %s, density %s | %.0f s" % (np.round(r["rate"], 4), np.round(r["turn"], 1), np.round(r["speed"], 4), np.round(r["hmin"], 3), time.time() - tic), flush=True)
    tic = time.time()
    LD = dict(X=X_of(7.9, 94.3), R=57.2)
    FD3.f0 = FD3.f
    o, q = None, None
    # whole cell, real fields: pumped state, then a small odd wave, its growth from period to period
    d = FD3([driven(dict(LOADED, load=LD), DR_LOADED, s) for s in ss], N=100, filt=0.004)
    xi = d.xc / d.L
    a = []
    um = np.zeros(d.B)
    for k in range(42):
        if k == 24:
            d.y[0] = d.y[0] + 1e-4 * np.sin(0.5 * np.pi * xi) / d.K
        if k == 39:
            um[:] = 0
        for i in range(d.npp):
            d.step1()
            if i % 4 == 0:
                um = np.maximum(um, d.speed().max(0))
        h = d.y[0]
        od = 0.5 * (h - h[::-1])
        v = 0.5 * (d.y[1] + d.y[1][::-1])
        a.append([(np.sin(0.5 * np.pi * xi) * od).sum(0), (np.cos(0.5 * np.pi * d.xf / d.L) * v).sum(0)])
    a = np.array(a)[30:]
    out = []
    from fd2 import ar2
    for j in range(d.B):
        zz = ar2(a[:, :, j])
        out.append((math.log(abs(zz[0])), math.degrees(np.angle(zz[0]))))
    print("whole cell s2_fd3.py, 100 cells: rate %s, turn %s, speed %s | %.0f s" % ([round(v[0], 4) for v in out], [round(v[1], 1) for v in out], np.round(um, 4), time.time() - tic), flush=True)
    r1 = evaluate_load([scaled(BEST_D, 1.0)], N=84, ty=np.float64, load=1e-4)
    r2 = evaluate([scaled(BEST_D, 1.0)], N=84, ty=np.float64)
    print("load x 0.0001 against the closed cell (lane D's best): %.4f, %.4f" % (r1["rate"][0], r2["rate"][0]))
