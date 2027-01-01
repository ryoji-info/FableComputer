# -*- coding: utf-8 -*-
"""leap8.py (Part VIII, round 1, lane design, 27 December 2026).
Made from Part VII's design program leap.py (copy in p7\\, SHA-256 E9C3A44C...): the same equations (law G, side contact with exchange, 10-nm edges, smoothed thermal noise), the same grid and the same leapfrog step.
What is new here:
 - a factor g on the clock of every arm in every slot (PLAN8 1.1);  - arm kinds P and N (clock halves exchanged) (1.2);
 - any level of the three S gates in every slot;  - arms of other lengths in one batch, every length along the arm times (1 + eps), strip and slit too, the contact's g_c times (1 + eps) (1.4);
 - the slot, the window of the burst, its edges and the read windows are arguments (PLAN8 4, 3 (b)); a read over n carrier periods; a clock that stays on ("cont": the factor goes from g[k-1] to g[k] with an edge at the start of slot k);
 - only the strip read (arm A85S).
One program (the design program).  Processor, PyTorch.

row(ps, L, g, kind, eps, A): one arm;  L = levels [slot, 3] (inner, outer left, outer right) or [3];  g [slot].
run8(rows, ...): y [row, slot, read] complex, largest speed and lowest density per slot."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "p7"))
from core3 import Cells3, strip_weights, smooth_matrix, VF2, SM, CMAX, A85S, TAUS, theta_of          # noqa
from par import F0, T0, W0, LU, WE, NU0, TEE, SREF, PHASE0, SLOT, EDGE, SHARE, TC, TW                 # noqa

torch.set_grad_enabled(False)
torch.set_flush_denormal(True)
CLK = {0.85: 0.260, 0.40: 0.375}                                               # Part VII, plan 3, A3
H = (1.00, 0.20, 0.20)                                                         # Part VII's bit 1: inner, outer left, outer right
L = (-0.20, 1.00, 1.00)                                                        # bit 0
READS3 = ((38.864, 1), (42.864, 1), (46.864, 1))
STATE = {"PH": ("P", H), "PL": ("P", L), "NH": ("N", H), "NL": ("N", L)}


def row(ps, lev, g, kind="P", eps=0.0, A=None, scale=0.0, width=0.0):
    """width: relative error of the arm's width (noise and contact change with it; the arm's share in the row's sum changes too: that factor is applied by the reader)"""
    g = np.atleast_1d(np.asarray(g, float))
    lv = np.asarray(lev, float)
    if lv.ndim == 1:
        lv = np.repeat(lv[None], len(g), 0)
    return dict(ps=ps, L=lv, g=g, kind=kind, eps=float(eps), A=CLK[ps] if A is None else float(A), scale=float(scale), width=float(width))


def to_core(r):
    q = 1 + r["eps"]
    return dict(A85S, A=r["A"], tau=TAUS[r["ps"]], len=tuple(q * x for x in A85S["len"]), lc=q * A85S["lc"], gc=q * A85S["gc"] / (1 + r["width"]), strip=tuple(q * x for x in A85S["strip"]),
                clock=dict(TL=-1.0, TR=1.0) if r["kind"] == "P" else dict(TL=1.0, TR=-1.0), Si=0.0, SoL=0.0, SoR=0.0)


