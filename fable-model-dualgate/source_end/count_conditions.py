# -*- coding: utf-8 -*-
"""Step 1. How many conditions does the source end x = 0 of Part V's pumped cell need?

Equations (Part V, MODEL.md section 3; density h, flow q, viscous stress P, fluid speed u = q/h):
    dh/dt + dq/dx = 0
    dq/dt + d(q^2/h - P)/dx + h d[K (h - h_ref)]/dx = -q/tau
    tau_ee dP/dt + P = nu0 h du/dx
The pump sits in h_ref(x, t) = 1 + p P(x) E(t) sin(2 w0 t), which is given, so it adds no derivative of an unknown.
With c^2 = K h and k = nu0/tau_ee the derivative part is  dU/dt + M dU/dx = ...,  U = (h, q, P),
    M = [[0, 1, 0], [c^2 - u^2, 2 u, -1], [k u, -k, 0]].
Its eigenvalues l are the wave speeds:  l^3 - 2 u l^2 - (c^2 + k - u^2) l + k u = 0.
Put m = l - u:  g(m) = (m + u)(m^2 - c^2) - k m = 0.   For u > 0:
    g(-inf) < 0,  g(-u) = k u > 0,  g(0) = -u c^2 < 0,  g(+inf) > 0
so there is one root below m = -u (l < 0), one between -u and 0 (0 < l < u, the slow wave) and one above 0 (l > u):
always three real waves, exactly two of them with l > 0.  Mirrored for u < 0: exactly one with l > 0.
A wave with l > 0 enters the cell at x = 0 and needs a condition.  This holds for every K, h, nu0, tau_ee > 0 and every u.
The script checks the count numerically, also for |u| above the wave speed, and checks that the conditions used fix the
entering waves (the small matrix that has to be inverted is never singular)."""
import itertools
import math
import numpy as np

NU0, TEE = 0.01544, 0.3356
k = NU0 / TEE
KS = 0.240009                      # Part V, 2/2/2, stretch at the source
print("k = nu0/tau_ee = %.6f;  K over the source-side S stretch = %.6f" % (k, KS))


def waves(u, K, h):
    c2 = K * h
    M = np.array([[0.0, 1.0, 0.0], [c2 - u * u, 2 * u, -1.0], [k * u, -k, 0.0]])
    w, v = np.linalg.eig(M)
    return w, v


n = bad = 0
smallest_gap = 9.0
dmin2 = dmin1h = dmin1p = 9.0
for K, h, u in itertools.product(np.r_[KS, 0.265803, np.linspace(0.05, 1.5, 30)], np.linspace(0.2, 2.5, 47), np.r_[-np.geomspace(1e-6, 1.5, 60), np.geomspace(1e-6, 1.5, 60)]):
    w, v = waves(u, K, h)
    n += 1
    if np.abs(w.imag).max() > 1e-12 * max(1.0, np.abs(w).max()):
        bad += 1; continue
    w = w.real; v = v.real
    inn = w > 0
    if inn.sum() != (2 if u > 0 else 1):
        bad += 1; continue
    V = v[:, inn] / v[0, inn]                      # entering waves, scaled to one unit of density
    if u > 0:                                      # two conditions: density and stress
        dmin2 = min(dmin2, abs(np.linalg.det(V[[0, 2], :])) / (K * h + k))
    else:                                          # one condition: density (component 1 by the scaling), or pressure K h dh - dP
        dmin1p = min(dmin1p, abs(K * h * V[0, 0] - V[2, 0]) / (K * h + k))
print("numerical scan: %d states (K 0.05 to 1.5, h 0.2 to 2.5, |u| 1e-6 to 1.5): %d with another count or a complex speed" % (n, bad))
print("   inflow:  density and stress fix the two entering waves: smallest determinant / (K h + k) = %.3f (0 would be singular)" % dmin2)
print("   outflow: pressure fixes the one entering wave:          smallest coefficient / (K h + k) = %.3f; density always does" % dmin1p)
for u in (0.2, 0.01, -0.01, -0.2):
    w, _ = waves(u, KS, 1.0)
    w = np.sort(w.real)
    print("   u = %+.2f, h = 1: wave speeds %s -> %d enter at x = 0" % (u, ", ".join("%+.4f" % x for x in w), int((w > 0).sum())))
w, _ = waves(0.0, KS, 1.0)
print("   u = 0      : wave speeds %s; the slow wave stands still and needs no condition" % ", ".join("%+.4f" % x for x in np.sort(w.real)))
print("   at the drain end u = 0 at all times (closed end): one wave comes in from the cell's end, one condition (q = 0) is right there")
