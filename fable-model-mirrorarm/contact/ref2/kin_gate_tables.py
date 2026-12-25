# -*- coding: utf-8 -*-
"""R4: the kinetic cell with the clock through the gate, as tables beside the simpler line and the linear solution of Part VI's cell -> kin_gate_tables.md, .json (reference subagent, second part, 23 December 2026).
Input: kin_gate.json (kin_gate.py run); the cell's numbers come from lin_swing.py at the same contacts, 1 THz, no drift, small clock.  Light.
Feeds: kinetic cell and simpler line 'lead' (the physics check's: the clock's voltage between lead and gates), 'uniform' (gate potential in proportion to the local stiffness, so that every point is asked for the same change of its
density, as Part VI writes the clock) and 'voltage' (one voltage on the top gate); cell 'end' (the clock only at the source end), 'uniform' (Part VI) and 'voltage'."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS

K = {(r["R"], r["a"]): r for r in json.load(open(os.path.join(HERE, "kin_gate.json"), encoding="utf-8"))["rows"]}
S1 = 1j * LC.W0
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)
cell = [LS.CellW(LEV[b], 0.0, ("end", "uniform", "voltage")) for b in (0, 1)]


def cell_D(R, a):
    """[clock at the source end only, read as a density (so + w(L), as in r4_chain.py B1); uniform; voltage]"""
    z = [cell[b].clock(S1, R * DEN[b] ** -a / LC.ZU, "half")[0][0] + np.array([cell[b].wL[0], 0.0, 0.0]) for b in (0, 1)]
    return np.abs(z[1] - z[0])


# must repeat r4_chain.py, B1 and A5 (one R; ratio for a = 0.26 and 0.5) and r3_tables.py (one gate voltage)
for R_, want in ((57.2, ((0.2643, 0.82, 0.92), (0.2660, 1.09, 1.38))), (100.0, ((0.1495, 0.59, 0.74), (0.1470, 1.05, 1.48))), (150.0, ((0.1034, 0.43, 0.62), (0.1056, 1.02, 1.45))), (200.0, ((0.0804, 0.35, 0.56), (0.0887, 1.00, 1.39)))):
    v = np.array([cell_D(R_, a) for a in (0.0, 0.26, 0.5)])
    for q_ in (0, 1):
        got = (v[0, q_], v[1, q_] / v[0, q_], v[2, q_] / v[0, q_])
        assert abs(got[0] - want[q_][0]) < 6e-5 and abs(got[1] - want[q_][1]) < 0.0051 and abs(got[2] - want[q_][2]) < 0.0051, (R_, q_, got, want[q_])
print("the cell's numbers repeat r4_chain.py (B1 and A5) at 57.2, 100, 150 and 200 ohm um: yes")


FE = ("lead", "uniform", "voltage")
NM = ("clock at the source end", "clock through the gate as Part VI has it", "one voltage on the top gate")
Rs = sorted({k[0] for k in K if (k[0], 0.0) in K})
As = sorted({k[1] for k in K if k[0] == 150.0})
out = dict(note="meaning: kin_gate_tables.py", rows=[])
L = []
for q, f in enumerate(FE):
    L += ["", "%s: wave for unequal bits over its value with one R for both bits, a = 0.26 / a = 0.5 (in brackets the wave with one R, per unit clock)" % NM[q], "",
          "| R (ohm um) | kinetic cell | simpler line of the physics check | the same line with electron-electron collisions | linear solution of Part VI's cell |", "|---|---|---|---|---|"]
    for R in Rs:
        c0, c1, c2 = (cell_D(R, a)[q] for a in (0.0, 0.26, 0.5))
        t = []
        for m in ("kinetic", "line 1", "line 2"):
            d = [K[R, a]["D"]["%s|%s" % (m, f)] for a in (0.0, 0.26, 0.5)]
            t.append("%.2f / %.2f (%.4f)" % (d[1] / d[0], d[2] / d[0], d[0]))
            out["rows"].append(dict(feed=f, R=R, model=m, one_R=d[0], ratio_026=d[1] / d[0], ratio_050=d[2] / d[0]))
        out["rows"].append(dict(feed=f, R=R, model="cell", one_R=float(c0), ratio_026=float(c1 / c0), ratio_050=float(c2 / c0)))
        L.append("| %g | %s | %.2f / %.2f (%.4f) |" % (R, " | ".join(t), c1 / c0, c2 / c0, c0))
L += ["", "At 150 ohm um against the exponent a (ratio to a = 0):", "", "| a | " + " | ".join("%s: kinetic / cell" % n for n in NM) + " |", "|---|---|---|---|"]
for a in As:
    c, c0 = cell_D(150.0, a), cell_D(150.0, 0.0)
    L.append("| %.2f | " % a + " | ".join("%.2f / %.2f" % (K[150.0, a]["D"]["kinetic|" + f] / K[150.0, 0.0]["D"]["kinetic|" + f], c[q] / c0[q]) for q, f in enumerate(FE)) + " |")
    out["rows"].append(dict(R=150.0, a=a, kinetic={f: K[150.0, a]["D"]["kinetic|" + f] for f in FE}, cell={f: float(c[q]) for q, f in enumerate(FE)}))
json.dump(out, open(os.path.join(HERE, "kin_gate_tables.json"), "w"), indent=1)
open(os.path.join(HERE, "kin_gate_tables.md"), "w", encoding="utf-8").write("\n".join(L).strip() + "\n")
print("\n".join(L))
