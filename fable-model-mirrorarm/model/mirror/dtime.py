# -*- coding: utf-8 -*-
"""C4: Part VI's quarter cell with a drift, in time, under graphene's own drift law, held bit states without noise (lane C, own program, processor).

Variables: h and P in the middle of the grid cells, the momentum per carrier p on the faces (units and equations: head of dlaw.py).
    q = h u(p, h),   u = vF b,   b^2 = 2 X^2/(X^2 + sqrt(X^4 + 4)),   X = p/(vF sqrt(h))         (solves p = sqrt(h) u (1 - b^2)^(-1/4); b stays below 1 for any p)
    h_t = - q_x
    p_t = - [ sqrt(h) vF^2 G(b) - m vF^2 + Es (h - h_s) - m K swing ]_x - (p - p_s)/tau + (m/h) P_x        friction 'v':  - m (u - u_s)/tau
    P_t = ( nu0 h u_x - P )/tau_ee
Ends: h(0) = h_ref(0) - Zs (q(0) - J)/(m K), stress 0 while fluid flows in and free while it flows out;  q(L) = J.
Grid, time step, smoothing, clock, reads: as in mir.py."""
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mir import Cells, SM, CMAX, torch
from par import *            # noqa

VFM = 1.0e6 / SU


def b_of(p, h):
    x2 = p * p / (VFM * VFM * h)
    return np.sign(p) * np.sqrt(2 * x2 / (x2 + np.sqrt(x2 * x2 + 4)))


def G0(b):
    return (1 - b * b) ** -0.25


def p_of(u, h):
    return np.sqrt(h) * u * G0(u / VFM)


def held(rows, N=100, nslot=3, fric="p", dt_factor=0.75, t_pre=0.0, reads=READS):
    tic = time.time()
    B = len(rows)
    cl = Cells(rows, N, "quarter", 1, torch.float64)
    r = {k: v.numpy() for k, v in cl.rest(cl.lev[:, :, 0]).items()}
    hs, mK = r["hc"], r["mK"]
    ms = np.sqrt(hs)
    Es = mK - ms * VFM ** 2 / (2 * hs)
    Vp = r["Vp"]
    J = np.array([[float(x.get("J", 0.0))] for x in rows])
    Zs = np.array([[float(x.get("R", 0.0)) / ZU] for x in rows])
    dx = cl.dx
    npp = int(math.ceil(T0 / (dt_factor * dx.min() / CMAX)))
    dt = T0 / npp
    hf, mf = r["hf"], r["mf"]
    us = J / hf
    ps = mf * us * G0(us / VFM)
    he, we, emK = r["he"], r["we"], r["emK"]
    Ese = emK[:, :1] - mf[:, :1] * VFM ** 2 / (2 * he[:, :1])
    sm = SM * CMAX / (16 * dx)

    def smooth(v):
        d = np.zeros((B, v.shape[1] + 2))
        d[:, 2:-2] = v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2]
        return sm * (d[:, 2:] - 2 * d[:, 1:-1] + d[:, :-2])

    def ends(h, p, c):
        H0 = he[:, :1] + we[:, :1] * c
        h0 = H0
        for _ in range(6 if Zs.any() else 1):
            h0 = H0 - Zs * (h0 * VFM * b_of(p[:, :1], h0) - J) / emK[:, :1]
        hL = 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]
        return H0, h0, hL

    def rates(h, p, P, c):
        H0, h0, hL = ends(h, p, c)
        H = np.concatenate([h0, 0.5 * (h[:, 1:] + h[:, :-1]), hL], 1)
        p = p.copy()
        p[:, -1:] = p_of(J / hL, hL)
        U = VFM * b_of(p, H)
        q = H * U
        q[:, -1:] = J
        P0 = np.where(q[:, :1] < 0, 1.5 * P[:, :1] - 0.5 * P[:, 1:2], 0.0)
        dP = (NU0 * h * (U[:, 1:] - U[:, :-1]) / dx - P) / TEE
        dh = (q[:, :-1] - q[:, 1:]) / dx - smooth(h - hs)
        en = np.sqrt(h) * VFM ** 2 * G0(b_of(0.5 * (p[:, 1:] + p[:, :-1]), h)) - ms * VFM ** 2 + Es * (h - hs) - Vp * c
        e0 = np.sqrt(h0) * VFM ** 2 * G0(b_of(p[:, :1], h0)) - mf[:, :1] * VFM ** 2 + Ese * (h0 - he[:, :1]) - emK[:, :1] * we[:, :1] * c
        dp = np.zeros_like(p)
        dp[:, 1:-1] = -(en[:, 1:] - en[:, :-1]) / dx + mf[:, 1:-1] / H[:, 1:-1] * (P[:, 1:] - P[:, :-1]) / dx
        dp[:, :1] = 2 / dx * (-(en[:, :1] - e0) + mf[:, :1] / h0 * (P[:, :1] - P0))
        dp -= (p - ps) / TAU if fric == "p" else mf * (U - us) / TAU
        dp -= smooth(p - ps)
        dp[:, -1] = 0.0
        return dh, dp, dP

    h, p, P = hs.copy(), ps.copy(), np.zeros_like(hs)
    # the rest state under the drift settles during t_pre (level under the source gate: the flow is not uniform)
    k0 = -int(round(t_pre / dt))
    win = [(j, int(round(((nslot - 1) * SLOT + v) / dt))) for j, v in enumerate(reads)]
    kend = max(w[1] for w in win)
    Z = np.zeros((B, len(reads)), complex)
    umax, hmin, u0max = np.zeros(B), np.full(B, 9.0), np.zeros(B)
    carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0
    for k in range(k0, kend + 1):
        t = k * dt
        c0, ch, c1 = carrier(t), carrier(t + dt / 2), carrier(t + dt)
        hit = [w for w in win if w[1] - npp <= k < w[1]]
        if hit:
            y = (1.5 * h[:, -1] - 0.5 * h[:, -2]) - he[:, 1] - we[:, 1] * c0
            e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
            for j, _ in hit:
                Z[:, j] += y * e
        if k % 5 == 0:
            _, h0, hL = ends(h, p, c0)
            H = np.concatenate([h0, 0.5 * (h[:, 1:] + h[:, :-1])], 1)
            u = np.abs(VFM * b_of(p[:, :-1], H)).max(1)
            if k < 0:
                u0max = u
            umax, hmin = np.maximum(umax, u), np.minimum(hmin, h.min(1))
        a1 = rates(h, p, P, c0)
        a2 = rates(h + dt / 2 * a1[0], p + dt / 2 * a1[1], P + dt / 2 * a1[2], ch)
        a3 = rates(h + dt / 2 * a2[0], p + dt / 2 * a2[1], P + dt / 2 * a2[2], ch)
        a4 = rates(h + dt * a3[0], p + dt * a3[1], P + dt * a3[2], c1)
        h, p, P = [v + dt / 6 * (x1 + 2 * x2 + 2 * x3 + x4) for v, x1, x2, x3, x4 in zip((h, p, P), a1, a2, a3, a4)]
    return dict(Z=Z, umax=umax, hmin=hmin, npp=npp, seconds=time.time() - tic, u_rest=u0max, state=(h, p, P))
