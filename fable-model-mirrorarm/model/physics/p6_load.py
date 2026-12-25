# -*- coding: utf-8 -*-
"""P6(b): what a 1-THz line sees at the clock gates of an arm (linear, kinetic, 353 K, side contact with the strip's loss).
Charge on the top gate per area: over an S stretch  s = C0 V/2 + e n1/2 ;  over the gap (bottom gate 10 nm away)  s = C0 V/3 + 2 e n1/3   (from n1 = sum of plate charges, S gates and bottom gate at rest).
I = -i w W integral s dx (one half);  Y = I/V.  The two halves carry opposite voltages, so a balanced line sees 2/Y.
Check: (1/2) |V|^2 Re Y must be the power that the sheet takes (computed by the work of the clock's potential on the density, p6_numbers.py)."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from p1_contact import loss
from p1_arm import ARMS

E, EPS0 = 1.602176634e-19, 8.8541878128e-12
C0, N0, W0, U0 = 3.32 * EPS0 / 5e-9, 1e16, 2 * math.pi * 1e12, 58.31e-3
F1 = ka.F_of(1.0, 353.0)
u1 = (1 + ka.G_S * F1) / F1                                               # potential energy (in E_F/2) for a clock of size 1
out = {}
print("gate voltage for a clock of size 1: %.1f mV" % (2 * u1 * U0 * 1e3))
for nm, a, s in (("MC1", 0.155, 0.91), ("MC2", 0.165, 0.91), ("M0 c220", 0.140, 0.92)):
    ln, si, so, lc, gc = ARMS[nm]
    for b in (0, 1):
        rg = ka.arm(ln, si[b], so[b], lc, scale=s)
        ex = [0.0] * len(rg)
        ex[0] = loss(1 + si[b])
        v, pr = ka.solve(rg, 1.0, "odd", drives=("V",), full=True, iso=True, extra=ex)
        V = 2 * u1 * U0                                                     # volts at a clock of size 1
        x, h, top = pr["x"] * 1e-9, pr["h"][:, 0], np.array([rg[i]["top"] for i in pr["reg"]])
        gap = top > 1.1
        sig = np.where(gap, C0 * V / 3 + 2 * E * N0 * h / 3, C0 * V / 2 + E * N0 * h / 2)
        Yw = -1j * W0 * np.trapezoid(sig, x) / V                            # S per m of width
        U = -u1 * top * U0 * E
        pw = 0.5 * W0 * abs(np.trapezoid(U * np.imag(h) * N0, x))
        for W in (0.686, 1.0, 3.0):
            Y = Yw * W * 1e-6
            Zb = 2 / Y
            res = {}
            for Z0 in (50, 100, 150):
                r = abs((Zb - Z0) / (Zb + Z0)) ** 2
                res[Z0] = 1 - r
            P = abs(V * a) ** 2 * Y.real                                    # both halves, peak voltage V a
            out["%s bit %d W %.3f" % (nm, b, W)] = dict(Y=[Y.real, Y.imag], Z_balanced=[Zb.real, Zb.imag], taken={str(k): v for k, v in res.items()}, P=P)
            print("%-8s bit %d clock %.3f W %.3f um: gate %.0f mV, current per half %.2f mA (peak), balanced load %.0f %+.0fi ohm ; share of the arriving power that enters: 50 ohm %.2f, 100 ohm %.2f, 150 ohm %.2f ; power %.1f uW (by the sheet's work %.1f)" % (
                nm, b, a, W, V * a * 1e3, abs(Y) * V * a * 1e3, Zb.real, Zb.imag, res[50], res[100], res[150], P * 1e6, 2 * pw * a * a * W * 1e-6 * 1e6))
json.dump(out, open(os.path.join(HERE, "p6_load.json"), "w"), indent=1)
