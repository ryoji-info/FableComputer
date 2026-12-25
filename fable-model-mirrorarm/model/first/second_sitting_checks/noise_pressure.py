# -*- coding: utf-8 -*-
"""Second sitting: why do the phasors with noise have another mean than without noise, and why more so on finer grids?
Not a run of the model but a calculation for its scheme: uniform sheet (rest density 1, S stretch, no clock), waves of every length on the grid, MacCormack step pair by pair with the random force and stress held for `hold` steps.
Steady covariance of (h, q, P) for every wave number; from it the second-order means that act on a slow wave like an extra pressure:
   Pi = <q'^2>/H  (momentum carried)  + K <h'_j h'_j+1>/2  (pressure, in the discrete form of the scheme)  - P2 (mean of nu0 h du/dx, i.e. nu0 <h' u'_x>, in the discrete form of both stages).
Its slope with the density H, over H K, is the relative change of the stiffness that a slow wave feels, if the noise follows the wave at once (true for the short waves that the scheme damps fast).
An exact scheme gives no such change: the energy per wave is theta whatever H is."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cellmodel as M

K, TAU, NU0, TEE = 0.361032, M.TAU, M.NU0, M.TEE; th = M.THETA1 / 0.686
kap = (np.arange(400) + 0.5) / 400 * 2 * np.pi - np.pi


def pressure(H, dx, dt, hold, parts=(1, 1)):
    n = len(kap); Dp = (np.exp(1j * kap) - 1) / dx; Dm = (1 - np.exp(-1j * kap)) / dx; I = np.broadcast_to(np.eye(3, dtype=complex), (n, 3, 3))

    def gen(D):
        A = np.zeros((n, 3, 3), complex); A[:, 0, 1] = -D; A[:, 1, 0] = -H * K * D; A[:, 1, 1] = -1 / TAU; A[:, 1, 2] = D; A[:, 2, 1] = NU0 * D / TEE; A[:, 2, 2] = -1 / TEE
        return A
    G = {True: gen(Dp), False: gen(Dm)}; Th = hold * dt; F = np.zeros((n, 3, 3)); F[:, 1, 1] = parts[0] * 2 * th * H / (TAU * dx * Th); F[:, 2, 2] = parts[1] * 2 * th * NU0 * H / (TEE ** 2 * dx * Th)
    A, C = I.copy(), np.zeros((n, 3, 3), complex); maps = []
    steps = hold if hold % 2 == 0 else 2 * hold
    assert hold % 2 == 0
    for i in range(steps):
        a, b = G[i % 2 == 0], G[i % 2 == 1]; As, Cs = A + dt * a @ A, C + dt * (a @ C + I); maps.append((A, C, As, Cs, i % 2 == 0)); A, C = 0.5 * (A + As + dt * b @ As), 0.5 * (C + Cs + dt * (b @ Cs + I))
    S, B = C @ F @ np.conj(C.transpose(0, 2, 1)), A
    for _ in range(40):
        S, B = S + B @ S @ np.conj(B.transpose(0, 2, 1)), B @ B
    cov = lambda x, y: x[0] @ S @ np.conj(y[0].transpose(0, 2, 1)) + x[1] @ F @ np.conj(y[1].transpose(0, 2, 1)); e = np.exp(1j * kap); mean = lambda v: float(np.real(v).mean())
    qq = cc = p2 = hh = 0.0
    for A_, C_, As, Cs, fwd in maps:
        for s, up in ((cov((A_, C_), (A_, C_)), fwd), (cov((As, Cs), (As, Cs)), not fwd)):                     # stage 1 takes the difference in the direction `fwd`, stage 2 in the other one
            w = 1 / (2 * len(maps)); qh = s[:, 1, 0]; qq += w * mean(s[:, 1, 1]); hh += w * mean(s[:, 0, 0]); cc += w * mean(s[:, 0, 0] * e)
            p2 += w * NU0 / (H * dx) * (mean(e * qh - qh) if up else mean(qh - np.conj(e) * qh))
    return np.array([qq / H, K * cc / 2, -p2]), hh * K * dx / th, qq * dx / (th * H)


def line(name, dx, dt, hold, parts=(1, 1)):
    d = 0.02; hi, lo = pressure(1 + d, dx, dt, hold, parts)[0], pressure(1 - d, dx, dt, hold, parts)[0]; v, eh, eq = pressure(1.0, dx, dt, hold, parts); s = (hi - lo) / (2 * d) / K
    print("| %-26s | %6.3f | %.5f | %2d | %.3f, %.3f | %+.5f, %+.5f, %+.5f | %+.4f %+.4f %+.4f = %+.4f %% |" % (name, dx * M.LU, dt, hold, eh, eq, *v, *(100 * s), 100 * s.sum()), flush=True); return s.sum()


if __name__ == "__main__":
    g = M.Geo("mirror"); dx, dt = g.dx, M.TP / 400
    print("theta (0.686 um) = %.5e, theta/dx on the base grid %.5f, over K %.3f %%; CFL number of the fastest waves %.3f" % (th, th / dx, 100 * th / dx / K, np.sqrt(K + NU0 / TEE) * dt / dx))
    print("| case | dx (nm) | time step | hold | energy per cell over theta: K h'^2 / theta, q'^2 / theta | parts of the noise pressure: q^2, K c1/2, - P2 | relative change of the stiffness: the three parts = sum |\n|---|---|---|---|---|---|---|")
    for name, a in dict(base=(1, 1, 8), base_hold2=(1, 1, 2), base_hold32=(1, 1, 32), base_dt2=(1, 2, 16), base_dt4=(1, 4, 32), base_dt16=(1, 16, 128), fine_own=(2, 2, 16), fine_own_hold8=(2, 2, 8), fine_own_hold32=(2, 2, 32), fine_own_dt2=(2, 4, 32), fine_own_dt4=(2, 8, 64), fine_own_dt16=(2, 32, 256), three_own=(3, 3, 24), three_own_dt2=(3, 6, 48)).items():
        line(name, dx / a[0], dt / a[1], a[2])
    for name, a in dict(base=(1, 1, 8), fine_own=(2, 2, 16)).items():
        line(name + ", force alone", dx / a[0], dt / a[1], a[2], (1, 0)); line(name + ", stress alone", dx / a[0], dt / a[1], a[2], (0, 1))
