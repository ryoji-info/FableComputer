# -*- coding: utf-8 -*-
"""D0, tests of the mirror geometry.  (1) At a clock of 0.002 on TR (+) and TL (-) the odd wave against the wave of the ideal quarter cell (same clock on the whole top gate, form P), for the three forms of the source end.  The mirrored
cell has zero viscous stress at x = 0 by symmetry, so the form that belongs to it is "both".
(2) The charge of the closed cell is kept.  (3) An even drive leaves the odd part at rounding.  (4) Free odd wave against the quarter cell (already in d0_free.json)."""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
out = {}
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    A = 0.002
    forms = ("both", "density", "pressure")
    q = Run("quarter", [dict(stack=st, len=ln, form="P", src=f, dr=[("T", 1, A, 0.0, "cw")]) for f in forms], 5, envs={"cw": cw(8.0)})
    zqs = q.go(26)["Z"]["R"][1][-1]
    c = Run("mirror", [dict(stack=st, len=ln, form="P", dr=[("TR", 1, A, 0.0, "cw"), ("TL", 1, -A, 0.0, "cw")])], 5, envs={"cw": cw(8.0)})
    r = c.go(26)
    zm = r["odd"][1][-1, 0]
    for f, zq in zip(forms, zqs):
      out["/".join(map(str, st)) + " " + f] = dict(quarter=[zq.real, zq.imag], mirror=[zm.real, zm.imag], difference=float(abs(zm - zq) / abs(zq)))
      print(f, "stack %s clock %.3f: quarter %.6f at %.2f deg, mirror %.6f at %.2f deg, ratio %.4f, difference of the phasors %.2f %%" % (st, A, abs(zq), np.degrees(np.angle(zq)), abs(zm), np.degrees(np.angle(zm)),
          abs(zm / zq), 100 * abs(zm - zq) / abs(zq)))
rows = [dict(form="V", dr=[("Si", 2, 0.12, 0.0, "cw"), ("So", 2, -0.12, 0.0, "cw")]), dict(form="V", dr=[("TR", 1, 0.14, 0.0, "cw"), ("TL", 1, -0.14, 0.0, "cw")])]
c = Run("mirror", rows, 4, envs={"cw": cw(8.0)})
r = c.go(20)
o = split(c)[1]
print("charge (integral of h - h_s), largest over 20 periods: pump row %.1e, clock row %.1e (cell length %.3f)" % (np.abs(r["charge"][:, 0]).max(), np.abs(r["charge"][:, 1]).max(), 2 * c.g.L[0]))
print("pump row (even drive, no seed): odd part of the density after 20 periods %.1e; largest speeds %.3f (pump 0.12) and %.3f (clock 0.14)" % (o[0][:, 0].abs().max(), r["umax"][:, 0].max(), r["umax"][:, 1].max()))
out["charge"] = [float(np.abs(r["charge"][:, i]).max()) for i in (0, 1)]
out["odd_part_even_drive"] = float(o[0][:, 0].abs().max())
json.dump(out, open(os.path.join(HERE, "d0_mirror.json"), "w"), indent=1)
