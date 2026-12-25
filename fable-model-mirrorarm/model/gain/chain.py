# -*- coding: utf-8 -*-
"""Second sitting: closed mirrored cells whose two ends are wired to the outer S gates of the next cell (cell.py's program with a node at each end).

The last grid cell at each end is joined to a wire; the wire has the sheet's potential there, U = m K (h - h_ref) (in units of V0).
 row key load = f : the wire carries a capacitor of f times the plate capacitance of the cell's own outer S gate, other plate at rest:            charge of the wire = f X U
 row key to = j   : the wire at the right (left) end is the gate SoR (SoL) of row j (same batch, j > own index), with the exact electrostatics of the plan's stack:
                       potential on the sheet of j under that gate  + (1 - tS) U W(x),       charge of the wire = tS X U - (1 - tS) int W (h_j - rest) dx          (tS: top gate's share over an S stretch)
                    so the coupling works both ways (the same energy term).  row key zeta (of row j): its input gate covers only the part zeta of the outer stretch, next to the end wall;  the rest of the stretch keeps its own gate.  The gate does not cover the last grid cell of j (the place of its own contact).
 X = (eps/d_S) V0/(e n0) L_So/LU.    row key Rc = resistance (ohm um) between the sheet and the wire at each end.
 The node is passive: density term + u^2/2 is continuous into the wire (whole head kept, both directions), no viscous stress there; leaving fluid takes its velocity with it.
Record: self.U = list of (U_right, U_left) at every time step."""
import math
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import types

_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell.py"), encoding="utf-8").read()
_a = "n1, n2, n3 = 8 * m, 5 * m, 8 * m"
assert _s.count(_a) == 1
cell = types.ModuleType("cell")
cell.__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell.py")
sys.modules["cell"] = cell
exec(compile(_s.replace(_a, "n1, n2, n3 = m if isinstance(m, tuple) else (8 * m, 5 * m, 8 * m)"), "cell.py with free numbers of grid cells", "exec"), cell.__dict__)
from cell import *

V0 = ZU * 1e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)                  # volt


def X_of(ds_nm, length_nm):
    return EPS0 * EPSZ / (ds_nm * 1e-9) * V0 / (E * 1e16) * length_nm / LU


class ChainRun(cell.Run):
    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        g, T, B = self.g, self.T, self.B
        tS = np.array([stack_g(r.get("stack", (5, 5, 5)))[2] for r in rows])
        X = np.zeros(B)
        self.link = []
        for b, r in enumerate(rows):
            if r.get("to") is not None:
                j = r["to"]
                X[b] = tS[j] * X_of(rows[j]["stack"][1], rows[j]["len"][2]) * rows[j].get("zeta", 1.0)
                self.link.append((b, j))
            elif r.get("load"):
                X[b] = r["load"] * X_of(r["stack"][1], r["len"][2])
        self.X, self.on = T(X), torch.tensor(X > 0)
        self.mKl = T(np.stack([g.mK[0], g.mK[-1]]))
        self.dxl = T(np.stack([g.dx[0], g.dx[-1]]))
        self.ff = self.X * self.mKl / (self.dxl + self.X * self.mKl)
        self.rc = T(np.array([r.get("Rc", 0.0) for r in rows]) / ZU)
        self.hs0 = self.hs.clone()
        self.rec_t, self.U = [], []
        if self.link:
            s, d = [b for b, _ in self.link], [j for _, j in self.link]
            self.src, self.dst = torch.tensor(s), torch.tensor(d)
            edge = np.array([g.L[j] - rows[j].get("zeta", 1.0) * (g.L[j] - g.b1[j]) for j in d])[None]          # inner edge of the input gates
            WR, WL = step(g.xc[:, d] - edge), step(-g.xc[:, d] - edge)
            WR[-1], WL[0] = 0.0, 0.0
            WR[: self.n // 2], WL[self.n // 2:] = 0.0, 0.0
            c = (1 - tS[d])[None]
            self.cR, self.cL = T(c * WR / g.mK[:, d]), T(c * WL / g.mK[:, d])
            self.bR, self.bL = T(c * WR * g.dx[:, d]), T(c * WL * g.dx[:, d])

    def wires(self, h, t):
        s = 0.0
        for key, D, _ in self.ch:
            a = self.amp(key, t)
            if a:
                s = s + a * D[[0, -1]]
        return self.mKl * (h[[0, -1]] - self.hs0[[0, -1]]) - s

    def rates(self, h, q, P, t, out):
        U = self.wires(h, t)
        if h is self.h:
            self.rec_t.append(t)
            self.U.append((U[1].clone(), U[0].clone()))
        if self.link:
            self.hs = self.hs0.clone()
            self.hs[:, self.dst] -= self.cR * U[1][self.src] + self.cL * U[0][self.src]
        f = self.ff
        q[0], q[-1] = f[0] * q[1], f[1] * q[-2]
        super().rates(h, q, P, t, out)
        dh, dq, dP = out
        d = 1e-4
        sw = 0.0
        for key, D, _ in self.ch:
            s = (self.amp(key, t + d) - self.amp(key, max(t - d, 0.0))) / (t + d - max(t - d, 0.0))
            if s:
                sw = sw + s * D[[0, -1]]
        add = self.X * sw
        if self.link:
            z = torch.zeros_like(U)
            z[1][self.src] = (self.bR * dh[:, self.dst]).sum(0)
            z[0][self.src] = (self.bL * dh[:, self.dst]).sum(0)
            add = add + z
        w = (1 - f) / self.dxl
        dh[0] = (dh[0] * self.dxl[0] - f[0] * q[1] + (add[0] if isinstance(add, torch.Tensor) else 0.0)) * w[0]
        dh[-1] = (dh[-1] * self.dxl[1] + f[1] * q[-2] + (add[1] if isinstance(add, torch.Tensor) else 0.0)) * w[1]
        for i, face, fx, sg in ((0, 1, 0, -1.0), (-1, -2, -1, 1.0)):
            qi, e = q[face], 0 if i == 0 else 1
            old = P[i] - (0.5 * (1 + f[e]) * qi) ** 2 / h[i]
            new = -0.5 * qi * qi / h[i]
            dq[face] += torch.where(self.on, sg * (new - old) * self.idxf[fx] - self.Hi[fx] * (-self.imf[fx]) * self.rc * qi * self.idxf[fx], torch.zeros_like(qi))
        q[0], q[-1] = 0.0, 0.0
        dq[0], dq[-1] = 0.0, 0.0

    def odd(self):
        """time and odd part of the two wires, (right - left)/2, all steps"""
        return np.array(self.rec_t), np.stack([0.5 * (a - b).numpy() for a, b in self.U])

    def even(self):
        return np.stack([0.5 * (a + b).numpy() for a, b in self.U])


def phasor_at(t, y, tend, f0=F0):
    """1-THz phasor over the period that ends at tend"""
    T0 = 1 / f0
    s = (t > tend - T0 + 1e-9) & (t <= tend + 1e-9)
    return 2j * (y[s] * np.exp(-2j * np.pi * f0 * t[s])[:, None]).mean(0)


def shift_factor(st):
    """shift that a wire potential U (units of V0) makes when it is put on an S gate:  a = U (1 - tS)/K_S"""
    gS, gG, tS, tG = stack_g(st)
    return (1 - tS) / float(K_of(1.0, gS))


def svd2(Z0, Z90, v):
    a, b = Z0 / v, Z90 / v
    M = np.array([[a.real, b.real], [a.imag, b.imag]])
    return np.linalg.svd(M)
