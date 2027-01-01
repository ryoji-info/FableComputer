# -*- coding: utf-8 -*-
"""leap.py (lane C, round 3): the same equations (law G, contact with exchange, 10-nm edges, smoothed noise) on the same staggered grid as core2.py / core3.py, but stepped in time by leapfrog instead of Runge-Kutta 4: one evaluation per step.
Made for the many rows with noise.  Tested against run3 (t_leap.py).

h, P at t_n; p at t_(n-1/2).  One step:
   p* = 1.5 p - 0.5 p_old (momentum at t_n);  X = the head B from h, p*;  S = - G X
   p_new = [ p (1 - it dt/2) + dt ( - X_x + (m_s/H) P_x - max(S,0) p*/H - smoothing + noise ) ] / (1 + it dt/2),      it = 1/tau + Gamma
   h* = 1.5 h - 0.5 h_old;  U, Q from p_new and h*;   h_new = h - dt Q_x + dt S* - smoothing + noise,  S* from X* = 1.5 X - 0.5 X_old;   P_new = P e + (1 - e) nu0 h* U_x + noise,  e = exp(-dt/tau_ee)
The smoothing (fourth differences) has the same strength per time as in core2.py.  The contact's terms are worked out only where the contact is (|x| up to 40 nm beyond its edge; beyond that G is below 1e-7 of its value).

runl(rows, lam, ...): rows = arms (dicts as in core3: A, tau, strip, gc, W; Si, SoL, SoR as pairs), all with the same lengths; lam [row, slot]: level lambda of every slot;  decide(slot, y): called when the last read of a slot is complete, with y [row, read]
(complex, the wall read 1.5 or, for a strip arm, the strip read), returns the levels lambda of the next slot (or None: as in lam)."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import Cells3, strip_weights, smooth_matrix, NUH, VF2, SM, CMAX, A85, A85S, TAUS, NOM, theta_of, width

torch.set_grad_enabled(False)
torch.set_flush_denormal(True)
READS3 = (38.864, 42.864, 46.864)


def runl(rows, lam, N=100, f=1.0, reads=READS3, theta=0.0, seed=0, hold=2, every=4, decide=None, dtype=torch.float32, sigma_n=15.0, kappa=0.45, log=None, read_slots=None, stop_after_last_read=True):
    tic = time.time()
    lam = np.array(lam, float)
    B, nslot = lam.shape
    assert B == len(rows)
    keys = ("Si", "SoL", "SoR")
    L0, L1 = [np.array([[r[k][i] for k in keys] for r in rows], float) for i in (0, 1)]
    cl = Cells3([dict(r, Si=0.0, SoL=0.0, SoR=0.0) for r in rows], N, "mirror", 1, "soft", kappa, TAU)
    M, dx = cl.M, float(cl.dx[0])
    if np.ptp(cl.dx) > 1e-12:
        raise ValueError("all rows need the same lengths")
    npp = int(math.ceil(T0 / (f * dx / CMAX)))
    dt = T0 / npp
    T = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=dtype)
    Pc, Pf = T(cl.Pc[:, :, 0].T), T(cl.Pf[:, 1:-1, 0].T)                        # [M, 3], [M-1, 3]
    V = T(cl.MK1[None] * (cl.sc + cl.tc * (1 + (cl.rT - 1) * np.clip(1 - cl.Pc.sum(0), 0, 1))))
    fg = T(np.clip(1 - cl.Pc.sum(0), 0, 1)[:, :1])
    ic = np.nonzero(cl.G.max(1) > 1e-7 * cl.G.max())[0]
    ca, cb = int(ic[0]), int(ic[-1]) + 1                                         # cells of the contact
    G = T(cl.G[ca:cb])
    Gf = T(cl.Gf[1:-1])
    itau, kap = T(1 / cl.tau), T(cl.kappa)
    WS = strip_weights(cl)
    strip = WS.any((0, 1))
    iS = np.nonzero(WS.any((0, 2)))[0] if strip.any() else np.arange(1)
    WSt, iSt = torch.tensor(WS[:, iS], dtype=torch.float64), torch.tensor(iS)
    lev = lambda l: L0 + np.asarray(l, float)[:, None] * (L1 - L0)
    th = np.zeros(B) + np.asarray(theta, float)
    noisy = bool((th > 0).any())
    dth = dt * hold
    gS, gG, S2 = float(cl.gS[0]), float(cl.gG[0]), SREF ** 2
    c_q = T(np.sqrt(2 * th / (dx * dth)))

    def rest(L):
        """L numpy [row, 3]"""
        l = T(L.T)
        hc = torch.matmul(Pc, l).add_(1.0)
        m = hc.sqrt()
        k = []
        for g in (gS, gG):
            g1 = m * g
            n = g1 + 1
            k.append(n.mul(n).div_(n.add_(g1)))
        K = (k[1] - k[0]).mul_(fg).add_(k[0]).div_(hc).div_(S2)
        Es = (m * K).sub_((VF2 / 2) / m)
        B0 = (Es * hc).add_(m, alpha=VF2).neg_()
        mf = torch.matmul(Pf, l).add_(1.0).sqrt_()
        it = (Gf * kap * (VF2 / 2)).div_(mf).add_(itau)
        o = dict(hc=hc, Es=Es, B0=B0, mfdt=mf * (dt / dx), f1=1 - it * (dt / 2), f2=1 / (1 + it * (dt / 2)))
        if noisy:
            o.update(im4=m.sqrt().reciprocal_(), mf=mf, sq=it.sqrt().mul_(c_q).mul_(dt))
        return o

    def ends(L):
        r = cl.rest(L)
        return dict(he=r["he"], we=r["we"], emK=r["emK"], poh=r["me"] / r["he"], hcS=torch.tensor(r["hc"][iS], dtype=torch.float64))

    E, O = (lambda m: torch.empty((m, B), dtype=dtype)), (lambda m: torch.zeros((m, B), dtype=dtype))

    class Buf:
        def __init__(self, a):
            self.a, self.r, self.l, self.i = a, a[1:], a[:-1], a[1:-1]
            self.p2, self.p0 = a[2:], a[:-2]
            self.c = a[ca:cb]
    X, a, w, Xo, S, eta = E(M), E(M), E(M), O(cb - ca), E(cb - ca), Buf(E(M))
    H, af, wf, d, dl, Sf = E(M - 1), E(M - 1), E(M - 1), E(M - 1), E(M - 1), E(cb - ca - 1)
    U, Q, ps, hs = Buf(O(M + 1)), Buf(O(M + 1)), Buf(O(M + 1)), Buf(E(M))
    Xr, Xl, Xc, Sr, Sl, dc, Hc = X[1:], X[:-1], X[ca:cb], S[1:], S[:-1], d[ca:cb - 1], H[ca:cb - 1]
    dlc = dl[ca:cb - 1]
    psc = ps.a[ca + 1:cb]
    Zq, Zb = O(M + 3), O(M + 2)
    Zqd, Zqa, Zqb, Zqc = Zq[2:-2], Zq[3:-1], Zq[1:-3], Zq[2:-2]                   # second differences on the faces 1..M-1; the fourth on the same faces
    Zbd, Zba, Zbb, Zbc = Zb[2:-2], Zb[2:], Zb[:-2], Zb[1:-1]
    o1, o2 = E(M - 1), E(M)
    smd = -SM * CMAX / (16 * dx) * dt
    e1 = math.exp(-dt / TEE)
    n0 = (1 - e1) * NU0 / dx
    iv2, dtx = 1 / (2 * VF2), dt / dx
    add, mul, sub, div, lerp, addcmul = torch.add, torch.mul, torch.sub, torch.div, torch.lerp, torch.addcmul

    if noisy:
        gen = torch.Generator()
        gen.manual_seed(int(seed))
        aP, aG = T((1 - e1) * TEE * np.sqrt(2 * th * NU0 / (TEE ** 2 * dx * dth))), T(dt * np.sqrt(2 * th * cl.G[ca:cb] / (dx * dth)))
        Fq, Fc = [T(smooth_matrix(x[:, 0] * LU, sigma_n, float(cl.L[0]) * LU, dx * LU)) for x in (cl.xf[1:-1], cl.xc)]
        Fg = Fc[ca:cb]
        nr = Fq.shape[1]
        raw = E(3 * nr)
        rq, rP, rh, nq, nP = E(M - 1), E(M), E(cb - ca), E(M - 1), E(M)

    L = lev(lam[:, 0])
    cur, ecur = rest(L), ends(L)
    h, ho = Buf(cur["hc"].clone()), Buf(cur["hc"].clone())
    p, po = Buf(O(M + 1)), Buf(O(M + 1))
    P = Buf(O(M))
    nR = len(reads)
    ZV, ZS = np.zeros((B, nslot, nR, 2), complex), np.zeros((B, nslot, nR, 2), complex)
    umax, hmin = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype)
    us, hs_ = np.zeros((B, nslot)), np.full((B, nslot), 9.0)
    dead = np.full(B, np.nan)
    sw = 1j * W0
    lam_used = lam.copy()
    kc = 0
    for s in range(nslot):
        t0 = s * SLOT
        n0_, n1_ = int(math.ceil(t0 / dt - 1e-9)), int(math.ceil((t0 + SLOT) / dt - 1e-9))
        nrd = [int(round((t0 + r) / dt)) for r in reads]
        last = max(nrd)
        if s == nslot - 1 and stop_after_last_read:
            n1_ = last + 1
        nxt = None
        same = True
        umax.zero_()
        hmin.fill_(9.0)
        fac = ecur["poh"] * NUH(sw) * sw
        den = ecur["emK"] + fac
        for n in range(n0_, n1_):
            t = n * dt
            loc = t - t0
            c = window(loc) * math.sin(W0 * (t + PHASE0)) if loc < SLOT else 0.0
            if n == last and s + 1 < nslot:
                y = 0.5 * (ZV[:, s, :, 1] - ZV[:, s, :, 0])
                y[strip] = 0.5 * (ZS[strip][:, s, :, 1] - ZS[strip][:, s, :, 0])
                if decide is not None:
                    q = decide(s, y)
                    if q is not None:
                        lam_used[:, s + 1] = q
                Ln = lev(lam_used[:, s + 1])
                same = np.array_equal(L, Ln)
                nxt, enxt = (cur, ecur) if same else (rest(Ln), ends(Ln))
            if same or loc <= TC - TW / 2:
                st = cur
            elif loc >= TC + TW / 2:
                st = nxt
            else:
                al = 0.5 * (1 - math.cos(math.pi * (loc - (TC - TW / 2)) / TW))
                st = rest(L + al * (Ln - L))
            ha = h.a
            hit = [j for j in range(nR) if nrd[j] - npp <= n < nrd[j]]
            if hit:
                ed = torch.stack([ha[0], ha[1], ha[-2], ha[-1], P.a[0], P.a[1], P.a[-2], P.a[-1]]).double().numpy()
                hw = np.stack([1.5 * ed[0] - 0.5 * ed[1], 1.5 * ed[3] - 0.5 * ed[2]])
                Pw = np.stack([1.5 * ed[4] - 0.5 * ed[5], 1.5 * ed[7] - 0.5 * ed[6]])
                v = (ecur["emK"] * (hw - ecur["he"] - ecur["we"] * c) - ecur["poh"] * Pw - fac * (ecur["we"] * c)) / den
                e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
                if strip.any():
                    ys = (WSt * (ha[iSt].double() - ecur["hcS"])[None]).sum(1).numpy()
                for j in hit:
                    ZV[:, s, j] += (v * e).T
                    if strip.any():
                        ZS[:, s, j] += (ys * e).T
            if noisy and n % hold == 0:
                raw.normal_(generator=gen)
                torch.matmul(Fq, raw[:nr], out=rq)
                rq.mul_(st["sq"])
                torch.matmul(Fc, raw[nr:2 * nr], out=rP)
                rP.mul_(aP)
                torch.matmul(Fg, raw[2 * nr:], out=rh)
                rh.mul_(aG)
            # the head at t_n
            lerp(po.a, p.a, 1.5, out=ps.a)
            add(ps.r, ps.l, out=a)
            if n % every == 0:
                pc = a * 0.5
            a.mul_(a).mul_(iv2 / 4)
            mul(a, a, out=w)
            w.addcmul_(ha, ha).sqrt_().add_(a).sqrt_()
            if n % every == 0:
                m = pc.div_(w).abs_().amax(0)
                hm = ha.amin(0)
                bad = ~((m < 3.0) & (hm > 1e-3))
                if bool(bad.any()):
                    dead = np.where(bad.numpy() & np.isnan(dead), t, dead)
                    for q in (h.a, ho.a):
                        q.copy_(torch.where(bad, st["hc"], q))
                    for q in (p.a, po.a, ps.a, P.a):
                        q.copy_(torch.where(bad, torch.zeros_like(q), q))
                    Xo.copy_(torch.where(bad, torch.zeros_like(Xo), Xo))
                    m, hm = torch.where(bad, torch.zeros_like(m), m), torch.where(bad, torch.ones_like(hm), hm)
                    add(ps.r, ps.l, out=a)
                    a.mul_(a).mul_(iv2 / 4)
                    mul(a, a, out=w)
                    w.addcmul_(ha, ha).sqrt_().add_(a).sqrt_()
                torch.maximum(umax, m, out=umax)
                torch.minimum(hmin, hm, out=hmin)
            mul(w, VF2, out=X)
            X.addcmul_(st["Es"], ha).add_(st["B0"]).add_(V, alpha=-c)
            add(h.r, h.l, out=H)
            H.mul_(0.5)
            mul(G, Xc, out=S)                                                       # - S
            # momentum to t_(n+1/2)
            sub(P.r, P.l, out=dl)
            dl.mul_(st["mfdt"])
            add(Sr, Sl, out=Sf)
            Sf.mul_(0.5 * dt).clamp_(max=0)                                         # - dt max(S, 0) at the faces
            dlc.addcmul_(Sf, psc)
            dl.div_(H)
            sub(Xl, Xr, out=d)
            d.mul_(dtx).add_(dl)
            add(p.p2, p.p0, out=Zqd)
            Zqd.add_(p.i, alpha=-2)
            add(Zqa, Zqb, out=o1)
            o1.add_(Zqc, alpha=-2)
            d.add_(o1, alpha=smd)
            if noisy:
                div(st["mf"], H, out=nq)
                d.addcmul_(rq, nq.abs_().sqrt_())
            addcmul(d, p.i, st["f1"], out=po.i)
            po.i.mul_(st["f2"])
            p, po = po, p
            # density and stress to t_(n+1)
            lerp(ho.a, ha, 1.5, out=hs.a)
            add(hs.r, hs.l, out=H)
            H.mul_(0.5)
            mul(p.i, p.i, out=af)
            af.mul_(iv2)
            mul(af, af, out=wf)
            wf.addcmul_(H, H).sqrt_().add_(af).sqrt_()
            div(p.i, wf, out=U.i)
            mul(H, U.i, out=Q.i)
            sub(U.r, U.l, out=a)
            a.mul_(hs.a)
            P.a.mul_(e1).add_(a, alpha=n0)
            if noisy:
                torch.abs(ha, out=nP).sqrt_().mul_(st["im4"])
                P.a.addcmul_(rP, nP)
            sub(ha, st["hc"], out=eta.a)
            add(eta.p2, eta.p0, out=Zbd)
            Zbd.add_(eta.i, alpha=-2)
            add(Zba, Zbb, out=o2)
            o2.add_(Zbc, alpha=-2)
            add(ha, o2, alpha=smd, out=ho.a)
            sub(Q.l, Q.r, out=a)
            ho.a.add_(a, alpha=dtx)
            lerp(Xo, Xc, 1.5, out=S)
            ho.c.addcmul_(G, S, value=-dt)
            if noisy:
                ho.c.add_(rh)
            Xo.copy_(Xc)
            h, ho = ho, h
            kc += 1
            if log and kc % log == 0:
                print("      slot %d of %d, step %d, %.0f s" % (s, nslot, kc, time.time() - tic), flush=True)
        us[:, s], hs_[:, s] = umax.double().numpy(), hmin.double().numpy()
        if s + 1 < nslot and not same:
            L, cur, ecur = Ln, nxt, enxt
    y = 0.5 * (ZV[..., 1] - ZV[..., 0])
    y[strip] = 0.5 * (ZS[strip][..., 1] - ZS[strip][..., 0])
    lost = np.isfinite(dead)
    for b in np.nonzero(lost)[0]:
        y[b, int(dead[b] // SLOT):] = np.nan
    return dict(y=y, lam=lam_used, umax=us, hmin=hs_, dead=dead, npp=npp, dt=dt, seconds=time.time() - tic, steps=kc)
