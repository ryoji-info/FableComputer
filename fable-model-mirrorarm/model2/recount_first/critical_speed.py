# -*- coding: utf-8 -*-
"""critical_speed.py - my own calculation of the flow speed at which one of the two waves of the sheet stops running against the flow
(one characteristic speed becomes 0). At a source end that keeps the density this is the speed of the outflow at which the end loses its hold.
Uniform stretch with rest density h_s, density h, stiffness K_S(h_s) of the 5/5/5 stack; no friction, no viscosity.
  law M: h_t + q_x = 0, q_t + (q^2/h)_x + (h/m) (m K h)_x = 0   ->  speeds u +- sqrt(h K)       (m K / m = K)
  law G: h_t + (h u)_x = 0, p_t + B_x = 0, matrix of derivatives taken numerically from the plan's formulas (PLAN2 1.1)"""
import numpy as np
from scipy.optimize import brentq

from own2 import GS, VF, stiff


def u_of(h, p):
    X = p / (VF * np.sqrt(h))
    return VF * X * np.sqrt(2 / (X * X + np.sqrt(X ** 4 + 4)))


def B_of(h, p, hs):
    m = np.sqrt(hs)
    E = m * stiff(hs, GS) - VF ** 2 / (2 * m)
    b = u_of(h, p) / VF
    return np.sqrt(h) * VF ** 2 * (1 - b * b) ** -0.25 + E * h


def speeds_G(h, p, hs, d=1e-6):
    f = lambda h, p: np.array([h * u_of(h, p), B_of(h, p, hs)])
    A = np.array([(f(h + d, p) - f(h - d, p)) / (2 * d), (f(h, p + d) - f(h, p - d)) / (2 * d)]).T
    return np.sort(np.linalg.eigvals(A).real)


print("small waves at rest: law G speeds", speeds_G(1.0, 1e-9, 1.0), " sqrt(K) =", float(np.sqrt(stiff(1.0, GS))))
p0 = 1e-3
print("small flow, law G: mean of the two speeds over u =", float(speeds_G(1.0, p0, 1.0).mean() / u_of(1.0, p0)), "(the plan: 1/2)")
print("critical speed of the flow, density kept at the rest density h = h_s (source end, density condition):")
for hs, lab in ((0.8, "level -0.20 (bit 0)"), (1.0, "level 0"), (1.4, "level +0.40 (bit 1)")):
    p = brentq(lambda p: speeds_G(hs, p, hs)[0], 1e-3, 5.0)
    print("  %-22s law G: |u| = %.4f (%.3f of v_F)   law M: |u| = sqrt(h K) = %.4f" % (lab, u_of(hs, p), u_of(hs, p) / VF, float(np.sqrt(hs * stiff(hs, GS)))))