class Arms:
    """constant arrays of a batch"""

    def __init__(s, rows, N, f, dtype, sigma_n, hold, kappa=0.45):
        s.rows, s.B, s.N, s.dtype = rows, len(rows), N, dtype
        s.nslot = len(rows[0]["g"])
        s.lev = np.stack([r["L"] for r in rows])                                # [row, slot, 3]
        s.g = np.stack([r["g"] for r in rows])                                  # [row, slot]
        cl = s.cl = Cells3([to_core(r) for r in rows], N, "mirror", 1, "soft", kappa, 1.0)
        s.M = cl.M
        T = s.T = lambda v: torch.tensor(np.ascontiguousarray(v), dtype=dtype)
        s.npp = int(math.ceil(T0 / (f * float(cl.dx.min()) / CMAX)))
        s.dt = T0 / s.npp
        s.th = np.array([theta_of(r["scale"]) / (1 + r["width"]) if r["scale"] else 0.0 for r in rows])
        s.noisy = bool((s.th > 0).any())
        ic = np.nonzero(cl.G.max(1) > 1e-7 * cl.G.max())[0]
        s.ca, s.cb = int(ic[0]), int(ic[-1]) + 1
        s.V = cl.MK1[None] * (cl.sc + cl.tc * (1 + (cl.rT - 1) * np.clip(1 - cl.Pc.sum(0), 0, 1)))
        s.fg = np.clip(1 - cl.Pc.sum(0), 0, 1)
        s.gS, s.gG = float(cl.gS[0]), float(cl.gG[0])
        s.WS = strip_weights(cl)
        s.iS = np.nonzero(s.WS.any((0, 2)))[0]
        s.hold = hold
        if s.noisy:
            th, dx, dth = s.th, cl.dx, s.dt * hold
            s.c_q = np.sqrt(2 * th / (dx * dth))
            e1 = math.exp(-s.dt / TEE)
            s.aP = (1 - e1) * TEE * np.sqrt(2 * th * NU0 / (TEE ** 2 * dx * dth))
            s.aG = s.dt * np.sqrt(2 * th * cl.G[s.ca:s.cb] / (dx * dth))
            s.groups = []                                                       # contiguous runs of rows with the same length
            b0 = 0
            for b in range(1, s.B + 1):
                if b == s.B or abs(cl.dx[b] - cl.dx[b0]) > 1e-12:
                    Fq, Fc = [smooth_matrix(x[:, b0] * LU, sigma_n, float(cl.L[b0]) * LU, float(cl.dx[b0]) * LU) for x in (cl.xf[1:-1], cl.xc)]
                    s.groups.append((b0, b, T(Fq), T(Fc)))
                    b0 = b
            s.nr = max(q[2].shape[1] for q in s.groups)


def window(loc, wend, edge):
    if loc < 0 or loc >= wend:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * min(loc, wend - loc, edge) / edge))


