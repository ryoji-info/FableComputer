# -*- coding: utf-8 -*-
"""Second sitting: a second, separately written program for the growth of a small ODD wave on the EVEN pumped state of a mirrored cell (numpy; no code shared with cell.py's rates).

Only the right half 0 <= x <= L is computed.  Fields: density h and stress P in the cells, current q on the faces; the equations of PLAN.md:
    h_t + q_x = S,   q_t + (q^2/h - P)_x + (h/m) phi_x = - q / tau + S u_s,   tau_ee P_t + P = nu0 h u_x,   phi = m K (h - h_ref),   S = - G(x) phi  (side contact)
(S u_s: momentum of the fluid that is exchanged with the side contact; the plan has u_s = 0;  mom = 'real': leaving fluid takes its own velocity with it, entering fluid brings none;
 mom = (a, b): u_s = a u for entering and b u for leaving fluid.  With a constant density across a short contact the momentum balance asks for u_s = 2 u: that is what Part V's ideal end supplies.)
Two sets of fields are carried together:
  the even state  (h, q, P), nonlinear, driven by the voltages;
  the odd wave    (h1, q1, P1), linearised exactly around the even state at the same instant (no rounding problem, no second order), with h1 = 0 and P1 = 0 at x = 0; scaled back to size 1 after every period.
The middle x = 0:
  hold = None  : one sheet, q(0) = 0 for the even state (with or without the side contact G(x))
  hold = R     : node tied to the lead by R ohm um (shared by both halves), density form of cell.py's source end, P = 0 there ('both')
                 head = (a, b): the node holds phi/m + a u^2/2 for entering, + b u^2/2 for leaving fluid (0: the density, as in Part V; 1: the whole head, as a large reservoir at rest does)
(half_u.py is the first version of this file, with the momentum equation in the velocity form u_t + (u^2/2)_x + phi_x/m = ...; the same for smooth waves, not for steep fronts, where it does not keep the momentum.)
Energy budget of the odd wave (m = 1, levels 0; exact for smooth waves):  E1 = int h u1^2/2 + u h1 u1 + K h1^2/2,   u1 = (q1 - u h1)/h
  dE1/dt = q1 b1 (x = 0) + int (h_t u1^2/2 + u_t h1 u1) dx + int q1 f1 dx,    b1 = u u1 + K h1,  f1 = friction and stress
           'middle'        'pump work'                        'loss'             (each divided by 2 E1 and summed over the period: contribution to the rate per period)
Rows are the dicts of cell.py (electrodes Si, So, T, TC, TO), plus hold, mom."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import CEIL, CSM, F0, K_of, LIM, LU, MAIN, NU0, PART5, TAU, TEE, WID, ZU, stack_g      # constants and the closed form of the cell only


def stp(x):
    return 0.5 * (1 + np.tanh(x / WID))


class Half:
    def __init__(self, rows, m=3, f0=F0, dt_factor=1.0, ramp=6.0, sm=0.2, npp=None, n=None, prec="f8"):
        """m: 8 m, 5 m, 8 m cells in the three stretches;  n: n cells in all, shared out in proportion to the lengths (at least 3 per stretch);  prec "f4": single precision (searches only)"""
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
        self.tc = np.array([r.get("tc", 0.0) for r in rows]) / LU
        lev = lambda e: np.array([r.get("lev", {}).get(e, 0.0) for r in rows])
        el = [e for e in ("Si", "So", "T", "TC", "TO") if np.any(lev(e))]
        hsc = 1 + sum((lev(e) * self.W(e, self.xc) for e in el), np.zeros((n, B)))
        hsf = 1 + sum((lev(e) * self.W(e, self.xf) for e in el), np.zeros((n + 1, B)))
        self.hs, self.mc = hsc, np.sqrt(hsc)
        imf = 1 / np.sqrt(hsf)
        K = K_of(hsc, np.where(gap, gG, gS))
        self.K, self.mK, self.KS = K, self.mc * K, K_of(np.ones(B), gS)
        self.rt = np.where(gap, tG / tS, 1.0)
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
        self.G = gc * p / (2 * (p * dx).sum(0)) if gc.any() else None
        mom = [{"plan": (0.0, 0.0), "real": (0.0, 1.0)}.get(r.get("mom", "plan"), r.get("mom")) for r in rows]          # velocity of the exchanged fluid in units of the local one: (entering, leaving)
        self.bi, self.bo = np.array([float(a[0]) for a in mom]), np.array([float(a[1]) for a in mom])
        self.realany = bool((self.bi != 0).any() or (self.bo != 0).any()) and self.G is not None
        self.has = np.array([r.get("hold") is not None for r in rows])
        self.zh = np.array([2 * (r.get("hold") or 0.0) for r in rows]) / ZU / self.mK0
        head = [r.get("head", (0.0, 0.0)) for r in rows]                                  # share of the head u^2/2 that the node holds: (fluid entering, fluid leaving)
        self.ci, self.co, self.K0 = np.array([float(a[0]) for a in head]), np.array([float(a[1]) for a in head]), self.mK0 / np.sqrt(hsf[0])
        self.anyhead = bool((self.ci != 0).any() or (self.co != 0).any())
        # the voltages: potential at the cells, swing of h_ref at x = 0
        self.w0 = 2 * math.pi * f0
        self.ch = {}
        for b, r in enumerate(rows):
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
        self.ramp = ramp
        T0 = 1 / f0
        dxm = dx.min()
        st = max(1e-9, float((self.G * self.mK).max() * dxm) if self.G is not None else 0.0, float((4 * np.array([(r.get("hold") or 0.0) for r in rows]) / ZU * 1.35).max()))
        self.npp = npp or int(math.ceil(T0 / min(dt_factor * dxm / CSM, 1.8 * dxm / st)))
        self.dt = T0 / self.npp
        self.smh, self.smq = sm * CSM / 16 / self.KS * self.idx, sm * CSM / 16 / dx.mean(0)
        self.it, self.i0, self.iT = 1 / self.tau, 2 * self.idx[0], 1 / TEE
        self.D0 = self.hs * self.mK
        self.imfi, self.imf0 = imf[1:-1] * self.idxf, imf[0]
        z = lambda k: np.zeros((k, B))
        self.y = [hsc.copy(), z(n + 1), z(n), np.sin(np.pi * self.xc / (2 * self.L)) / self.mK, 0.3 * np.cos(np.pi * self.xf / (2 * self.L)), z(n)]
        self.y[4][-1] = 0
        self.t = 0.0
        self.anyhold, self.dead = bool(self.has.any()), np.zeros(B, bool)
        self.par0 = np.where(self.has, 1.0, -1.0)
        if prec != "f8":
            for k, v in list(self.__dict__.items()):
                if isinstance(v, np.ndarray) and v.dtype == np.float64:
                    setattr(self, k, v.astype(prec))
            self.y = [v.astype(prec) for v in self.y]
            self.ch = {k: [v[0].astype(prec), v[1].astype(prec)] for k, v in self.ch.items()}
        self.dt_ = self.y[0].dtype

    def We(self, e, x, b):
        """window of an electrode for one row"""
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

    def f(self, y, t, bud=None):
        h, q, P, h1, q1, P1 = y
        E = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
        mK, wl, wr, idx, idxf, imfi, it, i0 = self.mK, self.wl, self.wr, self.idx, self.idxf, self.imfi, self.it, self.i0
        ph, ph1 = mK * h, mK * h1
        ph -= self.D0
        H0 = self.hsf0
        for (k, c), (pot, end) in self.ch.items():
            a = E * (math.sin(k * self.w0 * t) if c == "s" else math.cos(k * self.w0 * t))
            ph -= a * pot
            if self.anyhold:
                H0 = H0 + a * end
        H, H1 = h[:-1] * wl, h1[:-1] * wl
        H += h[1:] * wr
        H1 += h1[1:] * wr
        iH = 1 / H
        qi, q1i = q[1:-1], q1[1:-1]
        u, u1 = np.empty_like(q), np.empty_like(q)
        np.multiply(qi, iH, out=u[1:-1])
        np.subtract(q1i, u[1:-1] * H1, out=u1[1:-1])
        u1[1:-1] *= iH
        hn = h[0]                                                                    # density of the face x = 0: mean of the two cells beside it, which are equal
        if self.anyhold:
            hn = np.where(self.has, H0 - self.zh * q[0], hn)
        h1n = 0.0
        if self.anyhead:
            chi = np.where(self.has, np.where(q[0] > 0, self.ci, self.co), 0.0)
            h00 = hn
            for _ in range(3):
                hn = h00 - 0.5 * chi * (q[0] / hn) ** 2 / self.K0
            u0 = q[0] / hn
            h1n = -chi * u0 * q1[0] / (self.K0 * hn - chi * u0 * u0)
        u[0], u1[0], u[-1], u1[-1] = q[0] / hn, (q1[0] - q[0] / hn * h1n) / hn, 0.0, 0.0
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
        d -= qi * it
        d1 -= (mF1[1:] - mF1[:-1]) * idxf
        dph1 *= H
        dph1 += H1 * dph
        dph1 *= imfi
        d1 -= dph1
        d1 -= q1i * it
        if self.anyhold:
            phn = self.mK0 * (hn - H0)
            dq0 = -(mF[0] - q[0] * u[0] + hn * (ph[0] - phn) * self.imf0) * i0 - q[0] * it
            dq[0] = np.where(self.has, dq0, 0.0)
        dq1[0] = -(mF1[0] - (2 * u[0] * q1[0] - u[0] ** 2 * h1n) + hn * (ph1[0] - self.mK0 * h1n) * self.imf0) * i0 - q1[0] * it
        if self.anyhead:
            dq1[0] -= np.where(self.has, h1n * (ph[0] - self.mK0 * (hn - H0)) * self.imf0 * i0, 0.0)
        S = None
        if self.G is not None:
            S, S1 = -self.G * ph, -self.G * ph1
            dh += S
            dh1 += S1
            if self.realany or bud is not None:
                Sf, S1f = S[:-1] * wl + S[1:] * wr, S1[:-1] * wl + S1[1:] * wr
                on = np.where(Sf > 0, self.bi, self.bo)
                d += on * Sf * u[1:-1]
                t1 = on * (S1f * u[1:-1] + Sf * u1[1:-1])
                d1 += t1
                on0 = np.where(S[0] > 0, self.bi, self.bo)
                t10 = on0 * S[0] * u1[0]
                dq1[0] += t10
        # weak smoothing by fourth differences (keeps the charge; mirror values at the ends)
        n = self.n
        e = np.empty((n + 4, self.B), self.dt_)
        for w, o, par in ((ph, dh, 1.0), (ph1, dh1, -1.0)):
            e[2:-2], e[0], e[1], e[-2], e[-1] = w, par * w[1], par * w[0], w[-1], w[-2]
            if self.anyhead and par < 0:                                             # the odd wave's potential at the node is not zero with a held head: mirror about that value
                e[0] += 2 * self.mK0 * h1n
                e[1] += 2 * self.mK0 * h1n
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            o -= self.smh * (g[2:] - 2 * g[1:-1] + g[:-2])
        e = np.empty((n + 5, self.B), self.dt_)
        for w, o, par in ((q, dq, self.par0), (q1, dq1, 1.0)):
            e[2:-2], e[0], e[1], e[-2], e[-1] = w, par * w[2], par * w[1], -w[-2], -w[-3]
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            s = self.smq * (g[2:] - 2 * g[1:-1] + g[:-2])
            o[1:-1] -= s[1:-1]
            if o is dq1:
                o[0] -= s[0]
        if bud is not None:
            z1 = np.zeros((1, self.B))
            dxf0 = np.concatenate([self.dx[:1] / 2, self.dxf, self.dx[-1:] / 2])
            Hf, H1f = np.concatenate([hn[None], H, h[-1:]]), np.concatenate([z1, H1, h1[-1:]])
            Ht = np.concatenate([(dh[:1]), dh[:-1] * wl + dh[1:] * wr, dh[-1:]])
            ut = (dq - u * Ht) / Hf
            En = (dxf0 * (Hf * u1 ** 2 / 2 + u * H1f * u1)).sum(0) + (self.dx * self.K * h1 ** 2 / 2).sum(0)
            gP, gP1 = np.concatenate([P[:1] * i0 * self.has, (P[1:] - P[:-1]) * idxf, z1]), np.concatenate([P1[:1] * i0, (P1[1:] - P1[:-1]) * idxf, z1])
            ff = gP1 / Hf - gP * H1f / Hf ** 2 - u1 * it
            sd = 0.0
            if S is not None:                                       # side contact: b1 S1 and the momentum of the exchanged fluid (velocity form: S (u_s - u) / h)
                b1 = 0.5 * (u[1:] * u1[1:] + u[:-1] * u1[:-1]) + ph1
                kk, k1 = (1 - on) * Sf, (1 - on) * S1f
                tt = np.concatenate([-((1 - on0) * S[0] * u1[0] / hn)[None], -((k1 * u[1:-1] + kk * u1[1:-1]) * iH - kk * u[1:-1] * H1 * iH * iH), z1])
                sd = (self.dx * b1 * S1).sum(0) + (dxf0 * q1 * tt).sum(0)
            bud.update({"E": En, "middle": q1[0] * (u[0] * u1[0] + self.K0 * h1n), "pump work": (dxf0 * (Ht * u1 ** 2 / 2 + ut * H1f * u1)).sum(0), "loss": (dxf0 * q1 * ff).sum(0), "side contact": sd, "friction": -(dxf0 * q1 * u1).sum(0) * it})
        return [dh, dq, dP, dh1, dq1, dP1]

    def period(self, budget=False, rec=True):
        """one carrier period by Runge-Kutta 4; the odd wave is scaled back to size 1 afterwards.  Returns log growth, and records of the period"""
        npp, dt, w0 = self.npp, self.dt, self.w0
        y = self.y
        um, hm = np.zeros(self.B), np.full(self.B, 9.0)
        z = {k: np.zeros(self.B, complex) for k in ("L1", "L2", "L4", "C1", "C2", "Q1", "Q2", "Q0", "odd1", "odd3")}
        acc = {}
        for i in range(npp):
            t = self.t + i * dt
            if rec or i % 4 == 0:
                uu = np.abs(y[1][1:-1] / (y[0][:-1] * self.wl + y[0][1:] * self.wr)).max(0)
                um, hm = np.maximum(um, uu), np.minimum(hm, y[0].min(0))
                if self.anyhold:
                    um = np.maximum(um, np.abs(y[1][0] / y[0][0]))
            if rec:
                e1 = complex(math.cos(w0 * t), -math.sin(w0 * t))
                hL, hC, d = 1.5 * y[0][-1] - 0.5 * y[0][-2], 1.5 * y[0][0] - 0.5 * y[0][1], 1.5 * y[3][-1] - 0.5 * y[3][-2]
                z["L1"] += hL * e1
                z["L2"] += hL * e1 ** 2
                z["L4"] += hL * e1 ** 4
                z["C1"] += hC * e1
                z["C2"] += hC * e1 ** 2
                z["Q1"] += y[1][0] * e1
                z["Q2"] += y[1][0] * e1 ** 2
                z["Q0"] += y[1][0]
                z["odd1"] += d * e1
                z["odd3"] += d * e1 ** 3
            bud = {} if budget else None
            a = self.f(y, t, bud)
            if budget:
                for k in bud:
                    if k != "E":
                        acc[k] = acc.get(k, 0.0) + bud[k] / (2 * bud["E"]) * dt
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
            y = new
            if i % 16 == 15:
                bad = ~((np.abs(y[1]).max(0) < 3.0) & (y[0].min(0) > 1e-3) & np.isfinite(y[3]).all(0))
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
        for k in (3, 4, 5):
            y[k] /= nn
        self.y = y
        out = {k: 2j * v / npp for k, v in z.items()}
        out["Q0"] = z["Q0"].real / npp
        return np.log(nn.astype(float)), um, hm, out, acc

    def run(self, nper=16, last=4, budget=False):
        G, U, HM, Z = [], [], [], []
        with np.errstate(all="ignore"):
            for p in range(nper):
                g, um, hm, z, acc = self.period(budget and p == nper - 1, rec=p >= nper - 2)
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
                if budget:
                    r["budget"] = {k: float(np.broadcast_to(v, (self.B,))[b]) for k, v in acc.items()}
                res.append(r)
        return res


def rates(rows, m=3, nper=16, last=4, block=128, **kw):
    bud = kw.pop("budget", False)
    out = []
    for a in range(0, len(rows), block):
        out += Half(rows[a:a + block], m, **kw).run(nper, last, bud)
    return out


def pump(p, inner="Si", outer="So"):
    return [(inner, 2, p, 0.0, "cw"), (outer, 2, -p, 0.0, "cw")]
