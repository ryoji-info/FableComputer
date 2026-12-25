# -*- coding: utf-8 -*-
"""D0: free waves (frequency in units of 1 THz, decay per time unit) of the cells, from the matrix of the linearised program.  Check of the quarter cell against lin_cell.py (Chebyshev)."""
import json
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cell import *

torch.set_num_threads(1)
out = []
CON = {"none": {}, "c50": dict(gc=0.1650, lc=50.0), "c220": dict(gc=0.7258, lc=220.0)}


def show(name, geom, row, m):
    w = free_waves(geom, row, m)
    out.append(dict(name=name, geom=geom, row={k: v for k, v in row.items()}, m=m, waves=w))
    print("%-46s m %d: %s" % (name, m, "  ".join("%s%.4f (%.4f)" % (x["parity"], x["f"], x["decay"]) for x in w)), flush=True)


for m in (3, 5, 8):
    show("quarter 5/5/5 ideal source, tau 0.85", "quarter", dict(stack=(5, 5, 5), len=MAIN, src="density"), m)
for m in (3, 5):
    show("mirror 5/5/5 no contact, tau 0.85", "mirror", dict(stack=(5, 5, 5), len=MAIN), m)
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for tau in (TAU, TAU * 0.40 / 0.85):
        for c in CON:
            show("mirror %d/%d/%d contact %s, tau %.2f ps" % (st + (c, tau * 0.24735)), "mirror", dict(stack=st, len=ln, tau=tau, **CON[c]), 4)
        for R in (0.0, 57.2, 150.0, 200.0):
            show("quarter %d/%d/%d R %.1f, tau %.2f ps" % (st + (R, tau * 0.24735)), "quarter", dict(stack=st, len=ln, tau=tau, R=R, src="density"), 4)
json.dump(out, open(os.path.join(HERE, "d0_free.json"), "w"), indent=1)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref"))
import lin_cell as LC
for f in ("dens", "pres"):
    s = LC.Cell(0.0).mode(0.0, complex(-0.19, 1.55), f)
    print("lin_cell.py, main cell, ideal source end, reading '%s': f %.4f decay %.4f" % (f, s.imag / (2 * math.pi * F0), -s.real))
