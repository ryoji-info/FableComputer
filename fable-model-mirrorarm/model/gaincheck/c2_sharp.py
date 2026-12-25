# -*- coding: utf-8 -*-
"""The sharp step of K settled: geometric grids, elements of 1 to 3 nm at the steps, degree 5.  usage: c2_sharp.py <search json> <step widths, comma> <scales, comma> <grid number>"""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
src, kws, fac, gn = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3].split(",")], int(sys.argv[4])
R = json.load(open(src))["best"]["row"]
rows, names = [], []
for kw in kws:
    for f in fac:
        rows.append(dict(R, kw=kw, dr=[(d[0], d[1], d[2] * f, d[3], "cw") for d in R["dr"]]))
        names.append("%g nm x %.2f" % (kw, f))
ne, p, gr = (((7, 10, 4), 5, ("geo", 2, 16)), ((9, 12, 5), 5, ("geo", 2, 16)), ((10, 14, 6), 5, ("geo", 2, 32)), ((12, 16, 7), 5, ("geo", 2, 64)))[gn]
t = time.time()
d = DG(rows, ne=ne, p=p, grade=gr)
print("grid %d: elements %s degree %d, smallest %.2f, largest %.1f nm, %d steps per period" % (gn, ne, p, float((d.xe[1:] - d.xe[:-1]).min()) * LU, float((d.xe[1:] - d.xe[:-1]).max()) * LU, d.npp), flush=True)
if len(sys.argv) > 5:
    t = time.time()
    for _ in range(200):
        d.step1()
    print("%.3f ms per step" % ((time.time() - t) * 5))
    sys.exit()
r, d = floquet(rows, nset=14, nkry=4, ne=ne, p=p, grade=gr)
print("%.0f s" % (time.time() - t))
for n, v in zip(names, r):
    print("   %-18s rate %8.4f speed %.3f lowest density %.2f%s" % (n, v["rate"], v["speed"], v["hmin"], " DEAD" if v["dead"] else ""), flush=True)
json.dump(dict(row=R, ne=ne, p=p, grade=gr, runs=dict(zip(names, r))), open("sharp_%s_g%d_%s.json" % (os.path.basename(src)[:-5], gn, sys.argv[2].replace(",", "-")), "w"), indent=1)
