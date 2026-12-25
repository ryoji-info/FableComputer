# -*- coding: utf-8 -*-
"""D2: retuning of the dispersive cells.  All lengths times a factor, pump size, and the even resonance moved against the odd one by lengthening the outer S; form V, no contact, 0.85 ps."""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
info = json.load(open(os.path.join(HERE, "d2_dispersive.json")))
P = [0.03, 0.06, 0.10, 0.14, 0.18]
F = [0.80, 0.86, 0.92, 0.98, 1.04, 1.10, 1.16, 1.24]
out = []
for ci in (0, 3, 4):
    c = info[ci]
    rows = [dict(stack=tuple(c["stack"]), len=tuple(v * f for v in c["len"]), form="V", dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")], p=p, f=f) for f in F for p in P]
    o = grow(rows, 3, dt_factor=1.5)
    print("stack %s lengths %s times f (rows) against pump p (columns %s): rate per period (largest speed)" % (c["stack"], "/".join("%.0f" % v for v in c["len"]), " ".join("%.2f" % p for p in P)))
    for f in F:
        print("  f %.2f  %s" % (f, "  ".join("%+.3f(%.2f)" % (r["rate"], r["urun"]) for w, r in zip(rows, o) if w["f"] == f)))
    out += [dict(stack=c["stack"], len=w["len"], f=w["f"], p=w["p"], **r) for w, r in zip(rows, o)]
json.dump(out, open(os.path.join(HERE, "d2_tune.json"), "w"), indent=0)
