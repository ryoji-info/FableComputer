# -*- coding: utf-8 -*-
"""own2.py - a program of my own for the mirrored arm of round 2, both laws of motion, written from PLAN2.md sections 1.1 to 1.5.
Place to start from: round 1's recount (..\\..\\model\\recount_first\\own_cell.py, own_noise.py), which knows law M only. Nothing is imported
from the driver (..\\first) or from Part VI's package.

Grid: h and P at N cell centres, the momentum variable (q under law M, p under law G) at the N - 1 inner faces, both walls closed (u = 0).
Central differences, classical Runge-Kutta of 4th order in time. Under law M these central differences grow a ripple of two cells while the clock
runs (found with own2_diag.py; the first version of this file is own2_version1.py;
own2_version2.py had the damping but forgot to add the random stress xP to P_t, found with local_noise.py). So h - h_s and the momentum get a damping
- eps/(16 dx) x their fourth difference: it kills two-cell ripples at the rate eps/dx and falls with the third power of the cell for a given wave.

  law M   h_t = - q_x + S,        q_t = - (q^2/h - P)_x - (h/m_s) phi_x - q (1/tau + Gamma) + u min(S, 0)
          phi = m_s K (h - h_s) - V,                                       S = - G_c phi
  law G   h_t = - (h u)_x + S,    p_t = - B_x - p (1/tau + Gamma) + (m_s/h) P_x - max(S, 0) p/h
          B = sqrt(h) v_F^2 (1 - b^2)^(-1/4) - m_s v_F^2 + E_s (h - h_s) - V,   S = - G_c B
          u = v_F b,  b = X sqrt(2/(X^2 + sqrt(X^4 + 4))),  X = p/(v_F sqrt(h)),  E_s = m_s K - v_F^2/(2 m_s)
  both    tau_ee P_t + P = nu0 h u_x,   Gamma = kappa G_c v_F^2/(2 m_s),   V = a(t) W(x) K_S(1) r_T(x)

Noise (1.4): white in x and t, smoothed along x with a Gaussian of 15 nm (weights with sum 1; raw numbers 60 nm beyond each end), held over
`hold` steps:  q_t: sqrt(2 th (1/tau + Gamma) h/m_s),  p_t: (m_s/h) times that,  P_t: sqrt(2 th nu0 h/m_s)/tau_ee,  h_t: sqrt(2 th G_c);
th = theta(1 um)/0.686 * scale^2.
Read (1.5): V_w = m K (h - h_s) - V - (m/h_s) P at the wall, y = [V_w - (m/h_s) nu^ s a]/(m K + (m/h_s) nu^ s); output (y_R - y_L)/2."""
import math
import time

import numpy as np

LU, F0, NU0, TEE, VF = 576.62, 0.247350, 0.01544, 0.3356, 0.42896
W0, T1 = 2 * math.pi * F0, 1 / F0
SLOT, TSET = 58.58, 150.0
ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)
GREF, GS, GG = 9.343570619760712, 9.343570619760712 * 0.25, 9.343570619760712 / 3.0          # d_eff = 2.5 nm over an S stretch, 10/3 nm over the gap (5/5/5)
THETA1 = 8.3207e-6                                                                            # W = 1 um, 353 K (PLAN2, noise_rest.py)


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


def stiff(hs, g):
    return (s_of(g * np.sqrt(hs)) / s_of(GREF)) ** 2 / hs


class Arm:
    def __init__(self, lengths, N, edge=10.0):
        self.b0, self.b1, self.l = lengths[0], lengths[0] + lengths[1], float(sum(lengths))
        self.N, self.dx_nm = N, 2 * self.l / N
        self.dx = self.dx_nm / LU
        self.xc, self.xf = -self.l + (np.arange(N) + 0.5) * self.dx_nm, -self.l + np.arange(1, N) * self.dx_nm
        self.E = edge / (2 * math.atanh(0.8))

    def win(self, x):
        a, b = np.tanh((np.abs(x) - self.b0) / self.E), np.tanh((np.abs(x) - self.b1) / self.E)
        return 0.5 * (1 - a), 0.5 * (1 + b), 0.5 * (a - b)                                    # inner S gate, outer S gates, gap

    def hs(self, si, so, x):
        wi, wo, _ = self.win(x)
        return 1 + np.multiply.outer(si, wi) + np.multiply.outer(so, wo)

    def K(self, hs, x):
        f = self.win(x)[2]
        return stiff(hs, GS) + (stiff(hs, GG) - stiff(hs, GS)) * f

    def contact(self, gc, lc, x):
        if gc == 0:
            return np.zeros_like(x)
        return gc * 0.5 * (np.tanh((x + lc / 2) / self.E) - np.tanh((x - lc / 2) / self.E)) / (lc / LU)

    def drive(self, x):                                                                       # V/a(t): TL -, TR +
        return np.tanh(x / self.E) * stiff(1.0, GS) * (1 + (4.0 / 3.0 - 1) * self.win(x)[2])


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


