# -*- coding: utf-8 -*-
"""Second sitting: why do the phasors with noise have another mean than without noise, and why more so on finer grids?  (After noise_pressure.py, which shows that the pressure of the noise is 50 times too small.)
Not a run of the model but a calculation for its scheme: uniform sheet (rest density 1, S stretch) that flows with the constant speed U; waves of every length on the grid; MacCormack steps, forward and backward differences in turn;
random force and stress held for `hold` steps.  Steady covariance of (h, q, P) for every wave number at every step.
The pressure force of the scheme is  - (h_j/m) (phi_j+1 - phi_j)/dx  in one stage and  - (h_j/m) (phi_j - phi_j-1)/dx  in the other.  With noise its mean is  - K <h'_j (h'_j+1 - h'_j)>/dx  and  - K <h'_j (h'_j - h'_j-1)>/dx.
In a sheet at rest these cancel over two steps (left-right symmetry).  With a flow U they need not cancel: the noise then pushes the flow, with a force F = - r U.  r is a friction rate made by the scheme and the noise together.
Beside it: the slope of the mean momentum flux and of the mean stress with U is even in U and gives nothing."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cellmodel as M

K0, TAU, NU0, TEE = 0.361032, M.TAU, M.NU0, M.TEE; th = M.THETA1 / 0.686
kap = (np.arange(600) + 0.5) / 600 * 2 * np.pi - np.pi


def force(U, dx, dt, hold, parts=(1, 1), K=K0, H=1.0):
    """mean force of the noise on the flow (pressure term of the scheme), and its parts by wavelength"""
    n = len(kap); Dp = (np.exp(1j * kap) - 1) / dx; Dm = (1 - np.exp(-1j * kap)) / dx; I = np.broadcast_to(np.eye(3, dtype=complex), (n, 3, 3))

    def gen(D):
        A = np.zeros((n, 3, 3), complex); A[:, 0, 1] = -D; A[:, 1, 0] = (U * U - H * K) * D; A[:, 1, 1] = -2 * U * D - 1 / TAU; A[:, 1, 2] = D; A[:, 2, 0] = -NU0 * U * D / TEE; A[:, 2, 1] = NU0 * D / TEE; A[:, 2, 2] = -1 / TEE
        return A
    G = {True: gen(Dp), False: gen(Dm)}; Th = hold * dt; F = np.zeros((n, 3, 3)); F[:, 1, 1] = parts[0] * 2 * th * H / (TAU * dx * Th); F[:, 2, 2] = parts[1] * 2 * th * NU0 * H / (TEE ** 2 * dx * Th)
    A, C = I.copy(), np.zeros((n, 3, 3), complex); maps = []; steps = hold if hold % 2 == 0 else 2 * hold; assert hold % 2 == 0
    for i in range(steps):
        a, b = G[i % 2 == 0], G[i % 2 == 1]; As, Cs = A + dt * a @ A, C + dt * (a @ C + I); maps.append((A, C, As, Cs, i % 2 == 0)); A, C = 0.5 * (A + As + dt * b @ As), 0.5 * (C + Cs + dt * (b @ Cs + I))
    S, B = C @ F @ np.conj(C.transpose(0, 2, 1)), A
    for _ in range(40):
        S, B = S + B @ S @ np.conj(B.transpose(0, 2, 1)), B @ B
    c = lambda x: x[0] @ S @ np.conj(x[0].transpose(0, 2, 1)) + x[1] @ F @ np.conj(x[1].transpose(0, 2, 1)); f = np.zeros(n)
    for A_, C_, As, Cs, fwd in maps:
        for s, up in ((c((A_, C_)), fwd), (c((As, Cs)), not fwd)):                                             # <h_j h_j+1> = mean of S_hh cos; the difference in the direction `up`
            hh = np.real(s[:, 0, 0]); f += (-K / dx) * hh * ((np.cos(kap) - 1) if up else (1 - np.cos(kap))) / (2 * len(maps))
    return f


def rate(dx, dt, hold, parts=(1, 1), U=0.02):
    f = (force(U, dx, dt, hold, parts) - force(-U, dx, dt, hold, parts)) / (2 * U); return -f.mean(), -f / len(kap)


if __name__ == "__main__":
    g = M.Geo("mirror"); dx, dt = g.dx, M.TP / 400
    print("theta/dx on the base grid %.5f; friction rate of the model 1/tau = %.4f" % (th / dx, 1 / TAU)); print("mean force on a sheet at rest (every interval of held numbers starts with a forward step, so left and right are not quite alike): %+.2e on the base grid, %+.2e with twice the cells" % (force(0.0, dx, dt, 8).mean(), force(0.0, dx / 2, dt / 2, 16).mean()))
    print("| case | dx (nm) | time step | hold | friction rate r made by the noise in the scheme | over 1/tau | half of it comes from wavelengths below (nm) |\n|---|---|---|---|---|---|---|")
    for name, a in dict(base=(1, 1, 8), base_hold2=(1, 1, 2), base_hold32=(1, 1, 32), base_dt2=(1, 2, 16), base_dt4=(1, 4, 32), fine_own=(2, 2, 16), fine_own_hold8=(2, 2, 8), fine_own_hold32=(2, 2, 32), fine_own_dt2=(2, 4, 32), fine_own_dt4=(2, 8, 64), three_own=(3, 3, 24), three_own_dt2=(3, 6, 48), base_force=(1, 1, 8, (1, 0)), base_stress=(1, 1, 8, (0, 1)), fine_force=(2, 2, 16, (1, 0)), fine_stress=(2, 2, 16, (0, 1))).items():
        r, p = rate(dx / a[0], dt / a[1], a[2], a[3] if len(a) > 3 else (1, 1)); o = np.argsort(-np.abs(kap)); cum = np.cumsum(p[o]); i = np.nonzero(np.abs(cum) >= np.abs(cum[-1]) / 2)[0][0]
        print("| %-16s | %.3f | %.5f | %2d | %+.6f | %+.3f %% | %.1f |" % (name, dx / a[0] * M.LU, dt / a[1], a[2], r, 100 * r * TAU, 2 * np.pi / abs(kap[o][i]) * dx / a[0] * M.LU), flush=True)
    print("linear in U: r at U = 0.02, 0.1, 0.3 on the base grid: %s" % ", ".join("%+.6f" % rate(dx, dt, 8, U=u)[0] for u in (0.02, 0.1, 0.3)))
