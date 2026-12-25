# -*- coding: utf-8 -*-
"""Constants, closed form of the stiffness, gate windows and the two laws of motion.  Checker of round 2 ("gaincheck"), 24 December 2026.
Taken over from my model.py of round 1 (..\\..\\model\\gaincheck\\model.py); law G written by me from PLAN2.md, section 1.1 (nothing from lane D's code, nothing from dtime.py).

Law M:  h_t + q_x = S ,   q_t + (q^2/h - P)_x + (h/m) phi_x = - (q - h J/h_s)/tau ,                   phi = m K (h - h_s) - V
Law G:  h_t + (h u)_x = S ,  p_t + B_x - (m/h) P_x = - (p - p_s)/tau ,                                 B = v^2 sqrt(h) G - m v^2 + E (h - h_s) - V ,  E = m K - v^2/(2 m)
        both:  tau_ee P_t + P = nu0 h u_x
        X = p/(v sqrt h) = b G(b),  G = (1-b^2)^(-1/4)   =>   G^2 = (X^2 + sqrt(X^4 + 4))/2 ,  b = X/G ,  1 - b^2 = G^-4      (no root of the sign needed, smooth at p = 0)
My own algebra of the waves on a flow (used at the ends of the sheet and in the test of the uniform channel):
        with a = u/(2 - b^2) (law M: u),  1/M = 2 G^-5/(2 - b^2),  c2 = (1/M) [ v^2 G^-3/(2 - b^2) + sqrt(h) E ] (law M: K h),  n = (nu0/tau_ee) m/(sqrt(h) M) (law M: nu0/tau_ee)
        the three speeds solve   l [ (l - a)^2 - c2 - n ] + n u = 0 ;   the wave with speed l carries  dh : dq : dP = 1 : l : -(nu0/tau_ee) (l - u)/l"""
import math

import numpy as np

F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
VF_ = 0.42896                                           # Fermi velocity in model units (plan2_values.json)
T0, W0 = 1 / F0, 2 * math.pi * F0
LU, ZU = 576.62, 169.75
WID = 10.0 / LU / (2 * math.atanh(0.8))                 # tanh scale of an edge that is 10 nm wide from 10 to 90 %
SLOT, EDGE = 58.58, 4.0
E, EPS0, EPSZ, HBAR, VF, KB = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6, 1.380649e-23
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)                           # speed unit, m/s
V0 = ZU * 1e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)    # volt per unit of potential
MAIN, PART5 = (136.056, 85.290, 136.056), (109.967, 68.936, 109.967)


def g_of(d):
    return 9.343570619760712 * d / 10.0


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


S0 = float(s_of(9.343570619760712))


def stiff(hs, g1):
    """K at the rest density hs for a stretch with g = g1 at density 1"""
    return (s_of(g1 * np.sqrt(hs)) / S0) ** 2 / hs


def stack(st):
    """st = (top gate, S gate, extra depth of the next metal under the gap), nm -> g over S, g over the gap, top gate's share over S and over the gap"""
    dt, ds, db = st
    eff = lambda a, b: 1 / (1 / a + 1 / b)
    return g_of(eff(dt, ds)), g_of(eff(dt, ds + db)), (1 / dt) / (1 / dt + 1 / ds), (1 / dt) / (1 / dt + 1 / (ds + db))


def step(x, w=WID):
    return 0.5 * (1 + np.tanh(x / w))


def window(t):
    """clock window of slot 0: on for 0.8 of the slot, raised-cosine edges of 4 units"""
    end = 0.8 * SLOT
    if t <= 0 or t >= end:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))


def gate(e, x, b0, b1):
    """window W_e(x) of an electrode; mirrored cell -L..L, or the right half of it (x >= 0); quarter cell: S1 = Si, S2 = So"""
    if e in ("Si", "S1"):
        return step(x + b0) - step(x - b0)
    if e in ("SoR", "S2"):
        return step(x - b1)
    if e == "SoL":
        return step(-x - b1)
    if e == "So":
        return step(x - b1) + step(-x - b1)
    if e == "T":
        return np.ones_like(x)
    if e == "TR":
        return step(x)
    if e == "TL":
        return step(-x)
    raise KeyError(e)


def gap_share(x, b0, b1, kw=10.0):
    """f(x): 1 over the gap, 0 over the S stretches, tanh edges kw nm wide (10 to 90 %)"""
    w = kw / LU / (2 * math.atanh(0.8))
    return step(np.abs(x) - b0, w) - step(np.abs(x) - b1, w)


def coefficients(row, x, side):
    """rest density, m, m K and the potentials per unit amplitude at the points x (units of LU); side: 0 over an S stretch, 1 over the gap (decides at the steps themselves, only for kw = 0).
    row: stack, len (Si, gap, So; nm), lev {gate: shift}, form 'V' | 'P', kw = width (nm, 10 to 90 %) of the step of K (0: sharp; absent: 10)"""
    b0, b1 = row["len"][0] / LU, (row["len"][0] + row["len"][1]) / LU
    gS, gG, tS, tG = stack(row["stack"])
    hs = np.ones_like(x)
    for e, a in row.get("lev", {}).items():
        hs = hs + a * gate(e, x, b0, b1)
    m = np.sqrt(hs)
    kw = row.get("kw", 10.0)
    f = gap_share(x, b0, b1, kw) if kw > 0 else side.astype(float)
    KS, KG = stiff(hs, gS), stiff(hs, gG)
    K = KS + (KG - KS) * f
    if row.get("Kflat"):                                 # test only: a uniform stiffness given as a number
        K = np.full_like(hs, float(row["Kflat"]))
    r = 1 + (tG / tS - 1) * f
    K1 = float(stiff(1.0, gS))
    pots = {}
    for e in row.get("gates", ()):
        w = gate(e, x, b0, b1)
        pots[e] = w * m * K if row.get("form", "V") == "P" else w * K1 * (r if e[0] == "T" else 1.0)
    return hs, m, K, pots


