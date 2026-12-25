# -*- coding: utf-8 -*-
"""The third program of Part VI's Section 6.11 with a contact at the source end (reference subagent, 23 December 2026).

Scheme of control/source_third.py, written again for many rows at once (torch, double precision, processor or graphics processor): density h and viscous stress P in the
middle of N equal cells, flow q on the N + 1 cell faces, centred differences, fourth-order Runge-Kutta, a weak smoothing by fourth differences (0.2 of the largest wave speed).
The faces x = 0 and x = L are grid points of q, so both ends stand at their right place; the conditions are asked for at every stage of the Runge-Kutta step, so also at their right time.

Source end, face x = 0, with H0 = h_ref(0, t) + n(t) and the contact   m K (h - H0) = - Zs (q - J):
   Hc = H0 - Zs (q - J)/(m K)            the density that the contact leaves at x = 0   (m, K of the rest density of the bit level at x = 0)
   'density'     h = Hc.   Stress: 0 while fluid flows in (q > 0), continued in a straight line from inside while it flows out.
   'pressure'    while fluid flows in the same; while it flows out  K h^2/2 - P = K Hc^2/2  with P from inside.
   'both'        h = Hc and P = 0 at all times (one condition too many while fluid flows out; only for the comparison with stored rows)
   'R_rest'      as 'density', the contact following the rest density of the bit level under it:       Zs = Zs0 h_s(0)^(-1/2)
   'R_now'       as 'density', the contact following the density at x = 0 at the moment:                Zs = Zs0 h(0,t)^(-1/2)
Drain end, face x = L:  q = J.
Clock through the top gate, slot and window of Appendix A.4, time origin and carrier phase of the first code (settling 150 units, carrier sin(w0 t) from the start of the settling).
Phasor: y = h(L) - h_ref(L) = Im(Z exp(i w0 t)) over the one carrier period that ends at the read end."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from share import gate                                               # keeps this subagent within two heavy processes; no part of the computation

torch.set_grad_enabled(False)
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62
L, B0, B1 = 357.402 / LU, 136.056 / LU, (136.056 + 85.290) / LU
W = 10.0 / LU / (2 * math.atanh(0.8))
SLOT, EDGE, SETTLE = 58.58, 4.0, 150.0
READS = (38.864, 42.864, 46.864, 50.864, 54.864)
W0, T0 = 2 * math.pi * F0, 1 / F0
SMOOTH, JTH, ZU = 0.2, 0.11950, 169.75
E2, EPS0, EPSZ, HBAR, VF = 1.602176634e-19 ** 2, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6
KF = math.sqrt(math.pi * 1e16)
FORMS = ("density", "pressure", "both", "R_rest", "R_now")


def g_of(d_nm):
    return 2 * E2 * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def speed(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


G_S, G_GAP, S0 = g_of(1 / (1 / 5 + 1 / 5)), g_of(1 / (1 / 5 + 1 / 10)), speed(g_of(10.0))


def stiffness(x, hs):
    g = np.where((x < B0) | (x > B1), G_S, G_GAP) * np.sqrt(hs)
    return (speed(g) / S0) ** 2 / hs


def window(t, nslot):
    t = t - SETTLE
    if t < 0 or t >= nslot * SLOT:
        return 0.0
    t = t % SLOT
    end = 0.8 * SLOT
    if t >= end:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))


def tone_table(rows, n, dt, tones=64):
    """source noise of Part VI's second code: 64 tones of A/8, one at a random place in each of 64 equal bins of f0 (1 +- 0.25), phases random; table with step dt"""
    tab = np.zeros((len(rows), n))
    t = np.arange(n) * dt
    for b, r in enumerate(rows):
        if r.get("noise", 0) > 0:
            rng = np.random.default_rng(int(r["seed"]))
            fk = F0 * (0.75 + 0.5 * (np.arange(tones) + rng.random(tones)) / tones)
            ph = rng.random(tones) * 2 * np.pi
            for f, p in zip(fk, ph):
                tab[b] += np.sin(2 * np.pi * f * t + p)
            tab[b] *= r["noise"] / math.sqrt(tones)
    return tab


