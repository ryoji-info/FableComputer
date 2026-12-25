# -*- coding: utf-8 -*-
"""prints lock (change of the phase of the odd wave's 1-THz part from period to period: 0 = the odd wave repeats after one clock period, 180 = after two, i.e. a wave at 0.5 THz) of the best rows of a search3 file, and the
free odd and even resonances of the cells (design.py, lossless).  usage: s21_look.py <file> ..."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import design
from s6_best import load

for f in sys.argv[1:]:
    for _, k, w, r in load(f):
        lv = w.get("lev", {})
        a = (lv.get("T", 0) + lv.get("Si", 0), lv.get("T", 0), lv.get("T", 0) + lv.get("So", 0))
        c, Z = design.cz(w["stack"], a)
        fg = design.FG
        design.FG = np.linspace(0.1, 5.0, 2000)
        o, e = design.modes(c, Z, w["len"], 4)
        design.FG = fg
        print("%-18s rate %+.3f speed %.3f lock %4.0f spread %.3f | rest density Si/gap/So %s len %s | odd %s even %s THz | clock wave at the ends %.2f, 2 THz %.2f, x = 0: %.2f %.2f; current through the middle 1 THz %.3f, 2 THz %.3f" % (
            k, r["rate"], r["urun"], r["lock"], r["spread"], " ".join("%.2f" % (1 + v) for v in a), "/".join("%.0f" % v for v in w["len"]), " ".join("%.2f" % v for v in o[:, 0]), " ".join("%.2f" % v for v in e[:, 0]), r["L1"], r["L2"], r["C1"], r["C2"], r["Q1"], r["Q2"]))
