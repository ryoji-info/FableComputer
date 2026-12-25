# -*- coding: utf-8 -*-
"""Lane D, round 2, SECOND program (numpy, right half only: even state nonlinear, small odd wave exactly linearised around it).  Taken over from round 1's half.py (same lane), with law G of PLAN2 1.1,
the 10-nm edge of the stiffness (1.3), the contact rule of 1.2, a drift (for the test on the uniform channel) and a drive of the odd wave (one slot from rest).  No code is shared with gcell.py's rates.

Law G here: fields (h, p, P) and (h1, p1, P1).  At the faces  G^2 = (Y + sqrt(Y^2+4))/2, Y = p^2/(v^2 H), 1 - b^2 = G^-4, u = p/(sqrt(H) G), and with c = (1 - b^2)/(2 - b^2)
      du = 2c/(G sqrt(H)) dp - c u/H dH ,        q = H u
in the cells, from the mean p of the two faces (other than in gcell.py, which averages the kinetic part of the faces),
      B = v^2 sqrt(h) G - m_s v^2 + E_s (h - h_s) - V ,      dB = u/(2 - b^2) dp + [ v^2 G c / sqrt(h) + E_s ] dh .
Rows as in half.py (Si, So, T, TC, TO; hold = R ohm um shared by both halves, head only for law M) plus kappa, J (drift; then hold = 0 is the source end and the outer end carries J), X and Rc (load: a wire at the end, see gchain.py)."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcell
from gcell import CSM, F0, K_of, LU, MAIN, NU0, PART5, TAU, TEE, VF_, WID, ZU, stack_g, window      # constants and the closed form of the cell only

LIM = 0.386


def stp(x, w=WID):
    return 0.5 * (1 + np.tanh(x / w))


def ramp_env(ramp):
    return lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * t / ramp))


class Half:
    def __init__(self, rows, m=3, f0=F0, dt_factor=1.0, ramp=6.0, sm=0.2, npp=None, n=None, prec="f8", law=None, kw=None, env=None, cfl=1.3):
        """m: 8 m, 5 m, 8 m cells in the three stretches;  n: n cells in all, shared out in proportion to the lengths (at least 3 per stretch);  prec "f4": single precision (searches only)"""
        self.law, self.kw = law or gcell.LAW, gcell.KW if kw is None else kw
        self.rows, self.m, self.f0 = rows, m, f0
        B = self.B = len(rows)
        Ls = np.array([r.get("len", MAIN) for r in rows], float).T / LU
        if n is None:
            N = np.repeat(np.array([[8 * m], [5 * m], [8 * m]]), B, 1)
        else:
            N = np.maximum(3, np.rint(n * Ls / Ls.sum(0)).astype(int))
            for b in range(B):
                while N[:, b].sum() < n:
                    N[np.argmax(Ls[:, b] / N[:, b]), b] += 1
                while N[:, b].sum() > n:
                    N[np.argmin(np.where(N[:, b] > 3, Ls[:, b] / N[:, b], 9e9)), b] -= 1
        n = self.n = int(N[:, 0].sum())
        j = np.arange(n)[:, None]
        gap = (j >= N[0]) & (j < N[0] + N[1])
        dx = self.dx = np.where(j < N[0], Ls[0] / N[0], np.where(gap, Ls[1] / N[1], Ls[2] / N[2]))
        self.xf = np.concatenate([np.zeros((1, B)), np.cumsum(dx, 0)])
        self.xc = 0.5 * (self.xf[1:] + self.xf[:-1])
        self.b0, self.b1, self.L = Ls[0], Ls[0] + Ls[1], Ls.sum(0)
        gS, gG, tS, tG = np.array([stack_g(r.get("stack", (5, 5, 5))) for r in rows]).T
        self.gS = gS
        self.tc = np.array([r.get("tc", 0.0) for r in rows]) / LU
        lev = lambda e: np.array([r.get("lev", {}).get(e, 0.0) for r in rows])
        el = [e for e in ("Si", "So", "T", "TC", "TO") if np.any(lev(e))]
        hsc = 1 + sum((lev(e) * self.W(e, self.xc) for e in el), np.zeros((n, B)))
        hsf = 1 + sum((lev(e) * self.W(e, self.xf) for e in el), np.zeros((n + 1, B)))
        self.hs, self.mc = hsc, np.sqrt(hsc)
        imf = 1 / np.sqrt(hsf)
        if self.kw > 0:
            w = self.kw / LU / (2 * math.atanh(0.8))
            fg = stp(self.xc - self.b0, w) - stp(self.xc - self.b1, w)
        else:
            fg = gap.astype(float)
        K = K_of(hsc, gS) + (K_of(hsc, gG) - K_of(hsc, gS)) * fg
        self.K, self.mK, self.KS = K, self.mc * K, K_of(np.ones(B), gS)
        self.rt = 1 + (tG / tS - 1) * fg
        self.mK0 = np.sqrt(hsf[0]) * K_of(hsf[0], gS)
        self.hsf0 = hsf[0]
        self.tau = np.array([r.get("tau", TAU) for r in rows], float)
        self.nu = np.array([r.get("nu0", NU0) for r in rows], float) / TEE
        self.idx = 1 / dx
        self.dxf = 0.5 * (dx[1:] + dx[:-1])
        self.idxf = 1 / self.dxf
        self.wl, self.wr = dx[1:] / (dx[1:] + dx[:-1]), dx[:-1] / (dx[1:] + dx[:-1])
        gc, lc = np.array([r.get("gc", 0.0) for r in rows]), np.array([max(r.get("lc", 0.0), 1e-6) for r in rows]) / LU
        p = stp(self.xc + lc / 2) - stp(self.xc - lc / 2)
        pf = stp(self.xf + lc / 2) - stp(self.xf - lc / 2)
        nrm = 2 * (p * dx).sum(0)
        self.G = gc * p / nrm if gc.any() else None
        new = gcell.CONT == "new"
        mom = [{"plan": (0.0, 0.0), "real": (0.0, 1.0)}.get(r.get("mom", "real" if new else "plan"), r.get("mom")) for r in rows]
        self.bi, self.bo = np.array([float(a[0]) for a in mom]), np.array([float(a[1]) for a in mom])
        self.realany = bool((self.bi != 0).any() or (self.bo != 0).any()) and self.G is not None
        kap = np.array([r.get("kappa", gcell.KAPPA if new else 0.0) for r in rows], float)
        self.itf = 1 / self.tau + kap * gc * pf / nrm * VF_ ** 2 / (2 * np.sqrt(hsf))                # friction at the faces, with the exchange under a contact
        self.has = np.array([r.get("hold") is not None for r in rows])
        self.zh = np.array([2 * (r.get("hold") or 0.0) for r in rows]) / ZU / self.mK0
        head = [r.get("head", (0.0, 0.0)) for r in rows]
        self.ci, self.co, self.K0 = np.array([float(a[0]) for a in head]), np.array([float(a[1]) for a in head]), self.mK0 / np.sqrt(hsf[0])
        self.anyhead = bool((self.ci != 0).any() or (self.co != 0).any())
        self.w0 = 2 * math.pi * f0
        self.ch = {}
        amp = 0.0
        for b, r in enumerate(rows):
            amp = max(amp, sum(abs(d[2]) for d in r.get("dr", [])))
            for e, k, a, ph, _ in r.get("dr", []):
                if a == 0:
                    continue
                w, we = self.We(e, self.xc, b), self.We(e, self.xf[:1], b)[0]
                V = r.get("form", "V") == "V"
                pot = w * (self.rt[:, b] if e[0] == "T" else 1.0) * self.KS[b] if V else w * self.mK[:, b]
                end = we * self.KS[b] / self.mK0[b] if V else we
                for c_, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                    if (k, c_) not in self.ch:
                        self.ch[k, c_] = [np.zeros((n, B)), np.zeros(B)]
                    self.ch[k, c_][0][:, b] += a * c * pot
                    self.ch[k, c_][1][b] += a * c * end
        self.env = env or ramp_env(ramp)
        T0 = 1 / f0
        dxm = dx.min()
        st = max(1e-9, float((self.G * self.mK).max() * dxm) if self.G is not None else 0.0, float((4 * np.array([(r.get("hold") or 0.0) for r in rows]) / ZU * 1.35).max()))
        cm = np.sqrt(K * (hsc + min(0.6, 1.5 * amp)) + NU0 / TEE) + min(0.35, amp)
        self.npp = npp or int(math.ceil(T0 / min(dt_factor * dxm / CSM, 1.8 * dxm / st, dt_factor * cfl * float((dx / cm).min()))))
        self.npp_rows = T0 / np.minimum(np.minimum(dt_factor * dx.min(0) / CSM, 1.8 * dxm / st), dt_factor * cfl * (dx / cm).min(0))      # what each row alone would need (searches sort by it)
        self.dt = T0 / self.npp
        self.smh, self.smq = sm * CSM / 16 / self.KS * self.idx, sm * CSM / 16 / dx.mean(0)
        self.i0, self.iT = 2 * self.idx[0], 1 / TEE
        self.D0 = self.hs * self.mK
        self.imfi, self.imf0, self.mfi, self.mf0 = imf[1:-1] * self.idxf, imf[0], 1 / imf[1:-1], 1 / imf[0]
        # law G
        self.Es = self.mK - VF_ ** 2 / (2 * self.mc)
        self.c0 = self.mc * VF_ ** 2 + self.Es * hsc
        self.Es0 = self.mK0 - VF_ ** 2 / (2 * self.mf0)
        self.J = np.array([r.get("J", 0.0) for r in rows], float)
        self.drift = bool(self.J.any())
        us = self.J / hsf
        self.ps = np.sqrt(hsf) * us * (1 - (us / VF_) ** 2) ** -0.25 if self.law == "G" else self.J * np.ones_like(hsf)
        if self.drift and self.law == "M" and np.ptp(hsf):
            raise ValueError("drift under law M here only for a uniform channel")
        # load at the end
        self.X, self.rc = np.array([r.get("X", 0.0) for r in rows], float), np.array([r.get("Rc", 0.0) for r in rows], float) / ZU
        self.loaded = bool(self.X.any())
        z = lambda k: np.zeros((k, B))
        self.y = [hsc.copy(), self.ps.copy() if self.drift else z(n + 1), z(n), np.sin(np.pi * self.xc / (2 * self.L)) / self.mK, 0.3 * np.cos(np.pi * self.xf / (2 * self.L)), z(n)]
        self.y[4][-1] = 0
        self.t = 0.0
        self.anyhold, self.dead = bool(self.has.any()), np.zeros(B, bool)
        self.par0 = np.where(self.has, 1.0, -1.0)
        self.inp = None                                                               # odd input voltage: (potential per unit input, function t -> [rows])
        if prec != "f8":
            for k, v in list(self.__dict__.items()):
                if isinstance(v, np.ndarray) and v.dtype == np.float64:
                    setattr(self, k, v.astype(prec))
            self.y = [v.astype(prec) for v in self.y]
            self.ch = {k: [v[0].astype(prec), v[1].astype(prec)] for k, v in self.ch.items()}
        self.dt_ = self.y[0].dtype

    def We(self, e, x, b):
        x = x[:, b]
        if e == "Si":
            return stp(x + self.b0[b]) - stp(x - self.b0[b])
        if e == "So":
            return stp(x - self.b1[b]) + stp(-x - self.b1[b])
        if e == "T":
            return np.ones_like(x)
        c = stp(x + self.tc[b]) - stp(x - self.tc[b])
        return c if e == "TC" else 1 - c

    def W(self, e, x):
        return np.stack([self.We(e, x, b) for b in range(self.B)], 1)

    def f(self, y, t):
        return self.fM(y, t) if self.law == "M" else self.fG(y, t)

    # ---------------------------------------------------------------- law M: half.py's rates
    def fM(self, y, t):
        h, q, P, h1, q1, P1 = y
        E = self.env(t)
        mK, wl, wr, idx, idxf, imfi, it, i0 = self.mK, self.wl, self.wr, self.idx, self.idxf, self.imfi, self.itf, self.i0
        ph, ph1 = mK * h, mK * h1
        ph -= self.D0
        H0 = self.hsf0
        for (k, c), (pot, end) in self.ch.items():
            a = E * (math.sin(k * self.w0 * t) if c == "s" else math.cos(k * self.w0 * t))
            ph -= a * pot
            if self.anyhold:
                H0 = H0 + a * end
        if self.inp is not None:
            ph1 -= self.inp[0] * self.inp[1](t)
        H, H1 = h[:-1] * wl, h1[:-1] * wl
        H += h[1:] * wr
        H1 += h1[1:] * wr
        iH = 1 / H
        qi, q1i = q[1:-1], q1[1:-1]
        u, u1 = np.empty_like(q), np.empty_like(q)
        np.multiply(qi, iH, out=u[1:-1])
        np.subtract(q1i, u[1:-1] * H1, out=u1[1:-1])
        u1[1:-1] *= iH
        hn = h[0]
        if self.anyhold:
            hn = np.where(self.has, H0 - self.zh * (q[0] - self.J), hn)
        h1n = 0.0
        if self.anyhead:
            chi = np.where(self.has, np.where(q[0] > 0, self.ci, self.co), 0.0)
            h00 = hn
            for _ in range(12):
                hn = h00 - 0.5 * chi * (q[0] / hn) ** 2 / self.K0
            u0 = q[0] / hn
            h1n = -chi * u0 * q1[0] / (self.K0 * hn - chi * u0 * u0)
        u[0], u1[0], u[-1], u1[-1] = q[0] / hn, (q1[0] - q[0] / hn * h1n) / hn, 0.0, 0.0
        if self.drift:
            hL, h1L = 1.5 * h[-1] - 0.5 * h[-2], 1.5 * h1[-1] - 0.5 * h1[-2]
            u[-1], u1[-1] = q[-1] / hL, -q[-1] / hL ** 2 * h1L
        gu, gu1 = (u[1:] - u[:-1]) * idx, (u1[1:] - u1[:-1]) * idx
        dP1 = h * gu1
        dP1 += h1 * gu
        dP1 *= self.nu
        dP1 -= self.iT * P1
        dP = h * gu
        dP *= self.nu
        dP -= self.iT * P
        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:-1] - q1[1:]) * idx
        qs, q1s = 0.5 * (q[1:] + q[:-1]), 0.5 * (q1[1:] + q1[:-1])
        v = qs / h
        mF = qs * v
        mF1 = 2 * q1s
        mF1 -= v * h1
        mF1 *= v
        mF -= P
        mF1 -= P1
        dq, dq1 = np.zeros_like(q), np.zeros_like(q)
        d, d1 = dq[1:-1], dq1[1:-1]
        dph, dph1 = ph[1:] - ph[:-1], ph1[1:] - ph1[:-1]
        d -= (mF[1:] - mF[:-1]) * idxf
        d -= H * dph * imfi
        d -= qi * it[1:-1]
        d1 -= (mF1[1:] - mF1[:-1]) * idxf
        dph1 *= H
        dph1 += H1 * dph
        dph1 *= imfi
        d1 -= dph1
        d1 -= q1i * it[1:-1]
        if self.drift:
            d += H * self.J * it[1:-1]
            d1 += H1 * self.J * it[1:-1]
        if self.anyhold:
            phn = self.mK0 * (hn - H0)
            dq0 = -(mF[0] - q[0] * u[0] + hn * (ph[0] - phn) * self.imf0) * i0 - (q[0] - hn / self.hsf0 * self.J) * it[0]
            dq[0] = np.where(self.has, dq0, 0.0)
        dq1[0] = -(mF1[0] - (2 * u[0] * q1[0] - u[0] ** 2 * h1n) + hn * (ph1[0] - self.mK0 * h1n) * self.imf0) * i0 - q1[0] * it[0]
        if self.anyhead:
            dq1[0] -= np.where(self.has, h1n * (ph[0] - self.mK0 * (hn - H0)) * self.imf0 * i0, 0.0)
        if self.G is not None:
            S, S1 = -self.G * ph, -self.G * ph1
            dh += S
            dh1 += S1
            if self.realany:
                Sf, S1f = S[:-1] * wl + S[1:] * wr, S1[:-1] * wl + S1[1:] * wr
                on = np.where(Sf > 0, self.bi, self.bo)
                d += on * Sf * u[1:-1]
                d1 += on * (S1f * u[1:-1] + Sf * u1[1:-1])
                dq1[0] += np.where(S[0] > 0, self.bi, self.bo) * S[0] * u1[0]
        self.smooth(((ph, dh, 1.0), (ph1, dh1, -1.0)), ((q - self.ps if self.drift else q, dq, self.par0), (q1, dq1, 1.0)), 2 * self.mK0 * h1n if self.anyhead else None)
        if self.loaded:
            self.end_load(h, h1, dh, dh1, dq, dq1, q, q1, t, None)
        return [dh, dq, dP, dh1, dq1, dP1]

    def smooth(self, hh, qq, node=None):
        """weak smoothing by fourth differences (keeps the charge; mirror values at the ends)"""
        n = self.n
        e = np.empty((n + 4, self.B), self.dt_)
        for w, o, par in hh:
            e[2:-2], e[0], e[1], e[-2], e[-1] = w, par * w[1], par * w[0], w[-1], w[-2]
            if node is not None and par < 0:
                e[0] += node
                e[1] += node
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            o -= self.smh * (g[2:] - 2 * g[1:-1] + g[:-2])
        e = np.empty((n + 5, self.B), self.dt_)
        for w, o, par in qq:
            e[2:-2], e[0], e[1], e[-2], e[-1] = w, par * w[2], par * w[1], -w[-2], -w[-3]
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            s = self.smq * (g[2:] - 2 * g[1:-1] + g[:-2])
            o[1:-1] -= s[1:-1]
            if o is qq[1][1]:
                o[0] -= s[0]

    # ---------------------------------------------------------------- law G
    def fG(self, y, t):
        h, p, P, h1, p1, P1 = y
        v2 = VF_ ** 2
        wl, wr, idx, idxf, it, i0 = self.wl, self.wr, self.idx, self.idxf, self.itf, self.i0
        E = self.env(t)
        sh = np.sqrt(h)
        ph = v2 * sh + self.Es * h - self.c0                                           # potential part of B: the pressure of the resting gas, E_s, the voltages
        H0 = self.hsf0
        for (k, c), (pot, end) in self.ch.items():
            a = E * (math.sin(k * self.w0 * t) if c == "s" else math.cos(k * self.w0 * t))
            ph -= a * pot
            if self.anyhold:
                H0 = H0 + a * end
        ph1 = (0.5 * v2 / sh + self.Es) * h1
        if self.inp is not None:
            ph1 -= self.inp[0] * self.inp[1](t)
        H, H1 = h[:-1] * wl + h[1:] * wr, h1[:-1] * wl + h1[1:] * wr
        pi, p1i = p[1:-1], p1[1:-1]
        # flow at the faces
        sH = np.sqrt(H)
        Y = pi * pi / (v2 * H)
        g2 = 0.5 * (Y + np.sqrt(Y * Y + 4))
        Gf, r = np.sqrt(g2), 1 / (g2 * g2)                                             # r = 1 - b^2
        c = r / (1 + r)
        u, u1, q, q1 = np.zeros_like(p), np.zeros_like(p), np.zeros_like(p), np.zeros_like(p)
        u[1:-1] = pi / (sH * Gf)
        u1[1:-1] = 2 * c / (Gf * sH) * p1i - c * u[1:-1] / H * H1
        q[1:-1] = H * u[1:-1]
        q1[1:-1] = H * u1[1:-1] + H1 * u[1:-1]
        # node or middle x = 0
        hn, r0, G0 = h[0], 1.0, 1.0
        if self.anyhold:
            hh = H0
            for _ in range(8 if (self.zh > 0).any() else 1):
                Y0 = p[0] * p[0] / (v2 * hh)
                g20 = 0.5 * (Y0 + np.sqrt(Y0 * Y0 + 4))
                u0 = p[0] / np.sqrt(hh * g20)
                hh = H0 - self.zh * (hh * u0 - self.J)
            hn = np.where(self.has, hh, hn)
            Y0 = p[0] * p[0] / (v2 * hn)
            g20 = 0.5 * (Y0 + np.sqrt(Y0 * Y0 + 4))
            r0, G0 = 1 / (g20 * g20), np.sqrt(g20)
        shn = np.sqrt(hn)
        u[0] = p[0] / (shn * G0)
        u1[0] = 2 * r0 / (1 + r0) / (G0 * shn) * p1[0]
        q[0], q1[0] = hn * u[0], hn * u1[0]
        if self.drift:                                                                 # outer end carries the drift current
            hL, h1L = 1.5 * h[-1] - 0.5 * h[-2], 1.5 * h1[-1] - 0.5 * h1[-2]
            uL = self.J / hL
            rL = 1 - (uL / VF_) ** 2
            GL, sL = rL ** -0.25, np.sqrt(hL)
            p, p1 = p.copy(), p1.copy()
            p[-1] = sL * uL * GL
            u[-1], q[-1] = uL, self.J
            u1[-1] = -uL / hL * h1L
            p1[-1] = 0.5 * uL * GL / sL * h1L + sL * GL * (1 + rL) / (2 * rL) * u1[-1]
        # B in the cells, from the mean of p
        pc, p1c = 0.5 * (p[1:] + p[:-1]), 0.5 * (p1[1:] + p1[:-1])
        if self.loaded:                                                                # the last grid cell is the joint to the wire: fluid at rest there
            pc[-1], p1c[-1] = np.where(self.X > 0, 0.0, pc[-1]), np.where(self.X > 0, 0.0, p1c[-1])
        Y = pc * pc / (v2 * h)
        g2 = 0.5 * (Y + np.sqrt(Y * Y + 4))
        Gc, r = np.sqrt(g2), 1 / (g2 * g2)
        Bc = ph + v2 * sh * (Gc - 1)
        # d[v^2 sqrt(h) (G - 1)] : by p  u/(2 - b^2) ;  by h  v^2 G c/sqrt(h) - v^2/(2 sqrt(h))
        B1 = ph1 + pc / (sh * Gc) / (1 + r) * p1c + v2 / sh * (Gc * r / (1 + r) - 0.5) * h1
        gu, gu1 = (u[1:] - u[:-1]) * idx, (u1[1:] - u1[:-1]) * idx
        dP = self.nu * h * gu - self.iT * P
        dP1 = self.nu * (h * gu1 + h1 * gu) - self.iT * P1
        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:-1] - q1[1:]) * idx
        dp, dp1 = np.zeros_like(p), np.zeros_like(p)
        d, d1 = dp[1:-1], dp1[1:-1]
        PP, PP1 = P, P1
        if self.loaded:
            PP, PP1 = P.copy(), P1.copy()
            PP[-1], PP1[-1] = np.where(self.X > 0, 0.0, P[-1]), np.where(self.X > 0, 0.0, P1[-1])
        gP, gP1 = (PP[1:] - PP[:-1]) * idxf * self.mfi / H, (PP1[1:] - PP1[:-1]) * idxf * self.mfi / H
        d += (Bc[:-1] - Bc[1:]) * idxf - (pi - self.ps[1:-1]) * it[1:-1] + gP
        d1 += (B1[:-1] - B1[1:]) * idxf - p1i * it[1:-1] + gP1 - gP * H1 / H
        if self.anyhold:
            Bn = v2 * shn * G0 - self.mf0 * v2 + self.Es0 * (hn - self.hsf0) - self.mK0 * (H0 - self.hsf0)
            dp0 = (Bn - Bc[0]) * i0 - (p[0] - self.ps[0]) * it[0] + self.mf0 / hn * P[0] * i0
            dp[0] = np.where(self.has, dp0, 0.0)
        dp1[0] = (u[0] / (1 + r0) * p1[0] - B1[0]) * i0 - p1[0] * it[0] + self.mf0 / hn * P1[0] * i0
        if self.G is not None:
            S, S1 = -self.G * Bc, -self.G * B1
            dh += S
            dh1 += S1
            if self.realany:                                                           # entering fluid comes at rest, leaving fluid takes its share along: - max(S, 0) p/h
                Sf, S1f = S[:-1] * wl + S[1:] * wr, S1[:-1] * wl + S1[1:] * wr
                on = (Sf > 0).astype(self.dt_)
                d -= on * Sf * pi / H
                d1 -= on * ((S1f * pi + Sf * p1i) / H - Sf * pi * H1 / (H * H))
                dp1[0] -= np.maximum(S[0], 0) * p1[0] / h[0]
        self.smooth(((ph, dh, 1.0), (ph1, dh1, -1.0)), ((p - self.ps if self.drift else p, dp, self.par0), (p1, dp1, 1.0)))
        if self.loaded:
            self.end_load(h, h1, dh, dh1, dp, dp1, q, q1, t, 1)
        if self.drift:
            dp[-1], dp1[-1] = 0.0, 0.0
        return [dh, dp, dP, dh1, dp1, dP1]

    def end_load(self, h, h1, dh, dh1, dq, dq1, q, q1, t, lawG):
        """the last grid cell is joined to a wire that carries the charge X U, U = potential part of B (law G) or m K (h - h_ref) (law M) there:  dx h_t + X U_t = q(last face);
        the current into the wire passes Rc.  U_t = U_h h_t - V_t."""
        if not lawG:
            raise ValueError("load here only under law G")
        X, dxl = self.X, self.dx[-1]
        Uh = 0.5 * VF_ ** 2 / np.sqrt(h[-1]) + self.Es[-1]
        Uhh = -0.25 * VF_ ** 2 / h[-1] ** 1.5
        e = 1e-4
        t0, t1 = max(t - e, 0.0), t + e
        Vt, V1t = 0.0, 0.0
        for (k, c), (pot, _) in self.ch.items():
            fn = math.sin if c == "s" else math.cos
            Vt = Vt + (self.env(t1) * fn(k * self.w0 * t1) - self.env(t0) * fn(k * self.w0 * t0)) / (t1 - t0) * pot[-1]
        if self.inp is not None:
            V1t = (self.inp[1](t1) - self.inp[1](t0)) / (t1 - t0) * self.inp[0][-1]
        den = dxl + X * Uh
        on = X > 0
        a = (dh[-1] * dxl + X * Vt) / den                                              # dh[-1] holds q(last face)/dx + smoothing (the wall carries nothing there)
        a1 = (dh1[-1] * dxl + X * V1t - X * Uhh * h1[-1] * a) / den
        dh[-1], dh1[-1] = np.where(on, a, dh[-1]), np.where(on, a1, dh1[-1])
        dq[-2] -= np.where(on, self.rc * q[-2] * self.idxf[-1], 0.0)
        dq1[-2] -= np.where(on, self.rc * q1[-2] * self.idxf[-1], 0.0)

    # ---------------------------------------------------------------- time
    def step(self, y, t):
        dt = self.dt
        a = self.f(y, t)
        b = self.f([p + (0.5 * dt) * k for p, k in zip(y, a)], t + 0.5 * dt)
        c = self.f([p + (0.5 * dt) * k for p, k in zip(y, b)], t + 0.5 * dt)
        d4 = self.f([p + dt * k for p, k in zip(y, c)], t + dt)
        new = []
        for p, k1, k2, k3, k4 in zip(y, a, b, c, d4):
            k2 += k3
            k2 *= 2
            k2 += k1
            k2 += k4
            k2 *= dt / 6
            k2 += p
            new.append(k2)
        return new

    def speed_now(self, y):
        H = y[0][:-1] * self.wl + y[0][1:] * self.wr
        if self.law == "M":
            uu = np.abs(y[1][1:-1] / H).max(0)
            if self.anyhold:
                uu = np.maximum(uu, np.abs(y[1][0] / y[0][0]))
            return uu
        uu = np.abs(gcell.u_of(y[1][1:-1], H)).max(0)
        if self.anyhold:
            uu = np.maximum(uu, np.abs(gcell.u_of(y[1][0], y[0][0])))
        return uu

    def period(self, rec=True, scale_back=True):
        """one carrier period by Runge-Kutta 4; the odd wave is scaled back to size 1 afterwards.  Returns log growth, and records of the period"""
        npp, dt, w0 = self.npp, self.dt, self.w0
        y = self.y
        um, hm = np.zeros(self.B), np.full(self.B, 9.0)
        z = {k: np.zeros(self.B, complex) for k in ("L1", "L2", "L4", "C1", "C2", "Q1", "Q2", "Q0", "odd1", "odd3")}
        for i in range(npp):
            t = self.t + i * dt
            if rec or i % 4 == 0:
                um, hm = np.maximum(um, self.speed_now(y)), np.minimum(hm, y[0].min(0))
            if rec:
                e1 = complex(math.cos(w0 * t), -math.sin(w0 * t))
                hL, hC, d = 1.5 * y[0][-1] - 0.5 * y[0][-2], 1.5 * y[0][0] - 0.5 * y[0][1], 1.5 * y[3][-1] - 0.5 * y[3][-2]
                for k, v in (("L1", hL * e1), ("L2", hL * e1 ** 2), ("L4", hL * e1 ** 4), ("C1", hC * e1), ("C2", hC * e1 ** 2), ("Q1", y[1][0] * e1), ("Q2", y[1][0] * e1 ** 2), ("Q0", y[1][0]), ("odd1", d * e1), ("odd3", d * e1 ** 3)):
                    z[k] += v
            y = self.step(y, t)
            if i % 16 == 15:
                bad = ~((np.abs(y[1]).max(0) < 3.0) & (y[0].min(0) > 1e-3) & np.isfinite(y[3]).all(0) & np.isfinite(y[1]).all(0))
                if bad.any():
                    self.dead |= bad
                    y[0][:, bad] = self.hs[:, bad]
                    for k in (1, 2, 3, 5):
                        y[k][:, bad] = 0.0
                    y[4][:-1, bad] = 1e-3
                    for k in self.ch:
                        self.ch[k][0][:, bad] = 0.0
                        self.ch[k][1][bad] = 0.0
        self.t += npp * dt
        nn = np.sqrt((self.dx * (self.mK * y[3] ** 2 + (0.5 * (y[4][1:] + y[4][:-1])) ** 2)).sum(0))
        if scale_back:
            for k in (3, 4, 5):
                y[k] /= nn
        self.y = y
        out = {k: 2j * v / npp for k, v in z.items()}
        out["Q0"] = z["Q0"].real / npp
        return np.log(np.maximum(nn.astype(float), 1e-300)), um, hm, out

    def run(self, nper=16, last=4):
        G, U, HM, Z = [], [], [], []
        with np.errstate(all="ignore"):
            for p in range(nper):
                g, um, hm, z = self.period(rec=p >= nper - 2)
                G.append(g), U.append(um), HM.append(hm), Z.append(z)
            G, U, HM = np.array(G), np.array(U), np.array(HM)
            res = []
            for b in range(self.B):
                g = G[-last:, b]
                dz = Z[-1]["odd1"][b] / Z[-2]["odd1"][b] if abs(Z[-2]["odd1"][b]) > 0 else 1.0
                r = dict(rate=float(g.mean()) if not self.dead[b] else float("nan"), spread=float(np.ptp(g)) if not self.dead[b] else float("nan"), lock=float(np.degrees(np.angle(dz))), dead=bool(self.dead[b]),
                         u=float(U[-1, b]), urun=float(U[:, b].max()), hmin=float(HM[-1, b]), hminrun=float(HM[:, b].min()))
                for k in ("L1", "L2", "L4", "C1", "C2", "Q1", "Q2"):
                    r[k] = float(abs(Z[-1][k][b]))
                r["Q0"] = float(Z[-1]["Q0"][b])
                r["odd3"] = float(abs(Z[-1]["odd3"][b]) / max(abs(Z[-1]["odd1"][b]), 1e-30))
                r["growth"] = [float(v) for v in G[:, b]]
                res.append(r)
        return res


def rates(rows, m=3, nper=16, last=4, block=128, **kw):
    out = []
    for a in range(0, len(rows), block):
        out += Half(rows[a:a + block], m, **kw).run(nper, last)
    return out


def one_slot(rows, n=63, sm=0.2, nper=10, tend=38.864, m=3, block=256, **kw):
    """one slot of the plan from rest: the pump of the row (dr, any envelope name) and a weak odd input on the outer S gates (+ on the right, - on the left; form V) at 1 THz, both inside the plan's window.  Every row is run for the
    input phases 0 and 90 degrees at the same time (two copies).  Output: density of the odd wave at the wall minus what the gates ask for, phasor over the period that ends at tend, per unit input.
    With a load: the odd potential of the wire, as the shift that it makes on the next S gate, per unit input shift.  Returns gain (best phase), worst, speed, response."""
    out = []
    for a in range(0, len(rows), block):
        rr = [r for r in rows[a:a + block] for _ in (0, 1)]
        c = Half(rr, m, n=n, sm=sm, env=lambda t: window(t, 1), **kw)
        cs, sn = np.array([1.0, 0.0] * (len(rr) // 2)), np.array([0.0, 1.0] * (len(rr) // 2))
        w0 = c.w0
        fn = lambda t: window(t, 1) * (math.sin(w0 * t) * cs + math.cos(w0 * t) * sn)
        c.inp = (c.W("So", c.xc) * c.KS, fn)
        mKe = np.sqrt(c.hs[-1]) * K_of(c.hs[-1], c.gS)
        for k in (3, 4, 5):
            c.y[k][:] = 0.0
        t, y, um, hm = [], [], np.zeros(c.B), np.full(c.B, 9.0)
        T0 = 1 / c.f0
        nst = int(round(min(nper * T0, tend + 0.5) / c.dt)) if tend > nper * T0 - 1 else int(round(nper * T0 / c.dt))
        with np.errstate(all="ignore"):
            for i in range(nst):
                tt = i * c.dt
                if tt > tend - T0 - 0.1:
                    t.append(tt)
                    if c.loaded:
                        U1 = (0.5 * VF_ ** 2 / np.sqrt(c.y[0][-1]) + c.Es[-1]) * c.y[3][-1] - c.inp[0][-1] * fn(tt)
                        y.append(U1)
                    else:
                        y.append(1.5 * c.y[3][-1] - 0.5 * c.y[3][-2] - c.KS / mKe * fn(tt))
                if i % 4 == 0:
                    um, hm = np.maximum(um, c.speed_now(c.y)), np.minimum(hm, c.y[0].min(0))
                c.y = c.step(c.y, tt)
            t, y = np.array(t), np.array(y, float)
            s = (t > tend - T0 + 1e-9) & (t <= tend + 1e-9)
            Z = 2j * (y[s] * np.exp(-1j * w0 * t[s])[:, None]).mean(0)
        for i in range(len(rr) // 2):
            z0, z9 = Z[2 * i], Z[2 * i + 1]
            ok = np.isfinite(z0) and np.isfinite(z9) and np.isfinite(um[2 * i])
            g = np.linalg.svd(np.array([[z0.real, z9.real], [z0.imag, z9.imag]]), compute_uv=False) if ok else (np.nan, np.nan)
            f = 1.0
            if c.loaded:
                _, _, tS, _ = stack_g(rr[2 * i].get("stack", (5, 5, 5)))
                f = (1 - tS) / float(c.KS[2 * i])
            out.append(dict(gain=float(g[0]) * f, worst=float(g[1]) * f, speed=float(um[2 * i]), hmin=float(hm[2 * i]), dead=not ok, response=[[float(z0.real), float(z0.imag)], [float(z9.real), float(z9.imag)]]))
    return out


def pump(p, inner="Si", outer="So"):
    return [(inner, 2, p, 0.0, "cw"), (outer, 2, -p, 0.0, "cw")]
