# -*- coding: utf-8 -*-
"""Pumped rates with the electrostatics of two dimensions.  usage: fd2d_run.py <B | search json> <N> <filter> <length factors> <voltage factors> [local]"""
import json
import sys
import time
import warnings

from fd2d import *

warnings.filterwarnings("ignore")
base, N, filt = cell(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
fl, fv = [[float(v) for v in a.split(",")] for a in sys.argv[4:6]]
rows, names = [], []
if "local" in sys.argv:
    rows += [dict(base, model="local", kw=10, dr=[(d[0], d[1], d[2] * s, d[3]) for d in base["dr"]]) for s in fv]
    names += ["local 10 nm, length x 1, voltage x %.2f" % s for s in fv]
for a in fl:
    for s in fv:
        rows.append(dict(base, model="nonlocal", len=[v * a for v in base["len"]], dr=[(d[0], d[1], d[2] * s, d[3]) for d in base["dr"]]))
        names.append("nonlocal, length x %.3f, voltage x %.2f" % (a, s))
t = time.time()
r = rates(rows, N=N, filt=filt)
print("%s N %d filter %g, %d steps per period, %.0f s" % (sys.argv[1], N, filt, r["npp"], time.time() - t))
for i, n in enumerate(names):
    print("   %-46s rate %+.4f (spread %.4f) speed %.3f lowest density %.2f" % (n, r["rate"][i], r["spread"][i], r["speed"][i], r["hmin"][i]), flush=True)
