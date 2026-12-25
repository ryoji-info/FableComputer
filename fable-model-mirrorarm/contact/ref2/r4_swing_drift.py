# -*- coding: utf-8 -*-
"""R4/R3, light: what each form of the clock gives without a contact and with one R for both bits (linear cell, small clock) (reference subagent, second part, 23 December 2026).
For the profiles of lin_swing.py: sizes of the two bits, angle, D, per unit clock; no drift and drift 0.05975; also the drift gain at level 0.  Writes r4_forms.json."""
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
NAMES = ("uniform", "sheet", "voltage", "end")
JD = 0.5 * LC.JTH
c = {(s, J): LS.CellW(s, J, NAMES) for s in (0.0, -0.2, 0.4) for J in (0.0, JD)}
out = []
print("per unit clock; 'end' = clock at the source end only (density read); others h - h_ref")
for R in (0.0, 20.0, 57.2, 65.0, 100.0, 150.0, 200.0):
    for q, name in enumerate(NAMES):
        t = []
        rec = dict(R=R, form=name)
        for J in (0.0, JD):
            y = {s: complex(c[s, J].clock(S1, R / LC.ZU, "half" if J == 0 else "dens")[0][0, q]) + (c[s, J].wL[q] if name == "end" else 0) for s in (0.0, -0.2, 0.4)}
            rec["N" if J == 0 else "D"] = dict(size=[abs(y[s]) for s in (0.0, -0.2, 0.4)], angle_deg=float(np.degrees(np.angle(y[0.4] / y[-0.2]))), unequal=abs(y[0.4] - y[-0.2]))
            t.append("%.4f | %.4f %.4f %+.2f deg D %.4f" % (*rec["N" if J == 0 else "D"]["size"], rec["N" if J == 0 else "D"]["angle_deg"], rec["N" if J == 0 else "D"]["unequal"]))
        rec["gain_dB_level0"] = 20 * math.log10(rec["D"]["size"][0] / rec["N"]["size"][0])
        out.append(rec)
        print("R %5.1f %-8s no drift: %s || drift: %s || gain at level 0 %+.2f dB" % (R, name, *t, rec["gain_dB_level0"]))
json.dump(out, open(os.path.join(HERE, "r4_forms.json"), "w"), indent=1)
