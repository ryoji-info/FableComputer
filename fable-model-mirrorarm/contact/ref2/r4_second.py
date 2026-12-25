# -*- coding: utf-8 -*-
"""R4/R3, second program: gate-fed against source-fed clock with the functions of noise_check.py (Runge-Kutta through the cell; no common code with lin_cell.py) (reference subagent, second part, 23 December 2026).
Compared with lin_swing.py.  No drift, 1 THz.  Writes r4_second.json."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import noise_check as NC
import lin_cell as LC
import lin_swing as LS

s = 1j * NC.om0 * np.ones(1)
o = {b: NC.ends(sig, s, False) for b, sig in ((0, -0.20), (1, 0.40))}
c = {b: LS.CellW(sig, 0.0, ("uniform", "end")) for b, sig in ((0, -0.20), (1, 0.40))}
DEN = (0.80, 1.40)
out, worst = [], 0.0
for R in (57.2, 65.0, 100.0, 150.0, 200.0):
    t = []
    for a in (0.0, 0.26, 0.5):
        z, w = [], []
        for b in (0, 1):
            Zs = R * DEN[b] ** -a / LC.ZU
            z.append([complex(NC.answers(o[b], Zs, 0.5, d)[0][0]) for d in ("a", "n")])
            y = c[b].clock(1j * LC.W0, Zs, "half")[0][0]
            w.append([complex(y[0]), complex(y[1] + c[b].wL[1])])
        d2, d1 = [abs(z[1][i] - z[0][i]) for i in (0, 1)], [abs(w[1][i] - w[0][i]) for i in (0, 1)]
        worst = max(worst, max(abs(z[b][i] / w[b][i] - 1) for b in (0, 1) for i in (0, 1)))
        out.append(dict(R=R, a=a, gate_fed=d2[0], source_fed=d2[1], gate_fed_lin_swing=d1[0], source_fed_lin_swing=d1[1]))
        t.append(d2)
    print("R %5.1f: gate-fed D %.4f, x %.3f, x %.3f | source-fed D %.4f, x %.3f, x %.3f" % (R, t[0][0], t[1][0] / t[0][0], t[2][0] / t[0][0], t[0][1], t[1][1] / t[0][1], t[2][1] / t[0][1]))
print("largest relative distance between the two programs, single answers: %.1e" % worst)
json.dump(dict(note="second program; meaning: r4_second.py", rows=out, largest_distance=worst), open(os.path.join(HERE, "r4_second.json"), "w"), indent=1)
