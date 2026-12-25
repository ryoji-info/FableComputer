# -*- coding: utf-8 -*-
"""mir6.py, second sitting (19:54): mir5.py with an upwind momentum flux in the half grid cell at the source end of a quarter cell while fluid flows in (with the centred flux q0 ran away in rows with strong noise).
mir5.py, second sitting (19:43): mir4.py with another treatment of a source end with a series contact when noise is on.  In mir4.py (and mir.py, mir2.py, mir3.py) the edge density in the
nonlinear terms at x = 0 was h0 = h_ref - Zs q0/(m K), without the random voltage of the contact; the white random voltage drives q0, so h0 jumped by 0.05 to 0.3 from step to step and rows were lost at rest.
The true edge potential is -Zs q0 + V_n, which stays next to that of the first cell.  Here the nonlinear terms at x = 0 (q0^2/h0, q0/h0, the factor h0/m) use the density of the first cell for rows with a contact.
mir4.py, second sitting (19:18): mir3.py plus filter_nm (the random force and stress are smoothed along x with a Gaussian of that width; long waves keep their strength).  Below: the text of mir3.py.
mir3.py, second sitting (18:27): mir2.py plus quiet_nm (no random stress within that distance of the source end of a quarter cell) and avg_fs (largest speed of the flow averaged over blocks of that length).
mir2.py: copy of mir.py with two changes: (1) the terminal potential of the read uses the rest state at that end, V = m K (h - h_ref) - (m/h_s) P, as the plan's part A says (mir.py was right only for a
rest density of 1 at the wall, so for outer S gates at level 0);  (2) defaults dt_factor 1.5 (t5_steps.log: same phasors to 1e-4) and the largest speed looked at every second step.
The cell in time, quarter and mirror geometry, many rows at once (lane C, own program, 23 December 2026; processor, torch).

Model: Part VI, Appendix A.1, and PLAN.md, sections 1 to 4.  Fields h, P (viscous stress) in the middle of equal cells, q on the faces; centred differences, Runge-Kutta 4, weak smoothing by fourth
differences (strength 0.2 of the largest wave speed), as Part VI's third program has them.  Written anew: every row has its own lengths, levels per slot on Si, SoL, SoR, clock amplitudes on the five
electrodes, side contact; stiffness and clock swing of a grid cell that contains the edge of a stretch are averages over the grid cell.

row = dict(
   A       clock amplitude (the swing over an S stretch at density 1),
   form    'V' (one voltage) or 'P' (the same swing of the density at every point under the electrode),
   clock   dict of relative amplitudes, mirror: TL, TR, Si, SoL, SoR (default TL -1, TR +1);  quarter: T (default 1), Si, So,
   Si, SoL, SoR   levels: a number, or one number per slot;   quarter: Si (source side), So (drain side),
   len     (inner S, gap, outer S) in nm,
   gc, lc  side contact (mirror),        R  ohm um, J  drift current (quarter))
Fast voltage: h_ref = h_s + A E(t) sin(w0 (t + 150)) w(x);  form P: w = sum a_e W_e;  form V: w = sum a_e W_e (2 C_e/C_all) (m K at density 1 over S)/(m K)(x), 2 C_e/C_all = 1 over an S stretch and 4/3 for
the top gate over the gap, 1 for an S gate (its 10-nm edge is kept whole, also where it reaches into the gap).
Time t = 0 is the start of slot 0.  Output y = h - h_ref at the end x = L (quarter) or half the difference of the two ends (mirror).
Noise (theta > 0): random force with the friction, random stress with the viscosity, random current with the side contact, random voltage with the series contact; new in every step; strengths from the
fluctuation-dissipation theorem (energy of the fluid: phi per particle, (m/h) q^2/2, m tau_ee P^2/(2 nu0 h)).  Zt is then the phasor of the terminal potential over m K (density minus stress at the wall)."""
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par import *            # noqa

torch.set_grad_enabled(False)
SM = 0.2
CMAX = 1.1


def _lev(v, nslot):
    v = np.atleast_1d(np.asarray(v, float))
    return np.full(nslot, v[0]) if len(v) == 1 else v[:nslot]


