# -*- coding: utf-8 -*-
"""Where does the growing wave of a found cell stop?  Seeds from below (0.05) and from above (0.35), long run; amplitude of the odd 1-THz wave at the ends, largest speed and its place, harmonics at the end.
usage: c2_stop.py <search json> <step width> <scales, comma> <n1> <n2> <n3> <p> <grade> <periods>"""
import json
import os
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
src, kw, fac = sys.argv[1], float(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")]
ne, p, gr, nper = tuple(int(v) for v in sys.argv[4:7]), int(sys.argv[7]), float(sys.argv[8]), int(sys.argv[9])
R = json.load(open(src))["best"]["row"]
rows, names = [], []
for f in fac:
    for a in (0.05, 0.35):
        rows.append(dict(R, kw=kw, dr=[(d[0], d[1], d[2] * f, d[3], "cw") for d in R["dr"]]))
        names.append((f, a))
t0 = time.time()
d = DG(rows, ne=ne, p=p, grade=gr)
for _ in range(8 * d.npp):                                                         # the pumped state first, then the seed
    d.step1()
d.seed_odd(np.array([a for _, a in names]))
hist = []
print("%s, step %g nm, elements %s degree %d, %d steps per period; seed added after 8 periods" % (src, kw, ne, p, d.npp), flush=True)
for per in range(nper):
    um, hm, where = np.zeros(d.B), np.full(d.B, 9.0), np.zeros(d.B)
    acc = np.zeros((4, 2, d.B), complex)
    for i in range(d.npp):
        l, r = d.y_ends()
        for k in range(4):
            e = np.exp(-1j * (k + 1) * d.w0 * d.t) * 2j / d.npp
            acc[k, 0] += 0.5 * (r - l) * e
            acc[k, 1] += 0.5 * (r + l) * e
        if i % 4 == 0:
            u = np.abs(d.q / d.h)
            m = u.max((0, 1))
            for b in np.nonzero(m > um)[0]:
                where[b] = d.x[:, :, b].ravel()[int(np.argmax(u[:, :, b]))] * LU
            um, hm = np.maximum(um, m), np.minimum(hm, d.h.min((0, 1)))
        if i % 16 == 0:
            d.check()
        d.step1()
    hist.append(dict(odd=np.abs(acc[:, 0]).tolist(), even=np.abs(acc[:, 1]).tolist(), phase=np.degrees(np.angle(acc[0, 0])).tolist(), speed=um.tolist(), where=where.tolist(), hmin=hm.tolist()))
    if per + 1 in (1, 5, 10, 20, 30, 40, 60, 80, 100, 120, 150) or per + 1 == nper:
        print("period %d (%.0f s): " % (per + 1, time.time() - t0) + "; ".join("x%.2f/%.2f: %.4f  %.3f at %d nm%s" % (*n, hist[-1]["odd"][0][b], um[b], where[b], " DEAD" if not np.isnan(d.dead[b]) else "") for b, n in enumerate(names)), flush=True)
print("last period, harmonics 1 to 4 (THz) at the ends:")
for b, n in enumerate(names):
    print("   x%.2f seed %.2f: odd %s  even %s  lowest density %.2f" % (*n, " ".join("%.4f" % hist[-1]["odd"][k][b] for k in range(4)), " ".join("%.4f" % hist[-1]["even"][k][b] for k in range(4)), hist[-1]["hmin"][b]))
json.dump(dict(row=R, names=names, hist=hist, ne=ne, p=p, grade=gr, kw=kw), open("stop_%s_%gnm.json" % (os.path.basename(src)[:-5], kw), "w"))
