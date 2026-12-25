# -*- coding: utf-8 -*-
"""Second sitting: half.py (with the exact head relation of exacthead.py) plus the exchange of electrons between sheet and metal under a side contact.
A contact with the conductance g per area lets every electron of the sheet leave at the rate Gamma = g / C_q (C_q = quantum capacitance), also when no net current flows; another one comes back from the lead without any drift.
So the current under the contact decays at the rate Gamma:  q_t = ... - Gamma(x) q.  In the units of the plan  Gamma(x) = G(x) dE_F/dn = G(x) v_F^2 / (2 sqrt(h_rest)),  v_F^2/2 = 0.0920,  G(x) = 169.75 / R_total spread over the contact.
Row keys: ex = 1 switches it on (0 = the plan's contact);  exR = total resistance (both halves) used for it, needed only for a middle that is held through R ohm um (then lc = length of the strip, 50 nm if not given).
Import BEFORE anything that imports half; exacthead is imported here."""
import os
import sys
import types

import exacthead

src = exacthead.src
for a, b in (("        self.realany = ", """        ex = np.array([float(r.get("ex", 0.0)) for r in rows])
        exg = np.array([ZU / r["exR"] if r.get("exR") else r.get("gc", 0.0) for r in rows])
        lx = np.array([max(r.get("lc", 50.0 if r.get("exR") else 0.0), 1e-6) for r in rows]) / LU
        px, pxf = stp(self.xc + lx / 2) - stp(self.xc - lx / 2), stp(self.xf + lx / 2) - stp(self.xf - lx / 2)
        self.itx = 1 / self.tau + ex * exg * pxf / (2 * (px * dx).sum(0)) * CEIL ** 2 / 2 / np.sqrt(hsf)
        self.realany = """),
             ("        d -= qi * it\n", "        d -= qi * self.itx[1:-1]\n"),
             ("        d1 -= q1i * it\n", "        d1 -= q1i * self.itx[1:-1]\n"),
             ("- q[0] * it\n", "- q[0] * self.itx[0]\n"),
             ("- q1[0] * it\n", "- q1[0] * self.itx[0]\n"),
             ("- u1 * it\n", "- u1 * self.itx\n"),
             ('"friction": -(dxf0 * q1 * u1).sum(0) * it}', '"friction": -(dxf0 * q1 * u1 * self.itx).sum(0)}')):
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
half = types.ModuleType("half")
half.__file__ = os.path.join(exacthead.HERE, "half.py")
sys.modules["half"] = half
exec(compile(src, "half.py with the exact head relation and the exchange under a contact", "exec"), half.__dict__)
