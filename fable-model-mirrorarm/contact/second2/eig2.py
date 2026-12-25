# -*- coding: utf-8 -*-
"""Is a state with the drift J = 0.123 steady?  Growth rates of small disturbances with a contact at the source end, and the linear answer to a small clock.
Processor only, no time run: one step of the code (contact_second.py, the reference step) is linearised about the steady state, as phase/code/p6core.py does it
for the threshold (Lin: finite differences, all eigenvalues of the step).  The contact is put into the step through the module's own Ends.

A growth rate below 0 means: a small disturbance dies, the state with a small clock becomes steady; above 0: it grows, there is no steady small-signal state.
usage: python eig2.py            writes raw/eig2.json, prints the table"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import torch

torch.set_num_threads(2)
import contact_second as C

P, VH = C.P, C.VH


def step_with(R):
    """the reference step with the contact R (one R), for the linearisation; H0 at the start and at the middle of the step can be given apart (attribute mid)"""
    def step(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):
        c = C.Ends(h.shape[0], R=[R] * h.shape[0]); mK, Z = c.contact(hs0, K0)
        c.now = dict(H0m=H0 if step.mid is None else hs0 + step.mid, mK=mK, Z=Z)
        return C.step_contact(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, c)
    step.mid = None
    return step


M = lambda J: 1843 if J > 0.12 else 1751                                    # steps per half carrier period: the code's own rule asks for 1843 with J = 0.123 (runs2.py, small2)


def state(R, J, s, ncell=240, m=None):
    used = VH.step_RMp; st = step_with(R); VH.step_RMp = st
    try:
        L = P.Lin(P.G1(), J, s, 0.0, True, ncell, m=(m or M(J)) * ncell // 240)
        U = L.steady(); e = L.eig()
        # linear answer of the drain density to a clock through the top gate: h_ref swings by a everywhere; the lead follows it (H0 at t, H0m and h_ref at t + dt/2)
        eps = 1e-7; w = C.W0; one = torch.ones(1, L.n, dtype=torch.float64); UU = torch.cat([U, U], 0); pm = torch.tensor([eps, -eps], dtype=torch.float64); z = torch.zeros(2, dtype=torch.float64)
        st.mid = z; b0 = L.phi(UU, sC=pm)                                       # H0 at the start of the step
        st.mid = pm; b1 = L.phi(UU, dR=pm[:, None] * one, dr0=pm)               # H0m and h_ref at its middle
        d = lambda r: ((r[0] - r[1]) / (2 * eps)).numpy()
        b = d(b0) + d(b1) * np.exp(0.5j * w * L.dt)
        X = np.linalg.solve(np.exp(1j * w * L.dt) * np.eye(L.N) - L.A, b.astype(complex))
        ans = complex(X[L.n - 1]) - 1.0                                         # the read takes h - h_ref at the drain, and h_ref swings there too
        return dict(R=R, J=J, level=s, cells=ncell, m=L.m if hasattr(L, "m") else (m or M(J)), growth=e["sigma"], omega=e["omega"], growth_near_clock=e["sigma_f"], omega_near_clock=e["omega_f"], Newton=L.res, answer=[ans.real, ans.imag], size=abs(ans))
    finally:
        VH.step_RMp = used


if __name__ == "__main__":
    out = []; T0 = 1.0 / C.F0
    print("growth: rate per time unit (0.24735 ps) of the mode that dies last or grows; slots to 1 %: time in which it falls to 1 %, in slots of 58.58 units; size: linear answer per unit of the clock")
    print("| J | contact | level | growth rate | frequency / clock | slots to 1 % | linear size per unit of clock |\n|---|---|---|---|---|---|---|")
    for J in (0.123, 0.119222, 0.059611):
        for R in (0.0, 20.0, 57.2, 65.0, 100.0):
            for s in (0.0, -0.20, 0.40):
                r = state(R, J, s); out.append(r)
                g = r["growth"]
                print("| %.6f | %g | %+.2f | %+.5f | %.3f | %s | %.4f |" % (J, R, s, g, r["omega"] / C.W0, "%.2f" % (math.log(100) / -g / P.SLOT) if g < 0 else "grows", r["size"]), flush=True)
    os.makedirs(os.path.join(HERE, "raw"), exist_ok=True)
    json.dump(dict(what="linearised step of contact_second.py with a contact: growth rate of the leading mode and linear answer to a clock through the top gate", rows=out), open(os.path.join(HERE, "raw", "eig2.json"), "w"), indent=1)
