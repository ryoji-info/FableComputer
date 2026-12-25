# -*- coding: utf-8 -*-
"""Second sitting: a capacitor at each end of a mirrored cell, as the load by the S gate of a next cell (wired to the end of the sheet by a contact without resistance; its other plate at rest).
Charge of the sheet's last grid cell plus charge of the capacitor:  d/dt [dx h + X phi] = current that arrives,   phi = m K (h - h_ref),   X = (eps/d_S) V0/(e n0) x (length of the gate)/LU  (plate rule).
So the last cell's 1/dx in the mass equation becomes 1/(dx + X m K), and the voltages that move h_ref at the end add  X d(swing)/dt / (dx + X m K).
Row key: load = length in nm of the loading gate (same width, same distance d_S as the cell's own S gates).
half: half.py (with exacthead.py and exchange.py) with this load.   LoadRun: cell.Run with this load at both ends (mirror geometry).
Import BEFORE anything else that imports half."""
import os
import sys
import types

import numpy as np

import exchange
import cell
from cell import E, EPS0, EPSZ, F0, LU, ZU

V0 = ZU * 1e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)                  # volt


def X_of(ds_nm, length_nm):
    return EPS0 * EPSZ / (ds_nm * 1e-9) * V0 / (E * 1e16) * length_nm / LU


src = exchange.src
for a, b in (("        self.dxf = 0.5 * (dx[1:] + dx[:-1])\n", """        self.XL = np.array([X_of(r["stack"][1], r["load"]) if r.get("load") else 0.0 for r in rows])
        self.idm = self.idx.copy()
        self.idm[-1] = 1 / (dx[-1] + self.XL * self.mK[-1])
        self.dxf = 0.5 * (dx[1:] + dx[:-1])
"""),
             ("sm * CSM / 16 / self.KS * self.idx, ", "sm * CSM / 16 / self.KS * self.idm, "),
             ("        H0 = self.hsf0\n", "        H0 = self.hsf0\n        sw = 0.0\n        Ed = 0.0 if t >= self.ramp else 0.5 * math.pi / self.ramp * math.sin(math.pi * t / self.ramp)\n"),
             ("            ph -= a * pot\n", """            ph -= a * pot
            s_, c_ = math.sin(k * self.w0 * t), math.cos(k * self.w0 * t)
            sw = sw + (Ed * (s_ if c == "s" else c_) + E * k * self.w0 * (c_ if c == "s" else -s_)) * pot[-1]
"""),
             ("        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:-1] - q1[1:]) * idx\n", "        dh, dh1 = (q[:-1] - q[1:]) * self.idm, (q1[:-1] - q1[1:]) * self.idm\n        dh[-1] += self.XL * self.idm[-1] * sw\n")):
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
half = types.ModuleType("half")
half.__file__ = os.path.join(exchange.exacthead.HERE, "half.py")
half.X_of = X_of
sys.modules["half"] = half
exec(compile(src, "half.py with head, exchange and load", "exec"), half.__dict__)


class LoadRun(cell.Run):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        g = self.g
        X = np.array([X_of(r["stack"][1], r["load"]) if r.get("load") else 0.0 for r in g.rows])
        self.ie = []
        for i in (0, -1):
            v = 1 / (g.dx[i] + X * g.mK[i])
            self.idx[i] = self.T(v)
            self.ie.append(self.T(X * v))
        self.loaded = bool(X.any())

    def rates(self, h, q, P, t, out):
        super().rates(h, q, P, t, out)
        if self.loaded:
            d = 1e-4
            for key, D, _ in self.ch:
                s = (self.amp(key, t + d) - self.amp(key, max(t - d, 0.0))) / (t + d - max(t - d, 0.0))
                if s:
                    out[0][0].addcmul_(self.ie[0], D[0], value=s)
                    out[0][-1].addcmul_(self.ie[1], D[-1], value=s)
