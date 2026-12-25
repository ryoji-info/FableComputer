# -*- coding: utf-8 -*-
"""Independent check of the arms at a weak clock: the linear equations of PLAN2.md, 1.1 to 1.3, solved directly at the carrier frequency (no time step; h in the middle of a cell, q on its faces; no part of the scheme of
cell3.py is used, only its profiles), on 1,000, 2,000 and 4,000 cells with extrapolation, against the linear answer of the code's own step (lin3.py) on its normal grid and on twice the cells.
Per arm, bit and friction time: odd part of y at the ends per unit clock.      -> chk_linear.json, logs\\chk_linear.md"""
import math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L, drive3 as D


def direct(st, bit, n, kappa=0.45):
    """odd part of y per unit clock (phasor against sin)"""
    g = C.mirror(n, st["lengths"]); lev = {k: v[bit] for k, v in st["levels"].items()}; hs, K = g.rest(lev); hf = 1.0 + sum(v * g.WLf[k] for k, v in g.spread(lev).items()); m, mf = np.sqrt(hs), np.sqrt(hf); s = 1j * C.W0; nu = C.NU0 / (1 + s * C.TEE); dx = g.dx
    p = lambda x: 0.5 * (np.tanh((x + st["lc"] / 2 / C.LU) / C.WT) - np.tanh((x - st["lc"] / 2 / C.LU) / C.WT)) / (st["lc"] / C.LU); xf = g.x[0] - 0.5 * dx + np.arange(n + 1) * dx; Gc, Gf = st["gc"] * p(g.x), st["gc"] * p(xf)
    V = sum(a * g.W[e] * g.share[e] for e, a in st["clock"].items()) * g.stack.KS1; N = 2 * n + 1; ab = np.zeros((7, N), complex); rhs = np.zeros(N, complex); ku = kl = 3                      # unknowns q0 h0 q1 h1 ... qn
    def put(r, c, v):
        ab[ku + r - c, c] += v
    a = m * K
    for i in range(n):
        r = 2 * i + 1; put(r, r, s + Gc[i] * a[i]); put(r, r + 1, 1 / dx); put(r, r - 1, -1 / dx); rhs[r] = Gc[i] * V[i]
    put(0, 0, 1.0); put(N - 1, N - 1, 1.0)
    for f in range(1, n):
        r = 2 * f; put(r, r, s + 1 / st["tau"] + kappa * Gf[f] * C.VF2 / (2 * mf[f])); put(r, r + 1, mf[f] * a[f] / dx); put(r, r - 1, -mf[f] * a[f - 1] / dx); rhs[r] = mf[f] * (V[f] - V[f - 1]) / dx
        for c, sg in ((f, 1.0), (f - 1, -1.0)):                              # - dP/dx, P in cell c = nu h_s (u_{c+1} - u_c)/dx
            t = -sg * nu * hs[c] / dx ** 2; put(r, 2 * (c + 1), t / hf[c + 1]); put(r, 2 * c, -t / hf[c])
    from scipy.linalg import solve_banded
    x = solve_banded((kl, ku), ab, rhs); h = x[1::2]; y = [1.5 * h[-1] - 0.5 * h[-2] - V[-1] / a[-1], 1.5 * h[0] - 0.5 * h[1] - V[0] / a[0]]; return 0.5 * (y[0] - y[1])


S = D.sets(); out = []; P = []; p = P.append; t0 = time.time()
p("| arm, friction | bit | direct solution: size, phase (deg) | this code, normal grid: size, phase; difference of the phasor | twice the cells: difference of the phasor |\n|---|---|---|---|---|")
for n in ("M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40"):
    st = S[n]; w = []
    for bit in (0, 1):
        z = [direct(st, bit, k) for k in (1000, 2000, 4000)]; ex = z[2] + (z[2] - z[1]) / 3; order = math.log2(abs(z[1] - z[0]) / abs(z[2] - z[1])); r = []
        for ce in (1, 2):
            g = C.mirror(C.cells_for(st["lengths"]) * ce, st["lengths"]); row = C.row({k: [v[bit]] for k, v in st["levels"].items()}, [(e, 1, a) for e, a in st["clock"].items()], "V", law="G", tau=st["tau"], gc=st["gc"], lc=st["lc"]); a = L.Lin(g, row, clock=True).answer(); r.append(0.5 * (a[0] - a[1]))
        w.append([ex] + r); out.append(dict(set=n, bit=bit, direct=[ex.real, ex.imag], order=order, code=[[x.real, x.imag] for x in r], difference=[abs(x / ex - 1) for x in r])); f = lambda x: "%.4f, %.2f" % (abs(x), math.degrees(np.angle(x)))
        p("| %s, %.2f ps | %d | %s | %s; %.2f %% | %.2f %% |" % (st["arm"], st["friction_ps"], bit, f(ex), f(r[0]), 100 * abs(r[0] / ex - 1), 100 * abs(r[1] / ex - 1))); C.log("%s bit %d: order of the direct solution %.2f, %.0f s" % (n, bit, order, time.time() - t0))
    q = [abs(w[1][k] - w[0][k]) for k in range(3)]; out.append(dict(set=n, wave_unequal_per_unit_clock=q)); p("| %s, %.2f ps | wave for unequal bits per unit clock | %.4f | %.4f; %+.2f %% | %+.2f %% |" % (st["arm"], st["friction_ps"], q[0], q[1], 100 * (q[1] / q[0] - 1), 100 * (q[2] / q[0] - 1)))
C.save(os.path.join(HERE, "chk_linear.json"), out); t = "\n".join(P); open(os.path.join(HERE, "logs", "chk_linear.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
