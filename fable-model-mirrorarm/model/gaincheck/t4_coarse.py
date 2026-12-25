# -*- coding: utf-8 -*-
"""How coarse may the grid of my search be?  Rates of run B's cell and of two more cells."""
import time
import warnings
from c1_slot import *
warnings.filterwarnings("ignore")
rows, names = [], []
for s in (0.5, 1.0):
    c = cellB(s)
    c["dr"] = [(e, h, a, ph, "cw") for e, h, a, ph, _ in c["dr"]]
    rows.append(c), names.append("B x%.1f" % s)
rows.append(dict(stack=(5, 5, 5), len=MAIN, form="P", dr=[("Si", 2, 0.16, 0.0, "cw"), ("So", 2, -0.16, 0.0, "cw")])), names.append("5/5/5 p .16")
rows.append(dict(cellB(1.0), len=(395.0, 208.5, 48.0), dr=[("So", 2, 0.40, 0.0, "cw")])), names.append("other")
for ne, p in (((3, 2, 1), 3), ((4, 3, 1), 3), ((6, 4, 1), 3), ((3, 2, 1), 4), ((4, 3, 1), 4), ((6, 5, 2), 4)):
    t = time.time()
    r, d = floquet(rows, nset=12, nkry=5, ne=ne, p=p, grade=0.0)
    print(ne, p, "npp", d.npp, "%.1f s" % (time.time() - t), "; ".join("%s %.3f (%.3f)" % (n, v["rate"], v["speed"]) for n, v in zip(names, r)), flush=True)
