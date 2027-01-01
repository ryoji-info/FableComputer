# -*- coding: utf-8 -*-
"""pairfast.py (lane pump, Part VIII): one pumped pair of Part IV, many runs at once, with an integrator of my own.

The circuit is Part IV's (MODEL.md, Sections 3 to 5 and 9), with one simplification: the short stub (R_k = 1 ohm, 0.1333 fF, 1.33 pH) is a
capacitor of 0.1333 fF at the pad, so the pad is the place where the seed enters and where the level is read.
State per run (9): [vb, vj+, ix+, vp+, iL+, vj-, ix-, vp-, iL-].  Units V, mA, fF, kohm, nH, ps.
Numerics (different from Part IV's leapfrog and trapezoidal rule): the linear circuit, contacts and delays included, is propagated by its exact
matrix exponential over one step; the diode's current enters with the second-order exponential Adams-Bashforth rule; the supply and the seed are
held at their mid-step values; every noise source is a kick at mid-step, carried on by the exponential over half a step.
Noise as Part IV: thermal noise of rho (two), R_L (two), R_b at 353 K, full shot noise of the two conduction currents; 'scale' multiplies every power.
A load may hang on each pad: conductance GL (mS, with its thermal noise) and capacitance CL (fF).
Factor m of a smaller pair (every impedance times m): not a new circuit; run it with the seed times m and the noise power times m (voltages stay, currents are divided by m).
"""
import math

import numpy as np
from scipy.linalg import expm

import p4_cellbase as cellbase
import p4_rtdiv as rtdiv

KB, QE, TEMP = 1.380649e-23, 1.602176634e-19, 353.0
FD = cellbase.F_CARRIER                                                       # 1.076 THz
W = 2 * math.pi * FD
SLOT4 = 14.5                                                                  # Part IV's slot, ps

_IV = rtdiv.variant(*cellbase.IV)
_V0, _DV, _NT = -1.5, 2.5e-4, 20001                                           # table of the diode law, -1.5 ... 3.5 V
_TAB = rtdiv.J(_V0 + _DV * np.arange(_NT), _IV)
_DTAB = np.append(np.diff(_TAB), 0.0)


def J(v):
    """current of the full device, mA (table with linear interpolation, step 0.25 mV)"""
    u = (v - _V0) * (1.0 / _DV)
    i = u.astype(np.int32)
    return _TAB[i] + (u - i) * _DTAB[i]


CELL = dict(area=cellbase.CELL_F["area"], Cd=cellbase.CELL_F["cd"] * cellbase.CELL_F["area"], tau_d=cellbase.CELL_F["tau_d"], rho=cellbase.CELL_F["rho"],
            Rb=cellbase.CELL_F["Rb"], Cb=cellbase.CELL_F["Cb"], Lodd=cellbase.CELL_F["Lodd"], kL=cellbase.CELL_F["kL"], RL=cellbase.CELL_F["RL"],
            Cp=cellbase.CELL_F["Cp"], Cs=2.0 / (100.0 * 150.0) * 1e3)         # Cs: the whole stub, l / (Z0 s) = 0.1333 fF


