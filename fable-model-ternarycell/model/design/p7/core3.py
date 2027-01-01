# -*- coding: utf-8 -*-
"""core3.py (lane C, round 3, 24 December 2026): round 2's core2.py (unchanged copy beside this file) with what round 3 adds.  Processor, torch.
 - the strip arm of PLAN3 1.4: a row with "strip" = (strip nm, slit nm): the clock's profile on each half is multiplied by an edge (tanh, 10 nm wide, 10 to 90 %) centred strip + slit before the end of the arm;
   the read of an end is the mean of h - h_s over the last strip nm (cells that are cut by the strip's edge count with their share), h_s the rest density of the slot: no part of the clock is taken off;
 - "lam": one number per slot, the level between bit 0 (0) and bit 1 (1) of PLAN3 1.3; Si, SoL, SoR are then pairs (bit 0, bit 1);
 - "W": the width in units of W0 = 0.686 um: contact g_c / W (PLAN3 1.2); the noise is theta = THETA1 / 0.686 * scale^2 / W per row (theta_of);
 - Z: read 1.5 of plan 2 at the walls; Zs: strip read (NaN for rows without a strip).  Both are the odd part of the two ends.
 - the noise may be held over 'hold' time steps (strength taken with the longer step), to save time; hold = 1 is round 2's noise.
The equations, the grid and the time stepping are those of core2.run, copied."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import Fld, Sm
from core import Cells, smooth_matrix, arm, held, NUH, VF2, VFM, SM, CMAX, _lev

torch.set_grad_enabled(False)
torch.set_flush_denormal(True)
WID0 = 0.686
A85 = arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.00), So=(1.00, 0.20))
A85S = dict(A85, strip=(60.0, 10.0))
TAUS = {0.85: 3.4359, 0.40: 1.6169}
NOM = {0.85: 0.185, 0.40: 0.255}


def theta_of(scale, W=1.0):
    """temperature in model units of an arm W times as wide as W0 at a noise scale (PLAN3 1.2: every random term times sqrt(W0/W))"""
    return THETA1 / WID0 * scale ** 2 / W


def width(d, W):
    return dict(d, gc=d["gc"] / W, W=W)


def with_lam(d, lam):
    """levels of the slots from lambda (one number per slot)"""
    lam = np.atleast_1d(np.asarray(lam, float))
    return dict(d, **{k: d[k][0] + lam * (d[k][1] - d[k][0]) for k in ("Si", "SoL", "SoR")})


class Cells3(Cells):
    def drive(self, x, pr, A):
        s, t = Cells.drive(self, x, pr, A)
        for b, r in enumerate(self.rows):
            if r.get("strip"):
                t[:, b] *= 0.5 * (1 - np.tanh((np.abs(x[:, b]) - (self.L[b] - sum(r["strip"]) / LU)) / WE))
        return s, t


def strip_weights(cl):
    """[2, M, row]: shares of the cells in the mean over the last strip nm, left and right end; 0 for rows without a strip"""
    w = np.zeros((2, cl.M, cl.B))
    for b, r in enumerate(cl.rows):
        if r.get("strip"):
            a = float(cl.L[b]) - r["strip"][0] / LU
            lo, hi = np.abs(cl.xc[:, b]) - cl.dx[b] / 2, np.abs(cl.xc[:, b]) + cl.dx[b] / 2
            c = np.clip(hi - np.maximum(lo, a), 0, None)
            c[c < 1e-12] = 0
            for e in (0, 1):
                v = np.where(cl.xc[:, b] < 0 if e == 0 else cl.xc[:, b] > 0, c, 0)
                w[e, :, b] = v / v.sum()
    return w


def run3(rows, law="G", N=200, nslot=1, read_slots=None, reads=READS, dt_factor=1.5, dtype=torch.float64, theta=0.0, seed=0, sigma_n=15.0, kedge="soft", kappa=0.45, mom=True, tau=TAU, smooth=SM, every=2, log=None,
         t_start=0.0, hold=1, trace=None):
    tic = time.time()
    B = len(rows)
    read_slots = tuple(range(nslot)) if read_slots is None else tuple(read_slots)
    cl = Cells3(rows, N, "mirror", nslot, kedge, kappa, tau)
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
    WS = strip_weights(cl)
    strip = bool(WS.any())
    iS = np.nonzero(WS.any((0, 2)))[0] if strip else np.arange(1)
    WSt, iSt = torch.tensor(WS[:, iS], dtype=torch.float64), torch.tensor(iS)

    def pack(r):
        o = dict(hc=T(r["hc"]), V=T(r["V"]), it=T(r["it"][1:-1]), mfdx=T(r["mf"][1:-1] / cl.dx), imfdx=T(1 / (r["mf"][1:-1] * cl.dx)), im4=T(r["hc"] ** -0.25), imf=T(1 / r["mf"][1:-1]), mf=T(r["mf"][1:-1]), he=r["he"], we=r["we"], emK=r["emK"],
                 poh=r["me"] / r["he"], hcS=torch.tensor(r["hc"][iS], dtype=torch.float64))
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
        dh_ = dt * hold
        aP, aG, aq0 = full(np.sqrt(2 * th * NU0 / (TEE ** 2 * cl.dx * dh_)), M), T(np.sqrt(2 * th * cl.G / (cl.dx * dh_))), full(np.sqrt(2 * th / (cl.dx * dh_)), M - 1)
        if np.ptp(cl.dx) > 0:
            raise ValueError("smoothed noise needs the same lengths in all rows")
        Fq, Fc = [T(smooth_matrix(x[:, 0] * LU, sigma_n, float(cl.L[0]) * LU, cl.dx[0] * LU)) for x in (cl.xf[1:-1], cl.xc)]
        nr = Fq.shape[1]
        raw = torch.empty((3 * nr, B), dtype=dtype)

        def draw(it):
            raw.normal_(generator=gen)
            return (Fq @ raw[:nr]).mul_(torch.sqrt(it)).mul_(aq0), (Fc @ raw[nr:2 * nr]).mul_(aP), (Fc @ raw[2 * nr:]).mul_(aG) if shunt else None

    k0 = int(round(t_start / dt))
    s0 = state(t_start)
    F0_ = Fld(s0["hc"].clone(), O(M + 1), O(M))
    h, p, P = F0_.all
    Y = Fld(E(M), O(M + 1), E(M))
    K1, K2, K3, K4 = [Fld(E(M), O(M + 1), E(M)) for _ in range(4)]
    win = [(i, j, int(round((s * SLOT + r) / dt))) for i, s in enumerate(read_slots) for j, r in enumerate(reads)]
    kend = max(x[2] for x in win) + 1
    nR = len(reads)
    ZV, ZS = np.zeros((B, len(read_slots), nR, 2), complex), np.zeros((B, len(read_slots), nR, 2), complex)
    umax, hmin, uw, hw_ = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype), torch.zeros(B, dtype=torch.long), torch.zeros(B, dtype=torch.long)
    dead = np.full(B, np.nan)
    carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0
    sw = 1j * W0
    s1 = state(k0 * dt)
    for k in range(k0, kend + 1):
        t = k * dt
        s0, sh_, s1 = s1, state(t + 0.5 * dt), state(t + dt)
        c0, ch, c1 = carrier(t), carrier(t + 0.5 * dt), carrier(t + dt)
        if noisy and (k - k0) % hold == 0:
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
            if strip:
                ys = (WSt * (h[iSt].double() - s0["hcS"])[None]).sum(1).numpy()
            for i, j, _ in hit:
                ZV[:, i, j] += (v * e).T
                if strip:
                    ZS[:, i, j] += (ys * e).T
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
    odd = lambda z, nan: np.where(nan[:, None, None], np.nan, 0.5 * (z[..., 1] - z[..., 0]))
    r = np.arange(B)
    return dict(Z=odd(ZV, bad), Zs=odd(ZS, bad | ~WS.any((0, 1))), Zend=ZV, Zsend=ZS, umax=umax.double().numpy(), umax_x_nm=cl.xc[uw.numpy(), r] * LU, hmin=hmin.double().numpy(), hmin_x_nm=cl.xc[hw_.numpy(), r] * LU, dead=dead, npp=npp, dt=dt,
                seconds=time.time() - tic, cells=cl)


def ladder(V, level, step=0.5, theta=None):
    """the ladder read of PLAN3 1.1 on noise-free reads V (complex) with their levels (whole numbers): axis, thresholds, margins.  theta None: scanned in steps of 0.5 degrees for the largest smallest margin."""
    V, level = np.ravel(V), np.ravel(level).astype(int)
    L = np.arange(level.min(), level.max() + 1)
    best = None
    for th in (np.radians(np.arange(0, 360, step)) if theta is None else [theta]):
        v = (V * np.exp(-1j * th)).real
        lo, hi = np.array([v[level == q].min() for q in L]), np.array([v[level == q].max() for q in L])
        m = 0.5 * (lo[1:] - hi[:-1])
        if best is None or m.min() > best["m"].min():
            best = dict(theta=float(th), c=0.5 * (lo[1:] + hi[:-1]), m=m, v=v, lo=lo, hi=hi, levels=L)
    return best
