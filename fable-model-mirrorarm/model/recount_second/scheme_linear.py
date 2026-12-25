# -*- coding: utf-8 -*-
"""Extra to step 5: how much thermal energy does each wave length hold at rest in the second code?  Not by running rows but from the time step itself: the step of cell2.py (method step), made linear here by hand
around the density 1 in a uniform channel, for a wave with the phase theta per cell.  State (h, q, P); the random force and the random stress are held for 8 steps (PK).  The covariance that the step keeps
is solved exactly and divided by the thermal one (theta/K, theta, theta nu0/tau_ee per cell).  Beside it: the same with new random numbers in every step, and the measured values of short_waves_480.json."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "second"))
import cell2 as M                                                           # only for the constants
K = M.P.Kclosed(1.0, M.CS); TAU, TEE, k = M.TAU, M.TEE_353, M.NU0_353 / M.TEE_353


def kept(lam_nm, dx_nm, m, hold=8):
    """ratio of the energy in the density and in the current to the thermal one"""
    dt = M.TP / m; dx = dx_nm / M.LU; r = dt / dx; fr = dt / TAU; th = 2 * math.pi * dx_nm / lam_nm; s, mu = 2j * math.sin(th / 2), math.cos(th / 2)
    # columns h, q, P of the state at the start of the step
    I = np.eye(3, dtype=complex); h, q, P = I
    Fh = mu * h - 0.5 * r * s * q; Fq = (1 - 0.5 * fr) * mu * q - 0.5 * r * K * s * h
    h1 = h - r * s * Fq; q1 = q - r * K * s * Fh - fr * mu * Fq + r * s * P; P1 = (1 - dt / TEE) * P + r * k * s * q1
    G = np.array([h1, q1, P1]); b = np.array([[0, 0], [1, 0], [r * k * s, 1]], complex)      # the random force enters q before the stress is renewed
    g = 2 * dt / hold; N = np.diag([g / TAU, g * k / TEE])                       # per cell, theta/dx taken out
    S = np.zeros((3, 3), complex); Gp = np.eye(3, dtype=complex)
    for _ in range(hold):
        S += Gp; Gp = G @ Gp
    b = S @ b; Q = b @ N @ b.conj().T; A = np.eye(9) - np.kron(Gp, Gp.conj()); C = np.linalg.solve(A, Q.reshape(9)).reshape(3, 3)
    return C[0, 0].real * K, C[1, 1].real, C[2, 2].real / k, float(np.max(np.abs(np.linalg.eigvals(G))))


if __name__ == "__main__":
    me = json.load(open(os.path.join(H, "short_waves_480.json"))); d = me["cell_nm"]; m = me["m"]; out = []
    print("constants: tau %.3f, tau_ee %.4f, nu0/tau_ee %.3f, K %.3f, step %.6f, held %.6f time units; fast speed %.2f; cell %.3f nm" % (TAU, TEE, k, K, M.TP / m, 8 * M.TP / m, math.sqrt(K + k), d))
    print("wave length (nm)   measured at rest   step, held 8 steps   step, new numbers every step   on cells half as long (held 8)   Part VI's quarter-cell grid (240 cells)")
    for lo, hi, a, b, n in me["bands"]:
        ks = np.linspace(1 / hi, 1 / lo, 41)[1:]; f = lambda *x: float(np.mean([kept(1 / u, *x)[0] for u in ks])); v = (f(d, m), f(d, m, 1), f(d / 2, 2 * m)); out.append((lo, hi, a, *v)); print("%4d to %4d          %.3f              %.3f                 %.3f                          %.3f" % (lo, hi, a, *v))
    lam = np.array([2 * d * 480 / j for j in range(1, 480)]); e = np.array([kept(x, d, m)[0] for x in lam]); e2 = np.array([kept(x, d / 2, 2 * m)[0] for x in [d * 960 / j for j in range(1, 960)]])
    print("scatter of the density of one cell over the thermal one: %.3f (measured %.3f); on cells half as long %.3f; so the scatter of one cell there is %.2f times that on the plan's cells" % (math.sqrt(e.mean()), me["cell_scatter"] / me["cell_scatter_thermal"], math.sqrt(e2.mean()), math.sqrt(2 * e2.mean() / e.mean())))
    json.dump(dict(bands=out, cell=math.sqrt(e.mean()), cell_half=math.sqrt(e2.mean())), open(os.path.join(H, "scheme_linear.json"), "w"), indent=1)
