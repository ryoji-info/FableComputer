# -*- coding: utf-8 -*-
"""The linear cell of lin_cell.py with another profile of the clock (reference subagent, second part, 23 December 2026).

Part VI: h_ref(x, t) = h_s(x) + a exp(s t) at every point.  Here  h_ref = h_s + a w(x) exp(s t)  with w(x) chosen:
   'uniform'   w = 1                                Part VI's clock through the top gate
   'end'       w = m K(0) / (m K)(x)                no force inside the cell: only the source end asks for the clock's swing (Part VI's other feed, and the feed of the physics check's line)
   'sheet'     w = [g/(1+g)] / [g_S/(1+g_S)]        one gate voltage, turned into a density at each place with the capacitance of the sheet in series with those of the gates; g = C_q/C at the place.
                                                    0.966 at density 0.8, 1.049 at 1.4 (the two factors of the physics check), 1.081 in the gap, 1 over the S gates at density 1
   'sheet S1'  the same under the source-side S gate only (w = 1 in the gap and under the drain-side gate)
   'to gap'    as 'uniform' up to the middle of the gap, beyond it no force: used to split the answer into its parts (source end, force at b0, force at b1)
   'voltage'   w = (C_t/C)(x)/(C_t/C)_S  (m K)_S/(m K)(x)      one gate voltage as a force: the force of the clock is the gradient of e V C_t/C, which is the same over both S stretches whatever their
                                                    density, and 4/3 of it in the gap (C_t: capacitance of the top gate, C: of all gates)
The force of the clock inside the cell is (h/m) d(m K w)/dx.  Nothing else is changed.  Several profiles are solved at once.
Read: y = h(L) - h_ref(L), or the density itself, y + w(L)."""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
from lin_cell import *          # noqa


def sheet(g):
    return g / (1 + g) / (LC.G_S / (1 + LC.G_S))


Q0, Q1 = sheet(LC.G_S * math.sqrt(0.8)), sheet(LC.G_S * math.sqrt(1.4))          # 0.966 and 1.049

MKS = float(LC.K_of(1.0, LC.G_S))                                                 # m K over an S stretch at density 1


def w_of(name, hs, m, K, g1, mK0, x):
    if name == "uniform":
        return np.ones_like(hs)
    if name == "end":
        return mK0 / (m * K)
    if name == "sheet":
        return sheet(g1 * np.sqrt(hs))
    if name == "sheet S1":
        return sheet(LC.G_S * np.sqrt(hs))                           # at density 1 this is 1 whatever the gates: only the shift of the density counts
    if name == "to gap":                                           # the clock's force at the edge of the bit gate (b0) is there, the one at b1 is not
        mid = 0.5 * (LC.B0 + LC.B1)
        return np.where(x <= mid, 1.0, float(LC.K_of(1.0, LC.G_G)) / (m * K))
    if name == "voltage":
        return (g1 / LC.G_S) * MKS / (m * K)                         # C_t/C goes as 1/C, so as g1
    raise ValueError(name)