def run8(rows, N=100, f=1.0, reads=READS3, seed=0, hold=2, every=4, dtype=torch.float32, sigma_n=15.0, slot=SLOT, wend=None, edge=EDGE, tc=TC, tw=TW, cont=False, log=None, wave=None):
    tic = time.time()
    wend = SHARE * SLOT if wend is None else wend
    s_ = Arms(rows, N, f, dtype, sigma_n, hold)
    cl, B, M, nslot, T, dt, npp, noisy = s_.cl, s_.B, s_.M, s_.nslot, s_.T, s_.dt, s_.npp, s_.noisy
    dx = cl.dx
    ca, cb = s_.ca, s_.cb
    Pc, Pf, fg = T(cl.Pc.transpose(1, 0, 2)), T(cl.Pf[:, 1:-1].transpose(1, 0, 2)), T(s_.fg)                         # [M, 3, row], [M-1, 3, row]
    G, Gf = T(cl.G[ca:cb]), T(cl.Gf[1:-1])
    itau, kap, dtdx = T(1 / cl.tau), T(cl.kappa), T(dt / dx)
    WSt, iSt = torch.tensor(s_.WS[:, s_.iS], dtype=torch.float64), torch.tensor(s_.iS)
    gS, gG, S2 = s_.gS, s_.gG, SREF ** 2
    if noisy:
        c_q = T(s_.c_q)

    def rest(Lv):
        """Lv [row, 3]"""
        l = T(Lv.T)[None]                                                       # [1, 3, row]
        hc = (Pc * l).sum(1).add_(1.0)
        m = hc.sqrt()
        k = []
        for g_ in (gS, gG):
            g1 = m * g_
            n = g1 + 1
            k.append(n.mul(n).div_(n.add_(g1)))
        K = (k[1] - k[0]).mul_(fg).add_(k[0]).div_(hc).div_(S2)
        Es = (m * K).sub_((VF2 / 2) / m)
        B0 = (Es * hc).add_(m, alpha=VF2).neg_()
        mf = (Pf * l).sum(1).add_(1.0).sqrt_()
        it = (Gf * kap * (VF2 / 2)).div_(mf).add_(itau)
        o = dict(hc=hc, Es=Es, B0=B0, mfdt=mf * dtdx, f1=1 - it * (dt / 2), f2=1 / (1 + it * (dt / 2)), hcS=hc[iSt].double())
        if noisy:
            o.update(im4=m.sqrt().reciprocal_(), mf=mf, sq=it.sqrt().mul_(c_q).mul_(dt))
        return o

    E, O = (lambda m: torch.empty((m, B), dtype=dtype)), (lambda m: torch.zeros((m, B), dtype=dtype))

    class Buf:
        def __init__(self, a):
            self.a, self.r, self.l, self.i = a, a[1:], a[:-1], a[1:-1]
            self.p2, self.p0 = a[2:], a[:-2]
            self.c = a[ca:cb]
    X, a, w, Xo, S, eta = E(M), E(M), E(M), O(cb - ca), E(cb - ca), Buf(E(M))
    H_, af, wf, d, dl, Sf = E(M - 1), E(M - 1), E(M - 1), E(M - 1), E(M - 1), E(cb - ca - 1)
    U, Q, ps, hs = Buf(O(M + 1)), Buf(O(M + 1)), Buf(O(M + 1)), Buf(E(M))
    Xr, Xl, Xc, Sr, Sl = X[1:], X[:-1], X[ca:cb], S[1:], S[:-1]
    dlc = dl[ca:cb - 1]
    Zq, Zb = O(M + 3), O(M + 2)
    Zqd, Zqa, Zqb, Zqc = Zq[2:-2], Zq[3:-1], Zq[1:-3], Zq[2:-2]
    Zbd, Zba, Zbb, Zbc = Zb[2:-2], Zb[2:], Zb[:-2], Zb[1:-1]
    o1, o2 = E(M - 1), E(M)
    smd = T(-SM * CMAX / (16 * dx) * dt)
    e1 = math.exp(-dt / TEE)
    n0 = T((1 - e1) * NU0 / dx)
    iv2 = 1 / (2 * VF2)
    add, mul, sub, div, lerp, addcmul = torch.add, torch.mul, torch.sub, torch.div, torch.lerp, torch.addcmul
    if noisy:
        gen = torch.Generator()
        gen.manual_seed(int(seed))
        aP, aG, nr = T(s_.aP), T(s_.aG), s_.nr
        raw = E(3 * nr)
        rq, rP, rh, nq, nP = E(M - 1), E(M), E(cb - ca), E(M - 1), E(M)
    Lv = s_.lev[:, 0]
    cur = rest(Lv)
    h, ho = Buf(cur["hc"].clone()), Buf(cur["hc"].clone())
    p, po = Buf(O(M + 1)), Buf(O(M + 1))
    P = Buf(O(M))
    nR = len(reads)
    ZS = np.zeros((B, nslot, nR, 2), complex)
    umax, hmin = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype)
    us, hs_ = np.zeros((B, nslot)), np.full((B, nslot), 9.0)
    dead = np.full(B, np.nan)
    kc = 0
    waves = []
    Vp = None
    for s in range(nslot):
        t0 = s * slot
        Vs = T(s_.V * s_.g[None, :, s])
        n0_, n1_ = int(math.ceil(t0 / dt - 1e-9)), int(math.ceil((t0 + slot) / dt - 1e-9))
        nrd = [int(round((t0 + r[0]) / dt)) for r in reads]
        nlen = [npp * r[1] for r in reads]
        last = max(nrd)
        if s == nslot - 1:
            n1_ = last + 1
        Ln = s_.lev[:, min(s + 1, nslot - 1)]
        same = np.array_equal(Lv, Ln)
        nxt = cur if same else rest(Ln)
        umax.zero_()
        hmin.fill_(9.0)
        for n in range(n0_, n1_):
            t = n * dt
            loc = t - t0
            car = math.sin(W0 * (t + PHASE0))
            if cont:
                e_ = 0.5 * (1 - math.cos(math.pi * loc / edge)) if loc < edge else 1.0
                c, cp = car * e_, car * (1 - e_)
            else:
                c, cp = window(loc, wend, edge) * car, 0.0
            if same or loc <= tc - tw / 2:
                st = cur
            elif loc >= tc + tw / 2:
                st = nxt
            else:
                al = 0.5 * (1 - math.cos(math.pi * (loc - (tc - tw / 2)) / tw))
                st = rest(Lv + al * (Ln - Lv))
            ha = h.a
            hit = [j for j in range(nR) if nrd[j] - nlen[j] <= n < nrd[j]]
            if hit:
                ys = (WSt * (ha[iSt].double() - st["hcS"])[None]).sum(1).numpy()
                e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
                for j in hit:
                    ZS[:, s, j] += (ys * (e / reads[j][1])).T
            if wave is not None and n % wave == 0:
                ys = (WSt * (ha[iSt].double() - st["hcS"])[None]).sum(1).numpy()
                waves.append((t, 0.5 * (ys[1] - ys[0])))
            if noisy and n % hold == 0:
                raw.normal_(generator=gen)
                for b0, b1, Fq, Fc in s_.groups:
                    k = Fq.shape[1]
                    r_ = raw[:, b0:b1]
                    rq[:, b0:b1] = Fq @ r_[:k]
                    rP[:, b0:b1] = Fc @ r_[nr:nr + k]
                    rh[:, b0:b1] = Fc[ca:cb] @ r_[2 * nr:2 * nr + k]
                rq.mul_(st["sq"])
                rP.mul_(aP)
                rh.mul_(aG)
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
            X.addcmul_(st["Es"], ha).add_(st["B0"])
            if c:
                X.add_(Vs, alpha=-c)
            if cp and Vp is not None:
                X.add_(Vp, alpha=-cp)
            add(h.r, h.l, out=H_)
            H_.mul_(0.5)
            mul(G, Xc, out=S)
            sub(P.r, P.l, out=dl)
            dl.mul_(st["mfdt"])
            add(Sr, Sl, out=Sf)
            Sf.mul_(0.5 * dt).clamp_(max=0)
            dlc.addcmul_(Sf, ps.a[ca + 1:cb])
            dl.div_(H_)
            sub(Xl, Xr, out=d)
            d.mul_(dtdx).add_(dl)
            add(p.p2, p.p0, out=Zqd)
            Zqd.add_(p.i, alpha=-2)
            add(Zqa, Zqb, out=o1)
            o1.add_(Zqc, alpha=-2)
            d.addcmul_(o1, smd)
            if noisy:
                div(st["mf"], H_, out=nq)
                d.addcmul_(rq, nq.abs_().sqrt_())
            addcmul(d, p.i, st["f1"], out=po.i)
            po.i.mul_(st["f2"])
            p, po = po, p
            lerp(ho.a, ha, 1.5, out=hs.a)
            add(hs.r, hs.l, out=H_)
            H_.mul_(0.5)
            mul(p.i, p.i, out=af)
            af.mul_(iv2)
            mul(af, af, out=wf)
            wf.addcmul_(H_, H_).sqrt_().add_(af).sqrt_()
            div(p.i, wf, out=U.i)
            mul(H_, U.i, out=Q.i)
            sub(U.r, U.l, out=a)
            a.mul_(hs.a)
            P.a.mul_(e1).addcmul_(a, n0)
            if noisy:
                torch.abs(ha, out=nP).sqrt_().mul_(st["im4"])
                P.a.addcmul_(rP, nP)
            sub(ha, st["hc"], out=eta.a)
            add(eta.p2, eta.p0, out=Zbd)
            Zbd.add_(eta.i, alpha=-2)
            add(Zba, Zbb, out=o2)
            o2.add_(Zbc, alpha=-2)
            addcmul(ha, o2, smd, out=ho.a)
            sub(Q.l, Q.r, out=a)
            ho.a.addcmul_(a, dtdx)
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
        Vp = Vs
        if s + 1 < nslot and not same:
            Lv, cur = Ln, nxt
    y = 0.5 * (ZS[..., 1] - ZS[..., 0])
    for b in np.nonzero(np.isfinite(dead))[0]:
        y[b, int(dead[b] // slot):] = np.nan
    return dict(y=y, umax=us, hmin=hs_, dead=dead, npp=npp, dt=dt, seconds=time.time() - tic, steps=kc, waves=waves)
