# -*- coding: utf-8 -*-
"""The closed cell found by my search, above the onset: does the odd wave grow from a small seed, where does it stop, how fast is the fluid then; both signs of the seed; and output per input in one slot.
usage: c2_grow.py <search json> <n1> <n2> <n3> <p> <periods>"""
import json
import os
import sys
import time
import warnings

from c1_slot import *

warnings.filterwarnings("ignore")
src = sys.argv[1]
ne, p, nper = tuple(int(v) for v in sys.argv[2:5]), int(sys.argv[5]), int(sys.argv[6])
R = json.load(open(src))["best"]["row"]
mk = lambda s, env="cw", **kw: dict(R, dr=[(d[0], d[1], d[2] * s, d[3], env) for d in R["dr"]], **kw)
rows, names = [], []
for s in (0.8, 0.85, 0.9, 1.0):
    for sg in (1, -1):
        rows.append(mk(s)), names.append((s, sg))
t0 = time.time()
d = DG(rows, ne=ne, p=p)
d.seed_odd(1e-3 * np.array([sg for _, sg in names]))
hist = []
for per in range(nper):
    u, hm = np.zeros(d.B), np.full(d.B, 9.0)
    acc = np.zeros(d.B, complex)
    for i in range(d.npp):
        l, r = d.y_ends()
        acc += 0.5 * (r - l) * np.exp(-1j * d.w0 * d.t) * 2j / d.npp
        if i % 4 == 0:
            u, hm = np.maximum(u, np.abs(d.q / d.h).max((0, 1))), np.minimum(hm, d.h.min((0, 1)))
        if i % 16 == 0:
            d.check()
        d.step1()
    hist.append(dict(amp=[float(v) for v in np.abs(acc)], phase=[float(v) for v in np.degrees(np.angle(acc))], speed=[float(v) for v in u], hmin=[float(v) for v in hm]))
print("from %s; elements %s degree %d, %d steps per period, %.0f s.  1-THz odd wave at the ends (amplitude, phase in degrees), largest speed in that period" % (src, ne, p, d.npp, time.time() - t0))
for b, (s, sg) in enumerate(names):
    k = [0, 4, 9, 19, 29, 39, 49, 59, 79, 99]
    print("  pump x %.2f seed %+d: " % (s, sg) + "; ".join("%d: %.4f %4.0f  %.3f" % (i + 1, hist[i]["amp"][b], hist[i]["phase"][b], hist[i]["speed"][b]) for i in k if i < nper) + ("  DEAD" if not np.isnan(d.dead[b]) else "") + "  lowest density %.2f" % hist[-1]["hmin"][b], flush=True)
print("one slot from rest:")
cells = [("pump x %.2f" % s, mk(s, "win")) for s in (0.0, 0.7, 0.8, 0.85, 0.9, 1.0)]
g, _ = slot_gain(cells, ne=ne, p=p)
json.dump(dict(row=R, names=names, hist=hist, slot=g, ne=ne, p=p), open("grow_%s_p%d_%d-%d-%d.json" % ((os.path.basename(src)[:-5], p) + ne), "w"), indent=1)
