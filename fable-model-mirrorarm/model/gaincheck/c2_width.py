# -*- coding: utf-8 -*-
"""How does the onset of a found closed cell depend on the width of the step of K, down to the sharp step?  Fine grids with small elements at the steps.  usage: c2_width.py <search json> <scale> ..."""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
src = sys.argv[1]
fac = [float(v) for v in sys.argv[2:]] or [0.9]
R = json.load(open(src))["best"]["row"]
rows, names = [], []
for kw in (20, 10, 5, 2.5, 0):
    for f in fac:
        rows.append(dict(R, kw=kw, dr=[(d[0], d[1], d[2] * f, d[3], "cw") for d in R["dr"]]))
        names.append("%g nm x %.2f" % (kw, f))
out = {}
for ne, p, gr in (((7, 6, 3), 5, 0.9), ((10, 8, 4), 5, 0.9), ((14, 12, 6), 4, 0.9))[:int(os.environ.get('GC_GRIDS', 3))]:
    t = time.time()
    r, d = floquet(rows, nset=16, nkry=5, ne=ne, p=p, grade=gr)
    print("elements %s degree %d, smallest %.1f nm, %d steps per period, %.0f s" % (ne, p, float((d.xe[1:] - d.xe[:-1]).min()) * LU, d.npp, time.time() - t), flush=True)
    for n, v in zip(names, r):
        print("   %-18s rate %8.4f speed %.3f lowest density %.2f%s" % (n, v["rate"], v["speed"], v["hmin"], " DEAD" if v["dead"] else ""), flush=True)
    out["%d:%d-%d-%d" % ((p,) + ne)] = dict(zip(names, r))
    json.dump(dict(row=R, runs=out), open("width_" + os.path.basename(src), "w"), indent=1)