class CellW(LC.Cell):
    def __init__(self, sig, J=0.0, names=("uniform",), M=16, fine=1.0, passive_stress=False, forces=None):
        """forces: optional, one entry per profile: None or a set of the joints ('b0', 'b1', 'inside') whose force is kept; used to split the answer into its parts"""
        super().__init__(sig, J, M, fine, passive_stress)
        self.names = names
        M, n1 = self.M, self.M + 1
        self.w = {q: [w_of(q, h, m, K, p[2], self.mK0, x) for h, m, K, p, x in zip(self.hs, self.m, self.K, self.pc, self.x)] for q in names}
        cols = []
        for q in names:
            w = self.w[q]
            b = np.zeros(self.n)
            if J > 0:
                P = LC.down(M, M)
                for j in range(self.nP):
                    a = 3 * n1 * j
                    b[a + n1 + 1:a + n1 + 1 + M] = P @ (self.hb[j] / self.m[j] * (self.D[j] @ (self.m[j] * self.K[j] * w[j])))
                    if j:
                        b[a + 2 * n1] = self.hb[j][0] * (self.K[j][0] * w[j][0] - self.K[j - 1][-1] * w[j - 1][-1])
            else:
                P = LC.down(M, M - 1)
                for j in range(self.nP):
                    b[j * n1 + 1:j * n1 + M] = P @ ((self.hs[j] / self.m[j]) * (self.D[j] @ (self.m[j] * self.K[j] * w[j])))
                    if j:
                        b[j * n1] = self.hs[j - 1][-1] * self.K[j - 1][-1] * w[j - 1][-1] - self.hs[j][0] * self.K[j][0] * w[j][0]
            cols.append(b)
        self.bw = np.array(cols).T
        self.w0 = np.array([self.w[q][0][0] for q in names])
        self.wL = np.array([self.w[q][-1][-1] for q in names])

    def clock(self, s, Zs, form="dens"):
        """y = h(L) - h_ref(L) per unit clock, [contact, profile]; and the current at the source end"""
        n, M, n1 = self.n, self.M, self.M + 1
        k = len(self.names)
        B = np.zeros((n, 1 + k), complex)
        B[0, 0] = 1.0
        B[:, 1:] = self.bw
        z = np.r_[0.0, self.w0]
        zL = np.r_[0.0, self.wL]
        if self.J > 0:
            U = np.linalg.solve(self.A0 + s * self.A1, B)
            p, eL = self.mK0 * (U[0] - z), U[n - 2 * n1 - 1] - zL
        else:
            nuh = LC.NU0 / (1 + s * LC.TEE)
            A = (s + 1 / LC.TAU) * self.A1 + self.Ai / s + nuh * self.Av + self.fix
            q = np.linalg.solve(A, B)
            q0, qL = q[:n1], q[-n1:]
            P0 = nuh * self.hs[0][0] * (self.D[0][0] @ (q0 / self.hs[0][:, None]))
            p = self.mK0 * (-(self.D[0][0] @ q0) / s - z) - LC.SHARE[form] * self.m[0][0] / self.hs[0][0] * P0
            eL = -(self.D[-1][-1] @ qL) / s - zL
        Zs = np.atleast_1d(np.asarray(Zs, float))[:, None]
        c = -p[None, 1:] / (p[0] + Zs)
        return eL[0] * c + eL[1:], c


if __name__ == "__main__":
    # the profile 'uniform' must give lin_cell.py's clock answer;  'end' plus w(L) must give its answer to a density asked for at the source end (its 'n')
    s = 1j * LC.W0
    Z = np.array([0.0, 57.2, 200.0]) / LC.ZU
    print("profiles: factor of the swing at density 0.8 / 1.4 %.4f / %.4f; in the gap %.4f; m K over S at 0.8 / 1 / 1.4 and in the gap, over m K at density 1: %.4f %.4f %.4f %.4f" % (
        Q0, Q1, sheet(LC.G_G), LC.K_of(0.8, LC.G_S) * math.sqrt(0.8) / MKS, 1.0, LC.K_of(1.4, LC.G_S) * math.sqrt(1.4) / MKS, LC.K_of(1.0, LC.G_G) / MKS))
    for sig in (0.0, -0.2, 0.4):
        for J in (0.0, 0.05975):
            c = CellW(sig, J, ("uniform", "end", "sheet", "sheet S1", "voltage"))
            y, _ = c.clock(s, Z, "half")
            o = c.solve(s)
            r = c.answer(s, Z, "half", o)[0]
            print("level %+.1f J %.5f: uniform against lin_cell.py %.1e; end + w(L) against its answer to the density asked for at the source end %.1e | R 57.2: %s" % (
                sig, J, np.abs(y[:, 0] / r[:, 0] - 1).max(), np.abs((y[:, 1] + c.wL[1]) / r[:, 1] - 1).max(), "  ".join("%s %.4f at %+.1f" % (q, abs(v), np.degrees(np.angle(v))) for q, v in zip(c.names, y[1]))))
