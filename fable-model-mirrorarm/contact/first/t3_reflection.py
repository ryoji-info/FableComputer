# -*- coding: utf-8 -*-
"""T3: a small smooth pulse runs into the source end of a uniform cell; reflected over incoming amplitude against the theory, for several contacts.

Theory (derived here).  Uniform cell, density h = 1 + e(x,t), current q = J + c(x,t), no friction, no stress, no gate shift, no clock, no noise.  Linear:
    e_t + c_x = 0,   c_t + 2 u c_x + (K - u^2) e_x = 0,   u = J (rest density 1).      Waves c = l e with l = u + s or u - s, s = sqrt(K).
A wave that runs towards x = 0 has c = (u - s) e, the one that comes back c = (u + s) e'.  Contact law at x = 0 (H0 = 1, m = 1):  K (e + e') = - Z_s (c + c').
    K (1 + r) = - Z_s [(u - s) + (u + s) r]      ->      r = e'/e = [Z_s (s - u) - K] / [Z_s (s + u) + K].
Without drift, with Z0 = m K / sqrt(K h) = K/s = s:    r = (Z_s - Z0) / (Z_s + Z0),   the reflection coefficient of the potential phi = m K (h - h_ref).
Sign: Z_s = 0 gives r = -1 (the density is held: the pulse comes back inverted), Z_s = Z0 gives 0, an open end (Z_s large) gives +1.  The current has -r.
How it is read: at the time at which the returning pulse stands where the incoming one started; r = projection of h - 1 on the pulse / its starting size."""
import json, math, os
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
E, G = C.E, C.G; torch = C.torch
HERE = os.path.dirname(os.path.abspath(__file__))
K = 0.361032; L_NM = 357.402
E.CELLS["U1"] = ([L_NM], [K]); E.PEDGE_CELL["U1"] = 10.0; G.G0STRETCH["U1"] = (2.335892654940178,)
s = math.sqrt(K); Z0 = s; eps = 1e-4
print("Z0 = m K / sqrt(K h) = %.5f = %.2f ohm um" % (Z0, Z0 * C.ZU))
out = []
for J, name in ((0.0, "no drift"), (0.0598, "uniform flow into the cell, J = 0.0598"), (-0.0598, "uniform flow out of the cell, J = -0.0598")):
    print("\n%s; pulse of %.0e of the rest density" % (name, eps))
    print("| Z_s / Z0 | R (ohm um) | theory | 99 cells | 199 cells | 399 cells | error 99 | error 199 | error 399 | largest rest of the shape, 99 |")
    ratios = [0.0, 0.2, 0.5, 1.0, 2.0, 5.0] + ([10.0] if J == 0 else [])
    tab = {}
    for N in (99, 199, 399):
        B = len(ratios); npp = 400 * (N + 1) // 100
        sim = C.CSim(N, npp, ["U1"] * B, J=[J] * B, C=1, visc=True, yref=True, tau=[1e30] * B, nu0=[0.0] * B, tau_ee=[E.TAU_EE] * B, R=[x * Z0 * C.ZU for x in ratios], ends="wave")
        x = torch.tensor(np.clip(sim.x, 0, sim.L[:, None]), dtype=G.DT).unsqueeze(1); Lm = sim.L[0]
        x0, w = 0.45 * Lm, 0.05
        g = lambda c: torch.exp(-((x - c) / w) ** 2)
        sim.h = 1 + eps * g(x0); sim.q = J + (J - s) * eps * g(x0)
        t_hit = x0 / (s - J); n = int(round((t_hit + x0 / (s + J)) / sim.dt)); sim.run(n)
        c1 = (sim.n * sim.dt - t_hit) * (s + J)                                       # centre of the returning pulse now
        w1 = w * (s + J) / (s - J)                                                    # its width changes with the speed when the fluid moves
        gg = torch.exp(-((x - c1) / w1) ** 2)[..., 1:N + 2]; e = (sim.h[..., 1:N + 2] - 1) / eps
        r = ((e * gg).sum(-1) / (gg * gg).sum(-1))[:, 0].numpy(); rest = (e - torch.tensor(r)[:, None, None] * gg).abs().amax(-1)[:, 0].numpy()
        tab[N] = (r, rest)
    for i, q in enumerate(ratios):
        Zs = q * Z0; th = (Zs * (s - J) - K) / (Zs * (s + J) + K); v = [tab[N][0][i] for N in (99, 199, 399)]
        print("| %.1f | %.1f | %+.5f | %+.5f | %+.5f | %+.5f | %+.5f | %+.5f | %+.5f | %.4f |" % (q, q * Z0 * C.ZU, th, *v, *[a - th for a in v], tab[99][1][i]))
        out.append(dict(J=J, ratio=q, theory=th, r99=v[0], r199=v[1], r399=v[2]))
json.dump(out, open(os.path.join(HERE, "t3_reflection.json"), "w"), indent=1)
m = lambda k, J0: max(abs(o[k] - o["theory"]) for o in out if (o["J"] == 0) == J0)
print("\nlargest error without drift: %.5f on 99 cells, %.5f on 199, %.5f on 399; with a uniform flow: %.5f, %.5f, %.5f" % (m("r99", True), m("r199", True), m("r399", True), m("r99", False), m("r199", False), m("r399", False)))
