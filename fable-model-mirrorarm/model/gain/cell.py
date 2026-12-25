# -*- coding: utf-8 -*-
"""Lane D's program for the cell of Part VII's plan (subagent "gain", 23 December 2026).  Time domain, many rows at once, processor.

Equations (PLAN.md, "The model"; Part VI, Appendix A.1):
    dh/dt + dq/dx = - G_c(x) phi,                        phi = m K (h - h_ref)
    dq/dt + d(q^2/h - P)/dx + (h/m) d phi/dx = -(q - h J/h_s)/tau
    tau_ee dP/dt + P = nu0 h du/dx,   u = q/h
Scheme as in the third program (contact/ref/third.py): h and P in the middle of the grid cells, q on the cell faces, centred differences, Runge-Kutta 4, weak smoothing by fourth
differences (0.2 of the speed 1.1).  Own choices: the faces lie exactly on the steps of K (each stretch has its own cell width), the smoothing acts on phi (which has no step) and keeps the
charge exactly, arrays are [cells, rows], every row has its own stack, lengths, losses, levels and voltages.

Geometry 'quarter': 0 <= x <= L, stretches S1, gap, S2; source end x = 0 with a series contact R (ohm um) and one of the forms density / pressure / both; drain end q = J.
Geometry 'mirror' : -L <= x <= L, stretches SoL, gap, Si | Si, gap, SoR; q = 0 at both ends; shunt contact g_c over the length l_c around x = 0.

A row is a dict:
    stack (dt, ds, db) nm;  len (S at x = 0, gap, outer S) nm;  lev {electrode: static shift};  form 'P' | 'V';  tau, nu0;
    dr [(electrode, harmonic, amplitude, phase in degrees, envelope name), ...]     swing = amplitude env(t) sin(harmonic w0 t + phase)
    gc, lc (mirror) | R, src, J (quarter);  seed (odd, mirror; sin(pi x/2L), quarter)
Electrodes: mirror Si SoL SoR So(both) TL TR T TC TO (TC: top gate over |x| < tc nm, TO: the rest);  quarter S1 S2 T.
Harmonics count the frequency f0 given to run(); f0 = F0 is 1 THz.
"""
import math
import time

import numpy as np
import torch

torch.set_grad_enabled(False)
f8 = torch.float64
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU, ZU, CEIL, LIM = 576.62, 169.75, 0.429, 0.386
WID = 10.0 / LU / (2 * math.atanh(0.8))
SLOT, EDGE, DUTY = 58.58, 4.0, 0.8
E, EPS0, EPSZ, HBAR, VF, KB = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6, 1.380649e-23
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)
THETA1 = KB * 353.0 / (1e16 * LU * 1e-9 * 1e-6 * HBAR * KF / VF * SU ** 2)          # k T in model units for a cell 1 um wide
SMOOTH, CSM = 0.2, 1.1
MAIN = (136.056, 85.290, 136.056)
PART5 = (109.967, 68.936, 109.967)


def g_of(d_nm):
    return 2 * E * E * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def speed(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


S0 = float(speed(g_of(10.0)))


def stack_g(st):
    """g of the closed form over an S stretch and over the gap, and the top gate's share of the capacitance in both"""
    dt, ds, db = st
    return g_of(1 / (1 / dt + 1 / ds)), g_of(1 / (1 / dt + 1 / (ds + db))), (1 / dt) / (1 / dt + 1 / ds), (1 / dt) / (1 / dt + 1 / (ds + db))


def K_of(hs, g1):
    return (speed(g1 * np.sqrt(hs)) / S0) ** 2 / hs


def step(x):
    return 0.5 * (1 + np.tanh(x / WID))


def window(t, nslot=10 ** 9):
    if t < 0 or t >= nslot * SLOT:
        return 0.0
    t = t % SLOT
    end = DUTY * SLOT
    return 0.0 if t >= end else 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))


def cw(ramp):
    return (lambda t: 1.0) if ramp <= 0 else (lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * max(t, 0.0) / ramp)))