class Cells:
    """rest profiles of a batch on its grid"""

    def __init__(self, rows, N, geom, nslot, dtype):
        self.geom, self.N, self.nslot, self.B = geom, N, nslot, len(rows)
        self.mir = geom == "mirror"
        M = self.M = 2 * N if self.mir else N
        ln = np.array([r.get("len", MAIN) for r in rows], float) / LU
        self.b0, self.b1, self.L = ln[:, :1], ln[:, :1] + ln[:, 1:2], ln.sum(1, keepdims=True)
        self.dx = self.L / N
        o = -self.L if self.mir else 0 * self.L
        self.xc, self.xf = o + (np.arange(M)[None] + 0.5) * self.dx, o + np.arange(M + 1)[None] * self.dx
        a = np.abs(self.xc)
        self.fg = np.clip((np.minimum(a + self.dx / 2, self.b1) - np.maximum(a - self.dx / 2, self.b0)) / self.dx, 0, 1)      # share of the grid cell that lies in the gap
        edge_r = lambda x: 0.5 * (1 + np.tanh((x - self.b1) / WE))
        edge_l = lambda x: 0.5 * (1 + np.tanh((-x - self.b1) / WE)) if self.mir else 0 * x
        prof = lambda x: np.stack([0.5 * (1 - np.tanh((np.abs(x) - self.b0) / WE)), edge_l(x), edge_r(x)])
        self.Pc, self.Pf = prof(self.xc), prof(self.xf)
        if self.mir:
            self.lev = np.array([[_lev(r.get(k, 0.0), nslot) for k in ("Si", "SoL", "SoR")] for r in rows])                   # [B, 3, slot]
        else:
            self.lev = np.array([[_lev(r.get(k, 0.0), nslot) for k in ("Si", "_", "So")] for r in rows])
        # fast voltage: per electrode the profile W_e and 2 C_e/C_all
        self.V = np.array([[r.get("form", "V") == "V"] for r in rows])
        A = np.array([[float(r.get("A", 0.0))] for r in rows])
        dflt = dict(TL=-1.0, TR=1.0) if self.mir else dict(T=1.0)
        self.wcS, self.wcG = np.zeros((self.B, M)), np.zeros((self.B, M))                       # sum of a_e W_e: S gates; top gate
        self.wfS, self.wfG = np.zeros((self.B, M + 1)), np.zeros((self.B, M + 1))
        tr = lambda x: 0.5 * (1 + np.tanh(x / WE))
        for b, r in enumerate(rows):
            for e, amp in r.get("clock", dflt).items():
                if not amp:
                    continue
                for x, s, g, pr in ((self.xc[b], self.wcS, self.wcG, self.Pc), (self.xf[b], self.wfS, self.wfG, self.Pf)):
                    if e == "T":
                        g[b] += amp
                    elif e == "TR":
                        g[b] += amp * tr(x)
                    elif e == "TL":
                        g[b] += amp * tr(-x)
                    else:
                        s[b] += amp * pr[{"Si": 0, "SoL": 1, "SoR": 2, "So": 2}[e]][b]
        self.wcS, self.wcG, self.wfS, self.wfG = A * self.wcS, A * self.wcG, A * self.wfS, A * self.wfG
        self.G = np.zeros((self.B, M))
        for b, r in enumerate(rows):
            if r.get("gc", 0) > 0:
                p = contact_p(self.xc[b], r["lc"])
                self.G[b] = r["gc"] * p / (p.sum() * self.dx[b])
        self.T = lambda v: torch.tensor(np.asarray(v, float), dtype=dtype)

    def rest(self, s):
        """arrays for the levels s [B, 3]"""
        s = np.asarray(s)
        hc = 1 + np.einsum("bk,kbi->bi", s, self.Pc)
        hf = 1 + np.einsum("bk,kbi->bi", s, self.Pf)
        KS, KG = K_of(hc, G_S), K_of(hc, G_G)
        m = np.sqrt(hc)
        K = 1 / (self.fg / KG + (1 - self.fg) / KS)
        mK = m * K
        wV = self.wcS * MK1 / mK + self.wcG * MK1 / m * (self.fg * (4 / 3) / KG + (1 - self.fg) / KS)       # average swing of the grid cell
        w = np.where(self.V, wV, self.wcS + self.wcG)
        mf = np.sqrt(hf)
        # the ends (always over an S stretch)
        eK = K_of(hf[:, [0, -1]], G_S)
        emK = mf[:, [0, -1]] * eK
        we = np.where(self.V, (self.wfS + self.wfG)[:, [0, -1]] * MK1 / emK, (self.wfS + self.wfG)[:, [0, -1]])
        T = self.T
        return dict(hc=T(hc), mK=T(mK), mKh=T(mK * hc), Vp=T(mK * w), imf=T(1 / (mf[:, 1:-1] * self.dx)), he=T(hf[:, [0, -1]]), emK=T(emK), eK=T(eK), we=T(we), mf=T(mf), hf=T(hf), im4=T(hc ** -0.25))


