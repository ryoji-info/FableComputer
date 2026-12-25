# -*- coding: utf-8 -*-
"""One-slot gain on geometric grids: how much does the sharp step cost.  usage: slot_geo.py <json> <step widths> <scales> <grid number>"""
import json
import sys
import time
import warnings

from c1_slot import *

warnings.filterwarnings("ignore")
src, kws, fac, gn = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3].split(",")], int(sys.argv[4])
R = json.load(open(src))["best"]["row"]
cells = [("%g nm, pump x %.2f" % (k, s), dict(R, kw=k, dr=[(d[0], d[1], d[2] * s, d[3], "win") for d in R["dr"]])) for k in kws for s in fac]
ne, p, gr = (((7, 10, 4), 5, ("geo", 2, 16)), ((9, 12, 5), 5, ("geo", 2, 16)), ((7, 6, 3), 5, 0.9))[gn]
t = time.time()
g, d = slot_gain(cells, ne=ne, p=p, grade=gr)
print("%s, grid %d: elements %s degree %d, smallest %.2f nm, %d steps per period, %.0f s" % (src, gn, ne, p, float((d.xe[1:] - d.xe[:-1]).min()) * LU, d.npp, time.time() - t))
json.dump(dict(row=R, ne=ne, p=p, runs=g), open("slotgeo_%s_g%d.json" % (src.split("\\")[-1][:-5], gn), "w"), indent=1)
