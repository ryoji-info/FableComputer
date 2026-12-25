# -*- coding: utf-8 -*-
"""The scheme of third.py with fewer and in-place array operations (reference subagent, 23 December 2026).  Same equations, same grid, same time step, same reads; only the order of the additions
differs, so the results agree to rounding (third_fast_check.py).  For held rows with slots; forms density, pressure, R_rest, R_now; tones at the source end; random forces.
run(rows, N, ...) has the arguments and the results of third.run that the held runs and the noise runs use.
COPY of ref/third_fast.py for the second part (ref2).  Added, without any change of the computation: ucell_read, the largest |q/h| in the middle of the grid cells over the last slot read
(flow = mean of the two faces), which is how Part VI takes the fluid speed; the option npp (steps per period given from outside);
and langevin['common'], the number of rows per block that share their random numbers (without it the numbers are drawn as before).
THIS FILE (third_swing.py): one more option per row, 'swing': 'voltage' = the clock as one voltage on the top gate: h_ref = h_s + w(x) x clock with w = (C_t/C) m K(density 1, S stretch) / (m K (x)), 1/2 over the
S stretches and 2/3 over the gap for C_t/C, so the force of the clock has no step at the edge of the bit gate; without the key w = 1 as in Part VI."""
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3
from share import gate

torch.set_grad_enabled(False)
f8 = torch.float64


