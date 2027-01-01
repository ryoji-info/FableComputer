# -*- coding: utf-8 -*-
"""t2_adj8.py (lane design): adj8.py against leap8.py (the same y without noise), against the linear noise at rest (Part VII's lin3.py) and, for the first few steps, against single random kicks (finite difference)."""
import math
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
from leap8 import H, L, READS3, row, run8, TAUS, A85S
from adj8 import along, noise8

for ps in (0.85, 0.40):
    rows = [row(ps, H, [1.0]), row(ps, L, [1.0]), row(ps, H, [0.0]), row(ps, L, [0.0])]
    a = run8(rows, dtype=torch.float64)
    for hold, back in ((2, None), (2, 25.0)):
        r = noise8(rows, reads=READS3, hold=hold, back=back)
        th = np.angle(r["y"][0, 1] - r["y"][1, 1])
        step = abs(r["y"][0, 1] - r["y"][1, 1])
        print("%.2f ps, noise followed %s: largest |y - leap8| %.1e; axis %.2f deg, step %.5f; %.0f s" % (ps, "to the start" if back is None else "%g units back" % back, np.abs(r["y"] - a["y"][:, 0]).max(), math.degrees(th), step, r["seconds"]), flush=True)
        for i, nm in enumerate(("H on ", "L on ", "H off", "L off")):
            print("   %s: noise of one arm, scale 1, along / across: %s" % (nm, "  ".join("read end %.3f: %.6f / %.6f" % (READS3[j][0], *along(r["C"][i, j], th)) for j in range(3))), flush=True)
        if back is None:
            s = [along(r["C"][i, 1], th)[0] for i in range(4)]
            print("   cell, bursts on: spread %.5f, F_plain(1) = %.2f; on or off: spread %.5f, F_plain(1) = %.2f" % (math.hypot(s[0], s[1]), 0.5 * step / math.hypot(s[0], s[1]), math.sqrt(sum(v * v for v in s) / 2), 0.5 * step / math.sqrt(sum(v * v for v in s) / 2)), flush=True)
from lin3 import Lin3
for ps in (0.85, 0.40):
    for nm, lv in (("H", H), ("L", L)):
        q = Lin3(dict(A85S, A=0.1, Si=lv[0], SoL=lv[1], SoR=lv[2]), 100, tau=TAUS[ps]).noise((15.0,), 20.0)[0] / math.sqrt(0.686)
        print("linear noise at rest (lin3.py, 100 cells), %.2f ps, %s: %.6f per quadrature" % (ps, nm, q), flush=True)
