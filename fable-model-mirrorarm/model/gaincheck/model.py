# -*- coding: utf-8 -*-
"""Constants, closed form of the stiffness and gate windows, written from Part VI's Appendix A and Part VII's PLAN.md, sections 1 to 3.
(checker "gaincheck", 24 December 2026; nothing is imported from any other program)

Fields: density h (rest density 1), flow q, viscous stress P; u = q/h.
    h_t + q_x = 0 ,   q_t + (q^2/h - P)_x + (h/m) phi_x = - (q - h J/h_s)/tau ,   tau_ee P_t + P = nu0 h u_x ,   phi = m K (h - h_s) - V(x,t)
V(x,t) = m K x (swing of h_ref): the potential that the fast voltages put on the sheet.
    form V: V = a(t) K_S W_e(x) r(x), r = share of the gate in the capacitance of the point / the same over an S stretch   (K_S: m K over an S stretch at density 1)
    form P: V = a(t) W_e(x) m K(x)
"""
import math

import numpy as np

F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
T0, W0 = 1 / F0, 2 * math.pi * F0
LU, ZU, CEIL = 576.62, 169.75, 0.429
WID = 10.0 / LU / (2 * math.atanh(0.8))                 # tanh scale of an edge that is 10 nm wide from 10 to 90 %
SLOT, EDGE = 58.58, 4.0
E, EPS0, EPSZ, HBAR, VF, KB = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6, 1.380649e-23
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)                           # speed unit, m/s  (length unit / time unit; time unit = F0 ps)
MAIN, PART5 = (136.056, 85.290, 136.056), (109.967, 68.936, 109.967)


def g_of(d):
    return 2 * E * E * KF * d * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def s_of(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


S0 = float(s_of(g_of(10.0)))                            # Part I's cell: gates 20 nm above and below, effective distance 10 nm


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


def gate(e, x, b0, b1, tc=0.0):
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
    if e == "TC":
        return step(x + tc) - step(x - tc)
    if e == "TO":
        return 1 - step(x + tc) + step(x - tc)
    raise KeyError(e)


def coefficients(row, x, side):
    """rest density, m, m K and the potentials per unit amplitude at the points x (units of LU); side: 0 over an S stretch, 1 over the gap (decides at the steps themselves).
    row: stack, len (Si, gap, So; nm), lev {gate: shift}, form 'V' | 'P', kw = width (nm, 10 to 90 %) of the step of K (0 or absent: sharp)"""
    b0, b1 = row["len"][0] / LU, (row["len"][0] + row["len"][1]) / LU
    gS, gG, tS, tG = stack(row["stack"])
    hs = np.ones_like(x)
    for e, a in row.get("lev", {}).items():
        hs = hs + a * gate(e, x, b0, b1, row.get("tc", 0.0) / LU)
    m = np.sqrt(hs)
    kw = row.get("kw", 0.0)
    if kw > 0:
        w = kw / LU / (2 * math.atanh(0.8))
        f = step(np.abs(x) - b0, w) - step(np.abs(x) - b1, w)                      # 1 over the gap, 0 over the S stretches
    else:
        f = side.astype(float)
    KS, KG = stiff(hs, gS), stiff(hs, gG)
    K = KS + (KG - KS) * f
    r = 1 + (tG / tS - 1) * f
    K1 = float(stiff(1.0, gS))
    pots = {}
    for e in row.get("gates", ()):
        w = gate(e, x, b0, b1, row.get("tc", 0.0) / LU)
        pots[e] = w * m * K if row.get("form", "V") == "P" else w * K1 * (r if e[0] == "T" else 1.0)
    return hs, m, K, pots
