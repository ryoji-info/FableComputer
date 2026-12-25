# -*- coding: utf-8 -*-
"""D2, does moving the third resonance off 3 THz bring the pump gain back?  Cells from design.py with f1 = 1, f2 = 2 and the third resonance as high as possible, for several stacks and static levels.
Pump at 2 THz on Si (+p) and So (-p), form V, no contact, 0.85 ps.  Printed per cell: its real free waves (full program), and the growth of the odd wave against the pump."""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import cz, family
from onset import *

torch.set_num_threads(1)
cases = [((5, 5, 5), (0, 0, 0)), ((5, 5, 5), (0.5, -0.4, 0.5)), ((5, 2, 20), (0, 0, 0)), ((10, 2, 20), (0, 0, 0)), ((20, 2, 30), (0, 0, 0)), ((10, 2, 20), (0.5, -0.4, 0.5)), ((20, 2, 30), (0.5, -0.4, 0.5))]
P = [0.0, 0.01, 0.02, 0.03, 0.04, 0.06, 0.08, 0.10, 0.13, 0.16, 0.20]
rows, info = [], []
for st, lev in cases:
    ln, r2, r3, r4 = family(st, lev)
    k = int(np.argmax(np.where(np.abs(r2 - 2) < 0.02, r3, 0)))
    row = dict(stack=st, len=tuple(float(v) for v in ln[:, k]), form="V", lev={"T": lev[1], "Si": lev[0] - lev[1], "So": lev[2] - lev[1]})
    w = free_waves("mirror", row, 3)
    info.append(dict(stack=st, lev=lev, len=row["len"], free=w))
    print("stack %s levels %s lengths %s: %s" % (st, lev, "/".join("%.0f" % v for v in row["len"]), "  ".join("%s%.3f (%.3f)" % (x["parity"], x["f"], x["decay"]) for x in w)), flush=True)
    rows += [dict(row, dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")], p=p, case=len(info) - 1) for p in P]
o = grow(rows, 3)
for i, c in enumerate(info):
    s = [(w, r) for w, r in zip(rows, o) if w["case"] == i]
    c["scan"] = [dict(p=w["p"], **r) for w, r in s]
    print("case %d %s %s: %s" % (i, c["stack"], c["lev"], "  ".join("%.2f:%+.3f(u%.2f)" % (w["p"], r["rate"], r["urun"]) for w, r in s)), flush=True)
json.dump(info, open(os.path.join(HERE, "d2_dispersive.json"), "w"), indent=0)
