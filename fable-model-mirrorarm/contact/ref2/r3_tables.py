# -*- coding: utf-8 -*-
"""R3: linear solution (lin_cell.py / lin_swing.py), small clock at 1 THz through the top gate (reference subagent, second part, 23 December 2026).

 cases   the held cases of R2 at a small clock: sizes, angle, wave for unequal bits (D) per unit clock, both designs
 (a)     D(a)/D(0) for the contact law R(bit) = R x (0.80 or 1.40)^(-a), a = 0 ... 0.7
 (b)     the same with the clock's swing larger for the denser bit.  Four ways:
           'whole'    the answer of each bit times 0.966 / 1.049, as p1_bits.py does (the clock as a whole larger for the denser bit)
           'S1'       the factor only where the density is shifted, that is under the source-side S gate
           'sheet'    the factor of the place everywhere (also 1.081 in the gap)
           'voltage'  one gate voltage taken as a force, C_t/C: the same over both S stretches for both bits, 4/3 in the gap
         always over D with one R for both bits and Part VI's clock
Readings of the wall: 'half' without drift (as the density form gives), two conditions with drift.  Writes r3_tables.json and r3_tables.md.  The drift J = 0.123 is in r3_drift.py."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS

S1 = 1j * LC.W0
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)
CON = (57.2, 65.0, 100.0, 150.0, 200.0)
AS = (0.0, 0.1, 0.2, 0.26, 0.3, 0.4, 0.5, 0.6, 0.7)
JD = 0.5 * LC.JTH
NAMES = ("uniform", "sheet S1", "sheet", "voltage", "end")
F = {"N": "half", "D": "dens"}
cells = {(d, b): LS.CellW(LEV[b], J, NAMES) for d, J in (("N", 0.0), ("D", JD)) for b in (0, 1)}
sol = {}


def ans(d, b, R):
    """answers y of one bit for the five profiles"""
    k = (d, b, round(R, 9))
    if k not in sol:
        sol[k] = cells[d, b].clock(S1, R / LC.ZU, F[d])[0][0]
    return sol[k]


L, out = [], dict(note="R3, linear solution at a small clock; meaning: r3_tables.py", contacts=CON, exponents=AS, drift_D=JD, factors=[LS.Q0, LS.Q1], factor_gap=LS.sheet(LC.G_G), cases=[], ratio={}, D0={})
P = L.append
# ---------------------------------------------------------------- the held cases at a small clock
P("**The cases of R2 at a small clock** (per unit clock; size of bit 0 / size of bit 1, phase of bit 1 against bit 0 in degrees, wave for unequal bits, in brackets over one R for both bits).\n")
P("| contact | R of the bits | no drift | drift 0.05975 |")
P("|---|---|---|---|")
for R, a in [(65.0, 0.0)] + [(r, x) for x in (0.26, 0.5) for r in CON]:
    r = [R * n ** -a for n in DEN]
    t = []
    for d in "ND":
        z = [ans(d, b, r[b])[0] for b in (0, 1)]
        z0 = [ans(d, b, R)[0] for b in (0, 1)]
        D, D0 = abs(z[1] - z[0]), abs(z0[1] - z0[0])
        out["cases"].append(dict(design=d, R=R, law=a, R_bit=r, Z=[[v.real, v.imag] for v in z], size0=abs(z[0]), size1=abs(z[1]), angle_deg=float(np.degrees(np.angle(z[1] / z[0]))), unequal=D, over_one_R=D / D0))
        t.append("%.4f / %.4f, %+.2f, **%.4f** (%.2f)" % (abs(z[0]), abs(z[1]), np.degrees(np.angle(z[1] / z[0])), D, D / D0))
    P("| %g%s | %.1f / %.1f | %s | %s |" % (R, "" if a == 0 else ", a = %g" % a, *r, *t))
# ---------------------------------------------------------------- (a), (b)
title = {"plan": "(a) The clock as Part VI has it (the same swing at every point, both bits)", "whole": "(b1) The clock as a whole 0.966 for bit 0 and 1.049 for bit 1 (the factors of the physics check, used as p1_bits.py uses them)",
         "S1": "(b2) The same factors, but only where the density is shifted (under the source-side S gate)", "sheet": "(b3) The factor of the place everywhere: 0.966 / 1.049 under the source-side S gate, 1.081 in the gap, 1 under the drain-side S gate",
         "voltage": "(b4) One gate voltage taken as a force: the same over both S stretches for both bits, 4/3 of it in the gap",
         "end": "For comparison, not Part VI's clock: the clock at the source end only, one swing for both bits (the feed of the physics check's line), over the same feed with one R"}
for kind in ("plan", "whole", "S1", "sheet", "voltage", "end"):
    P("\n**%s.** Wave for unequal bits over its value with one R for both bits%s.\n" % (title[kind], "" if kind in ("plan", "end") else " and Part VI's clock"))
    P("| R (ohm um) | " + " | ".join("a = %g" % a for a in AS) + " |")
    P("|---" * (len(AS) + 1) + "|")
    for d in "ND":
        for R in CON:
            def D(a, k):
                z = []
                for b in (0, 1):
                    y = ans(d, b, R * DEN[b] ** -a)
                    z.append({"plan": y[0], "whole": y[0] * (LS.Q0, LS.Q1)[b], "S1": y[1], "sheet": y[2], "voltage": y[3], "end": y[4] + cells[d, b].wL[4]}[k])
                return abs(z[1] - z[0]), abs(z[0]), abs(z[1]), float(np.degrees(np.angle(z[1] / z[0])))
            base = D(0.0, "end" if kind == "end" else "plan")[0]
            v = [D(a, kind)[0] / base for a in AS]
            out["ratio"]["%s|%s|%g" % (kind, d, R)] = v
            out["D0"]["%s|%s|%g" % (kind, d, R)] = [D(a, kind)[0] for a in AS]
            P("| %s, %g | " % ({"N": "no drift", "D": "drift"}[d], R) + " | ".join("%.2f" % x for x in v) + " |")
json.dump(out, open(os.path.join(HERE, "r3_tables.json"), "w"), indent=1)
open(os.path.join(HERE, "r3_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
