# -*- coding: utf-8 -*-
"""core2.py (lane C, round 2, 24 December 2026, 04:10): the time loop of core.py once more for the mirror geometry, the same equations and grid, made faster: slices are made once, everything is written in place.
New options: t_start (start of the row at a later time than 0, at rest with the levels of that slot; the clock runs by the same clock time), rate of the check of speed and density as before (every second step).
The quarter cell stays in core.py.  Test: t1_core2.py (the same numbers as core.py)."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *            # noqa
from core import Cells, smooth_matrix, arm, held, MC2, M220, OLD, NUH, VF2, VFM, SM, CMAX

torch.set_grad_enabled(False)
torch.set_flush_denormal(True)


class Fld:
    """h, p, P with their slices"""

    def __init__(self, h, p, P):
        self.h, self.p, self.P = h, p, P
        self.hr, self.hl, self.pr, self.pl, self.pi, self.Pr, self.Pl = h[1:], h[:-1], p[1:], p[:-1], p[1:-1], P[1:], P[:-1]
        self.p2, self.p0 = p[2:], p[:-2]
        self.all = (h, p, P)


class Sm:
    """fourth difference with zeros beyond the ends, as in core.py"""

    def __init__(self, m, B, dtype, sm):
        self.Z, self.o, self.sm = torch.zeros((m + 2, B), dtype=dtype), torch.empty((m, B), dtype=dtype), sm
        Z = self.Z
        self.d, self.a, self.b, self.c = Z[2:-2], Z[2:], Z[:-2], Z[1:-1]

    def add(self, v2, v0, v1, out):
        torch.add(v2, v0, out=self.d)
        self.d.add_(v1, alpha=-2)
        torch.add(self.a, self.b, out=self.o)
        self.o.add_(self.c, alpha=-2)
        out.addcmul_(self.o, self.sm)


def run(rows, law="G", N=100, nslot=1, read_slots=None, reads=READS, dt_factor=1.5, dtype=torch.float64, theta=0.0, seed=0, sigma_n=15.0, kedge="soft", kappa=0.45, mom=True, tau=TAU, smooth=SM, every=2, log=None, har=False,
        common=None, t_start=0.0, t_stop=None, trace=None, uslot=False):
    tic = time.time()
    B = len(rows)
    read_slots = tuple(range(nslot)) if read_slots is None else tuple(read_slots)
    cl = Cells(rows, N, "mirror", nslot, kedge, kappa, tau)
    M = cl.M
    T = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=dtype)
    full = lambda v, m: T(np.broadcast_to(v, (m, B)))
    npp = int(math.ceil(T0 / (dt_factor * cl.dx.min() / CMAX)))
    dt = T0 / npp
    G = law == "G"
    shunt = bool(cl.G.any())
    idx, idf = full(1 / cl.dx, M), full(1 / cl.dx, M - 1)
    n0dx, ige, iv2 = full(NU0 / TEE / cl.dx, M), 1 / TEE, 1 / (2 * VF2)
    Gc = T(-cl.G)

    def pack(r):
        o = dict(hc=T(r["hc"]), V=T(r["V"]), it=T(r["it"][1:-1]), mfdx=T(r["mf"][1:-1] / cl.dx), imfdx=T(1 / (r["mf"][1:-1] * cl.dx)), im4=T(r["hc"] ** -0.25), imf=T(1 / r["mf"][1:-1]), mf=T(r["mf"][1:-1]), he=r["he"], we=r["we"], emK=r["emK"],
                 poh=r["me"] / r["he"])
        if G:
            o.update(Es=T(r["Es"]), B0=T(-r["m"] * VF2 - r["Es"] * r["hc"]))
        else:
            o.update(mK=T(r["mK"]), mKh=T(r["mK"] * r["hc"]))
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
    pc, a, w, X, S, eta = E(M), E(M), E(M), E(M), E(M), E(M)
    H, af, wf, dl, Sf = [E(M - 1) for _ in range(5)]
    U, Q = O(M + 1), O(M + 1)
    Ui, Ur, Ul, Qi, Qr, Ql, Xr, Xl, Sr, Sl, wr, wl = U[1:-1], U[1:], U[:-1], Q[1:-1], Q[1:], Q[:-1], X[1:], X[:-1], S[1:], S[:-1], w[1:], w[:-1]
    e2, e0, e1 = eta[2:], eta[:-2], eta[1:-1]
    sh_h, sh_p = Sm(M, B, dtype, full(-smooth * CMAX / (16 * cl.dx), M)), Sm(M + 1, B, dtype, full(-smooth * CMAX / (16 * cl.dx), M + 1))
    lang = [None]
    add, mul, sub, div = torch.add, torch.mul, torch.sub, torch.div

    def rates(f, s, c, out):
        h, P, dh, dp, dP, d = f.h, f.P, out.h, out.p, out.P, out.pi
        add(f.hr, f.hl, out=H)
        H.mul_(0.5)
        pi = f.pi
        add(f.pr, f.pl, out=pc)
        pc.mul_(0.5)
        if G:
            mul(pc, pc, out=a)
            a.mul_(iv2)
            mul(a, a, out=w)
            w.addcmul_(h, h).sqrt_().add_(a).sqrt_()
            mul(w, VF2, out=X)
            X.addcmul_(s["Es"], h).add_(s["B0"]).add_(s["V"], alpha=-c)
            mul(pi, pi, out=af)
            af.mul_(iv2)
            mul(af, af, out=wf)
            wf.addcmul_(H, H).sqrt_().add_(af).sqrt_()
            div(pi, wf, out=Ui)
            mul(H, Ui, out=Qi)
        else:
            mul(s["mK"], h, out=X)
            X.sub_(s["mKh"]).add_(s["V"], alpha=-c)
            div(pi, H, out=Ui)
            Qi.copy_(pi)
        sub(Ur, Ul, out=dP)
        dP.mul_(h).mul_(n0dx).sub_(P, alpha=ige)
        sub(Ql, Qr, out=dh)
        dh.mul_(idx)
        sub(h, s["hc"], out=eta)
        sh_h.add(e2, e0, e1, dh)
        if shunt:
            mul(Gc, X, out=S)
            dh.add_(S)
        sub(Xl, Xr, out=d)
        if G:
            d.mul_(idf)
            sub(f.Pr, f.Pl, out=dl)
            dl.mul_(s["mfdx"]).div_(H)
            d.add_(dl)
        else:
            d.mul_(s["imfdx"]).mul_(H)
            mul(pc, pc, out=a)
            a.div_(h)
            sub(P, a, out=w)
            sub(wr, wl, out=dl)
            d.addcmul_(dl, idf)
        d.addcmul_(s["it"], pi, value=-1)
        sh_p.add(f.p2, f.p0, f.pi, dp)
        if shunt and mom:
            add(Sr, Sl, out=Sf)
            Sf.mul_(0.5)
            if G:
                Sf.clamp_(min=0).mul_(pi).div_(H)
                d.sub_(Sf)
            else:
                Sf.clamp_(max=0)
                d.addcmul_(Sf, Ui)
        if lang[0] is not None:
            rq, rP, rh = lang[0]
            if G:
                div(s["mf"], H, out=af)
            else:
                mul(s["imf"], H, out=af)
            d.addcmul_(rq, af.abs_().sqrt_())
            mul(h, s["im4"], out=a)
            torch.abs(h, out=a).sqrt_().mul_(s["im4"])
            dP.addcmul_(rP, a)
            if shunt:
                dh.add_(rh)
        dp[0] = 0.0
        dp[-1] = 0.0

    th = np.zeros(B) + np.asarray(theta, float)
    noisy = bool((th > 0).any())
    if noisy:
        gen = torch.Generator()
        gen.manual_seed(int(seed))
        nb = common or B
        aP, aG, aq0 = full(np.sqrt(2 * th * NU0 / (TEE ** 2 * cl.dx * dt)), M), T(np.sqrt(2 * th * cl.G / (cl.dx * dt))), full(np.sqrt(2 * th / (cl.dx * dt)), M - 1)
        if sigma_n:
            if np.ptp(cl.dx) > 0:
                raise ValueError("smoothed noise needs the same lengths in all rows")
            Fq, Fc = [T(smooth_matrix(x[:, 0] * LU, sigma_n, float(cl.L[0]) * LU, cl.dx[0] * LU)) for x in (cl.xf[1:-1], cl.xc)]
            nr = Fq.shape[1]
            raw = torch.empty((3 * nr, nb), dtype=dtype)
            rows_lc = np.nonzero(cl.G.any(1))[0]
            g0, g1 = (int(rows_lc[0]), int(rows_lc[-1]) + 1) if len(rows_lc) else (0, 0)

            def draw(it):
                raw.normal_(generator=gen)
                r = raw.repeat(1, B // nb) if nb != B else raw
                rq = (Fq @ r[:nr]).mul_(torch.sqrt(it)).mul_(aq0)
                rP = (Fc @ r[nr:2 * nr]).mul_(aP)
                rh = (Fc @ r[2 * nr:]).mul_(aG) if shunt else None
                return rq, rP, rh
        else:
            def draw(it):
                rn = lambda m: torch.randn((m, nb), dtype=dtype, generator=gen).repeat(1, B // nb)
                return rn(M - 1).mul_(torch.sqrt(it)).mul_(aq0), rn(M).mul_(aP), rn(M).mul_(aG) if shunt else None

    k0 = int(round(t_start / dt))
    s0 = state(t_start)
    F0_ = Fld(s0["hc"].clone(), O(M + 1), O(M))
    h, p, P = F0_.all
    Y = Fld(E(M), O(M + 1), E(M))
    K1, K2, K3, K4 = [Fld(E(M), O(M + 1), E(M)) for _ in range(4)]
    win = [(i, j, int(round((s * SLOT + r) / dt))) for i, s in enumerate(read_slots) for j, r in enumerate(reads)]
    kend = max(x[2] for x in win) + 1
    if t_stop is not None:
        kend = max(kend, int(round(t_stop / dt)))
    nR = len(reads)
    ZV, ZY, ha = np.zeros((B, len(read_slots), nR, 2), complex), np.zeros((B, len(read_slots), nR, 2), complex), np.zeros((B, len(read_slots), 3, 4), complex)
    j2 = min(1, nR - 1)
    umax, hmin, uw = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype), torch.zeros(B, dtype=torch.long)
    hw_, us = torch.zeros(B, dtype=torch.long), np.zeros((B, nslot, 2))
    us[:, :, 1] = 9.0
    dead = np.full(B, np.nan)
    carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0
    sw = 1j * W0
    s1 = state(k0 * dt)
    mid = M // 2
    for k in range(k0, kend + 1):
        t = k * dt
        s0, sh_, s1 = s1, state(t + 0.5 * dt), state(t + dt)
        c0, ch, c1 = carrier(t), carrier(t + 0.5 * dt), carrier(t + dt)
        if noisy:
            lang[0] = draw(s0["it"])
        hit = [x for x in win if x[2] - npp <= k < x[2]]
        if hit:
            ed = torch.stack([h[0], h[1], h[-2], h[-1], P[0], P[1], P[-2], P[-1]]).double().numpy()
            hw = np.stack([1.5 * ed[0] - 0.5 * ed[1], 1.5 * ed[3] - 0.5 * ed[2]])
            Pw = np.stack([1.5 * ed[4] - 0.5 * ed[5], 1.5 * ed[7] - 0.5 * ed[6]])
            y = hw - s0["he"] - s0["we"] * c0
            fac = s0["poh"] * NUH(sw) * sw
            v = (s0["emK"] * y - s0["poh"] * Pw - fac * (s0["we"] * c0)) / (s0["emK"] + fac)
            e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
            for i, j, _ in hit:
                ZV[:, i, j] += (v * e).T
                ZY[:, i, j] += (y * e).T
                if har and j == j2:
                    pt = np.stack([(0.5 * (h[mid - 1] + h[mid])).double().numpy(), hw[0], hw[1]], 1)
                    for n in range(4):
                        ha[:, i, :, n] += pt * ((1.0 if n == 0 else 2j) / npp * np.exp(-1j * n * W0 * (t + PHASE0)))
        if k % every == 0:
            add(F0_.pr, F0_.pl, out=pc)
            pc.mul_(0.5)
            if G:
                mul(pc, pc, out=a)
                a.mul_(iv2)
                mul(a, a, out=w)
                w.addcmul_(h, h).sqrt_().add_(a).sqrt_()
                div(pc, w, out=a)
            else:
                div(pc, h, out=a)
            m, i = a.abs_().max(0)
            hm, ih = h.min(0)
            bad = ~((m < 3.0) & (hm > 1e-3))
            if bool(bad.any()):
                bn = bad.numpy()
                dead = np.where(bn & np.isnan(dead), t, dead)
                h.copy_(torch.where(bad, s0["hc"], h))
                p.copy_(torch.where(bad, torch.zeros_like(p), p))
                P.copy_(torch.where(bad, torch.zeros_like(P), P))
                m, hm = torch.where(bad, torch.zeros_like(m), m), torch.where(bad, torch.ones_like(hm), hm)
            up = m > umax
            umax, uw = torch.where(up, m, umax), torch.where(up, i, uw)
            lo = hm < hmin
            hmin, hw_ = torch.where(lo, hm, hmin), torch.where(lo, ih, hw_)
            if uslot:
                si = min(max(int(t // SLOT), 0), nslot - 1)
                us[:, si, 0] = np.maximum(us[:, si, 0], m.numpy())
                us[:, si, 1] = np.minimum(us[:, si, 1], hm.numpy())
        if trace is not None:
            trace(t, h, p, P, s0, c0)
        rates(F0_, s0, c0, K1)
        for y_, v_, k_ in zip(Y.all, F0_.all, K1.all):
            add(v_, k_, alpha=dt / 2, out=y_)
        rates(Y, sh_, ch, K2)
        for y_, v_, k_ in zip(Y.all, F0_.all, K2.all):
            add(v_, k_, alpha=dt / 2, out=y_)
        rates(Y, sh_, ch, K3)
        for y_, v_, k_ in zip(Y.all, F0_.all, K3.all):
            add(v_, k_, alpha=dt, out=y_)
        rates(Y, s1, c1, K4)
        for v_, x1, x2, x3, x4 in zip(F0_.all, K1.all, K2.all, K3.all, K4.all):
            x2.add_(x3).mul_(2).add_(x1).add_(x4)
            v_.add_(x2, alpha=dt / 6)
        if log and k and k % log == 0:
            print("      step %d of %d, %.0f s" % (k, kend, time.time() - tic), flush=True)
    bad = np.isfinite(dead)
    out = lambda z: np.where(bad[:, None, None], np.nan, 0.5 * (z[..., 1] - z[..., 0]))
    r = np.arange(B)
    return dict(Z=out(ZV), Zy=out(ZY), Zend=ZV, Zyend=ZY, har=ha, umax=umax.double().numpy(), umax_x_nm=cl.xc[uw.numpy(), r] * LU, hmin=hmin.double().numpy(), hmin_x_nm=cl.xc[hw_.numpy(), r] * LU, dead=dead, npp=npp, dt=dt,
                seconds=time.time() - tic, state=(h, p, P), cells=cl, uslot=us)


def switch(ds, N=100, clocks=None, start=46.9, reads=(38.864, 42.864), **kw):
    """two rows per design, bit 1 then 0 and bit 0 then 1 (second slot read); start 46.9: at rest with the first bit just after the clock of the first slot has closed (0.0: the whole first slot too).
    ds: designs of arm(); returns z0, z1 [design, reads], D, u, hmin"""
    rows = [dict(d, **{k: [d[k][1 - b], d[k][b]] for k in ("Si", "SoL", "SoR")}) for d in ds for b in (0, 1)]
    o = run(rows, N=N, nslot=2, read_slots=(1,), reads=reads, t_start=start, **kw)
    z = o["Z"][:, 0]
    z0, z1 = z[0::2], z[1::2]
    return dict(z0=z0, z1=z1, D=np.abs(z1 - z0), u=np.maximum(o["umax"][0::2], o["umax"][1::2]), h=np.minimum(o["hmin"][0::2], o["hmin"][1::2]), o=o)
