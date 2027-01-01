# -*- coding: utf-8 -*-
"""pairstub.py (lane pump): pairfast.Pair with the short stub of Part IV's cell kept as a line and with a strip at its far end.
pairfast.py merges the stub (R_k = 1 ohm, 0.1333 fF, 1.333 pH) into the pad.  That is right for Part IV's own cell, where nothing hangs at the stub's end.  When a read strip of 1.7 to 1.8 fF (times m) hangs there it is not:
found on 27 December 2026 with the joined kinetic runs.  The stub's inductance then changes how strongly the pump, at twice the carrier, reaches the junctions.
State per run (13): [vb, (vj, ix, vp, iL, iS, vB) of the + half, the same of the - half].  vp: tank node ; iS: current from the tank node through R_k and the stub's inductance ; vB: far end of the stub, where strip, arms (GL, CL) and seed are and where the level is read.
Half of the stub's 0.1333 fF stands at each end.  Numerics, noise and units as pairfast.py (R_k has its thermal noise too)."""
import math

import numpy as np
from scipy.linalg import expm

import pairfast as pf

KB, QE, TEMP = pf.KB, pf.QE, pf.TEMP
LS = 100.0e-3 * 2.0 / 150.0                                                   # nH: Z0 l / s
RK = 0.001                                                                     # kohm
N = 13


class PairS(pf.Pair):
    def __init__(self, B, dt=0.005, noise=0.0, seed=1, shot=True, thermal=True, fano=1.0, GL=0.0, CL=0.0, CB=0.0, Ls=LS, **over):
        """CB: capacitance of the strip at the far end (fF, in the circuit's scale, that is times m) ; Cp in 'over' is what stays at the tank node ; CL, GL: the arms, also at the far end"""
        c = dict(pf.CELL)
        c.update(over)
        self.c, self.B, self.dt = c, B, dt
        rho, Rb, Cb, Cd, RL = c["rho"], c["Rb"], c["Cb"], c["Cd"], c["RL"]
        Ca, Ce = c["Cp"] + 0.5 * c["Cs"], CB + CL + 0.5 * c["Cs"]
        Lh = c["Lodd"] / (1 + c["kL"])
        Li = np.linalg.inv(np.array([[Lh, -c["kL"] * Lh], [-c["kL"] * Lh, Lh]]))
        A = np.zeros((N, N))
        A[0, 0] = -1 / (Rb * Cb)
        ix = lambda h, k: 1 + 6 * h + k                                        # k: 0 vj, 1 ix, 2 vp, 3 iL, 4 iS, 5 vB
        for h in (0, 1):
            j, i, p, l, s, b = [ix(h, k) for k in range(6)]
            for col, sg in ((0, 1.0), (j, -1.0), (p, -1.0)):
                A[0, col] -= sg / (rho * Cb)
                A[j, col] += sg / (rho * Cd)
                A[p, col] += sg / (rho * Ca)
            A[j, i] -= 1 / Cd
            A[i, i] -= 1 / c["tau_d"]
            A[p, l] -= 1 / Ca
            A[p, s] -= 1 / Ca
            A[s, p] += 1 / Ls
            A[s, b] -= 1 / Ls
            A[s, s] -= RK / Ls
            A[b, s] += 1 / Ce
            A[b, b] -= GL / Ce
            for h2 in (0, 1):
                A[l, ix(h2, 2)] += Li[h, h2]
                A[l, ix(h2, 3)] -= RL * Li[h, h2]
        self.A = A
        E, Eh, I = expm(A * dt), expm(A * dt / 2), np.eye(N)
        Ai = np.linalg.inv(A)
        F1 = Ai @ (E - I)
        F2 = Ai @ (F1 / dt - I)
        bN = np.zeros((N, 2))
        jd = c.get("jd", 0.0)
        bN[ix(0, 1), 0], bN[ix(1, 1), 1] = c["area"] * (1 + 0.5 * jd) / c["tau_d"], c["area"] * (1 - 0.5 * jd) / c["tau_d"]
        bV, bS = np.zeros(N), np.zeros(N)
        bV[0] = 1 / (Rb * Cb)
        bS[ix(0, 5)], bS[ix(1, 5)] = 1 / Ce, -1 / Ce
        self.fV, self.fS = F1 @ bV, F1 @ bS
        nk = 11 if GL else 9
        K = np.zeros((N, nk))                                                  # shot+-, rho+-, RL+-, Rb, Rk+-, (GL+-)
        kT = KB * TEMP
        e = lambda R: math.sqrt(2 * kT * R * 1e3 / 1e-12)
        sq = math.sqrt(dt)
        for h in (0, 1):
            K[ix(h, 0), h] = -1 / Cd
            K[0, 2 + h] -= e(rho) * sq / rho / Cb
            K[ix(h, 0), 2 + h] += e(rho) * sq / rho / Cd
            K[ix(h, 2), 2 + h] += e(rho) * sq / rho / Ca
            for h2 in (0, 1):
                K[ix(h2, 3), 4 + h] += Li[h2, h] * e(RL) * sq
            K[ix(h, 4), 7 + h] = e(RK) * sq / Ls
            if GL:
                K[ix(h, 5), 9 + h] = math.sqrt(2 * kT * GL * 1e-3 * 1e-12) * 1e15 * sq / Ce
        K[0, 6] = e(Rb) * sq / (Rb * Cb)
        if not thermal:
            K[:, 2:] = 0.0
        self.shotk = math.sqrt(fano * QE * 1e-3 * 1e-12 * dt) * 1e15 if shot else 0.0
        self.nk = nk
        self.M = np.concatenate([E, (F1 + F2) @ bN, -F2 @ bN, Eh @ K], 1).T.copy()
        self.noise = None
        if np.any(np.asarray(noise) > 0):
            self.noise = np.sqrt(np.broadcast_to(np.asarray(noise, float), (B,))).reshape(B, 1).copy()
        self.rng = np.random.Generator(np.random.SFC64(seed))
        self.U = np.zeros((B, N + 4 + nk))
        self.n, self.t = 0, 0.0

    @property
    def x(self):
        return self.U[:, :N]

    def step(self, vclk, sc=None, ss=None):
        U = self.U
        if self.n == 0:
            n0 = self.nonlin()
            U[:, N + 2:N + 4] = n0
            U[:, N:N + 2] = n0
        if self.noise is not None:
            z = self.rng.standard_normal((self.B, self.nk), dtype=np.float32) * self.noise
            z[:, 0] *= self.shotk * np.sqrt(np.abs(U[:, 2]))
            z[:, 1] *= self.shotk * np.sqrt(np.abs(U[:, 8]))
            U[:, N + 4:] = z
            X = U @ self.M
        else:
            X = U[:, :N + 4] @ self.M[:N + 4]
        X += np.multiply.outer(vclk, self.fV) if np.ndim(vclk) else vclk * self.fV
        if sc is not None:
            X += np.multiply.outer(sc, self.fS) if np.ndim(sc) else sc * self.fS
        U[:, N + 2:N + 4] = U[:, N:N + 2]
        U[:, :N] = X
        U[:, N:N + 2] = self.nonlin()
        self.n += 1
        self.t = self.n * self.dt

    def nonlin(self):
        return pf.J(self.U[:, (1, 7)])

    def odd(self):
        return 0.5 * (self.U[:, 6] - self.U[:, 12])

    def even(self):
        return 0.5 * (self.U[:, 6] + self.U[:, 12])

    def odd_tank(self):
        """level at the tank node, where the latch hangs"""
        return 0.5 * (self.U[:, 3] - self.U[:, 9])

    def i_supply(self, vclk):
        return (vclk - self.U[:, 0]) / self.c["Rb"]