class Pair:
    def __init__(self, B, dt=0.005, noise=0.0, seed=1, shot=True, thermal=True, fano=1.0, GL=0.0, CL=0.0, **over):
        """noise: factor on every noise power (scalar or one value per run); 1 = the 1-THz-class cell at 353 K"""
        c = dict(CELL)
        c.update(over)
        self.c, self.B, self.dt = c, B, dt
        self.GL, self.CL = GL, CL
        rho, Rb, Cb, Cd, RL = c["rho"], c["Rb"], c["Cb"], c["Cd"], c["RL"]
        Cpt = c["Cp"] + c["Cs"] + CL
        Lh = c["Lodd"] / (1 + c["kL"])
        Li = np.linalg.inv(np.array([[Lh, -c["kL"] * Lh], [-c["kL"] * Lh, Lh]]))
        A = np.zeros((9, 9))
        A[0, 0] = -1 / (Rb * Cb)
        for h in (0, 1):
            j, i, p, l = 1 + 4 * h, 2 + 4 * h, 3 + 4 * h, 4 + 4 * h
            for col, s in ((0, 1.0), (j, -1.0), (p, -1.0)):                    # current through the contact: (vb - vj - vp) / rho
                A[0, col] -= s / (rho * Cb)
                A[j, col] += s / (rho * Cd)
                A[p, col] += s / (rho * Cpt)
            A[j, i] -= 1 / Cd
            A[i, i] -= 1 / c["tau_d"]
            A[p, l] -= 1 / Cpt
            A[p, p] -= GL / Cpt                                                # 1 mS = 1/kohm; V/ps = mA/fF
            for h2 in (0, 1):
                A[l, 3 + 4 * h2] += Li[h, h2]
                A[l, 4 + 4 * h2] -= RL * Li[h, h2]
        self.A = A
        E, Eh, I9 = expm(A * dt), expm(A * dt / 2), np.eye(9)
        Ai = np.linalg.inv(A)
        F1 = Ai @ (E - I9)                                                     # integral of exp(A s) ds
        F2 = Ai @ (F1 / dt - I9)                                               # weight of (N_n - N_n-1)
        bN = np.zeros((9, 2))
        jd = c.get("jd", 0.0)                                                   # relative difference of the two diodes' currents (option, 0 in every counted run)
        bN[2, 0], bN[6, 1] = c["area"] * (1 + 0.5 * jd) / c["tau_d"], c["area"] * (1 - 0.5 * jd) / c["tau_d"]
        bV = np.zeros(9)
        bV[0] = 1 / (Rb * Cb)
        bS = np.zeros(9)
        bS[3], bS[7] = 1 / Cpt, -1 / Cpt                                       # seed: +i into the + pad, -i into the - pad
        self.fV, self.fS = F1 @ bV, F1 @ bS
        # kicks: columns shot+, shot-, rho+, rho-, RL+, RL-, Rb (and GL+, GL-)
        K = np.zeros((9, 9 if GL else 7))
        K[1, 0] = K[5, 1] = -1 / Cd                                            # times sqrt(q |ix| dt)
        kT = KB * TEMP
        e = lambda R: math.sqrt(2 * kT * R * 1e3 / 1e-12)                      # V per root ps, R in kohm: integral of e over dt has rms e sqrt(dt)
        sq = math.sqrt(dt)
        for h in (0, 1):
            K[0, 2 + h] -= e(rho) * sq / rho / Cb
            K[1 + 4 * h, 2 + h] += e(rho) * sq / rho / Cd
            K[3 + 4 * h, 2 + h] += e(rho) * sq / rho / Cpt
            for h2 in (0, 1):
                K[4 + 4 * h2, 4 + h] += Li[h2, h] * e(RL) * sq
            if GL:
                K[3 + 4 * h, 7 + h] = math.sqrt(2 * kT * GL * 1e-3 * 1e-12) * 1e15 * sq / Cpt       # charge kick in fC over fF
        K[0, 6] = e(Rb) * sq / (Rb * Cb)
        if not thermal:
            K[:, 2:] = 0.0
        self.shotk = math.sqrt(fano * QE * 1e-3 * 1e-12 * dt) * 1e15 if shot else 0.0               # sqrt(q |ix| dt) in fC = V fF, |ix| in mA
        self.nk = K.shape[1]
        N1, N2 = (F1 + F2) @ bN, -F2 @ bN
        self.M = np.concatenate([E, N1, N2, Eh @ K], 1).T.copy()               # [9 + 2 + 2 + nk, 9]
        self.noise = None
        if np.any(np.asarray(noise) > 0):
            self.noise = np.sqrt(np.broadcast_to(np.asarray(noise, float), (B,))).reshape(B, 1).copy()
            self.noisy = bool(np.any(self.noise > 0))
        self.rng = np.random.Generator(np.random.SFC64(seed))
        self.U = np.zeros((B, 9 + 4 + self.nk))
        self.n = 0
        self.t = 0.0

    @property
    def x(self):
        return self.U[:, :9]

    def step(self, vclk, sc=None, ss=None):
        """one step; vclk: supply at mid-step (scalar or [B]); seed current into the + pad at mid-step: sc (mA), scalar or [B]"""
        U = self.U
        if self.n == 0:
            n0 = self.nonlin()
            U[:, 11:13] = n0
            U[:, 9:11] = n0
        if self.noise is not None:
            z = self.rng.standard_normal((self.B, self.nk), dtype=np.float32)
            z = z * self.noise
            z[:, 0] *= self.shotk * np.sqrt(np.abs(U[:, 2]))
            z[:, 1] *= self.shotk * np.sqrt(np.abs(U[:, 6]))
            U[:, 13:] = z
        X = U @ self.M if self.noise is not None else U[:, :13] @ self.M[:13]
        X += np.multiply.outer(vclk, self.fV) if np.ndim(vclk) else vclk * self.fV
        if sc is not None:
            X += np.multiply.outer(sc, self.fS) if np.ndim(sc) else sc * self.fS
        U[:, 11:13] = U[:, 9:11]
        U[:, :9] = X
        U[:, 9:11] = self.nonlin()
        self.n += 1
        self.t = self.n * self.dt

    def nonlin(self):
        """full-device current at the two junctions"""
        return J(self.U[:, (1, 5)])

    def odd(self):
        return 0.5 * (self.U[:, 3] - self.U[:, 7])

    def even(self):
        return 0.5 * (self.U[:, 3] + self.U[:, 7])

    def i_supply(self, vclk):
        """mA from the supply source at the present time"""
        return (vclk - self.U[:, 0]) / self.c["Rb"]


def edge(t, tc, E):
    """raised cosine from 0 to 1, centred at tc, of length E"""
    y = min(max((t - tc) / E + 0.5, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * y)


def window(t, t_on, t_off, E, Eoff=None):
    return edge(t, t_on, E) - (edge(t, t_off, Eoff or E) if t_off is not None else 0.0)


def clean():
    """values of the merged cell against Part IV's specification"""
    return dict(CELL)
