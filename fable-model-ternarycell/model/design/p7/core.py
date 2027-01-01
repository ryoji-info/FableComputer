# -*- coding: utf-8 -*-
"""core.py (lane C, round 2, 24 December 2026): the cell in time with PLAN2.md, section 1, built in.  Processor, torch.  Started from round 1's mir6.py (law M) and dtime.py (law G), written anew with x as the first index.

LAW M:   h_t + q_x = S;   q_t + (q^2/h - P)_x + (h/m_s) phi_x = - (q - h J/h_s)(1/tau + Gamma) [+ u min(S, 0)];   phi = m_s K (h - h_s) - V
LAW G:   h_t + (h u)_x = S;   p_t + B_x = - (p - p_s)(1/tau + Gamma) + (m_s/h) P_x [- max(S, 0) p/h];   B = sqrt(h) vF^2 G(b) - m_s vF^2 + E_s (h - h_s) - V,   E_s = m_s K - vF^2/(2 m_s)
both:    tau_ee P_t + P = nu0 h u_x;    S = - G_c(x) phi  or  - G_c(x) B;    Gamma = kappa G_c vF^2/(2 m_s)
Closed forms used for law G:  with a = p^2/(2 vF^2) and s = sqrt(a + sqrt(a^2 + h^2)):   u = p/s,   sqrt(h) G(b) = s     (from p = sqrt(h) u G(b), G = (1 - b^2)^(-1/4))
Grid: h, P in the middle of equal cells, q or p on the faces; centred differences, Runge-Kutta 4, weak smoothing by fourth differences (0.2 of the largest wave speed), as mir6.py.

row = dict(A clock, form 'V'|'P', clock {TL,TR,Si,SoL,SoR | T,Si,So}, Si, SoL, SoR (quarter: Si, So): a level or one per slot, len (inner, gap, outer) nm, stack (d_T, d_S, d_B) nm, gc, lc, J, R)
options: law, kedge 'soft' (PLAN2 1.3) | 'sharp' (round 1), kappa, mom True (PLAN2 1.2: leaving fluid takes its velocity) | False (round 1), sigma_n nm (0: independent in every cell)
Read: Z = y of PLAN2 1.5 from V = m K (h - h_ref) - (m/h_s) P at the wall;  Zy = Part VI's y = h - h_ref at the wall (extrapolated)."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *            # noqa

torch.set_grad_enabled(False)
SM, CMAX = 0.2, 1.1
VFM = 1.0e6 / SU                                                        # 0.42896
VF2 = VFM ** 2
NUH = lambda s: NU0 / (1 + s * TEE)


def _lev(v, nslot):
    v = np.atleast_1d(np.asarray(v, float))
    return np.full(nslot, v[0]) if len(v) == 1 else v[:nslot]


class Cells:
    """profiles of a batch; arrays [x, row]"""

    def __init__(self, rows, N, geom="mirror", nslot=1, kedge="soft", kappa=0.45, tau=TAU):
        self.rows, self.geom, self.N, self.nslot, self.B, self.kedge = rows, geom, N, nslot, len(rows), kedge
        self.mir = geom == "mirror"
        M = self.M = 2 * N if self.mir else N
        ln = np.array([r.get("len", MAIN) for r in rows], float) / LU
        self.b0, self.b1, self.L = ln[:, 0], ln[:, 0] + ln[:, 1], ln.sum(1)
        self.dx = self.L / N
        o = -self.L if self.mir else 0 * self.L
        self.xc, self.xf = o + (np.arange(M)[:, None] + 0.5) * self.dx, o + np.arange(M + 1)[:, None] * self.dx
        a = np.abs(self.xc)
        self.fg = np.clip((np.minimum(a + self.dx / 2, self.b1) - np.maximum(a - self.dx / 2, self.b0)) / self.dx, 0, 1)
        st = np.array([r.get("stack", (5.0, 5.0, 5.0)) for r in rows], float)
        self.gS, self.gG = np.array([g_of(1 / (1 / t + 1 / s)) for t, s, b in st]), np.array([g_of(1 / (1 / t + 1 / (s + b))) for t, s, b in st])
        self.rT = np.array([((1 / t) / (1 / t + 1 / (s + b))) / ((1 / t) / (1 / t + 1 / s)) for t, s, b in st])      # t_gap/t_S
        self.MK1 = K_of(np.ones(self.B), self.gS)
        self.Pc, self.Pf = self.prof(self.xc), self.prof(self.xf)
        keys = ("Si", "SoL", "SoR") if self.mir else ("Si", "_", "So")
        self.lev = np.array([[_lev(r.get(k, 0.0), nslot) for k in keys] for r in rows])                   # [row, 3, slot]
        self.T0lev = np.array([float(r.get("T", 0.0)) for r in rows])                                       # a shift under the whole top gate
        A = np.array([float(r.get("A", 0.0)) for r in rows])
        self.V = np.array([r.get("form", "V") == "V" for r in rows])
        self.sc, self.tc = self.drive(self.xc, self.Pc, A)
        self.sf, self.tf = self.drive(self.xf, self.Pf, A)
        self.G = np.zeros((M, self.B))
        for b, r in enumerate(rows):
            if r.get("gc", 0) > 0:
                p = contact_p(self.xc[:, b], r["lc"])
                self.G[:, b] = r["gc"] * p / (p.sum() * self.dx[b])
        self.Gf = np.zeros((M + 1, self.B))
        self.Gf[1:-1] = 0.5 * (self.G[1:] + self.G[:-1])
        self.kappa = np.array([float(r.get("kappa", kappa)) for r in rows])
        self.tau = np.array([float(r.get("tau", tau)) for r in rows])

    def prof(self, x):
        el = 0.5 * (1 + np.tanh((-x - self.b1) / WE)) if self.mir else 0 * x
        return np.stack([0.5 * (1 - np.tanh((np.abs(x) - self.b0) / WE)), el, 0.5 * (1 + np.tanh((x - self.b1) / WE))])

    def drive(self, x, pr, A):
        """sum of a_e W_e: S gates; top gate"""
        s, t = np.zeros_like(x), np.zeros_like(x)
        dflt = dict(TL=-1.0, TR=1.0) if self.mir else dict(T=1.0)
        for b, r in enumerate(self.rows):
            for e, amp in r.get("clock", dflt).items():
                if not amp:
                    continue
                if e == "T":
                    t[:, b] += amp
                elif e == "TR":
                    t[:, b] += amp * 0.5 * (1 + np.tanh(x[:, b] / WE))
                elif e == "TL":
                    t[:, b] += amp * 0.5 * (1 + np.tanh(-x[:, b] / WE))
                else:
                    s[:, b] += amp * pr[{"Si": 0, "SoL": 1, "SoR": 2, "So": 2}[e]][:, b]
        return A * s, A * t

    def KV(self, hs, pr, sg, tg, fg=None):
        """K and the potential V per unit of the carrier at the points of pr"""
        KS, KG = K_of(hs, self.gS), K_of(hs, self.gG)
        m = np.sqrt(hs)
        if self.kedge == "sharp" and fg is not None:                       # round 1: average over the grid cell that holds the edge
            K = 1 / (fg / KG + (1 - fg) / KS)
            mK = m * K
            wV = sg * self.MK1 / mK + tg * self.MK1 / m * (fg * self.rT / KG + (1 - fg) / KS)
            return K, np.where(self.V, mK * wV, mK * (sg + tg))
        f = np.clip(1 - pr.sum(0), 0, 1) if self.kedge == "soft" else 0 * hs
        K = KS + (KG - KS) * f
        return K, np.where(self.V, self.MK1 * (sg + tg * (1 + (self.rT - 1) * f)), m * K * (sg + tg))

    def rest(self, lev):
        """numpy arrays for the levels lev [row, 3]"""
        lev = np.asarray(lev)
        hc = 1 + self.T0lev + np.einsum("bk,kxb->xb", lev, self.Pc)
        hf = 1 + self.T0lev + np.einsum("bk,kxb->xb", lev, self.Pf)
        m, mf = np.sqrt(hc), np.sqrt(hf)
        K, V = self.KV(hc, self.Pc, self.sc, self.tc, self.fg)
        Pe = self.Pf[:, [0, -1]]
        Ke, Ve = self.KV(hf[[0, -1]], Pe, self.sf[[0, -1]], self.tf[[0, -1]])
        he, me = hf[[0, -1]], mf[[0, -1]]
        r = dict(hc=hc, m=m, mK=m * K, V=V, hf=hf, mf=mf, he=he, me=me, emK=me * Ke, we=Ve / (me * Ke))
        r["it"] = 1 / self.tau + self.kappa * self.Gf * VF2 / (2 * mf)
        r["Es"] = r["mK"] - VF2 / (2 * m)
        r["Ese"] = r["emK"] - VF2 / (2 * me)
        return r


def s_of(p, h):
    a = p * p / (2 * VF2)
    return np.sqrt(a + np.sqrt(a * a + h * h))


def p_of(u, h):
    return np.sqrt(h) * u * (1 - (u / VFM) ** 2) ** -0.25


def run(rows, law="G", N=100, geom="mirror", nslot=1, read_slots=None, reads=READS, dt_factor=1.5, dtype=torch.float64, theta=0.0, seed=0, sigma_n=15.0, kedge="soft", kappa=0.45, mom=True, tau=TAU, smooth=SM, every=2,
        t_pre=0.0, log=None, har=False, trace=None, common=None):
    """returns Z, Zy [rows, read slots, reads], Zend (left, right), ... ; theta: temperature in model units (THETA1/W_um * scale^2), one or one per row"""
    tic = time.time()
    B = len(rows)
    read_slots = tuple(range(nslot)) if read_slots is None else tuple(read_slots)
    cl = Cells(rows, N, geom, nslot, kedge, kappa, tau)
    mir, M = cl.mir, cl.M
    T = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=dtype)
    full = lambda v, m: T(np.broadcast_to(v, (m, B)))
    npp = int(math.ceil(T0 / (dt_factor * cl.dx.min() / CMAX)))
    dt = T0 / npp
    G = law == "G"
    J = np.array([float(r.get("J", 0.0)) for r in rows])
    Zs = np.array([float(r.get("R", 0.0)) / ZU for r in rows])
    drift, shunt = bool(J.any()), bool(cl.G.any())
    if mir and (drift or Zs.any()):
        raise ValueError("no drift and no series contact in the mirror geometry")
    idx, idf, sm_c, sm_f = full(1 / cl.dx, M), full(1 / cl.dx, M - 1), full(-smooth * CMAX / (16 * cl.dx), M), full(-smooth * CMAX / (16 * cl.dx), M + 1)
    n0dx, ige, iv2 = full(NU0 / TEE / cl.dx, M), 1 / TEE, 1 / (2 * VF2)
    Gc = T(cl.G)

    def pack(r):
        o = dict(hc=T(r["hc"]), V=T(r["V"]), it=T(r["it"]), mfdx=T(r["mf"][1:-1] / cl.dx), imfdx=T(1 / (r["mf"][1:-1] * cl.dx)), he=T(r["he"]), we=T(r["we"]), emK=T(r["emK"]), im4=T(r["hc"] ** -0.25), imf=T(1 / r["mf"]), mf=T(r["mf"]),
                 poh=T(r["me"] / r["he"]))
        if G:
            o.update(Es=T(r["Es"]), B0=T(-r["m"] * VF2 - r["Es"] * r["hc"]))
        else:
            o.update(mK=T(r["mK"]), mKh=T(r["mK"] * r["hc"]))
        if not mir:
            us = J / r["hf"]
            o.update(ps=T(p_of(us, r["hf"])) if G else T(np.broadcast_to(J, r["hf"].shape)), hf=T(r["hf"]), n=r)
        return o

    st = [pack(cl.rest(cl.lev[:, :, s])) for s in range(nslot)]
    same = [s + 1 < nslot and np.array_equal(cl.lev[:, :, s], cl.lev[:, :, s + 1]) for s in range(nslot)]

    def state(t):
        s = min(max(int(t // SLOT), 0), nslot - 1)
        loc = t - s * SLOT
        if s + 1 < nslot and loc > TC - TW / 2:
            if loc >= TC + TW / 2:
                return st[s + 1]
            if same[s]:
                return st[s]
            a = 0.5 * (1 - math.cos(math.pi * (loc - (TC - TW / 2)) / TW))
            return pack(cl.rest(cl.lev[:, :, s] + a * (cl.lev[:, :, s + 1] - cl.lev[:, :, s])))
        return st[s]

    E = lambda m: torch.empty((m, B), dtype=dtype)
    O = lambda m: torch.zeros((m, B), dtype=dtype)
    pc, a, w, X, H, af, wf, U, Q, dl, S, Sf = E(M), E(M), E(M), E(M), E(M - 1), E(M - 1), E(M - 1), O(M + 1), O(M + 1), E(M - 1), E(M), E(M - 1)
    Zb, Zq, o1, o2, oc, of = O(M + 2), O(M + 3), E(M), E(M + 1), E(M - 2), E(M - 1)
    lang = [None]
    zero = torch.zeros(B, dtype=dtype)
    Jt, Zst = T(J), T(Zs)
    keep = {}

    def smoo(v, Z, sm, out, o):
        d = Z[2:-2]
        torch.add(v[2:], v[:-2], out=d)
        d.add_(v[1:-1], alpha=-2)
        torch.add(Z[2:], Z[:-2], out=o)
        o.add_(Z[1:-1], alpha=-2)
        out.addcmul_(o, sm)

    def rates(h, p, P, s, c, out):
        dh, dp, dP = out
        torch.add(h[1:], h[:-1], out=H)
        H.mul_(0.5)
        pi = p[1:-1]
        torch.add(p[1:], p[:-1], out=pc)
        pc.mul_(0.5)
        if G:
            torch.mul(pc, pc, out=a)
            a.mul_(iv2)
            torch.mul(a, a, out=w)
            w.addcmul_(h, h).sqrt_().add_(a).sqrt_()
            torch.mul(w, VF2, out=X)
            X.addcmul_(s["Es"], h).add_(s["B0"]).add_(s["V"], alpha=-c)      # the head B
            torch.mul(pi, pi, out=af)
            af.mul_(iv2)
            torch.mul(af, af, out=wf)
            wf.addcmul_(H, H).sqrt_().add_(af).sqrt_()
            torch.div(pi, wf, out=U[1:-1])
            torch.mul(H, U[1:-1], out=Q[1:-1])
        else:
            torch.mul(s["mK"], h, out=X)
            X.sub_(s["mKh"]).add_(s["V"], alpha=-c)                          # phi
            torch.div(pi, H, out=U[1:-1])
            Q.copy_(p)
        if not mir:
            H0 = s["he"][0] + s["we"][0] * c
            h0 = H0
            if G:
                for _ in range(6 if Zs.any() else 1):
                    a0 = p[0] * p[0] * iv2
                    s0 = torch.sqrt(a0 + torch.sqrt(a0 * a0 + h0 * h0))
                    h0 = H0 - Zst * (h0 * p[0] / s0 - Jt) / s["emK"][0]
                a0 = p[0] * p[0] * iv2
                s0 = torch.sqrt(a0 + torch.sqrt(a0 * a0 + h0 * h0))
                U[0] = p[0] / s0
                Q[0] = h0 * U[0]
            else:
                h0 = H0 - Zst * (p[0] - Jt) / s["emK"][0]
                U[0] = p[0] / h0
            hL = 1.5 * h[-1] - 0.5 * h[-2]
            U[-1] = Jt / hL
            Q[-1] = Jt
            P0 = torch.where(Q[0] < 0, 1.5 * P[0] - 0.5 * P[1], zero)
            keep["h0"] = h0
        torch.sub(U[1:], U[:-1], out=dP)
        dP.mul_(h).mul_(n0dx).sub_(P, alpha=ige)
        torch.sub(Q[:-1], Q[1:], out=dh)
        dh.mul_(idx)
        torch.sub(h, s["hc"], out=o1)
        smoo(o1, Zb, sm_c, dh, w)
        if shunt:
            torch.mul(Gc, X, out=S)
            S.neg_()
            dh.add_(S)
        d = dp[1:-1]
        torch.sub(X[:-1], X[1:], out=d)
        if G:
            d.mul_(idf)
            torch.sub(P[1:], P[:-1], out=dl)
            dl.mul_(s["mfdx"]).div_(H)
            d.add_(dl)
        else:
            d.mul_(s["imfdx"]).mul_(H)
            torch.mul(pc, pc, out=a)
            a.div_(h)
            torch.sub(P, a, out=w)                                            # P - q^2/h
            torch.sub(w[1:], w[:-1], out=dl)
            d.addcmul_(dl, idf)
        if not mir:
            i2 = 2 * idx[0]
            if G:
                e0 = VF2 * s0 - s["mf"][0] * VF2 + T(s["n"]["Ese"][0]) * (h0 - s["he"][0]) - s["emK"][0] * s["we"][0] * c
                dp[0] = i2 * (e0 - X[0] + s["mf"][0] / h0 * (P[0] - P0))
                dp.addcmul_(s["it"], p - s["ps"], value=-1)
                torch.sub(p, s["ps"], out=o2)
            else:
                dp[0] = i2 * ((P[0] - pc[0] * pc[0] / h[0] + p[0] * p[0] / h0 - P0) - h0 / s["mf"][0] * (X[0] - s["emK"][0] * (h0 - H0)))
                if drift:
                    dp.add_(torch.cat([h0[None], H, hL[None]]) * Jt / s["hf"] * s["it"])
                    dp[-1] = 0
                dp.addcmul_(s["it"], p, value=-1)
                torch.sub(p, s["ps"], out=o2)
            smoo(o2, Zq, sm_f, dp, of1)
        else:
            dp[0], dp[-1] = 0.0, 0.0
            dp.addcmul_(s["it"], p, value=-1)
            smoo(p, Zq, sm_f, dp, of1)
        if shunt and mom:
            torch.add(S[1:], S[:-1], out=Sf)
            Sf.mul_(0.5)
            if G:
                Sf.clamp_(min=0).mul_(pi).div_(H)
                d.sub_(Sf)
            else:
                Sf.clamp_(max=0)
                d.addcmul_(Sf, U[1:-1])
        if lang[0] is not None:
            rq, rP, rh = lang[0]
            if G:
                d.add_(rq * torch.sqrt(s["mf"][1:-1] / H))
            else:
                d.add_(rq * torch.sqrt(H * s["imf"][1:-1]))
            dP.add_(rP * torch.sqrt(h.clamp(min=0)) * s["im4"])
            if shunt:
                dh.add_(rh)
        if mir:
            dp[0] = 0.0
        dp[-1] = 0.0

    of1 = E(M + 1)
    th = np.zeros(B) + np.asarray(theta, float)
    noisy = bool((th > 0).any())
    if noisy:
        if not mir:
            raise ValueError("noise only in the mirror geometry")
        gen = torch.Generator()
        gen.manual_seed(int(seed))
        nb = common or B
        aP, aG = T(np.sqrt(2 * th * NU0 / (TEE ** 2 * cl.dx * dt)) * np.ones((M, B))), T(np.sqrt(2 * th * cl.G / (cl.dx * dt)))
        aq0 = np.sqrt(2 * th / (cl.dx * dt))
        if sigma_n:
            if np.ptp(cl.dx) > 0:
                raise ValueError("smoothed noise needs the same lengths in all rows")
            FM = [T(smooth_matrix(x[:, 0] * LU, sigma_n, float(cl.L[0]) * LU, cl.dx[0] * LU)) for x in (cl.xf[1:-1], cl.xc, cl.xc)]
            nr = FM[0].shape[1]
            rnd = lambda i, m: FM[i] @ torch.randn((nr, nb), dtype=dtype, generator=gen).repeat(1, B // nb)
        else:
            rnd = lambda i, m: torch.randn((m, nb), dtype=dtype, generator=gen).repeat(1, B // nb)

    k0 = -int(round(t_pre / dt))
    s0 = state(0.0)
    h, p, P = s0["hc"].clone(), (s0["ps"].clone() if not mir else O(M + 1)), O(M)
    win = [(i, j, int(round((s * SLOT + r) / dt))) for i, s in enumerate(read_slots) for j, r in enumerate(reads)]
    kend = max(x[2] for x in win) + 1
    nR = len(reads)
    ZV, ZY, ha = np.zeros((B, len(read_slots), nR, 2), complex), np.zeros((B, len(read_slots), nR, 2), complex), np.zeros((B, len(read_slots), 3, 4), complex)
    j2 = min(1, nR - 1)
    umax, hmin, uw = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype), torch.zeros(B, dtype=torch.long)
    dead = np.full(B, np.nan)
    carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0
    sw = 1j * W0
    K1, K2, K3, K4 = [(E(M), O(M + 1), E(M)) for _ in range(4)]
    Y = (E(M), O(M + 1), E(M))
    s1 = state(k0 * dt)
    mid = M // 2
    for k in range(k0, kend + 1):
        t = k * dt
        s0, sh_, s1 = s1, state(t + 0.5 * dt), state(t + dt)
        c0, ch, c1 = carrier(t), carrier(t + 0.5 * dt), carrier(t + dt)
        if noisy:
            it = s0["it"][1:-1]
            lang[0] = (rnd(0, M - 1) * torch.sqrt(it) * T(aq0), rnd(1, M) * aP, rnd(2, M) * aG if shunt else None)
        hit = [x for x in win if x[2] - npp <= k < x[2]]
        if hit:
            hw = torch.stack([1.5 * h[0] - 0.5 * h[1], 1.5 * h[-1] - 0.5 * h[-2]])
            Pw = torch.stack([1.5 * P[0] - 0.5 * P[1], 1.5 * P[-1] - 0.5 * P[-2]])
            y = hw - s0["he"] - s0["we"] * c0
            fac = s0["poh"].numpy() * NUH(sw) * sw
            v = ((s0["emK"] * y - s0["poh"] * Pw).numpy() - fac * (s0["we"].numpy() * c0)) / (s0["emK"].numpy() + fac)
            e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
            for i, j, _ in hit:
                ZV[:, i, j] += (v * e).T
                ZY[:, i, j] += (y.numpy() * e).T
                if har and j == j2:
                    pt = np.stack([(0.5 * (h[mid - 1] + h[mid]) if mir else h[0]).numpy(), hw[0].numpy(), hw[1].numpy()], 1)
                    for n in range(4):
                        ha[:, i, :, n] += pt * ((1.0 if n == 0 else 2j) / npp * np.exp(-1j * n * W0 * (t + PHASE0)))
        if k % every == 0:
            torch.add(p[1:], p[:-1], out=pc)
            pc.mul_(0.5)
            if G:
                torch.mul(pc, pc, out=a)
                a.mul_(iv2)
                u = pc / torch.sqrt(a + torch.sqrt(a * a + h * h))
            else:
                u = pc / h
            u = u.abs()
            m, i = u.max(0)
            hm = h.min(0).values
            bad = ~((m < 3.0) & (hm > 1e-3))
            if bool(bad.any()):
                bn = bad.numpy()
                dead = np.where(bn & np.isnan(dead), t, dead)
                h, p, P = torch.where(bad, s0["hc"], h), torch.where(bad, torch.zeros_like(p) if mir else s0["ps"], p), torch.where(bad, torch.zeros_like(P), P)
                m, hm = torch.where(bad, torch.zeros_like(m), m), torch.where(bad, torch.ones_like(hm), hm)
            up = m > umax
            umax, uw, hmin = torch.where(up, m, umax), torch.where(up, i, uw), torch.minimum(hmin, hm)
        if trace is not None:
            trace(t, h, p, P, s0, c0)
        rates(h, p, P, s0, c0, K1)
        for y_, v_, k_ in zip(Y, (h, p, P), K1):
            torch.add(v_, k_, alpha=dt / 2, out=y_)
        rates(*Y, sh_, ch, K2)
        for y_, v_, k_ in zip(Y, (h, p, P), K2):
            torch.add(v_, k_, alpha=dt / 2, out=y_)
        rates(*Y, sh_, ch, K3)
        for y_, v_, k_ in zip(Y, (h, p, P), K3):
            torch.add(v_, k_, alpha=dt, out=y_)
        rates(*Y, s1, c1, K4)
        for v_, i in ((h, 0), (p, 1), (P, 2)):
            K2[i].add_(K3[i]).mul_(2).add_(K1[i]).add_(K4[i])
            v_.add_(K2[i], alpha=dt / 6)
        if log and k and k % log == 0:
            print("      step %d of %d, %.0f s" % (k, kend, time.time() - tic), flush=True)
    bad = np.isfinite(dead)
    out = lambda z: np.where(bad[:, None, None], np.nan, 0.5 * (z[..., 1] - z[..., 0]) if mir else z[..., 1])
    return dict(Z=out(ZV), Zy=out(ZY), Zend=ZV, Zyend=ZY, har=ha, umax=umax.double().numpy(), umax_x_nm=cl.xc[uw.numpy(), np.arange(B)] * LU, hmin=hmin.double().numpy(), dead=dead, npp=npp, dt=dt, seconds=time.time() - tic, state=(h, p, P), cells=cl)


def smooth_matrix(x_nm, sig, L_nm, dx_nm, step=None):
    """[x, raw]: unit white noise per grid cell smoothed with a Gaussian of standard deviation sig (nm).  Raw numbers on a grid of 0.6 sig that reaches 4 sig (rounded up) beyond both ends (the smoothed field has the
    same covariance as with raw numbers in every grid cell: the relative error is 2 exp(-(pi sig/step)^2) = 2e-12).  Long waves keep their strength."""
    step = step or 0.6 * sig
    n = int(math.ceil((L_nm + 4 * sig) / step))
    y = np.arange(-n, n + 1) * step
    return math.sqrt(dx_nm * step) * np.exp(-0.5 * ((np.asarray(x_nm)[:, None] - y[None]) / sig) ** 2) / (sig * math.sqrt(2 * math.pi))


def arm(name=None, A=0.1, len_=MAIN, lc=0.0, gc=None, Si=(0.0, 0.0), So=(0.0, 0.0), SoL=None, SoR=None, clock=None, R_c=150.0, W=0.686, **kw):
    """design with levels as pairs (bit 0, bit 1)"""
    return dict(A=A, form="V", clock=clock or dict(TL=-1.0, TR=1.0), len=tuple(len_), lc=lc, gc=(round(g_contact(lc, R_c, W), 4) if gc is None else gc) if lc else 0.0, Si=tuple(Si), SoL=tuple(SoL or So), SoR=tuple(SoR or So), **kw)


M220 = arm(A=0.140, len_=(136.056, 85.290, 136.056), lc=220.0, gc=0.7258, Si=(-0.20, 0.40))
MC2 = arm(A=0.165, len_=(255.0, 50.0, 110.0), lc=250.0, gc=0.8248, Si=(-0.30, 0.50), So=(0.50, 0.05))
OLD = dict(law="M", kedge="sharp", kappa=0.0, mom=False)                    # round 1's model


def held(d, bit):
    return dict(d, **{k: d[k][bit] for k in ("Si", "SoL", "SoR")})
