# -*- coding: utf-8 -*-
"""T4: balance of power in a steady state driven by the clock through the top gate, with a contact and without drift.

Derived here from the equations of Appendix A.1 (J = 0, held levels, so K, m and h_s do not depend on time; phi = m K (h - h_ref), h_ref = h_s + S(t),
S = A sin(w0 t)).  Momentum equation times m u, with the mass balance, integrated over the cell, mean over a carrier period of a periodic state:

    clock  =  friction + viscous + contact + end + edge
    clock      - int < phi dS/dt > dx                    power that the gate's swing feeds in
    friction     int < m q^2 / (h tau) > dx
    viscous      int < P d(m u)/dx > dx
    contact      Z_s < q(0)^2 >                            because phi(0) = - Z_s q(0)
    end        - < m q u^2 / 2 > + < m u P >   at x = 0    kinetic energy that the fluid carries through the end, and the work of the stress there
    edge       - int < dm/dx q u^2 / 2 > dx                the mass factor changes along the cell at the gate edge; zero at level 0, third order in the wave
Units: energy per width in units of e n0 PHIU LU; only ratios matter here.
The brief names the first four terms.  "end" and "edge" belong to the balance of the model as coded, so both sums are given.
First version of this script (stopped after its 99-cell table, 09:19): viscous written as int < m P du/dx >, the rest of it under "mass"; the complete sum was the same."""
import json, math, os, sys
os.environ["HA_DEVICE"] = "cpu"
import numpy as np
import contact_first as C
C.torch.set_num_threads(2)
import held as H
E, G, torch = C.E, C.G, C.torch
HERE = os.path.dirname(os.path.abspath(__file__))
cases = [dict(J=0.0, A=A, s=s, R=R) for A in (0.02, 0.14) for s in (0.0, -0.2, 0.4) for R in (0.0, 57.2, 200.0)]
NPER, TSET, NSL = 4, 5.0, 2
out = []
for N in (99, 199):
    npp = 400 * (N + 1) // 100; B = len(cases)
    A = torch.tensor([c["A"] for c in cases], dtype=G.DT)[:, None]
    n_end = int(math.ceil((TSET + NSL * E.SLOT + 1.0) / (E.TP / npp))); n_avg = NPER * 2 * npp
    acc = {k: torch.zeros(B, dtype=G.DT) for k in ("clock", "friction", "viscous", "contact", "end", "edge", "stored0", "stored1")}

    def hook(sim, hn, qn):
        if sim.n < n_end - n_avg:
            return
        n = slice(1, N + 2); t = sim.n * sim.dt
        h, q, P = hn[:, 0, n], qn[:, 0, n], sim.Pi[:, 0, n]
        hs, K, m = (v.expand(B, 1, sim.M)[:, 0, n] for v in (sim.hs_static, sim.K_static, sim.m_static))
        S, dS = A * math.sin(E.W0 * t), A * E.W0 * math.cos(E.W0 * t)
        dx = sim.dx[:, 0]; w = torch.ones(N + 1, dtype=G.DT); w[0] = w[-1] = 0.5; I = lambda f: (f * w).sum(-1) * dx[:, 0]
        u = q / h; phi = m * K * (h - hs - S)
        d = lambda f: torch.cat([f[:, 1:2] - f[:, :1], 0.5 * (f[:, 2:] - f[:, :-2]), f[:, -1:] - f[:, -2:-1]], 1) / dx
        if sim.n in (n_end - n_avg, n_end):
            acc["stored1" if sim.n == n_end else "stored0"] += I(m * q * q / (2 * h) + phi * phi / (2 * m * K))
        if sim.n == n_end - n_avg:
            return
        acc["clock"] += -I(phi * dS); acc["friction"] += I(m * q * q / h) / C.L.TAU; acc["viscous"] += I(P * d(m * u))
        acc["contact"] += sim.Zs[:, 0] * q[:, 0] ** 2
        acc["end"] += -m[:, 0] * q[:, 0] * u[:, 0] ** 2 / 2 + m[:, 0] * u[:, 0] * P[:, 0]
        acc["edge"] += -I(d(m) * q * u * u / 2)
    r = H.run_held(cases, N=N, nsl=NSL, cont=True, Tset=TSET, hook=hook)
    a = {k: (v / (1 if k.startswith("stored") else n_avg)).numpy() for k, v in acc.items()}
    print("\n%d grid cells, mean over the last %d carrier periods of %.0f units with the clock on, %.0f s" % (N, NPER, NSL * E.SLOT, r["seconds"]))
    print("| clock | level | R | fed in by the clock (1e-3) | friction | viscous | contact | end | edge | four terms: missing | all terms: missing | growth of the stored energy, part of the power |")
    for i, c in enumerate(cases):
        P = a["clock"][i]; four = a["friction"][i] + a["viscous"][i] + a["contact"][i]; al = four + a["end"][i] + a["edge"][i]
        T = n_avg * E.TP / npp
        o = dict(c, cells=N, **{k: float(v[i]) for k, v in a.items()}, missing_four=float(1 - four / P), missing_all=float(1 - al / P), drift_of_state=float((a["stored1"][i] - a["stored0"][i]) / T / P))
        out.append(o)
        print("| %.3f | %+.2f | %5.1f | %.5f | %5.1f %% | %4.1f %% | %5.1f %% | %+5.2f %% | %+5.2f %% | %+5.2f %% | %+5.2f %% | %.1e |" % (
            c["A"], c["s"], c["R"], 1e3 * P, *[100 * a[k][i] / P for k in ("friction", "viscous", "contact", "end", "edge")], 100 * o["missing_four"], 100 * o["missing_all"], o["drift_of_state"]))
    json.dump(out, open(os.path.join(HERE, "t4_power.json"), "w"), indent=1)
    sys.stdout.flush()
for N in (99, 199):
    for name, f in (("with a contact (57.2 and 200)", lambda o: o["R"] > 0), ("without", lambda o: o["R"] == 0)):
        q = [o for o in out if o["cells"] == N and f(o)]
        print("%d cells, %s: largest missing part, four terms %.2f %%, all terms %.2f %%" % (N, name, 100 * max(abs(o["missing_four"]) for o in q), 100 * max(abs(o["missing_all"]) for o in q)))
