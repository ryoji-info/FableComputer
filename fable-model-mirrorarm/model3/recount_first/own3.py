# -*- coding: utf-8 -*-
"""own3.py - a program of my own for the arms A85 and A85S of round 3, law G only. Starting point: own2.py of round 2's recount
(..\\..\\model2\\recount_first), which was written from PLAN2.md and shares nothing with the driver. New here, from PLAN3.md:
  1.2  every row has its own width: contact g_c = 0.5279 W0/W, noise times sqrt(W0/W)
  1.3  a level lambda per slot: every S gate at its bit-0 value plus lambda times the step to bit 1
  1.4  arm A85S: the clock's profile on each half ends 70 nm before the end (10-nm edge); the read of an end is the mean of h - h_s over the last 60 nm
Grid: h and P at N cell centres, the momentum p at the N - 1 inner faces, both walls closed. Central differences, classical Runge-Kutta of 4th order.
A small damping of two-cell ripples (fourth difference, eps = 0.1), as in own2.py.

  h_t = - (h u)_x + S,   p_t = - B_x - p (1/tau + Gamma) + (m_s/h) P_x - max(S, 0) p/h,   tau_ee P_t + P = nu0 h u_x
  B = sqrt(h) v_F^2 (1 - b^2)^(-1/4) - m_s v_F^2 + E_s (h - h_s) - V,  S = - G_c B,  u = v_F b,  b = X sqrt(2/(X^2 + sqrt(X^4 + 4))),  X = p/(v_F sqrt(h))
  E_s = m_s K - v_F^2/(2 m_s),  Gamma = kappa G_c v_F^2/(2 m_s),  V = a(t) W(x) K_S(1) r_T(x)"""
import math
import time

import numpy as np

LU, F0, NU0, TEE, VF = 576.62, 0.247350, 0.01544, 0.3356, 0.42896
OM, T1 = 2 * math.pi * F0, 1 / F0
SLOT, TSET = 58.58, 150.0
ENDS = (38.864, 42.864, 46.864)
GREF = 9.343570619760712
GS, GG = GREF * 0.25, GREF / 3.0                               # d_eff = 1/(1/5 + 1/5) = 2.5 nm over an S stretch, 1/(1/5 + 1/10) = 10/3 nm over the gap
THETA1 = 8.3207e-6                                             # 353 K, 1 um wide
LENGTHS = (240.0, 60.0, 85.0)
LV0, LV1 = {"Si": -0.20, "So": 1.00}, {"Si": 1.00, "So": 0.20}


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


def stiff(hs, g):
    return (s_of(g * np.sqrt(hs)) / s_of(GREF)) ** 2 / hs


class Arm:
    def __init__(self, N, strip=0.0, slit=0.0, edge=10.0):
        self.b0, self.b1, self.l = LENGTHS[0], LENGTHS[0] + LENGTHS[1], float(sum(LENGTHS))
        self.N, self.dx_nm = N, 2 * self.l / N
        self.dx = self.dx_nm / LU
        self.xc, self.xf = -self.l + (np.arange(N) + 0.5) * self.dx_nm, -self.l + np.arange(1, N) * self.dx_nm
        self.E = edge / (2 * math.atanh(0.8))
        self.strip, self.slit = strip, slit

    def win(self, x):
        a, b = np.tanh((np.abs(x) - self.b0) / self.E), np.tanh((np.abs(x) - self.b1) / self.E)
        return 0.5 * (1 - a), 0.5 * (1 + b), 0.5 * (a - b)      # inner S gate, outer S gates, gap

    def K(self, hs, x):
        f = self.win(x)[2]
        return stiff(hs, GS) + (stiff(hs, GG) - stiff(hs, GS)) * f

    def contact(self, gc, lc, x):
        return gc * 0.5 * (np.tanh((x + lc / 2) / self.E) - np.tanh((x - lc / 2) / self.E)) / (lc / LU)

    def drive(self, x):
        """V/a(t): TL with -1, TR with +1, form V; with a strip each half of the clock gate ends strip + slit before the arm's end"""
        w = np.tanh(x / self.E)
        if self.strip:
            xe = self.l - self.strip - self.slit
            w = w - 0.5 * (1 + np.tanh((x - xe) / self.E)) + 0.5 * (1 - np.tanh((x + xe) / self.E))
        return w * stiff(1.0, GS) * (1 + (4.0 / 3.0 - 1) * self.win(x)[2])

    def strip_weights(self, width):
        """share of every cell that lies in the last `width` nm of the right end, over the width (sum 1)"""
        lo, hi = self.xc - self.dx_nm / 2, self.xc + self.dx_nm / 2
        return np.clip(np.minimum(hi, self.l) - np.maximum(lo, self.l - width), 0, None) / width


def window(tl, nslots):
    ph = tl % SLOT
    on = 0.8 * SLOT
    if tl < 0 or tl >= nslots * SLOT or ph >= on:
        return 0.0
    if ph < 4:
        return 0.5 * (1 - math.cos(math.pi * ph / 4))
    if ph > on - 4:
        return 0.5 * (1 - math.cos(math.pi * (on - ph) / 4))
    return 1.0


