# -*- coding: utf-8 -*-
"""R3, beyond the brief (light): the wave for unequal bits per unit clock against the drift, for every contact and contact law, clock as Part VI has it and as one gate voltage; 1 THz, small clock
(reference subagent, second part, 23 December 2026).  In brackets the same per unit of rule-B noise at rest is NOT given: noise at these drifts was not computed.  Writes r3_more_drift.json."""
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
Js = (0.0, 0.05975, 0.0837, 0.123)
cells = {(b, J): LS.CellW(LEV[b], J, ("uniform", "voltage")) for b in (0, 1) for J in Js}
out = []
for q, name in enumerate(("uniform", "voltage")):
    print("clock: " + {"uniform": "as Part VI, same swing of the density at every point", "voltage": "one voltage on the top gate"}[name])
    for a in (0.0, 0.26, 0.5):
        for R in (57.2, 65.0, 100.0, 150.0, 200.0):
            t = []
            for J in Js:
                z = [complex(cells[b, J].clock(S1, R * DEN[b] ** -a / LC.ZU, "half" if J == 0 else "dens")[0][0, q]) for b in (0, 1)]
                out.append(dict(clock=name, law=a, R=R, J=J, size0=abs(z[0]), size1=abs(z[1]), angle_deg=float(np.degrees(np.angle(z[1] / z[0]))), unequal=abs(z[1] - z[0])))
                t.append(out[-1])
            print("  R %5.1f a %.2f: " % (R, a) + " | ".join("J %.3f: %.4f (%+.1f dB; sizes %.3f %.3f, %+.1f deg)" % (x["J"], x["unequal"], 20 * math.log10(x["unequal"] / t[0]["unequal"]), x["size0"], x["size1"], x["angle_deg"]) for x in t))
json.dump(dict(note="wave for unequal bits against the drift; meaning: r3_more_drift.py", rows=out), open(os.path.join(HERE, "r3_more_drift.json"), "w"), indent=1)