def run(rows, N=50, geom="mirror", nslot=1, read_slots=None, reads=READS, dt_factor=1.5, dtype=torch.float64, theta=0.0, seed=0, common=None, every=2, conv=1.0, visc=1.0, t_pre=0.0, smooth=SM,
        log=None, trace=None, tau=TAU, stop_after=None, pressure_end=False, quiet_nm=0.0, avg_fs=0.0, filter_nm=0.0, edge_cell=True, upwind=True):
    """returns Z [rows, read slots, reads], Zend (mirror: left, right), the 2-THz part and the steady part of the density at the middle and at the ends over the read period ending reads[1] (or the last), umax ..."""
    tic = time.time()
    B = len(rows)
    read_slots = tuple(range(nslot)) if read_slots is None else tuple(read_slots)
    cl = Cells(rows, N, geom, nslot, dtype)
    mir, M = cl.mir, cl.M
    T = cl.T
    dxm = cl.dx.min()
    J = np.array([[float(r.get("J", 0.0))] for r in rows])
    Zs = np.array([[float(r.get("R", 0.0)) / ZU] for r in rows])
    Amax = np.abs([[r.get("A", 0.0)] for r in rows]).max()
    lim = dt_factor * dxm / CMAX
    if Zs.max() > 0:
        lim = min(lim, 2.0 * dxm / float((2 * Zs * (1 + cl.lev[:, 0].max(1, keepdims=True) + CMAX * Amax) / np.sqrt(1 + cl.lev[:, 0].min(1, keepdims=True))).max()))
    npp = int(math.ceil(T0 / lim))
    dt = T0 / npp
    idx, sm = T(1 / cl.dx), T(-smooth * CMAX / (16 * cl.dx))
    G = T(cl.G)
    shunt = bool(cl.G.any())
    drift = bool(J.any())
    Jt, Zt_ = T(J), T(Zs)
    st_slot = [cl.rest(cl.lev[:, :, s]) for s in range(nslot)]
    same = [s + 1 < nslot and np.array_equal(cl.lev[:, :, s], cl.lev[:, :, s + 1]) for s in range(nslot)]
    n0, ige = NU0 * visc / TEE, 1 / TEE
    fr = 1 / tau

    def state(t):
        """rest profiles at the time t"""
        s = min(max(int(t // SLOT), 0), nslot - 1)
        loc = t - s * SLOT
        if s + 1 < nslot and loc > TC - TW / 2:
            if loc >= TC + TW / 2:
                return st_slot[s + 1]
            if same[s]:
                return st_slot[s]
            a = 0.5 * (1 - math.cos(math.pi * (loc - (TC - TW / 2)) / TW))
            return cl.rest(cl.lev[:, :, s] + a * (cl.lev[:, :, s + 1] - cl.lev[:, :, s]))
        return st_slot[s]

    Zb, Zq = torch.zeros((B, M + 2), dtype=dtype), torch.zeros((B, M + 3), dtype=dtype)

    def smooth_into(v, Z, out):
        d = Z[:, 2:-2]
        torch.add(v[:, 2:], v[:, :-2], out=d)
        d.add_(v[:, 1:-1], alpha=-2)
        o = Z[:, 2:] + Z[:, :-2]
        o.add_(Z[:, 1:-1], alpha=-2)
        out.addcmul_(o, sm)

    H, U = torch.empty((B, M + 1), dtype=dtype), torch.zeros((B, M + 1), dtype=dtype)
    zero = torch.zeros((B, 1), dtype=dtype)
    lang = None
    th = np.zeros((B, 1)) + (np.asarray(theta, float).reshape(-1, 1) if np.ndim(theta) else float(theta))      # one temperature (cell width) for all rows, or one per row
    noisy = bool((th > 0).any())
    h0k = [None]

    def rates(h, q, P, s, c):
        """s: rest state, c: clock E(t) sin(w0 t)"""
        torch.add(h[:, 1:], h[:, :-1], out=H[:, 1:-1])
        H[:, 1:-1].mul_(0.5)
        phi = s["mK"] * h
        phi.sub_(s["mKh"]).sub_(s["Vp"], alpha=c)
        torch.div(q[:, 1:-1], H[:, 1:-1], out=U[:, 1:-1])
        if not mir:
            q0 = q[:, :1]
            H0 = s["he"][:, :1] + s["we"][:, :1] * c
            h0 = H0 - Zt_ * (q0 - Jt) / s["emK"][:, :1]
            hn = torch.where(Zt_ > 0, h[:, :1], h0) if edge_cell else h0
            P0 = torch.where(q0 < 0, 1.5 * P[:, :1] - 0.5 * P[:, 1:2], zero)
            if pressure_end:                                                    # while fluid flows out the end keeps the pressure K h^2/2 - P, not the density
                h0 = torch.where(q0 < 0, torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / s["eK"][:, :1], min=1e-12)), h0)
            U[:, :1] = q0 / (hn if edge_cell else h0)
            hL = 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]
            U[:, -1:] = q[:, -1:] / hL
        dP = U[:, 1:] - U[:, :-1]
        dP.mul_(h).mul_(idx).mul_(n0).sub_(P, alpha=ige)
        dh = q[:, :-1] - q[:, 1:]
        dh.mul_(idx)
        smooth_into(h - s["hc"], Zb, dh)
        if shunt:
            dh.addcmul_(G, phi, value=-1.0)
        qm = q[:, 1:] + q[:, :-1]
        mF = torch.addcdiv(P, qm * qm, h, value=-0.25 * conv)                  # P - q^2/h
        dq = torch.zeros_like(q)
        d = dq[:, 1:-1]
        torch.sub(phi[:, 1:], phi[:, :-1], out=d)
        d.mul_(s["imf"]).mul_(H[:, 1:-1]).neg_()
        d.addcmul_(mF[:, 1:] - mF[:, :-1], idx)
        if not mir:
            phi0 = s["emK"][:, :1] * (h0 - H0)
            hz = hn if edge_cell else h0
            mF1 = torch.where(q0 > 0, P[:, :1] - conv * q0 * q0 / h[:, :1], mF[:, :1]) if upwind else mF[:, :1]
            dq[:, :1] = 2 * idx * ((mF1 + conv * q0 * q0 / hz - P0) - hz / s["mf"][:, :1] * (phi[:, :1] - phi0))
            if drift:
                dq.add_(torch.cat([h0, H[:, 1:-1], hL], 1) * Jt / s["hf"], alpha=fr)
            h0k[0] = h0
        dq.sub_(q, alpha=fr)
        smooth_into(q, Zq, dq)
        if lang is not None:
            HH = torch.cat([h[:, :1], H[:, 1:-1], h[:, -1:]], 1)
            dq.addcmul_(lang[0], torch.sqrt(HH / s["mf"]))
            dP.addcmul_(lang[1], torch.sqrt(h) * s["im4"])
            if shunt:
                dh.add_(lang[2])
            if not mir and lang[3] is not None:
                dq[:, :1] += 2 * idx * (h[:, :1] if edge_cell else h0) / s["mf"][:, :1] * lang[3]
        if mir:
            dq[:, 0] = 0.0
        dq[:, -1] = 0.0
        return dh, dq, dP

    if noisy:
        gen = torch.Generator()
        gen.manual_seed(int(seed))
        nb = common or B
        dxf = np.repeat(cl.dx, M + 1, 1)
        if not mir:
            dxf[:, 0] = cl.dx[:, 0] / 2
        aq = T(np.sqrt(2 * th / (tau * dxf * dt)))
        aP = T(np.sqrt(2 * th * NU0 * visc / (TEE ** 2 * cl.dx * dt)))
        aP = aP * T((np.abs(cl.xc) * LU > quiet_nm) if not mir else np.ones_like(cl.xc))             # quarter cell: no random stress within quiet_nm of x = 0 (plan, part A)
        aG = T(np.sqrt(2 * th * cl.G / (cl.dx * dt)))
        aS = T(np.sqrt(2 * th * Zs / dt)) if Zs.max() > 0 else None
        rnd = lambda m: torch.randn((nb, m), dtype=dtype, generator=gen).repeat(B // nb, 1)
        FM = {}
        if filter_nm:
            if len(set(map(tuple, np.asarray(cl.dx)))) > 1:
                raise ValueError("filter_nm needs the same lengths in all rows")
            for m in (M + 1, M):
                x = (np.arange(m) + (0.0 if m == M + 1 else 0.5)) * float(cl.dx[0, 0]) * LU
                Lx = M * float(cl.dx[0, 0]) * LU
                g = sum(np.exp(-0.5 * ((x[:, None] - y) / filter_nm) ** 2) for y in (x[None], -x[None], 2 * Lx - x[None]))      # mirror images at both ends
                FM[m] = T(g / g.sum(0, keepdims=True))
        raw = rnd
        rnd = lambda m: raw(m) @ FM[m] if m in FM else raw(m)
    k0 = -int(round(t_pre / dt))
    s0 = state(0.0)
    h, q, P = s0["hc"].clone(), Jt.repeat(1, M + 1), torch.zeros((B, M), dtype=dtype)
    # read windows: npp steps that end next to the read end
    win = [(i, j, int(round((s * SLOT + r) / dt))) for i, s in enumerate(read_slots) for j, r in enumerate(reads)]
    kend = max(w[2] for w in win) + 1
    if stop_after is not None:
        kend = max(kend, int(round(stop_after / dt)))
    nR = len(reads)
    Z = np.zeros((B, len(read_slots), nR, 2), complex)
    Zt = np.zeros_like(Z)
    j2 = min(1, nR - 1)
    har = np.zeros((B, len(read_slots), 3, 3), complex)                        # density at the middle, left end, right end: steady part, 1 THz, 2 THz over the read period j2
    umax, hmin = torch.zeros(B, dtype=dtype), torch.full((B,), 9.0, dtype=dtype)
    nav = max(1, int(round(avg_fs * 1e-3 / F0 / dt))) if avg_fs else 0                            # steps in one average (the unit of time is F0 ps)
    uac, uavg, nac = torch.zeros((B, M), dtype=dtype), torch.zeros(B, dtype=dtype), 0
    uwhere, uslot = torch.zeros(B, dtype=torch.long), np.zeros((B, nslot))
    dead = np.full(B, np.nan)
    tr = []
    mid = M // 2
    carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0
    s1 = state(k0 * dt)
    for k in range(k0, kend + 1):
        t = k * dt
        s0, sh_, s1 = s1, state(t + 0.5 * dt), state(t + dt)
        c0, ch, c1 = carrier(t), carrier(t + 0.5 * dt), carrier(t + dt)
        if noisy:
            lang = (aq * rnd(M + 1), aP * rnd(M), aG * rnd(M) if shunt else None, aS * rnd(1) if aS is not None else None)
        hit = [w for w in win if w[2] - npp <= k < w[2]]
        if hit:
            yr = (1.5 * h[:, -1] - 0.5 * h[:, -2]) - s0["he"][:, 1] - s0["we"][:, 1] * c0
            yl = (1.5 * h[:, 0] - 0.5 * h[:, 1]) - s0["he"][:, 0] - s0["we"][:, 0] * c0 if mir else 0 * yr
            y = np.stack([yl.numpy(), yr.numpy()], 1)
            pr = ((1.5 * P[:, -1] - 0.5 * P[:, -2]) / (s0["emK"][:, 1] * s0["mf"][:, -1])).numpy()
            pl = ((1.5 * P[:, 0] - 0.5 * P[:, 1]) / (s0["emK"][:, 0] * s0["mf"][:, 0])).numpy() if mir else 0 * pr
            yt = y - np.stack([pl, pr], 1)
            e = 2j / npp * complex(math.cos(W0 * (t + PHASE0)), -math.sin(W0 * (t + PHASE0)))
            for i, j, _ in hit:
                Z[:, i, j] += y * e
                Zt[:, i, j] += yt * e
                if j == j2:
                    pt = np.stack([(0.5 * (h[:, mid - 1] + h[:, mid]) if mir else h0k[0][:, 0] if h0k[0] is not None else h[:, 0]).numpy(), (1.5 * h[:, 0] - 0.5 * h[:, 1]).numpy(), (1.5 * h[:, -1] - 0.5 * h[:, -2]).numpy()], 1)
                    for n in range(3):
                        har[:, i, :, n] += pt * ((1.0 if n == 0 else 2j) / npp * np.exp(-1j * n * W0 * (t + PHASE0)))
        if nav:
            uac.add_(0.5 * (q[:, 1:] + q[:, :-1]) / h)
            nac += 1
            if nac == nav:
                uavg = torch.maximum(uavg, (uac / nav).abs().max(1).values)
                uac.zero_()
                nac = 0
        if k % every == 0:
            u = (0.5 * (q[:, 1:] + q[:, :-1]) / h).abs()
            m, i = u.max(1)
            hm = h.min(1).values
            bad = (~((m < 3.0) & (hm > 1e-3))).numpy()
            if bad.any():
                dead = np.where(bad & np.isnan(dead), t, dead)
                bt = torch.tensor(bad)[:, None]
                h, q, P = torch.where(bt, s0["hc"], h), torch.where(bt, Jt.expand(B, M + 1), q), torch.where(bt, torch.zeros_like(P), P)
                m = torch.where(bt[:, 0], torch.zeros_like(m), m)
            up = m > umax
            umax, uwhere = torch.where(up, m, umax), torch.where(up, i, uwhere)
            hmin = torch.minimum(hmin, torch.where(torch.tensor(bad), torch.ones_like(hm), hm))
            si = min(max(int(t // SLOT), 0), nslot - 1)
            uslot[:, si] = np.maximum(uslot[:, si], m.numpy())
        if trace is not None:
            trace(t, h, q, P, s0, c0)
        a1 = rates(h, q, P, s0, c0)
        a2 = rates(torch.add(h, a1[0], alpha=dt / 2), torch.add(q, a1[1], alpha=dt / 2), torch.add(P, a1[2], alpha=dt / 2), sh_, ch)
        a3 = rates(torch.add(h, a2[0], alpha=dt / 2), torch.add(q, a2[1], alpha=dt / 2), torch.add(P, a2[2], alpha=dt / 2), sh_, ch)
        a4 = rates(torch.add(h, a3[0], alpha=dt), torch.add(q, a3[1], alpha=dt), torch.add(P, a3[2], alpha=dt), s1, c1)
        for v, i in ((h, 0), (q, 1), (P, 2)):
            v.add_(a1[i].add_(a2[i], alpha=2).add_(a3[i], alpha=2).add_(a4[i]), alpha=dt / 6)
        if log and k and k % log == 0:
            print("      step %d of %d, %.0f s" % (k, kend, time.time() - tic), flush=True)
    bad = np.isfinite(dead)
    out = lambda z: np.where(bad[:, None, None], np.nan, 0.5 * (z[..., 1] - z[..., 0]) if mir else z[..., 1])
    return dict(Z=out(Z), Zt=out(Zt), Zend=Z, har=har, umax=umax.numpy(), umax_x_nm=cl.xc[np.arange(B), uwhere.numpy()] * LU, uslot=uslot, uavg=uavg.numpy(), hmin=hmin.numpy(), dead=dead, npp=npp, dt=dt, seconds=time.time() - tic, state=(h, q, P))


def pair(rows, **kw):
    """rows without a level: runs every row with bit 0 and bit 1 (levels given as (bit 0, bit 1) under Si, SoL, SoR); returns the result and the wave for unequal bits"""
    full = []
    for r in rows:
        for b in (0, 1):
            x = dict(r)
            for k in ("Si", "SoL", "SoR", "So"):
                if k in r and isinstance(r[k], (tuple, list)):
                    x[k] = r[k][b]
            full.append(x)
    o = run(full, **kw)
    z = o["Z"][:, -1]
    o["z0"], o["z1"] = z[0::2], z[1::2]
    o["D"] = np.abs(o["z1"] - o["z0"])
    o["u"] = np.maximum(o["umax"][0::2], o["umax"][1::2])
    return o