def run(rows, N, nslot=3, slots_read=(2,), cw=None, dt_factor=0.5, dev="cpu", every=5, phase_origin=0.0, observer=None, langevin=None, t_start=None, smooth_=SMOOTH, log=None,
        keep_y=False, uniform=None, tau=TAU, nu0=NU0, init=None, tend=None, pause=()):
    """rows: dicts with J, A, sig, R (ohm um), form.  Bit level held.  cw = length of a continuous clock (ramp of 4 units, no slots); then the phasor is read over the last carrier period.
    A row whose density reaches zero has no solution from there on: dead_t gives the time after the start of slot 0, its phasors are nan, its largest speed and lowest density are those before that moment.
    Returns phasors [rows, slots, read ends] (or [rows, 2] with cw: the last period and the one 5 periods earlier), largest speeds and where they are.
    For tests: uniform = dict(L, K): a uniform cell; tau, nu0: other losses (tau = inf, nu0 = 0: none); init(xc, xf) -> h - h_s, q: the start; tend: the length of such a run."""
    f8 = torch.float64
    B = len(rows)
    T = lambda a: torch.tensor(np.asarray(a, float), dtype=f8, device=dev)
    J, A, sig, Zs = [T([[float(r.get(k, 0.0))] for r in rows]) for k in ("J", "A", "sig", "R")]
    Zs = Zs / ZU
    form = np.array([FORMS.index(r.get("form", "density")) for r in rows])
    dx = (uniform["L"] if uniform else L) / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N + 1) * dx
    stiffness = (lambda x, hs: np.full_like(hs, uniform["K"])) if uniform else globals()["stiffness"]
    sg = np.array([[float(r.get("sig", 0.0))] for r in rows])
    rest = lambda x: 1 + sg * 0.5 * (1 - np.tanh((x[None] - B0) / W))
    hc_, hf_ = rest(xc), rest(xf)
    mK_ = np.sqrt(hc_) * stiffness(xc[None], hc_)
    K0_ = stiffness(xf[None, :1], hf_[:, :1])
    hc, hf, mf, mK, K0 = T(hc_), T(hf_), T(np.sqrt(hf_)), T(mK_), T(K0_)
    mK0 = mf[:, :1] * K0
    hf0, hfL = hf[:, :1], hf[:, -1:]
    # the contact makes the half cell at the source end stiff: dq(0)/dt = - (2/dx) (h/m) Zs q(0) + ...;  Runge-Kutta 4 bears rate times step up to 2.78, taken here: at most 2.0
    stiff = max(2 * float(r.get("R", 0.0)) / ZU * (1 + float(r.get("sig", 0.0)) + 1.1 * float(r.get("A", 0.0))) / math.sqrt(1 + float(r.get("sig", 0.0))) for r in rows)
    npp = int(math.ceil(T0 / min(dt_factor * dx / 1.1, 2.0 * dx / max(stiff, 1e-9))))
    dt = T0 / npp
    is_ = lambda *k: torch.tensor(np.isin(form, [FORMS.index(x) for x in k])[:, None], device=dev)
    both, pres, rrest, rnow = is_("both"), is_("pressure"), is_("R_rest"), is_("R_now")
    any_now, any_pres = bool(rnow.any()), bool(pres.any())
    Zs = torch.where(rrest, Zs / torch.sqrt(hf0), Zs)
    zk = Zs / mK0                                                    # Zs/(m K) at the source end
    JH, one = J / hf, torch.ones((B, 1), dtype=f8, device=dev)
    zero = torch.zeros((B, 1), dtype=f8, device=dev)
    smc = -smooth_ * 1.1 / (16 * dx)
    noise = None
    if any(r.get("noise", 0) > 0 for r in rows):
        dtn = T0 / 96
        noise = T(tone_table(rows, int((SETTLE + nslot * SLOT + 60) / dtn) + 4, dtn))

    def swing(t):                                                    # A is looked up at every call: a row that drops out gets A = 0
        w = (0.5 * (1 - math.cos(math.pi * min(max(t - t0, 0.0), 4.0) / 4.0))) if cw else window(t, nslot)
        return A * (w * math.sin(W0 * (t - phase_origin)))

    def nz(t):
        u = t / dtn
        i = int(u)
        return noise[:, i:i + 1] * (1 - (u - i)) + noise[:, i + 1:i + 2] * (u - i)

    def source(P, q0, H0):
        """density and stress at the face x = 0"""
        cur = zk * (q0 - J)
        h0 = H0 - cur
        if any_now:                                                  # h = H0 - c h^(-1/2)
            x = h0
            for _ in range(5):
                x = torch.clamp(x, min=0.05)
                x = x - (x - H0 + cur * x ** -0.5) / (1 - 0.5 * cur * x ** -1.5)
            h0 = torch.where(rnow, x, h0)
        P0 = torch.where((q0 < 0) & ~both, 1.5 * P[:, :1] - 0.5 * P[:, 1:2], zero)
        if any_pres:
            h0 = torch.where(pres & (q0 < 0), torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / K0, min=1e-12)), h0)
        return h0, P0

    def smooth(v):
        d2 = v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2]
        o = torch.zeros_like(v)
        o[:, 2:] = d2
        o[:, 1:-1] -= 2 * d2
        o[:, :-2] += d2
        return o.mul_(smc)

    def rates(h, q, P, t, full=False):
        s = swing(t)
        H0 = hf0 + s
        if noise is not None:
            H0 = H0 + nz(t)
        h0, P0 = source(P, q[:, :1], H0)
        if lang is not None:
            h0 = h0 + lang["c"]                                       # random voltage in series with the contact
        H = torch.cat([h0, 0.5 * (h[:, 1:] + h[:, :-1]), 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]], 1)
        u = q / H
        dv = h - hc
        dh = (q[:, 1:] - q[:, :-1]).mul_(-1 / dx).add_(smooth(dv))
        dP = ((u[:, 1:] - u[:, :-1]).mul_(NU0n / dx).mul_(h).sub_(P)).div_(TEE)
        qm = 0.5 * (q[:, 1:] + q[:, :-1])
        F = qm * qm / h - P
        phi = mK * (dv - s)
        dF = torch.cat([(F[:, :1] - (q[:, :1] ** 2 / h0 - P0)) * 2, F[:, 1:] - F[:, :-1], zero], 1)
        dp = torch.cat([(phi[:, :1] - mK0 * (h0 - hf0 - s)) * 2, phi[:, 1:] - phi[:, :-1], zero], 1)
        dq = (dF + H / mf * dp).mul_(-1 / dx)
        dq = dq - (q - H * JH) * gam + smooth(q)
        if lang is not None:
            dq = dq + lang["q"] * torch.sqrt(H / mf)
            dP = dP + lang["P"] * torch.sqrt(h) / mc4                 # energy of the stress (m tau_ee/(2 nu0 h)) P^2 per length
        dq[:, -1:] = 0.0
        return (dh, dq, dP, u, H, h0, P0, s) if full else (dh, dq, dP)

    gam, NU0n = 1 / tau, nu0
    lang = None
    if langevin:                                                     # random forces at the places of loss, new in every step (R3, third method)
        th = langevin["theta"]
        gen = torch.Generator(device=dev)
        gen.manual_seed(langevin["seed"])
        mc4 = T(hc_ ** 0.25)
        dxf = torch.full((1, N + 1), dx, dtype=f8, device=dev)
        dxf[0, 0] = dx / 2
        aq, aP = torch.sqrt(2 * th / (TAU * dxf * dt)), math.sqrt(2 * th * NU0 / (TEE ** 2 * dx * dt))
        ac = torch.sqrt(2 * th * Zs / dt) / mK0

    t0 = SETTLE if t_start is None else t_start
    if cw is None and t_start is None and float(J.abs().max()) > 0:
        t0 = 0.0
    k0 = int(round(t0 / dt))
    t0 = k0 * dt
    h, q, P = hc.clone(), J.repeat(1, N + 1), torch.zeros_like(hc)
    if init is not None:
        d0, q0_ = init(xc, xf)
        h, q = h + T(d0), q + T(q0_)
    if tend is not None:                                             # a test run without a read
        k1 = k0 + int(round(tend / dt))
        for k in range(k0, k1):
            t = k * dt
            r = rates(h, q, P, t, True)
            if observer is not None:
                observer(t, h, q, P, r)
            hd = 0.5 * dt
            a1 = r[:3]
            a2 = rates(h + hd * a1[0], q + hd * a1[1], P + hd * a1[2], t + hd)
            a3 = rates(h + hd * a2[0], q + hd * a2[1], P + hd * a2[2], t + hd)
            a4 = rates(h + dt * a3[0], q + dt * a3[1], P + dt * a3[2], t + dt)
            h = h + (a1[0] + 2 * (a2[0] + a3[0]) + a4[0]) * (dt / 6)
            q = q + (a1[1] + 2 * (a2[1] + a3[1]) + a4[1]) * (dt / 6)
            P = P + (a1[2] + 2 * (a2[2] + a3[2]) + a4[2]) * (dt / 6)
        return dict(h=h.cpu().numpy() - hc_, q=q.cpu().numpy(), P=P.cpu().numpy(), xc=xc, xf=xf, dx=dx, dt=dt, steps=k1 - k0)
    if cw:
        tend = t0 + cw
        windows = [(tend - T0, tend), (tend - 6 * T0, tend - 5 * T0)]
    else:
        windows = [(SETTLE + s * SLOT + r - T0, SETTLE + s * SLOT + r) for s in slots_read for r in READS]
        tend = max(b for _, b in windows)
    k1 = int(math.ceil(tend / dt)) + 2
    lo, hi = min(a for a, _ in windows), max(b for _, b in windows)
    ts, ys = [], []
    dead = torch.full((B,), float("nan"), dtype=f8, device=dev)
    umax, where_x, where_t = torch.zeros(B, dtype=f8, device=dev), torch.zeros(B, dtype=torch.long, device=dev), torch.zeros(B, dtype=f8, device=dev)
    u0max, hmin = torch.zeros(B, dtype=f8, device=dev), torch.full((B,), 9.0, dtype=f8, device=dev)
    out_steps, n_steps = torch.zeros(B, dtype=f8, device=dev), 0
    burst = (SETTLE + slots_read[-1] * SLOT + EDGE, SETTLE + slots_read[-1] * SLOT + READS[0])
    tic = time.time()
    for k in range(k0, k1 + 1):
        t = k * dt
        if pause and k % 200 == 0:
            gate(*pause)
        if langevin:
            lang = dict(q=aq * torch.randn((B, N + 1), dtype=f8, device=dev, generator=gen), P=aP * torch.randn((B, N), dtype=f8, device=dev, generator=gen), c=ac * torch.randn((B, 1), dtype=f8, device=dev, generator=gen))
        inwin = any(a - 2 * dt <= t <= b + 2 * dt for a, b in windows)
        look = inwin or k % every == 0
        r = rates(h, q, P, t, look)
        a1 = r[:3]
        if look:
            _, _, _, u, H, h0, P0, s = r
            if inwin:
                ts.append(t)
                ys.append(H[:, -1] - hfL[:, 0] - s[:, 0] if langevin is None or not langevin.get("terminal") else H[:, -1] - hfL[:, 0] - s[:, 0] - (1.5 * P[:, -1] - 0.5 * P[:, -2]) / (mK[:, -1] * H[:, -1] / hfL[:, 0]))
            ua = u.abs()
            m, i = ua.max(1)
            hm = h.min(1).values
            bad = ~((m < 3.0) & (hm > 1e-3) & (h0[:, 0] > 1e-3) & (H[:, -1] > 1e-3))
            if bool(bad.any()):                                      # a row whose density reaches zero has no solution any more: it is noted and drops out, the others go on
                dead = torch.where(bad & torch.isnan(dead), torch.full_like(dead, t - SETTLE), dead)
                A = torch.where(bad[:, None], zero, A)
                h, q, P = torch.where(bad[:, None], hc, h), torch.where(bad[:, None], J.expand(B, N + 1), q), torch.where(bad[:, None], torch.zeros_like(P), P)
                a1 = rates(h, q, P, t)
                m, hm = torch.where(bad, torch.zeros_like(m), m), torch.where(bad, torch.ones_like(hm), hm)
                ua = torch.where(bad[:, None], torch.zeros_like(ua), ua)
            up = m > umax
            umax = torch.where(up, m, umax)
            where_x = torch.where(up, i, where_x)
            where_t = torch.where(up, torch.full_like(where_t, t), where_t)
            u0max = torch.maximum(u0max, ua[:, 0])
            hmin = torch.minimum(hmin, hm)
            if cw is None and burst[0] <= t <= burst[1]:
                out_steps += q[:, 0] < 0
                n_steps += 1
            if observer is not None:
                observer(t, h, q, P, r)
        hd = 0.5 * dt
        a2 = rates(h + hd * a1[0], q + hd * a1[1], P + hd * a1[2], t + hd)
        a3 = rates(h + hd * a2[0], q + hd * a2[1], P + hd * a2[2], t + hd)
        a4 = rates(h + dt * a3[0], q + dt * a3[1], P + dt * a3[2], t + dt)
        h = h + (a1[0] + 2 * (a2[0] + a3[0]) + a4[0]).mul_(dt / 6)
        q = q + (a1[1] + 2 * (a2[1] + a3[1]) + a4[1]).mul_(dt / 6)
        P = P + (a1[2] + 2 * (a2[2] + a3[2]) + a4[2]).mul_(dt / 6)
        if log and (k - k0) % log == 0 and k > k0:
            print("      %d of %d steps, %.0f s" % (k - k0, k1 - k0, time.time() - tic), flush=True)
    ts, ys = np.array(ts), torch.stack(ys).cpu().numpy()
    Z = np.zeros((B, len(windows)), complex)
    for j, (a, b) in enumerate(windows):
        tt = b - T0 + (np.arange(2000) + 0.5) * T0 / 2000
        e = np.exp(-1j * W0 * (tt - phase_origin))
        for i in range(B):
            Z[i, j] = 2j * np.mean(np.interp(tt, ts, ys[:, i]) * e)
    dead = dead.cpu().numpy()
    Z[np.isfinite(dead)] = np.nan
    if not cw:
        Z = Z.reshape(B, len(slots_read), len(READS))
    res = dict(Z=Z, umax=umax.cpu().numpy(), umax_x_nm=where_x.cpu().numpy() * dx * LU, umax_t=where_t.cpu().numpy() - SETTLE, umax_source=u0max.cpu().numpy(), hmin=hmin.cpu().numpy(),
               dead_t=dead, outflow=(out_steps / max(n_steps, 1)).cpu().numpy(), npp=npp, seconds=time.time() - tic, state=(h, q, P))
    if keep_y:
        res["t"], res["y"] = ts, ys
    return res