class Grid:
    """geometry and constants of all rows; arrays [cells or faces, rows]"""

    def __init__(self, geom, rows, m=4):
        self.geom, self.rows, self.m = geom, rows, m
        B = len(rows)
        n1, n2, n3 = 8 * m, 5 * m, 8 * m
        Ls = np.array([r.get("len", MAIN) for r in rows], float) / LU                 # [rows, 3]
        half = np.concatenate([np.repeat((Ls[:, 0] / n1)[None], n1, 0), np.repeat((Ls[:, 1] / n2)[None], n2, 0), np.repeat((Ls[:, 2] / n3)[None], n3, 0)])
        gS, gG, tS, tG = np.array([stack_g(r.get("stack", (5, 5, 5))) for r in rows]).T
        reg = np.r_[np.zeros(n1, int), np.ones(n2, int), np.zeros(n3, int)]
        if geom == "mirror":
            self.dx = np.concatenate([half[::-1], half])
            self.reg = np.r_[reg[::-1], reg]
        else:
            self.dx, self.reg = half, reg
        n = self.n = len(self.reg)
        self.L = Ls.sum(1)
        self.b0, self.b1 = Ls[:, 0], Ls[:, 0] + Ls[:, 1]
        self.xf = np.concatenate([np.zeros((1, B)), np.cumsum(self.dx, 0)]) - (self.L if geom == "mirror" else 0.0)
        if geom == "mirror":                                                          # exactly antisymmetric positions, so that the scheme keeps the parity to rounding
            self.xf = 0.5 * (self.xf - self.xf[::-1])
        self.xc = 0.5 * (self.xf[1:] + self.xf[:-1])
        self.gc_ = np.where(self.reg[:, None] == 0, gS[None], gG[None])
        self.gS, self.gG = gS, gG
        self.ratio_top = np.where(self.reg[:, None] == 0, 1.0, (tG / tS)[None])          # top gate's share against that over an S stretch
        lev = [r.get("lev", {}) for r in rows]
        self.hs = 1 + sum(np.array([lv.get(e, 0.0) for lv in lev])[None] * self.W(e, self.xc) for e in self.names())
        self.hsf = 1 + sum(np.array([lv.get(e, 0.0) for lv in lev])[None] * self.W(e, self.xf) for e in self.names())
        self.mc, self.mf = np.sqrt(self.hs), np.sqrt(self.hsf)
        self.K = K_of(self.hs, self.gc_)
        self.mK = self.mc * self.K
        self.KS1 = K_of(np.ones(B), gS)                                               # m K over an S stretch at density 1
        self.mKe = np.stack([self.mf[0] * K_of(self.hsf[0], gS), self.mf[-1] * K_of(self.hsf[-1], gS)])      # m K at the two ends
        self.dxf = 0.5 * (self.dx[1:] + self.dx[:-1])
        self.wl, self.wr = self.dx[1:] / (self.dx[1:] + self.dx[:-1]), self.dx[:-1] / (self.dx[1:] + self.dx[:-1])
        self.tau = np.array([r.get("tau", TAU) for r in rows], float)
        self.nu0 = np.array([r.get("nu0", NU0) for r in rows], float)
        self.J = np.array([r.get("J", 0.0) for r in rows], float)
        if geom == "mirror":
            gc, lc = np.array([r.get("gc", 0.0) for r in rows], float), np.array([max(r.get("lc", 0.0), 1e-6) for r in rows], float) / LU
            p = (step(self.xc + lc / 2) - step(self.xc - lc / 2))
            self.Gc = gc[None] * p / (p * self.dx).sum(0)[None]

    def names(self):
        return ("Si", "SoL", "SoR", "So", "T") if self.geom == "mirror" else ("S1", "S2", "T")

    def W(self, e, x):
        b0, b1 = self.b0[None], self.b1[None]
        if self.geom == "mirror":
            tc = np.array([r.get("tc", 0.0) for r in self.rows], float)[None] / LU
            return {"Si": lambda: step(x + b0) - step(x - b0), "SoR": lambda: step(x - b1), "SoL": lambda: step(-x - b1), "So": lambda: step(x - b1) + step(-x - b1),
                    "TR": lambda: step(x), "TL": lambda: step(-x), "T": lambda: np.ones_like(x), "TC": lambda: step(x + tc) - step(x - tc), "TO": lambda: 1 - step(x + tc) + step(x - tc)}[e]()
        return {"S1": lambda: step(b0 - x), "S2": lambda: step(x - b1), "T": lambda: np.ones_like(x)}[e]()

    def pot(self, e):
        """potential m K dh_ref per unit amplitude of the electrode's voltage: at the cells [cells, rows], and dh_ref at the two ends [2, rows]"""
        V = np.array([r.get("form", "V") == "V" for r in self.rows])[None]
        w, we = self.W(e, self.xc), self.W(e, self.xf[[0, -1]])
        ratio = self.ratio_top if e.startswith("T") else 1.0
        return np.where(V, w * ratio * self.KS1[None], w * self.mK), np.where(V, we * self.KS1[None] / self.mKe, we)


