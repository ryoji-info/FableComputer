# -*- coding: utf-8 -*-
"""Second sitting: a second, separately written program for the growth of a small ODD wave on the EVEN pumped state of a mirrored cell (numpy; no code shared with cell.py's rates).

Only the right half 0 <= x <= L is computed.  Variables: density h and stress P in the cells, velocity u (not the current) on the faces; momentum in the form
    u_t + (u^2/2)_x + phi_x / m = P_x / h - u / tau + S (u_s - u) / h,      h_t + (h u)_x = S,      S = - G(x) phi,   phi = m K (h - h_ref),     tau_ee P_t + P = nu0 h u_x
(for smooth waves the same equations as in PLAN.md; S u_s is the momentum that the fluid from the side contact brings: plan u_s = 0).
Two sets of fields are carried together:
  the even state  (h0, u0, P0), nonlinear, driven by the voltages;
  the odd wave    (h1, u1, P1), linearised exactly around the even state at the same instant (so no rounding, no second order), with h1 = 0 and P1 = 0 at x = 0; scaled back to size 1 after every period.
The middle x = 0:
  hold = None  : one sheet, u0(0) = 0 (with or without the side contact G(x))
  hold = R     : node tied to the lead by R ohm um (shared by both halves), density form of cell.py's source end, P0 = 0 there ('both')
Energy budget of the odd wave, exact for these equations at m = 1 (levels 0):  E1 = int h0 u1^2/2 + u0 h1 u1 + K h1^2/2
  dE1/dt = q1 b1 (x = 0) + int (h0_t u1^2/2 + u0_t h1 u1) dx + int q1 f1 dx,    q1 = h0 u1 + u0 h1,  b1 = u0 u1 + K h1,  f1 = friction and stress
           'middle'          'pump work'                          'loss'             (each divided by 2 E1 and summed over the period: contribution to the rate per period)
Rows are the dicts of cell.py (electrodes Si, So, T, TC, TO), plus hold, mom ('plan' | 'real')."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import CEIL, CSM, F0, K_of, LIM, LU, MAIN, NU0, PART5, TAU, TEE, WID, ZU, stack_g      # constants and the closed form of the cell only


def stp(x):
    return 0.5 * (1 + np.tanh(x / WID))


class Half:
    def __init__(self, rows, m=3, f0=F0, dt_factor=1.0, ramp=6.0, sm=0.1, npp=None, n=None, prec="f8"):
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
        self.hs, self.mc, self.imf = hsc, np.sqrt(hsc), 1 / np.sqrt(hsf)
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
        self.real = np.array([r.get("mom", "plan") == "real" for r in rows])
        self.has = np.array([r.get("hold") is not None for r in rows])
        self.zh = np.array([2 * (r.get("hold") or 0.0) for r in rows]) / ZU / self.mK0
        # the voltages: potential at the cells, swing of h_ref at x = 0
        w0 = self.w0 = 2 * math.pi * f0
        self.ch = {}
        for b, r in enumerate(rows):
            for e, k, a, ph, _ in r.get("dr", []):
                if a == 0:
                    continue
                w, we = self.We(e, self.xc, b), self.We(e, self.xf[:1], b)[0]
                V = r.get("form", "V") == "V"
                pot = w * (self.rt[:, b] if e[0] == "T" else 1.0) * self.KS[b] if V else w * self.mK[:, b]
                end = we * self.KS[b] / self.mK0[b] if V else we
                for q, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                    if (k, q) not in self.ch:
                        self.ch[k, q] = [np.zeros((n, B)), np.zeros(B)]
                    self.ch[k, q][0][:, b] += a * c * pot
                    self.ch[k, q][1][b] += a * c * end
        self.ramp = ramp
        T0 = 1 / f0
        dxm = dx.min()
        st = max(1e-9, float((self.G * self.mK).max() * dxm) if self.G is not None else 0.0, float((4 * np.array([(r.get("hold") or 0.0) for r in rows]) / ZU * 1.35).max()))
        self.npp = npp or int(math.ceil(T0 / min(dt_factor * dxm / CSM, 1.8 * dxm / st)))
        self.dt = T0 / self.npp
        self.smh, self.smu = sm * CSM / 16 / self.KS * self.idx, sm * CSM / 16 / dx.mean(0)
        self.it, self.i0, self.iT = 1 / self.tau, 2 * self.idx[0], 1 / TEE
        self.D0 = self.hs * self.mK
        self.imfi, self.imf0 = self.imf[1:-1] * self.idxf, self.imf[0]
        z = lambda k: np.zeros((k, B))
        self.y = [hsc.copy(), z(n + 1), z(n), np.sin(np.pi * self.xc / (2 * self.L)) / self.mK, 0.3 * np.cos(np.pi * self.xf / (2 * self.L)), z(n)]
        self.y[4][-1] = 0
        self.t = 0.0
        self.anyhold, self.dead = bool(self.has.any()), np.zeros(B, bool)
        self.one, self.zero_ = np.ones(B), np.zeros(B)
        if prec != "f8":
            for k, v in list(self.__dict__.items()):
                if isinstance(v, np.ndarray) and v.dtype == np.float64:
                    setattr(self, k, v.astype(prec))
            self.y = [v.astype(prec) for v in self.y]
            self.ch = {k: [v[0].astype(prec), v[1].astype(prec)] for k, v in self.ch.items()}
        self.dt_ = self.y[0].dtype

    def We(self, e, x, b):
        """window of an electrode for one row"""
        s = lambda v: stp(v)
        x = x[:, b]
        if e == "Si":
            return s(x + self.b0[b]) - s(x - self.b0[b])
        if e == "So":
            return s(x - self.b1[b]) + s(-x - self.b1[b])
        if e == "T":
            return np.ones_like(x)
        c = s(x + self.tc[b]) - s(x - self.tc[b])
        return c if e == "TC" else 1 - c

    def W(self, e, x):
        return np.stack([self.We(e, x, b) for b in range(self.B)], 1)

    def f(self, y, t, bud=None):
        h, u, P, h1, u1, P1 = y
        E = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
        mK, wl, wr, idx, idxf, imfi, it, i0 = self.mK, self.wl, self.wr, self.idx, self.idxf, self.imfi, self.it, self.i0
        ph, ph1 = mK * h, mK * h1
        ph -= self.D0
        H0 = self.hsf0
        for (k, c), (pot, end) in self.ch.items():
            a = E * (math.sin(k * self.w0 * t) if c == "s" else math.cos(k * self.w0 * t))
            ph -= a * pot
            H0 = H0 + a * end
        H, H1 = h[:-1] * wl, h1[:-1] * wl
        H += h[1:] * wr
        H1 += h1[1:] * wr
        ui, u1i = u[1:-1], u1[1:-1]
        q, q1 = np.empty_like(u), np.empty_like(u)
        np.multiply(H, ui, out=q[1:-1])
        np.multiply(H, u1i, out=q1[1:-1])
        q1[1:-1] += H1 * ui
        hn = 1.5 * h[0] - 0.5 * h[1]
        if self.anyhold:
            hn = np.where(self.has, H0 / (1 + self.zh * u[0]), hn)
        q[0], q1[0], q[-1], q1[-1] = hn * u[0], hn * u1[0], 0.0, 0.0
        gu, gu1 = (u[1:] - u[:-1]) * idx, (u1[1:] - u1[:-1]) * idx
        dP1 = h * gu1
        dP1 += h1 * gu
        dP1 *= self.nu
        dP1 -= self.iT * P1
        dP = h * gu
        dP *= self.nu
        dP -= self.iT * P
        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:-1] - q1[1:]) * idx
        ke, ke1 = u * u, u * u1
        ke, ke1 = 0.25 * (ke[1:] + ke[:-1]), 0.5 * (ke1[1:] + ke1[:-1])
        iH = 1 / H
        gP, gP1 = (P[1:] - P[:-1]) * idxf, (P1[1:] - P1[:-1]) * idxf
        gP *= iH
        gP1 *= iH
        gP1 -= gP * H1 * iH
        du, du1 = np.zeros_like(u), np.zeros_like(u)
        d, d1 = du[1:-1], du1[1:-1]
        d += gP - ui * it
        d1 += gP1 - u1i * it
        f1 = d1.copy() if bud is not None else None
        d -= (ke[1:] - ke[:-1]) * idxf
        d -= (ph[1:] - ph[:-1]) * imfi
        d1 -= (ke1[1:] - ke1[:-1]) * idxf
        d1 -= (ph1[1:] - ph1[:-1]) * imfi
        if self.anyhold:
            phn = self.mK0 * (hn - H0)
            du0 = -(ke[0] - 0.5 * u[0] ** 2 + (ph[0] - phn) * self.imf0) * i0 + P[0] * i0 / hn - u[0] * it
            du[0] = np.where(self.has, du0, 0.0)
        f10 = P1[0] * i0 / hn - u1[0] * it
        du1[0] = -(ke1[0] - u[0] * u1[0] + ph1[0] * self.imf0) * i0 + f10
        S = None
        if self.G is not None:
            S, S1 = -self.G * ph, -self.G * ph1
            dh += S
            dh1 += S1
            Sf, S1f = S[:-1] * wl + S[1:] * wr, S1[:-1] * wl + S1[1:] * wr
            on = np.where(self.real, Sf > 0, True)
            T = on * Sf * iH
            d -= T * ui
            t1 = -(on * S1f * iH * ui + T * (u1i - ui * H1 * iH))
            d1 += t1
            t10 = -(np.where(self.real, S[0] > 0, True) * S[0] * u1[0] / hn)
            du1[0] += t10
        # weak smoothing by fourth differences (keeps the charge; mirror values at the ends)
        n = self.n
        e = np.empty((n + 4, self.B), self.dt_)
        for v, o, par in ((ph, dh, 1.0), (ph1, dh1, -1.0)):
            e[2:-2], e[0], e[1], e[-2], e[-1] = v, par * v[1], par * v[0], v[-1], v[-2]
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            o -= self.smh * (g[2:] - 2 * g[1:-1] + g[:-2])
        e = np.empty((n + 5, self.B), self.dt_)
        for v, o, par in ((u, du, -1.0), (u1, du1, 1.0)):
            e[2:-2], e[0], e[1], e[-2], e[-1] = v, par * v[2], par * v[1], -v[-2], -v[-3]
            g = e[2:] - 2 * e[1:-1] + e[:-2]
            s = self.smu * (g[2:] - 2 * g[1:-1] + g[:-2])
            o[1:-1] -= s[1:-1]
            if par > 0:
                o[0] -= s[0]
        if bud is not None:
            dxf0 = np.concatenate([self.dx[:1] / 2, self.dxf, self.dx[-1:] / 2])
            Hf = np.concatenate([hn[None], H, h[-1:]])
            Ht = np.concatenate([(dh[:1]), dh[:-1] * wl + dh[1:] * wr, dh[-1:]])
            En = (dxf0 * Hf * u1 ** 2).sum(0) / 2 + (self.dx * (ke1 * h1 + self.K * h1 ** 2 / 2)).sum(0)
            ff = np.concatenate([f10[None], f1, np.zeros((1, self.B))])
            sd = 0.0
            if S is not None:                                       # side contact: b1 S1 and the momentum it takes
                tt = np.concatenate([t10[None], t1, np.zeros((1, self.B))])
                sd = (self.dx * (ke1 + ph1) * S1).sum(0) + (dxf0 * q1 * tt).sum(0)
            bud.update({"E": En, "middle": q1[0] * u[0] * u1[0], "pump work": (dxf0 * Ht * u1 ** 2).sum(0) / 2 + (self.dx * 0.5 * (du[1:] * u1[1:] + du[:-1] * u1[:-1]) * h1).sum(0), "loss": (dxf0 * q1 * ff).sum(0),
                        "side contact": sd, "friction": -(dxf0 * q1 * u1).sum(0) * it})
        return [dh, du, dP, dh1, du1, dP1]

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
                um, hm = np.maximum(um, np.abs(y[1]).max(0)), np.minimum(hm, y[0].min(0))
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
                bad = ~((np.abs(y[1]).max(0) < 2.0) & (y[0].min(0) > 1e-3) & np.isfinite(y[3]).all(0))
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
        nn = np.sqrt((self.dx * (self.mK * y[3] ** 2 + (0.5 * (y[4][1:] + y[4][:-1]) * y[0]) ** 2)).sum(0))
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