def run(rows, N=214, npp=400, strip=0.0, slit=0.0, read_width=None, seed=1, hold=8, dec=4, sigma=15.0, eps=0.1, warm=30.0, own_ref=True):
    """rows: dicts with clock, tau, gc, lam (level per slot), noise (scale, 0 = none), W (um), kappa. All rows have the same number of slots.
    Returns Z[row, read end, slot] (wall read for strip = 0, mean over the strip else), also the wall read, speeds, densities."""
    a = Arm(N, strip, slit)
    B, nslots = len(rows), len(rows[0]["lam"])
    dx, dt = a.dx, T1 / (2 * npp)
    col = lambda k: np.array([float(r[k]) for r in rows])[:, None]
    amp, itau, kap, W, ns = col("clock"), 1 / col("tau"), col("kappa"), col("W"), col("noise")
    lam = np.array([r["lam"] for r in rows], float)
    lc = rows[0].get("lc", 160.0)
    Gc = np.array([a.contact(r["gc"], lc, a.xc) for r in rows])
    Gcf = np.array([a.contact(r["gc"], lc, a.xf) for r in rows])
    Dc = amp * a.drive(a.xc)
    wic, woc, _ = a.win(a.xc)
    wif, wof, _ = a.win(a.xf)
    cache = {}

    def level(t):
        tl = t - TSET
        k = int(min(max(math.floor((tl - 51.0) / SLOT), 0), nslots - 2))
        x = min(max((tl - k * SLOT - 51.0) / 6.0, 0.0), 1.0)
        return (k + 1, 0.0) if x >= 1.0 else (k, 0.5 * (1 - math.cos(math.pi * x)))

    def prof(t):
        key = level(t)
        if key not in cache:
            if len(cache) > 6:
                cache.clear()
            k, w = key
            l = lam[:, k] if w == 0 else lam[:, k] + w * (lam[:, k + 1] - lam[:, k])
            si, so = LV0["Si"] + l * (LV1["Si"] - LV0["Si"]), LV0["So"] + l * (LV1["So"] - LV0["So"])
            hc, hf = 1 + np.outer(si, wic) + np.outer(so, woc), 1 + np.outer(si, wif) + np.outer(so, wof)
            mc, mf = np.sqrt(hc), np.sqrt(hf)
            K = a.K(hc, a.xc)
            cache[key] = dict(hc=hc, mc=mc, mK=mc * K, mf=mf, Es=mc * K - VF ** 2 / (2 * mc), m0=mc * VF ** 2, fr=itau + kap * Gcf * VF ** 2 / (2 * mf))
        return cache[key]

    ext = int(math.ceil(4 * sigma / a.dx_nm))

    def smoother(x):
        raw = -a.l + (np.arange(-ext, N + ext) + 0.5) * a.dx_nm
        w = np.exp(-0.5 * ((x[:, None] - raw[None]) / sigma) ** 2)
        return (w / (w.sum(1, keepdims=True))).T
    Mc, Mf = smoother(a.xc), smoother(a.xf)
    rng = np.random.default_rng(seed)
    noisy = bool((ns > 0).any())
    c0 = np.sqrt(2 * THETA1 / W / (dx * hold * dt)) * ns                       # the width stands here: strength of the noise as 1/sqrt(W)
    xF, xP, xI = np.zeros((B, N - 1)), np.zeros((B, N)), np.zeros((B, N))
    u, q = np.zeros((B, N + 1)), np.zeros((B, N + 1))

    def damp(y, dy):
        f = eps / (16 * dx) * (y[:, 3:] - 3 * y[:, 2:-1] + 3 * y[:, 1:-2] - y[:, :-3])
        dy[:, 1:-2] -= f
        dy[:, 2:-1] += f

    def rhs(t, h, m, P):
        p = prof(t)
        V = window(t - TSET, nslots) * math.sin(OM * t) * Dc
        hf = 0.5 * (h[:, 1:] + h[:, :-1])
        X = m / (VF * np.sqrt(hf))
        X2 = X * X
        uf = VF * X * np.sqrt(2 / (X2 + np.sqrt(X2 * X2 + 4)))
        u[:, 1:-1], q[:, 1:-1] = uf, hf * uf
        b = (u[:, 1:] + u[:, :-1]) / (2 * VF)
        Be = np.sqrt(h) * VF ** 2 / np.sqrt(np.sqrt(1 - b * b)) - p["m0"] + p["Es"] * (h - p["hc"]) - V
        S = -Gc * Be
        r = p["mf"] / hf
        dm = -(Be[:, 1:] - Be[:, :-1]) / dx + r * (P[:, 1:] - P[:, :-1]) / dx - m * p["fr"] + r * xF - np.maximum(0.5 * (S[:, 1:] + S[:, :-1]), 0) * m / hf
        dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE + xP
        dh = -(q[:, 1:] - q[:, :-1]) / dx + S + xI
        if eps:
            damp(h - p["hc"], dh)
            damp(m, dm)
        return dh, dm, dP

    h, m, P = prof(TSET - 1)["hc"].copy(), np.zeros((B, N - 1)), np.zeros((B, N))
    n0 = int((TSET - (warm if noisy else 1.0)) / dt)
    n1 = int(math.ceil((TSET + (nslots - 1) * SLOT + ENDS[-1]) / dt)) + 1
    tr = np.array([[TSET + j * SLOT + e for j in range(nslots)] for e in ENDS])
    ws = a.strip_weights(read_width or strip) if strip else None
    S1, S0 = np.zeros((4,) + tr.shape + (B,), complex), np.zeros((4,) + tr.shape + (B,))
    C1, C0 = np.zeros(tr.shape, complex), np.zeros(tr.shape)                   # the clock's own shape window x sin over the read period
    E1, cnt = np.zeros(tr.shape, complex), np.zeros(tr.shape, int)
    umax, hmin = np.zeros(B), np.full(B, 9.0)
    t0 = time.time()
    for i in range(n0, n1):
        t = i * dt
        if noisy and i % hold == 0:
            p = prof(t)
            hf = 0.5 * (h[:, 1:] + h[:, :-1])
            g = rng.standard_normal((3, B, N + 2 * ext))
            xF = c0 * (g[0] @ Mf) * np.sqrt(p["fr"] * hf / p["mf"])
            xP = c0 * (g[1] @ Mc) * np.sqrt(NU0 * h / p["mc"]) / TEE
            xI = c0 * (g[2] @ Mc) * np.sqrt(Gc)
        if i % dec == 0:
            hit = np.argwhere((t >= tr - T1 - 1e-9) & (t < tr - 1e-9))
            if len(hit):
                p = prof(t)
                c = window(t - TSET, nslots) * math.sin(OM * t)
                Vw = p["mK"] * (h - p["hc"]) - c * Dc - P * p["mc"] / p["hc"]
                d = h - p["hc"]
                y = [(9 * Vw[:, -1] - Vw[:, -2]) / 8, (9 * Vw[:, 0] - Vw[:, 1]) / 8]
                y += [d @ ws, d[:, ::-1] @ ws] if strip else [0 * y[0], 0 * y[0]]
                e = complex(math.cos(OM * t), -math.sin(OM * t))
                for j, k in hit:
                    for z in range(4):
                        S1[z, j, k] += e * y[z]
                        S0[z, j, k] += y[z]
                    C1[j, k] += e * c
                    C0[j, k] += c
                    E1[j, k] += e
                    cnt[j, k] += 1
        if i % dec == 0:
            hf = 0.5 * (h[:, 1:] + h[:, :-1])
            X2 = m * m / (VF ** 2 * hf)
            umax = np.maximum(umax, VF * np.sqrt((2 * X2 / (X2 + np.sqrt(X2 * X2 + 4))).max(1)))
            hmin = np.minimum(hmin, h.min(1))
            if not np.isfinite(umax).all():
                raise SystemExit("numbers broke down at t = %.2f" % t)
        a1 = rhs(t, h, m, P)
        a2 = rhs(t + dt / 2, h + dt / 2 * a1[0], m + dt / 2 * a1[1], P + dt / 2 * a1[2])
        a3 = rhs(t + dt / 2, h + dt / 2 * a2[0], m + dt / 2 * a2[1], P + dt / 2 * a2[2])
        a4 = rhs(t + dt, h + dt * a3[0], m + dt * a3[1], P + dt * a3[2])
        h = h + dt / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
        m = m + dt / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        P = P + dt / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
    n = cnt[None, ..., None]
    Z = np.moveaxis(2j * (S1 - S0 / n * E1[None, ..., None]) / n, 3, 1)          # what (right wall, left wall, right strip, left strip), row, end, slot
    clk = 2j * (C1 - C0 / cnt * E1) / cnt                                        # end, slot: phasor of the clock's shape
    s = 1j * OM
    nh = NU0 / (1 + s * TEE)
    hw = 1 + LV0["So"] + lam * (LV1["So"] - LV0["So"])                           # row, slot: rest density at the walls
    mw, Kw = np.sqrt(hw), stiff(hw, GS)
    den = (mw * Kw + mw / hw * nh * s)[:, None]
    aw = 0 if strip else (amp * stiff(1.0, GS) / (mw * Kw))[:, None] * clk[None]    # swing of h_ref at the right wall (minus that at the left one)
    corr = (mw / hw * nh * s)[:, None] * aw
    wall = ((Z[0] - corr) / den - (Z[1] + corr) / den) / 2
    out = (Z[2] - Z[3]) / 2 if strip else wall
    return dict(Z=out, wall=wall, umax=umax, hmin=hmin, seconds=time.time() - t0, dx_nm=a.dx_nm)