_plain = pf.Pair


def make(B, **k):
    """pf.Pair for a cell without a strip at the stub's end, PairS if 'CB' is given"""
    return PairS(B, **k) if "CB" in k else _plain(B, **k)


if __name__ == "__main__":
    # test against Part IV's integrator with a capacitor at the stub's end (its own argument CpadB), no noise: levels after one slot for a seed of one count, and the noise as a current
    import json
    import os
    import time
    import pumplib as pl
    import seqlib as sq
    import u3_counts as u3
    pf.Pair = make
    T0, rows = time.time(), []
    C4 = 1.7844
    for p in (0.15, 0.20, 0.25, 0.30, 0.40):
        for uA in (80.38, 54.21):
            c = u3.seqc(0.94, p, 1.5, 1, 1.0)
            S = uA * 1e-3 * np.exp(1j * math.radians(5.0)) * np.array([[1.0, -1.0]])
            a = sq.run_seq(c, S, noise=0.0, CB=C4, Cp=pf.CELL["Cp"] - C4)[0]
            b = sq.run_seq(c, S, noise=0.0, engine="p4", CpadB=C4, Cp=pf.CELL["Cp"] - C4)[0]
            g = sq.run_seq(c, S, noise=0.0)[0]
            rows.append(dict(pump=p, uA=uA, mine_mV=float(abs(a[0]) * 1e3), part4_mV=float(abs(b[0]) * 1e3), apart_mV=float(abs(a[0] - b[0]) * 1e3), stub_merged_mV=float(abs(g[0]) * 1e3)))
            print("%2.0f %% pump, seed %.1f uA, 1.784 fF at the stub's end: mine %.1f mV, Part IV's integrator %.1f mV, phasors apart by %.1f mV ; the same capacitance in the tank %.1f mV ; %.0f s" % (100 * p, uA, rows[-1]["mine_mV"], rows[-1]["part4_mV"], rows[-1]["apart_mV"], rows[-1]["stub_merged_mV"], time.time() - T0), flush=True)
    lin = []
    for p in (0.20, 0.25):
        c = pl.case(V=0.94, p=p, E=1.5, tc=3.75, tr=10.0)
        a = pl.linear(c, B=8000, eps=1e-5, seed=5, CB=C4, Cp=pf.CELL["Cp"] - C4)
        b = pl.linear(c, engine="p4", B=2000, eps=1e-5, seed=6, CpadB=C4, Cp=pf.CELL["Cp"] - C4)
        lin.append(dict(pump=p, mine_uA=a["sigma_uA"], part4_uA=b["sigma_uA"], phase_deg=[a["phi0_deg"], b["phi0_deg"]]))
        print("%2.0f %% pump: noise as a current %.2f uA (mine, 8,000 runs), %.2f uA (Part IV's integrator, 2,000 runs: +- %.2f) ; best phase %.1f and %.1f deg ; %.0f s" % (100 * p, a["sigma_uA"], b["sigma_uA"], b["sigma_uA"] / math.sqrt(4000), a["phi0_deg"], b["phi0_deg"], time.time() - T0), flush=True)
    json.dump(dict(what=__doc__.split("\n")[0], levels=rows, noise=lin), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pairstub.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
