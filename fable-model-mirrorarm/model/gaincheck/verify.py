# -*- coding: utf-8 -*-
"""The best row of one of my searches on finer grids.  usage: verify.py <search json> [factor on the pump ...]"""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
src = sys.argv[1]
fac = [float(v) for v in sys.argv[2:]] or [1.0, 0.9]
S = json.load(open(src))
R = S["best"]["row"]
print("from %s, generation %d: rate %.4f speed %.4f" % (src, S["gens"], S["best"]["res"]["rate"], S["best"]["res"]["speed"]))
print("  stack %s nm, half lengths %s nm (cell %.0f nm), levels %s" % (np.round(R["stack"], 2), np.round(R["len"], 1), 2 * sum(R["len"]), {k: round(v, 3) for k, v in R["lev"].items()}))
print("  voltages %s" % [(e, h, round(a, 3), round(ph, 0)) for e, h, a, ph, _ in R["dr"]], flush=True)
rows, names = [], []
for kw in (0, 20):
    for f in fac:
        rows.append(dict(R, kw=kw, dr=[(e, h, a * f, ph, w) for e, h, a, ph, w in R["dr"]]))
        names.append("kw %g x %.2f" % (kw, f))
out = {}
for ne, p in (((3, 2, 1), 3), ((4, 3, 2), 4), ((7, 5, 3), 4), ((7, 5, 3), 5), ((12, 9, 4), 4)):
    t = time.time()
    r, d = floquet(rows, nset=16, nkry=6, ne=ne, p=p, grade=0.0 if p == 3 else 0.6)
    print("  elements %s degree %d, %d steps per period, %.0f s: " % (ne, p, d.npp, time.time() - t) + "; ".join("%s rate %.4f turn %.0f speed %.3f hmin %.2f drift %.0e%s" % (n, v["rate"], v["turn"], v["speed"], v["hmin"], v["drift"], " DEAD" if v["dead"] else "") for n, v in zip(names, r)), flush=True)
    out["%d:%d-%d-%d" % ((p,) + ne)] = dict(zip(names, r))
    json.dump(dict(source=src, row=R, runs=out), open("verify_" + os.path.basename(src), "w"), indent=1)
