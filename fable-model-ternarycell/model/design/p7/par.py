# -*- coding: utf-8 -*-
"""Constants, gate profiles and stiffness of the cell model (lane C, 23 December 2026).
Values: Part VI, Appendix A (Tables A1, A2), Part I's Eq. (1) through Part VI's A.1; the forms of a fast voltage and the side contact: PLAN.md, sections 2 and 3."""
import math

import numpy as np

F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62                                                             # nm per unit of length
T0, W0 = 1 / F0, 2 * math.pi * F0
MAIN = (136.056, 85.290, 136.056)                                       # inner S stretch, gap, outer S stretch (nm)
WE = 10.0 / LU / (2 * math.atanh(0.8))                                  # tanh width of an edge of 10 nm (10 to 90 %)
SLOT, EDGE, SHARE = 58.58, 4.0, 0.8                                     # slot, edges of the clock window, open share of the slot
TC, TW = 54.0, 6.0                                                      # switching edge: centre, width
READS = (38.864, 42.864, 46.864, 50.864, 54.864)
PHASE0 = 150.0                                                          # the carrier is sin(w0 (t + 150)), t from the start of slot 0: the time origin of the reference program
ZU = 169.75
E, EPS0, EPSZ, HBAR, VF, KB, TEMP = 1.602176634e-19, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6, 1.380649e-23, 353.0
KF = math.sqrt(math.pi * 1e16)
SU = LU * 1e-9 / (F0 * 1e-12)                                           # m/s per unit of speed
THETA1 = KB * TEMP / (1e16 * LU * 1e-9 * 1e-6 * (HBAR * KF / VF) * SU ** 2)      # k T in model units for a cell 1 um wide
CEIL = 0.429
SEQ = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]


def g_of(d_nm):
    return 2 * E * E * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def spd(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


G_S, G_G, SREF = g_of(1 / (1 / 5 + 1 / 5)), g_of(1 / (1 / 5 + 1 / 10)), float(spd(g_of(10.0)))


def K_of(hs, g1):
    return (spd(g1 * np.sqrt(hs)) / SREF) ** 2 / hs


MK1 = float(K_of(1.0, G_S))                                             # m K over an S stretch at density 1


def edge_i(x, b0):
    return 0.5 * (1 - np.tanh((np.abs(x) - b0) / WE))


def edge_o(x, b1):
    return 0.5 * (1 + np.tanh((np.abs(x) - b1) / WE))


def contact_p(x, lc_nm):
    """flat over |x| <= l_c/2 with 10-nm edges, integral 1"""
    a = lc_nm / LU
    return (np.tanh((x + a / 2) / WE) - np.tanh((x - a / 2) / WE)) / (2 * a)


def g_contact(lc_nm, Rc=150.0, W_um=0.686):
    return ZU * 2 * lc_nm / (Rc * W_um * 1000.0)


def window(t):
    """clock window at the time t after the start of slot 0 (t >= 0)"""
    if t < 0:
        return 0.0
    t = t % SLOT
    end = SHARE * SLOT
    return 0.0 if t >= end else 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))
