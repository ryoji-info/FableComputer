# -*- coding: utf-8 -*-
"""adj8.py (lane design, Part VIII round 1): the thermal noise of one read, to first order in the noise, about the arm's own driven motion, without random rows.
The leapfrog step of leap8.py is written once more without in-place changes, so that PyTorch can differentiate it.  A run without noise is made first (the state is kept at the start of every segment); then the read of the last slot is
followed backwards segment by segment (reverse mode).  Every raw random number of leap8.py (standard normal, 'hold' steps long) gets its weight in the read, d y / d r; the variance of the read is the sum of the squares of the weights.
It is what an endless number of random rows would give at small noise.  Checked against random rows in t2_adj8.py.

noise8(rows, reads, slots...) -> for every row and read: y (complex, without noise), C (2 x 2 covariance of the real and the imaginary part at noise scale 1)."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leap8 import (Arms, H, L, PHASE0, READS3, SLOT, EDGE, SHARE, SM, CMAX, SREF, T0, TEE, NU0, VF2, W0, row, window, CLK)      # noqa


def d4(v):
    """fourth difference along the first axis with zeros beyond the ends, as the smoothing of leap8.py on [m, row]: second difference inside, second difference of that with zeros"""
    s = v[2:] - 2 * v[1:-1] + v[:-2]
    z = torch.zeros_like(v[:1])
    s = torch.cat([z, z, s, z, z])                                             # m + 2 values
    return s[2:] - 2 * s[1:-1] + s[:-2]                                         # m values


def noise8(rows, N=100, f=1.0, reads=((42.864, 1),), hold=2, dtype=torch.float64, sigma_n=15.0, slot=SLOT, wend=None, edge=EDGE, seg=250, cont=False, back=None, log=False, weights=None):
    """rows: arms with their levels held (the levels of slot 0) and a clock factor per slot; the reads are those of the last slot.  back: how far before the end of the last read the noise is followed (units of time; None: to the start)."""
    tic = time.time()
    wend = SHARE * SLOT if wend is None else wend
    rows = [dict(r, scale=1.0) for r in rows]
    s_ = Arms(rows, N, f, dtype, sigma_n, hold)
    cl, B, M, nslot, T, dt, npp = s_.cl, s_.B, s_.M, s_.nslot, s_.T, s_.dt, s_.npp
    dx, ca, cb = cl.dx, s_.ca, s_.cb
    Pc, Pf, fg = T(cl.Pc.transpose(1, 0, 2)), T(cl.Pf[:, 1:-1].transpose(1, 0, 2)), T(s_.fg)
    G = T(cl.G)                                                                 # over the whole arm here
    G = torch.where(torch.zeros(M, 1, dtype=torch.bool).index_fill(0, torch.arange(ca, cb), True), G, torch.zeros_like(G))
    Gf, dtdx = T(cl.Gf[1:-1]), T(dt / dx)
    l = T(s_.lev[:, 0].T)[None]
    hc = (Pc * l).sum(1) + 1
    m = hc.sqrt()
    k = [(m * g + 1) ** 2 / (2 * m * g + 1) for g in (s_.gS, s_.gG)]
    K = ((k[1] - k[0]) * fg + k[0]) / hc / SREF ** 2
    Es = m * K - VF2 / 2 / m
    B0 = -(Es * hc + VF2 * m)
    mf = ((Pf * l).sum(1) + 1).sqrt()
    it = Gf * T(cl.kappa) * (VF2 / 2) / mf + T(1 / cl.tau)
    mfdt, f1, f2, im4 = mf * dtdx, 1 - it * dt / 2, 1 / (1 + it * dt / 2), hc ** -0.25
    sq = it.sqrt() * T(s_.c_q) * dt
    smd = T(-SM * CMAX / (16 * dx) * dt)
    e1 = math.exp(-dt / TEE)
    n0 = T((1 - e1) * NU0 / dx)
    iv2 = 1 / (2 * VF2)
    aP = T(s_.aP)
    aG = torch.zeros((M, B), dtype=dtype)
    aG[ca:cb] = T(s_.aG)
    nr = s_.nr
    z1 = torch.zeros((1, B), dtype=dtype)
    WR = T(0.5 * (s_.WS[1] - s_.WS[0]))                                          # [M, row]: the odd part of the two strips
    V = [T(s_.V * s_.g[None, :, s]) for s in range(nslot)]
    groups = s_.groups

    def smooth(raw):
        """raw [3, nr, row] -> the three noise fields"""
        q, P_, h_ = [], [], []
        for b0, b1, Fq, Fc in groups:
            kk = Fq.shape[1]
            q.append(Fq @ raw[0, :kk, b0:b1])
            P_.append(Fc @ raw[1, :kk, b0:b1])
            h_.append(Fc @ raw[2, :kk, b0:b1])
        return torch.cat(q, 1) * sq, torch.cat(P_, 1) * aP, torch.cat(h_, 1) * aG

    def step(n, S_, noise):
        h, ho, p, po, P, Xo = S_
        t = n * dt
        s = min(int((t + 1e-9) // slot), nslot - 1)
        loc = t - s * slot
        car = math.sin(W0 * (t + PHASE0))
        ps = 1.5 * p - 0.5 * po                                                 # [M + 1]
        a = ((ps[1:] + ps[:-1]) / 2) ** 2 * iv2
        w = (a + (a * a + h * h).sqrt()).sqrt()
        X = VF2 * w + Es * h + B0
        if cont:
            e_ = 0.5 * (1 - math.cos(math.pi * loc / edge)) if loc < edge else 1.0
            X = X - V[s] * (car * e_)
            if e_ < 1 and s > 0:
                X = X - V[s - 1] * (car * (1 - e_))
        else:
            c = window(loc, wend, edge) * car
            if c:
                X = X - V[s] * c
        H_ = (h[1:] + h[:-1]) / 2
        S = G * X
        Sf = ((S[1:] + S[:-1]) * (0.5 * dt)).clamp(max=0)
        d = (X[:-1] - X[1:]) * dtdx + ((P[1:] - P[:-1]) * mfdt + Sf * ps[1:-1]) / H_
        d = d + smd * d4(p)[1:-1]
        if noise is not None:
            d = d + noise[0] * (mf / H_).sqrt()
        pi = (d + p[1:-1] * f1) * f2
        pn = torch.cat([z1, pi, z1])
        hs = 1.5 * h - 0.5 * ho
        H2 = (hs[1:] + hs[:-1]) / 2
        af = pi * pi * iv2
        U = pi / (af + (af * af + H2 * H2).sqrt()).sqrt()
        Q = torch.cat([z1, H2 * U, z1])
        U = torch.cat([z1, U, z1])
        Pn = P * e1 + (U[1:] - U[:-1]) * hs * n0
        hn = h + smd * d4(h - hc) + (Q[:-1] - Q[1:]) * dtdx - dt * G * (1.5 * X - 0.5 * Xo)
        if noise is not None:
            Pn = Pn + noise[1] * h.sqrt() * im4
            hn = hn + noise[2]
        return hn, h, pn, p, Pn, X

    t0 = (nslot - 1) * slot
    nrd = [int(round((t0 + r[0]) / dt)) for r in reads]
    nlen = [npp * r[1] for r in reads]
    last = max(nrd)
    nR = len(reads)

    def reads_of(n, h):
        """what the density at step n adds to the reads: list of (read, real part, imaginary part)"""
        hit = [j for j in range(nR) if nrd[j] - nlen[j] <= n < nrd[j]]
        if not hit:
            return []
        t = n * dt
        ys = (WR * (h - hc)).sum(0)
        e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
        return [(j, ys * (e.real / reads[j][1]), ys * (e.imag / reads[j][1])) for j in hit]

    # forward without noise.  leap8's Xo (the head of the step before) is zero at the start and only used on the contact
    st = (hc.clone(), hc.clone(), torch.zeros((M + 1, B), dtype=dtype), torch.zeros((M + 1, B), dtype=dtype), torch.zeros((M, B), dtype=dtype), torch.zeros((M, B), dtype=dtype))
    marks, keep = list(range(0, last, seg)), []
    y = np.zeros((B, nR), complex)
    umin = torch.full((B,), 9.0, dtype=dtype)
    with torch.no_grad():
        for n in range(last):
            if n % seg == 0:
                keep.append(st)
            for j, a_, b_ in reads_of(n, st[0]):
                y[:, j] += a_.numpy() + 1j * b_.numpy()
            st = step(n, st, None)
            if n % 8 == 0:
                umin = torch.minimum(umin, st[0].amin(0))
    # backward: 2 nR outputs (real and imaginary part of every read) per row
    no = 2 * nR
    W2 = np.zeros((B, no, no))
    lam = [[torch.zeros_like(v) for v in st] for _ in range(no)]
    nstop = 0 if back is None else max(0, last - int(back / dt))
    for i in range(len(marks) - 1, -1, -1):
        n0_, n1_ = marks[i], min(marks[i] + seg, last)
        if n1_ <= nstop:
            break
        with torch.enable_grad():
            S0 = [v.detach().clone().requires_grad_(True) for v in keep[i]]
            nh = [n for n in range(n0_, n1_) if n % hold == 0]
            if n0_ % hold:
                raise ValueError("seg must be a multiple of hold")
            raw = torch.zeros((len(nh), 3, nr, B), dtype=dtype, requires_grad=True)
            out = [torch.zeros(B, dtype=dtype) for _ in range(no)]
            S_, z = tuple(S0), None
            for n in range(n0_, n1_):
                for j, a_, b_ in reads_of(n, S_[0]):
                    out[2 * j], out[2 * j + 1] = out[2 * j] + a_, out[2 * j + 1] + b_
                if n % hold == 0:
                    z = smooth(raw[(n - n0_) // hold])
                S_ = step(n, S_, z)
            gr = []
            for o in range(no):
                tot = out[o].sum()
                for v, q in zip(S_, lam[o]):
                    tot = tot + (v * q).sum()
                if not tot.requires_grad:
                    gr.append([torch.zeros_like(raw)] + [torch.zeros_like(v) for v in S0])
                    continue
                g_ = torch.autograd.grad(tot, [raw] + S0, retain_graph=o < no - 1, allow_unused=True)
                gr.append([torch.zeros_like(a_) if b_ is None else b_ for a_, b_ in zip([raw] + S0, g_)])
        for o in range(no):
            lam[o] = [v.detach() for v in gr[o][1:]]
        A = torch.stack([gr[o][0].reshape(-1, B) for o in range(no)])            # [output, raw number, row]
        W2 += torch.einsum("onb,qnb->boq", A, A).numpy()
        if weights is not None:
            weights.append((n0_, A.numpy().copy()))
        keep[i] = None
        if log:
            print("   segment %d of %d, %.0f s" % (len(marks) - i, len(marks), time.time() - tic), flush=True)
    C = np.stack([W2[:, 2 * j:2 * j + 2, 2 * j:2 * j + 2] for j in range(nR)], 1)
    return dict(y=y, C=C, full=W2, seconds=time.time() - tic, hmin=umin.numpy(), dt=dt, npp=npp)


def along(C, th):
    """standard deviation along and across the axis th of the covariance C (2 x 2)"""
    u, v = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
    return math.sqrt(u @ C @ u), math.sqrt(v @ C @ v)