def run(lengths, lv0, lv1, gc, lc, tau, law, kappa, rows, bits, N, npp=400, nslots=17, seed=1, carry=True, hold=8, dec=4, edge=10.0, sigma=15.0, eps=0.1, probe=None):
    """rows: list of (arm index 0/1, clock, noise scale); bits: two lists. Returns the phasors of the output (row, read end, slot), speeds, densities."""
    a = Arm(lengths, N, edge)
    dx, B, dt = a.dx, len(rows), T1 / (2 * npp)
    pick = np.array([r[0] for r in rows])
    amp = np.array([r[1] for r in rows], float)[:, None]
    ns = np.array([r[2] for r in rows], float)[:, None]
    lv = np.array([[lv0["Si"], lv0["SoL"]], [lv1["Si"], lv1["SoL"]]], float)                   # bit, gate (SoL = SoR in all arms)
    seq = np.stack([lv[np.array(b[:nslots])] for b in bits])                                   # arm, slot, gate
    Gc, Gcf = a.contact(gc, lc, a.xc), a.contact(gc, lc, a.xf)
    Dc = amp * a.drive(a.xc)
    cache = {}

    def level(t):
        tl = t - TSET
        k = int(min(max(math.floor((tl - 51.0) / SLOT), 0), nslots - 2))
        x = min(max((tl - k * SLOT - 51.0) / 6.0, 0.0), 1.0)
        w = 0.5 * (1 - math.cos(math.pi * x))
        return (k + 1, 0.0) if x >= 1.0 else (k, w)

    def prof(t):
        key = level(t)
        if key not in cache:
            if len(cache) > 6:
                cache.clear()
            k, w = key
            s = seq[:, k] if w == 0 else seq[:, k] + w * (seq[:, k + 1] - seq[:, k])
            hc, hf = a.hs(s[:, 0], s[:, 1], a.xc), a.hs(s[:, 0], s[:, 1], a.xf)
            mc, mf = np.sqrt(hc), np.sqrt(hf)
            K = a.K(hc, a.xc)
            out = dict(hc=hc, mc=mc, mK=mc * K, mf=mf, Es=mc * K - VF ** 2 / (2 * mc), m0=mc * VF ** 2, fr=1 / tau + kappa * Gcf * VF ** 2 / (2 * mf))
            cache[key] = {k2: v[pick] for k2, v in out.items()}
        return cache[key]

    # smoothing of the noise
    ext = int(math.ceil(4 * sigma / a.dx_nm))
    def smoother(x):
        raw = -a.l + (np.arange(-ext, N + ext) + 0.5) * a.dx_nm
        w = np.exp(-0.5 * ((x[:, None] - raw[None]) / sigma) ** 2)
        return (w / (w.sum(1, keepdims=True))).T
    Mc, Mf = smoother(a.xc), smoother(a.xf)
    rng = np.random.default_rng(seed)
    noisy = np.nonzero(ns[:, 0] > 0)[0]
    th = THETA1 / 0.686
    c0 = math.sqrt(2 * th / (dx * hold * dt))
    xF, xP, xI = np.zeros((B, N - 1)), np.zeros((B, N)), np.zeros((B, N))

    u, q = np.zeros((B, N + 1)), np.zeros((B, N + 1))

    def damp(y, dy):                                                       # - eps/(16 dx) x fourth difference, in flux form (nothing passes the walls)
        f = eps / (16 * dx) * (y[:, 3:] - 3 * y[:, 2:-1] + 3 * y[:, 1:-2] - y[:, :-3])
        dy[:, 1:-2] -= f
        dy[:, 2:-1] += f

    def rhs(t, h, m, P):
        p = prof(t)
        c = window(t - TSET, nslots) * math.sin(W0 * t)
        V = c * Dc
        hf = 0.5 * (h[:, 1:] + h[:, :-1])
        if law == "M":
            uf = m / hf
            u[:, 1:-1], q[:, 1:-1] = uf, m
            phi = p["mK"] * (h - p["hc"]) - V
            S = -Gc * phi
            F = 0.25 * (q[:, 1:] + q[:, :-1]) * (u[:, 1:] + u[:, :-1]) - P
            dm = -(F[:, 1:] - F[:, :-1]) / dx - hf / p["mf"] * (phi[:, 1:] - phi[:, :-1]) / dx - m * p["fr"] + xF
            if carry:
                dm += uf * np.minimum(0.5 * (S[:, 1:] + S[:, :-1]), 0)
        else:
            X = m / (VF * np.sqrt(hf))
            X2 = X * X
            uf = VF * X * np.sqrt(2 / (X2 + np.sqrt(X2 * X2 + 4)))
            u[:, 1:-1], q[:, 1:-1] = uf, hf * uf
            b = (u[:, 1:] + u[:, :-1]) / (2 * VF)
            Be = np.sqrt(h) * VF ** 2 / np.sqrt(np.sqrt(1 - b * b)) - p["m0"] + p["Es"] * (h - p["hc"]) - V
            S = -Gc * Be
            r = p["mf"] / hf
            dm = -(Be[:, 1:] - Be[:, :-1]) / dx + r * (P[:, 1:] - P[:, :-1]) / dx - m * p["fr"] + r * xF
            if carry:
                dm -= np.maximum(0.5 * (S[:, 1:] + S[:, :-1]), 0) * m / hf
            else:
                dm -= 0.5 * (S[:, 1:] + S[:, :-1]) * m / hf
        dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE + xP
        dh = -(q[:, 1:] - q[:, :-1]) / dx + S + xI
        if eps:
            damp(h - p["hc"], dh)
            damp(m, dm)
        return dh, dm, dP

    def speed(h, m):
        hf = 0.5 * (h[:, 1:] + h[:, :-1])
        if law == "M":
            return np.abs(m / hf).max(1)
        X2 = m * m / (VF ** 2 * hf)
        return VF * np.sqrt((2 * X2 / (X2 + np.sqrt(X2 * X2 + 4))).max(1))

    h, m, P = prof(TSET - 1)["hc"].copy(), np.zeros((B, N - 1)), np.zeros((B, N))
    n0 = int((TSET - (1.0 if len(noisy) == 0 else 30.0)) / dt)                                   # rest before slot 0: with noise start 30 units (7 ps) earlier
    n1 = int(math.ceil((TSET + (nslots - 1) * SLOT + ENDS[-1]) / dt)) + 1
    tr = np.array([[TSET + j * SLOT + e for j in range(nslots)] for e in ENDS])
    S1, S0 = np.zeros((2,) + tr.shape + (B,), complex), np.zeros((2,) + tr.shape + (B,))
    E1, cnt = np.zeros(tr.shape, complex), np.zeros(tr.shape, int)
    umax, hmin = np.zeros(B), np.full(B, 9.0)
    t0 = time.time()
    for i in range(n0, n1):
        t = i * dt
        if len(noisy) and i % hold == 0:
            p = prof(t)
            hf = 0.5 * (h[:, 1:] + h[:, :-1])
            g = rng.standard_normal((3, len(noisy), N + 2 * ext))
            k = noisy
            xF[k] = c0 * ns[k] * (g[0] @ Mf) * np.sqrt(p["fr"][k] * hf[k] / p["mf"][k])
            xP[k] = c0 * ns[k] * (g[1] @ Mc) * np.sqrt(NU0 * h[k] / p["mc"][k]) / TEE
            xI[k] = c0 * ns[k] * (g[2] @ Mc) * np.sqrt(Gc)
        if i % dec == 0:
            hit = np.argwhere((t >= tr - T1 - 1e-9) & (t < tr - 1e-9))
            if len(hit):
                p = prof(t)
                Vw = p["mK"] * (h - p["hc"]) - window(t - TSET, nslots) * math.sin(W0 * t) * Dc - P * p["mc"] / p["hc"]
                yR, yL = (9 * Vw[:, -1] - Vw[:, -2]) / 8, (9 * Vw[:, 0] - Vw[:, 1]) / 8
                e = complex(math.cos(W0 * t), -math.sin(W0 * t))
                for j, k in hit:
                    S1[0, j, k] += e * yR
                    S1[1, j, k] += e * yL
                    S0[0, j, k] += yR
                    S0[1, j, k] += yL
                    E1[j, k] += e
                    cnt[j, k] += 1
            umax = np.maximum(umax, speed(h, m))
            if probe is not None:
                probe(t, h, m, P)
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
    Z = 2j * (S1 - S0 / cnt[None, ..., None] * E1[None, ..., None]) / cnt[None, ..., None]       # side, end, slot, row
    s = 1j * W0
    nh = NU0 / (1 + s * TEE)
    hw = 1 + seq[pick][:, :, 1]                                                                 # row, slot: rest density at the wall (outer S gate)
    mw = np.sqrt(hw)
    Kw = stiff(hw, GS)
    aw = amp * stiff(1.0, GS) / (mw * Kw)                                                       # swing of h_ref at the right wall while the clock is on
    on = np.array([1.0 if e < 0.8 * SLOT - 4 else 0.0 for e in ENDS])                           # the read period lies in the full clock (first two read ends only)
    Z = np.moveaxis(Z, 3, 1)                                                                    # side, row, end, slot
    den = (mw * Kw + mw / hw * nh * s)[:, None]
    corr = (mw / hw * nh * s * aw)[:, None] * on[None, :, None]
    yR, yL = (Z[0] - corr) / den, (Z[1] + corr) / den
    return dict(Z=(yR - yL) / 2, umax=umax, hmin=hmin, seconds=time.time() - t0, dx_nm=a.dx_nm)