def run(rows, N, nslot=3, slots_read=(2,), dt_factor=0.75, t_start=None, every=5, langevin=None, log=None, pause=(), reads=None, phase_origin=0.0, npp=None):
    F0, TAU, NU0, TEE, L, SETTLE, SLOT, T0, W0 = T3.F0, T3.TAU, T3.NU0, T3.TEE, T3.L, T3.SETTLE, T3.SLOT, T3.T0, T3.W0
    READS = reads or T3.READS
    B = len(rows)
    T = lambda a: torch.tensor(np.asarray(a, float), dtype=f8)
    col = lambda k, d=0.0: T([[float(r.get(k, d))] for r in rows])
    J, A, Zs = col("J"), col("A"), col("R") / T3.ZU
    form = np.array([r.get("form", "density") for r in rows])
    is_ = lambda k: torch.tensor((form == k)[:, None])
    pres, rrest, rnow = is_("pressure"), is_("R_rest"), is_("R_now")
    assert set(form) <= {"density", "pressure", "R_rest", "R_now"}
    any_now, any_pres = bool(rnow.any()), bool(pres.any())
    dx = L / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N + 1) * dx
    sg = np.array([[float(r.get("sig", 0.0))] for r in rows])
    rest = lambda x: 1 + sg * 0.5 * (1 - np.tanh((x[None] - T3.B0) / T3.W))
    hc_, hf_ = rest(xc), rest(xf)
    mK_ = np.sqrt(hc_) * T3.stiffness(xc[None], hc_)
    hc, hf, mf, mK, K0 = T(hc_), T(hf_), T(np.sqrt(hf_)), T(mK_), T(T3.stiffness(xf[None, :1], hf_[:, :1]))
    hf0, hfL, mK0 = hf[:, :1].clone(), hf[:, -1:].clone(), mf[:, :1] * K0
    Zs = torch.where(rrest, Zs / torch.sqrt(hf0), Zs)
    zk = Zs / mK0
    volts = np.array([[1.0 if r.get("swing") == "voltage" else 0.0] for r in rows])
    mK1 = float(T3.stiffness(np.array([[0.0]]), np.array([[1.0]]))[0, 0])                     # m K over an S stretch at density 1
    share = lambda x: np.where((x < T3.B0) | (x > T3.B1), 1.0, 4 / 3)[None]
    wc_ = 1 + volts * (share(xc) * mK1 / mK_ - 1)
    wc = T(wc_)
    w0, wL = T(1 + volts * (mK1 / (np.sqrt(hf_[:, :1]) * T3.stiffness(xf[None, :1], hf_[:, :1])) - 1)), T(1 + volts * (mK1 / (np.sqrt(hf_[:, -1:]) * T3.stiffness(xf[None, -1:], hf_[:, -1:])) - 1))
    stiff = max(2 * float(r.get("R", 0.0)) / T3.ZU * (1 + float(r.get("sig", 0.0)) + 1.1 * float(r.get("A", 0.0))) / math.sqrt(1 + float(r.get("sig", 0.0))) for r in rows)
    npp = npp or int(math.ceil(T0 / min(dt_factor * dx / 1.1, 2.0 * dx / max(stiff, 1e-9))))
    dt = T0 / npp
    sm, ge = -T3.SMOOTH * 1.1 / (16 * dx), 1 / TAU
    # constants of the interior faces 1 ... N-1
    imf = 1 / (mf[:, 1:-1] * dx)                                     # 1/(m dx)
    c0 = (mK * hc)
    c0 = (c0[:, 1:] - c0[:, :-1]) * imf                              # rest part of d phi/dx / m
    c1 = (mK[:, 1:] * wc[:, 1:] - mK[:, :-1] * wc[:, :-1]) * imf * A                          # part that follows the clock
    JHg = (J / hf * ge)
    Zb, Zq = torch.zeros((B, N + 2), dtype=f8), torch.zeros((B, N + 3), dtype=f8)

    def smooth_into(v, Z, out):
        """out += sm * fourth difference of v, with the boundary rows of third.py"""
        d = Z[:, 2:-2]
        torch.add(v[:, 2:], v[:, :-2], out=d)
        d.add_(v[:, 1:-1], alpha=-2)
        o = Z[:, 2:] + Z[:, :-2]
        o.add_(Z[:, 1:-1], alpha=-2)
        out.add_(o, alpha=sm)

    zero_h = torch.zeros((B, N), dtype=f8)
    smooth_into(hc, Zb, zero_h)
    smh0 = zero_h.clone()                                            # smoothing of the rest density itself: taken off again
    H = torch.empty((B, N + 1), dtype=f8)
    zero = torch.zeros((B, 1), dtype=f8)
    noise = None
    if any(r.get("noise", 0) > 0 for r in rows):
        dtn = T0 / 96
        noise = T(T3.tone_table(rows, int((SETTLE + nslot * SLOT + 60) / dtn) + 4, dtn))
    lang = None

    def rates(h, q, P, t):
        nonlocal A
        c = T3.window(t, nslot) * math.sin(W0 * (t - phase_origin))
        s = A * c
        H0 = hf0 + s * w0
        if noise is not None:
            u_ = t / dtn
            i = int(u_)
            H0 = H0 + noise[:, i:i + 1] * (1 - (u_ - i)) + noise[:, i + 1:i + 2] * (u_ - i)
        q0 = q[:, :1]
        cur = zk * (q0 - J)
        h0 = H0 - cur
        if any_now:
            x = h0
            for _ in range(5):
                x = torch.clamp(x, min=0.05)
                x = x - (x - H0 + cur * x ** -0.5) / (1 - 0.5 * cur * x ** -1.5)
            h0 = torch.where(rnow, x, h0)
        out = q0 < 0
        P0 = torch.where(out, 1.5 * P[:, :1] - 0.5 * P[:, 1:2], zero)
        if any_pres:
            h0 = torch.where(pres & out, torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / K0, min=1e-12)), h0)
        if lang is not None and not volt:
            h0 = h0 + lang[2]
        torch.add(h[:, 1:], h[:, :-1], out=H[:, 1:-1])
        H[:, 1:-1].mul_(0.5)
        H[:, :1] = h0
        H[:, -1:] = 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]
        u = q / H
        dP = u[:, 1:] - u[:, :-1]
        dP.mul_(h).mul_(NU0n).sub_(P, alpha=1 / TEE)
        dh = q[:, :-1] - q[:, 1:]
        dh.mul_(1 / dx)
        smooth_into(h, Zb, dh)
        dh.sub_(smh0)
        qs = q[:, 1:] + q[:, :-1]
        qs.mul_(qs)
        mF = torch.addcdiv(P, qs, h, value=-0.25)                    # - F = P - q^2/h
        G = mK * h
        dq = torch.empty_like(q)
        d = dq[:, 1:-1]
        torch.sub(G[:, 1:], G[:, :-1], out=d)
        d.mul_(imf).sub_(c0).sub_(c1, alpha=c)                       # d phi/dx / m
        d.mul_(H[:, 1:-1]).neg_()
        d.add_(mF[:, 1:], alpha=1 / dx).sub_(mF[:, :-1], alpha=1 / dx)
        phi0 = G[:, :1] - mK[:, :1] * (hc[:, :1] + s * wc[:, :1])
        dq[:, :1] = (2 / dx) * ((mF[:, :1] + q0 * q0 / h0 - P0) - h0 / mf[:, :1] * (phi0 - mK0 * (h0 - hf0 - s * w0)))
        if lang is not None and volt:                                # the contact's random voltage as a force on the half cell at x = 0, not as a density at the wall
            dq[:, :1] += (2 / dx) * h0 / mf[:, :1] * mK0 * lang[2]
        dq.sub_(q, alpha=ge).addcmul_(H, JHg)
        smooth_into(q, Zq, dq)
        if lang is not None:
            dq.addcmul_(lang[0], torch.sqrt(H / mf))
            dP.addcmul_(lang[1], torch.sqrt(h))
        dq[:, -1:] = 0.0
        return dh, dq, dP, u, h0, s

    NU0n = NU0 / dx / TEE
    volt = bool(langevin and langevin.get("contact_as_force"))
    if langevin:
        th = langevin["theta"]
        gen = torch.Generator()
        gen.manual_seed(langevin["seed"])
        dxf = torch.full((1, N + 1), dx, dtype=f8)
        dxf[0, 0] = dx / 2
        aq, aP, ac = torch.sqrt(2 * th / (TAU * dxf * dt)), math.sqrt(2 * th * NU0 / (TEE ** 2 * dx * dt)) / T(hc_ ** 0.25), torch.sqrt(2 * th * Zs / dt) / mK0
    t0 = SETTLE if t_start is None else t_start
    k0 = int(round(t0 / dt))
    h, q, P = hc.clone(), J.repeat(1, N + 1), torch.zeros_like(hc)
    windows = [(SETTLE + s * SLOT + r - T0, SETTLE + s * SLOT + r) for s in slots_read for r in READS]
    k1 = int(math.ceil(max(b for _, b in windows) / dt)) + 2
    ts, ys = [], []
    nan = float("nan")
    dead, umax, where_t, u0max, hmin = torch.full((B,), nan, dtype=f8), torch.zeros(B, dtype=f8), torch.zeros(B, dtype=f8), torch.zeros(B, dtype=f8), torch.full((B,), 9.0, dtype=f8)
    where_x = torch.zeros(B, dtype=torch.long)
    out_steps, n_steps = torch.zeros(B, dtype=f8), 0
    burst = (SETTLE + slots_read[-1] * SLOT + T3.EDGE, SETTLE + slots_read[-1] * SLOT + READS[0])
    ucell, slot_lo, slot_hi = torch.zeros(B, dtype=f8), SETTLE + slots_read[-1] * SLOT, SETTLE + (slots_read[-1] + 1) * SLOT
    tic = time.time()
    for k in range(k0, k1 + 1):
        t = k * dt
        if pause and k % 200 == 0:
            gate(*pause)
        if langevin:
            nb = langevin.get("common", B)                              # rows per block; every block of rows gets the same random numbers
            lang = tuple(a * torch.randn((nb, m_), dtype=f8, generator=gen).repeat(B // nb, 1) for a, m_ in ((aq, N + 1), (aP, N), (ac, 1)))
        inwin = any(a - 2 * dt <= t <= b + 2 * dt for a, b in windows)
        r = rates(h, q, P, t)
        if inwin or k % every == 0:
            _, _, _, u, h0, s = r
            HL = H[:, -1].clone()
            m, i = u.abs().max(1)
            hm = h.min(1).values
            bad = ~((m < 3.0) & (hm > 1e-3) & (h0[:, 0] > 1e-3) & (HL > 1e-3))
            if bool(bad.any()):
                dead = torch.where(bad & torch.isnan(dead), torch.full_like(dead, t - SETTLE), dead)
                b1 = bad[:, None]
                A = torch.where(b1, zero, A)
                c1 = torch.where(b1, torch.zeros_like(c1), c1)
                h, q, P = torch.where(b1, hc, h), torch.where(b1, J.expand(B, N + 1), q), torch.where(b1, torch.zeros_like(P), P)
                r = rates(h, q, P, t)
                u, h0, s = r[3], r[4], r[5]
                HL = H[:, -1].clone()
                m, hm = torch.where(bad, torch.zeros_like(m), m), torch.where(bad, torch.ones_like(hm), hm)
            if inwin:
                ts.append(t)
                y = HL - hfL[:, 0] - s[:, 0] * wL[:, 0]
                if langevin and langevin.get("terminal"):
                    y = y - (1.5 * P[:, -1] - 0.5 * P[:, -2]) / (mK[:, -1] * HL / hfL[:, 0])
                ys.append(y)
            up = m > umax
            umax, where_x, where_t = torch.where(up, m, umax), torch.where(up, i, where_x), torch.where(up, torch.full_like(where_t, t), where_t)
            u0max, hmin = torch.maximum(u0max, torch.where(bad, torch.zeros_like(m), u[:, 0].abs())), torch.minimum(hmin, hm)
            if slot_lo <= t < slot_hi:
                ucell = torch.maximum(ucell, (0.5 * (q[:, 1:] + q[:, :-1]) / h).abs().max(1).values)
            if burst[0] <= t <= burst[1]:
                out_steps += q[:, 0] < 0
                n_steps += 1
        sh, sq, sP = r[0], r[1], r[2]
        a = r
        for w, f in ((0.5, 2.0), (0.5, 2.0), (1.0, 1.0)):
            a = rates(torch.add(h, a[0], alpha=w * dt), torch.add(q, a[1], alpha=w * dt), torch.add(P, a[2], alpha=w * dt), t + w * dt)
            if w == 0.5 and sh is r[0]:
                sh, sq, sP = torch.add(sh, a[0], alpha=f), torch.add(sq, a[1], alpha=f), torch.add(sP, a[2], alpha=f)
            else:
                sh.add_(a[0], alpha=f), sq.add_(a[1], alpha=f), sP.add_(a[2], alpha=f)
        h.add_(sh, alpha=dt / 6), q.add_(sq, alpha=dt / 6), P.add_(sP, alpha=dt / 6)
        if log and (k - k0) % log == 0 and k > k0:
            print("      %d of %d steps, %.0f s" % (k - k0, k1 - k0, time.time() - tic), flush=True)
    ts, ys = np.array(ts), torch.stack(ys).numpy()
    Z = np.zeros((B, len(windows)), complex)
    for j, (a, b) in enumerate(windows):
        tt = b - T0 + (np.arange(2000) + 0.5) * T0 / 2000
        e = np.exp(-1j * W0 * (tt - phase_origin))
        for i in range(B):
            Z[i, j] = 2j * np.mean(np.interp(tt, ts, ys[:, i]) * e)
    dead = dead.numpy()
    Z[np.isfinite(dead)] = np.nan
    return dict(Z=Z.reshape(B, len(slots_read), len(READS)), umax=umax.numpy(), umax_x_nm=where_x.numpy() * dx * T3.LU, umax_t=where_t.numpy() - SETTLE, umax_source=u0max.numpy(), hmin=hmin.numpy(), ucell_read=ucell.numpy(),
                dead_t=dead, outflow=(out_steps / max(n_steps, 1)).numpy(), npp=npp, seconds=time.time() - tic)