# ------------------------------------------------------------------ law G
def lawG(h, p):
    """u, kinetic + pressure part of B (= v^2 sqrt(h) G), G, sqrt(h)"""
    r = np.sqrt(h)
    X2 = (p / (VF_ * r)) ** 2
    G = np.sqrt(0.5 * (X2 + np.sqrt(X2 * X2 + 4.0)))
    return p / (r * G), VF_ ** 2 * r * G, G, r


def p_of(h, u):
    """momentum per carrier of a flow u: sqrt(h) u (1 - b^2)^(-1/4)"""
    return np.sqrt(h) * u * (1 - (u / VF_) ** 2) ** -0.25


def wave_numbers(law, h, u, m, K, nup):
    """a, c2, n of the speeds' equation  l [(l - a)^2 - c2 - n] + n u = 0  at the state (h, u)"""
    if law == "M":
        return u, K * h, nup + 0.0 * h
    b2 = (u / VF_) ** 2
    G = (1 - b2) ** -0.25
    r = np.sqrt(h)
    E_ = m * K - VF_ ** 2 / (2 * m)
    iM = 2 * G ** -5 / (2 - b2)
    return u / (2 - b2), iM * (VF_ ** 2 * G ** -3 / (2 - b2) + r * E_), nup * m / r * iM


def channel_rate(law, L, h, J, m, K):
    """uniform channel without friction and viscosity, density kept at x = 0, current kept at x = L: (growth rate per time unit, circular frequency) of the quarter wave.
    waves with the speeds c+ > 0 > c-;  exp(i w T) = c-/c+ with T = L (1/c+ + 1/|c-|)   =>   rate = ln(c+/|c-|)/T,  w = pi/T"""
    a, c2, _ = wave_numbers(law, h, J / h, m, K, 0.0)
    cp, cm = a + math.sqrt(c2), math.sqrt(c2) - a
    T = L * (1 / cp + 1 / cm)
    return math.log(cp / cm) / T, math.pi / T


def channel_exact(law, L, h, J, m, K, tau=1e30, nu0=0.0, w_guess=None):
    """the same with friction and viscosity (linear waves on the uniform flow), complex frequency by Newton steps on the determinant.
    source: density kept, stress 0 (fluid enters);  drain: q' = 0.   Returns (rate, circular frequency)
    s h + q_x = 0;  law M: s q + (c2-u^2) h_x + 2 u q_x - P_x + (q - u h) fr = 0 with fr = 1/tau;  law G: linearised p equation;  tau_ee s P + P = nu0 h u'_x"""
    u = J / h
    s = complex(*channel_rate(law, L, h, J, m, K)) if w_guess is None else w_guess

    def matrix(s):
        # y = (dh, dq, dP):  A0 y + A1 y_x = 0, exp(k x) solutions: det(A0 + k A1) = 0
        nh = nu0 / (1 + s * TEE)
        # du = (dq - u dh)/h ;  dP = nh h du_x
        if law == "M":
            c2 = K * h
            A0 = np.array([[s, 0, 0], [-u / tau, s + 1 / tau, 0], [0, 0, 1]], complex)
            A1 = np.array([[0, 1, 0], [c2 - u * u, 2 * u, -1], [nh * u, -nh, 0]], complex)
        else:
            b2 = (u / VF_) ** 2
            G = (1 - b2) ** -0.25
            r = math.sqrt(h)
            Mb = G ** 5 * (1 - b2 / 2)                                       # dp = sqrt(h) M du + p/(2h) dh
            p = r * u * G
            E_ = m * K - VF_ ** 2 / (2 * m)
            Bu = VF_ * r * (u / VF_ / 2) * G ** 5                             # dB/du at fixed h :  v^2 sqrt(h) G'(b)/v
            Bh = VF_ ** 2 * G / (2 * r) + E_                                  # dB/dh at fixed u
            # dp = pu dq + ph dh   with du = (dq - u dh)/h
            pu, ph = r * Mb / h, p / (2 * h) - r * Mb * u / h
            bu, bh = Bu / h, Bh - Bu * u / h
            fr = s + 1 / tau                                                 # friction -(p - p_s)/tau with a fixed p_s
            A0 = np.array([[s, 0, 0], [fr * ph, fr * pu, 0], [0, 0, 1]], complex)
            A1 = np.array([[0, 1, 0], [bh, bu, -m / h], [nh * u, -nh, 0]], complex)
        return A0, A1

    def det(s):
        A0, A1 = matrix(s)
        if nu0 == 0:
            A0, A1 = A0[:2, :2], A1[:2, :2]
        # (A0 + k A1) v = 0  ->  k from the eigenvalues of -A1^-1 A0
        k, v = np.linalg.eig(-np.linalg.solve(A1, A0))
        n = len(k)
        rowsM = [v[0]]                                                       # density at x = 0
        if n == 3:
            rowsM.append(v[2])                                               # stress at x = 0 (fluid enters)
        rowsM.append(v[1] * np.exp(k * L))                                   # current at x = L
        M = np.array(rowsM)
        return np.linalg.det(M / np.abs(M).max(1, keepdims=True)) / np.linalg.det(v)
    for _ in range(60):
        d = 1e-6 * (1 + 1j)
        f0, f1 = det(s), det(s + d)
        ds = -f0 / ((f1 - f0) / d)
        s = s + ds
        if abs(ds) < 1e-13:
            break
    return s.real, s.imag