def smooth_into(v, Z, out, sm):
    """out += sm x fourth difference of v (its sum over the cells is zero)"""
    d = Z[2:-2]
    torch.add(v[2:], v[:-2], out=d)
    d.add_(v[1:-1], alpha=-2)
    o = Z[2:] + Z[:-2]
    o.add_(Z[1:-1], alpha=-2)
    out.addcmul_(o, sm) if isinstance(sm, torch.Tensor) else out.add_(o, alpha=sm)


class Run:
    def __init__(self, geom, rows, m=4, f0=F0, dt_factor=1.0, envs=None, theta=None, seed=0, npp=None, common=None):
        """envs: {name: function of t}; theta: k T in model units (thermal noise at every place of loss, new random numbers every step); common: rows per block that get the same noise"""
        self.g = g = Grid(geom, rows, m)
        self.geom, self.rows, self.B, self.n = geom, rows, len(rows), g.n
        self.f0, self.w0, self.T0 = f0, 2 * math.pi * f0, 1 / f0
        self.envs = envs or {"cw": cw(0.0)}
        T = self.T = lambda a: torch.tensor(np.asarray(a, float), dtype=f8)
        dxm = float(g.dx.min())
        R = np.array([r.get("R", 0.0) for r in rows], float) / ZU
        stiff = max(1e-9, float((2 * R * 2.2).max())) if geom == "quarter" else max(1e-9, float((g.Gc * g.mK).max() * dxm))
        npp = npp or int(math.ceil(self.T0 / min(dt_factor * dxm / CSM, 2.0 * dxm / stiff)))
        self.npp, self.dt = npp + (npp % 2), self.T0 / (npp + (npp % 2))
        n, B = self.n, self.B
        self.hs, self.mK, self.imf = T(g.hs), T(g.mK), T(-1 / g.mf[1:-1])
        self.idx, self.idxf, self.nux = T(1 / g.dx), T(1 / g.dxf), T(g.nu0[None] / (g.dx * TEE))
        self.wl, self.wr, self.ge = T(g.wl), T(g.wr), T(1 / g.tau)[None]
        self.uniform = bool(np.allclose(g.wl, 0.5))
        self.hsf0 = T(g.hsf[0])
        self.smh = T(np.repeat((-SMOOTH * CSM / 16 / g.KS1)[None], n, 0))             # times 1/dx afterwards
        self.smq = T(np.repeat((-SMOOTH * CSM / (16 * g.dx.mean(0)))[None], n + 1, 0))
        self.JH = T(g.J[None] / g.hsf / g.tau[None]) if np.any(g.J) else None
        self.Gc = T(g.Gc) if geom == "mirror" and np.any(g.Gc) else None
        self.chan()
        if geom == "quarter":
            src = np.array([r.get("src", "density") for r in rows])
            self.both, self.pres = torch.tensor(src == "both"), torch.tensor(src == "pressure")
            self.R, self.mK0, self.K0, self.J = T(R), T(g.mKe[0]), T(g.mKe[0] / g.mf[0]), T(g.J)
            self.zk = self.R / self.mK0
        self.Zb, self.Zq = torch.zeros((n + 2, B), dtype=f8), torch.zeros((n + 3, B), dtype=f8)
        e = lambda k: torch.empty((k, B), dtype=f8)
        self.phi, self.Hi, self.u, self.qs, self.mF, self.tmp = e(n), e(n - 1), torch.zeros((n + 1, B), dtype=f8), e(n), e(n), e(n - 1)
        self.k = [(e(n), torch.zeros((n + 1, B), dtype=f8), e(n)) for _ in range(2)]
        self.st = (e(n), torch.zeros((n + 1, B), dtype=f8), e(n))
        self.h, self.q, self.P = self.hs.clone(), T(np.repeat(g.J[None], n + 1, 0)), torch.zeros((n, B), dtype=f8)
        s = T(np.array([r.get("seed", 0.0) for r in rows], float))[None]
        self.h.add_(s * T(np.sin(np.pi * g.xc / (2 * g.L[None]))))
        self.t0, self.step_no = 0.0, 0
        self.theta = None
        if theta is not None:
            th = np.array([r.get("theta", theta) for r in rows], float)
            self.gen = torch.Generator()
            self.gen.manual_seed(int(seed))
            self.common = common
            dt = self.dt
            dxf = np.concatenate([g.dx[:1] / 2, g.dxf, g.dx[-1:] / 2])
            self.aq = T(np.sqrt(2 * th[None] / (g.tau[None] * dxf * dt * g.mf)))
            self.aP = T(np.sqrt(2 * th[None] * g.nu0[None] / (TEE ** 2 * g.dx * dt * g.mc)))
            self.aG = T(np.sqrt(2 * th[None] * g.Gc / (g.dx * dt))) if self.Gc is not None else None
            self.ac = T(np.sqrt(2 * th * R / dt)) if geom == "quarter" and R.max() > 0 else None      # random voltage of the series contact
            self.theta = th
        self.fn = None

    def chan(self):
        """the voltages as sums over (harmonic, sine or cosine, envelope): potential at the cells and dh_ref at the ends"""
        g, ch = self.g, {}
        for b, r in enumerate(self.rows):
            for e, k, a, ph, env in r.get("dr", []):
                if a == 0:
                    continue
                if (e, "pot") not in ch:
                    ch[e, "pot"] = g.pot(e)
                w, we = ch[e, "pot"]
                for quad, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                    if abs(c) < 1e-14:
                        continue
                    if (k, quad, env) not in ch:
                        ch[k, quad, env] = [np.zeros((g.n, self.B)), np.zeros((2, self.B))]
                    ch[k, quad, env][0][:, b] += a * c * w[:, b]
                    ch[k, quad, env][1][:, b] += a * c * we[:, b]
        self.ch = [(key, self.T(v[0]), v[1]) for key, v in ch.items() if key[1] in ("s", "c")]
        self.end_swing = [(key, v) for key, _, v in self.ch]
        self.ends_t = [self.T(v) for _, _, v in self.ch]

    def amp(self, key, t):
        k, quad, env = key
        a = k * self.w0 * t
        return self.envs[env](t) * (math.sin(a) if quad == "s" else math.cos(a))

    def rates(self, h, q, P, t, out):
        dh, dq, dP = out
        phi, Hi, u, qs, mF = self.phi, self.Hi, self.u, self.qs, self.mF
        torch.sub(h, self.hs, out=phi)
        phi.mul_(self.mK)
        for key, D, _ in self.ch:
            s = self.amp(key, t)
            if s:
                phi.sub_(D, alpha=s)
        if self.uniform:
            torch.add(h[1:], h[:-1], out=Hi)
            Hi.mul_(0.5)
        else:
            torch.mul(h[:-1], self.wl, out=Hi)
            Hi.addcmul_(h[1:], self.wr)
        torch.div(q[1:-1], Hi, out=u[1:-1])
        if self.geom == "quarter":
            h0, P0, H0 = self.source(h, q, P, t)
            u[0] = q[0] / h0
            u[-1] = q[-1] / (1.5 * h[-1] - 0.5 * h[-2])
        torch.sub(u[1:], u[:-1], out=dP)
        dP.mul_(h).mul_(self.nux).sub_(P, alpha=1 / TEE)
        torch.sub(q[:-1], q[1:], out=dh)
        smooth_into(phi, self.Zb, dh, self.smh)
        dh.mul_(self.idx)
        if self.Gc is not None:
            dh.addcmul_(self.Gc, phi, value=-1.0)
        torch.add(q[1:], q[:-1], out=qs)
        qs.mul_(qs)
        torch.addcdiv(P, qs, h, value=-0.25, out=mF)                                  # - (q^2/h - P)
        d = dq[1:-1]
        torch.sub(phi[1:], phi[:-1], out=d)
        d.mul_(Hi).mul_(self.imf)
        d.add_(mF[1:]).sub_(mF[:-1])
        d.mul_(self.idxf)
        if self.geom == "quarter":
            phi0 = self.mK0 * (h0 - H0)
            dq[0] = 2 * self.idx[0] * ((mF[0] + q[0] * q[0] / h0 - P0) - h0 / torch.sqrt(self.hsf0) * (phi[0] - phi0))
            if self.fn is not None and self.ac is not None:
                dq[0].add_(2 * self.idx[0] * h0 / torch.sqrt(self.hsf0) * self.fn[3])
            dq.addcmul_(q, self.ge, value=-1.0)
            if self.JH is not None:
                dq[1:-1].addcmul_(Hi, self.JH[1:-1])
                dq[0].add_(h0 * self.JH[0])
        else:
            d.addcmul_(q[1:-1], self.ge, value=-1.0)
            dq[0] = 0.0
        smooth_into(q, self.Zq, dq, self.smq)
        if self.fn is not None:
            d.addcmul_(self.fn[0][1:-1], torch.sqrt(Hi))
            dP.addcmul_(self.fn[1], torch.sqrt(h))
            if self.fn[2] is not None:
                dh.add_(self.fn[2])
            if self.geom == "quarter":
                dq[0].add_(self.fn[0][0] * torch.sqrt(h0))
        if self.geom == "mirror":
            dq[0] = 0.0
        dq[-1] = 0.0

    def source(self, h, q, P, t):
        H0 = self.hsf0.clone()
        for (key, _, _), e in zip(self.ch, self.ends_t):
            H0 = H0 + e[0] * self.amp(key, t)
        h0 = H0 - self.zk * (q[0] - self.J)
        P0 = torch.where((q[0] < 0) & ~self.both, 1.5 * P[0] - 0.5 * P[1], torch.zeros_like(h0))
        h0 = torch.where(self.pres & (q[0] < 0), torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / self.K0, min=1e-12)), h0)
        return h0, P0, H0

    def noise(self):
        nb = self.common or self.B
        r = lambda k: torch.randn((k, nb), dtype=f8, generator=self.gen).repeat(1, self.B // nb)
        self.fn = (self.aq * r(self.n + 1), self.aP * r(self.n), self.aG * r(self.n) if self.aG is not None else None, self.ac * r(1)[0] if self.ac is not None else None)

    def go(self, nper, every=8, harm=(0, 1, 2, 3), keep=False, stop=None, log=None):
        """advance by nper carrier periods.  Returns a dict: Z[quantity][harmonic][period, row] with y = Im(Z exp(i k w0 t)) (harmonic 0: the mean); quantities L, R (density minus what the gates
        ask for at the two ends), C (density at x = 0 minus the rest density there); umax, hmin [period, row]; charge [period, row]; t0 of every period; dead [row]."""
        g, dt, npp, B = self.g, self.dt, self.npp, self.B
        mid = self.n // 2
        quant = ("L", "R", "C") if self.geom == "mirror" else ("R", "S")
        Z = {a: {k: np.zeros((nper, B), complex) for k in harm} for a in quant}
        umax, hmin, uat = np.zeros((nper, B)), np.zeros((nper, B)), np.zeros((nper, B))
        charge = np.zeros((nper, B))
        if not hasattr(self, "dead"):
            self.dead = np.full(B, np.nan)
        raw = {a: [] for a in quant}
        times = []
        tic = time.time()
        h, q, P, st = self.h, self.q, self.P, self.st
        for per in range(nper):
            ts = self.t0 + (self.step_no + np.arange(npp)) * dt
            ends = {key: np.array([self.amp(key, t) for t in ts])[:, None] * v[:, None, :] for key, v in self.end_swing}       # [2, npp, rows]
            rec = {a: torch.empty((npp, B), dtype=f8) for a in quant}
            um, hm, ua = torch.zeros(B, dtype=f8), torch.full((B,), 9.0, dtype=f8), torch.zeros(B, dtype=torch.long)
            for i in range(npp):
                t = float(ts[i])
                if self.theta is not None:
                    self.noise()
                rec["R"][i] = 1.5 * h[-1] - 0.5 * h[-2]
                if self.geom == "mirror":
                    rec["L"][i] = 1.5 * h[0] - 0.5 * h[1]
                    rec["C"][i] = 0.5 * (h[mid - 1] + h[mid])
                k, a = self.k
                self.rates(h, q, P, t, k)                                             # k: first stage, then the weighted sum of all four; a: the later stages
                if self.geom == "quarter":
                    rec["S"][i] = q[0]
                if i % every == 0:
                    v, j = self.u.abs().max(0)
                    up = v > um
                    ua = torch.where(up, j, ua)
                    um, hm = torch.maximum(um, v), torch.minimum(hm, h.min(0).values)
                    bad = ~((v < 2.0) & (h.min(0).values > 1e-3))
                    if bool(bad.any()):
                        w = bad.numpy() & np.isnan(self.dead)
                        self.dead[w] = t
                        h[:, bad], q[:, bad], P[:, bad] = self.hs[:, bad], self.T(g.J)[bad], 0.0
                        for _, D, _ in self.ch:
                            D[:, bad] = 0.0
                        self.rates(h, q, P, t, k)
                src = k
                for f, w in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
                    torch.add(h, src[0], alpha=f * dt, out=st[0]), torch.add(q, src[1], alpha=f * dt, out=st[1]), torch.add(P, src[2], alpha=f * dt, out=st[2])
                    self.rates(st[0], st[1], st[2], t + f * dt, a)
                    k[0].add_(a[0], alpha=w), k[1].add_(a[1], alpha=w), k[2].add_(a[2], alpha=w)
                    src = a
                h.add_(k[0], alpha=dt / 6), q.add_(k[1], alpha=dt / 6), P.add_(k[2], alpha=dt / 6)
                self.fn = None
            self.step_no += npp
            for a in quant:
                y = rec[a].numpy()
                if a in ("L", "R"):
                    y = y - g.hsf[0 if a == "L" else -1][None] - sum(v[0 if a == "L" else 1] for v in ends.values())
                elif a == "C":
                    y = y - g.hsf[mid][None]
                for kk in harm:
                    Z[a][kk][per] = y.mean(0) if kk == 0 else 2j * (y * np.exp(-1j * kk * self.w0 * ts)[:, None]).mean(0)
                if keep:
                    raw[a].append(y)
            times.append(float(ts[0]))
            umax[per], hmin[per], uat[per] = um.numpy(), hm.numpy(), g.xf[ua.numpy(), np.arange(B)] * LU
            charge[per] = ((h.numpy() - g.hs) * g.dx).sum(0)
            if log and (per + 1) % log == 0:
                print("      period %d of %d, %.0f s" % (per + 1, nper, time.time() - tic), flush=True)
            if stop and stop(per, Z, umax):
                nper = per + 1
                break
        cut = lambda a: a[:nper]
        res = dict(Z={a: {k: cut(v) for k, v in d.items()} for a, d in Z.items()}, umax=cut(umax), hmin=cut(hmin), uat=cut(uat), charge=cut(charge), t=np.array(times), dead=self.dead.copy(),
                   npp=npp, seconds=time.time() - tic)
        if self.geom == "mirror":
            res["odd"] = {k: 0.5 * (res["Z"]["R"][k] - res["Z"]["L"][k]) for k in harm}
            res["even"] = {k: 0.5 * (res["Z"]["R"][k] + res["Z"]["L"][k]) for k in harm}
        if keep:
            res["raw"] = {a: np.concatenate(v) for a, v in raw.items()}
            res["ts"] = self.t0 + np.arange(len(res["raw"]["R"])) * dt
        return res


def rate_matrix(geom, row, m=4, f0=F0, eps=1e-7):
    """matrix of the linearised program around rest, from the program itself (central differences of its rates); fields (h, q on the faces that move, P)"""
    n = 21 * m * (2 if geom == "mirror" else 1)
    lo = 1 if geom == "mirror" else 0
    nq = n - 1 if geom == "mirror" else n
    N = 2 * n + nq
    r = {k: v for k, v in row.items() if k not in ("dr", "seed")}
    c = Run(geom, [r] * N, m, f0)
    M = np.zeros((N, N))
    for sgn in (1, -1):
        h, q, P = c.hs.clone(), torch.zeros((n + 1, N), dtype=f8), torch.zeros((n, N), dtype=f8)
        for j in range(n):
            h[j, j] += sgn * eps
            P[j, n + nq + j] += sgn * eps
        for j in range(nq):
            q[lo + j, n + j] += sgn * eps
        c.rates(h, q, P, 0.0, c.k[0])
        dh, dq, dP = [a.numpy().copy() for a in c.k[0]]
        M += sgn * np.concatenate([dh, dq[lo:lo + nq], dP]) / (2 * eps)
    return M, c.g, (n, nq, lo)


def free_waves(geom, row, m=4, f0=F0, top=4.5):
    """free waves exp(s t) with 0.3 f0 < f < top f0, sorted by frequency: list of dict(f in units of f0, decay per time unit, parity '+' even / '-' odd / '' (quarter))"""
    M, g, (n, nq, lo) = rate_matrix(geom, row, m, f0)
    s, V = np.linalg.eig(M)
    out = []
    for i in np.argsort(s.imag):
        f = s[i].imag / (2 * math.pi * f0)
        if 0.3 < f < top and s[i].real > -1.2:
            v = V[:n, i]
            par = ""
            if geom == "mirror":
                a = np.vdot(v[::-1], v).real / np.vdot(v, v).real
                par = "+" if a > 0 else "-"
            out.append(dict(f=float(f), decay=float(-s[i].real), parity=par))
    return out
