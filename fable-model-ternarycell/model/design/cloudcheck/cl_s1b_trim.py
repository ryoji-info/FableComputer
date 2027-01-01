# Copy of part8\cloud\part8-cloud-model\model\s1b_trim.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line, and the module name (cl_tern3 in place of tern3)
# -*- coding: utf-8 -*-
"""s1b_trim.py: can the inner S gate's own level trim an arm that is cut 1 or 2 % too long or too short?  No noise, strip-read arm, 100 cells per half, clock on.
For each such arm and each of its two level sets the inner level is shifted until the read along the axis is that of an arm of the right length.
Also printed: which rows of s1_free.py leave Part VII's limits (speed 0.36, density 0.45).
Usage: python3 s1b_trim.py <path to model3/design> <out.json> [s1_free.json]"""
import json
import sys

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import cl_tern3 as tern3
from cl_tern3 import HI, LO

torch.set_num_threads(1)
ns = tern3.load(sys.argv[1])
SH = (-0.24, -0.16, -0.12, -0.08, -0.04, 0.0, 0.04, 0.08, 0.12, 0.16, 0.24)
out = {}
for ps in (0.85, 0.40):
    rows, meta = [tern3.row(ns, ps, *LO, nslot=2), tern3.row(ns, ps, *HI, nslot=2)], [None, None]
    for f in (0.98, 0.99, 1.01, 1.02):
        for b, lv in enumerate((LO, HI)):
            for d in SH:
                rows.append(tern3.row(ns, ps, lv[0] + d, lv[1], nslot=2, f=f))
                meta.append((f, b, d))
    r = ns["run3"](rows, N=100, nslot=2)
    y = tern3.out(r)[:, 1]
    D = y[1] - y[0]
    u = lambda v: v * np.conj(D / abs(D)) / abs(D)
    out[str(ps)] = dict(meta=meta, re=y.real.tolist(), im=y.imag.tolist(), umax=r["umax"].tolist(), hmin=r["hmin"].tolist())
    print("friction time %.2f ps" % ps)
    for f in (0.98, 0.99, 1.01, 1.02):
        s = "  arm x %.2f:" % f
        for b, nm in ((1, "H"), (0, "L")):
            ii = [i for i, q in enumerate(meta) if q and q[0] == f and q[1] == b]
            x, v = np.array([meta[i][2] for i in ii]), np.array([u(y[i] - y[b]) for i in ii])
            cr = [j for j in range(len(x) - 1) if v[j].real * v[j + 1].real <= 0]
            if cr:
                j = cr[0]
                w = v[j].real / (v[j].real - v[j + 1].real)
                k = int(np.argmin(abs(x)))
                s += " %s levels: untrimmed %+.3f steps along; zero at an inner shift of %+.3f (%+.0f mV), then %+.3f across, speed %.3f, density %.3f;" % (
                    nm, v[k].real, x[j] + w * (x[j + 1] - x[j]), (x[j] + w * (x[j + 1] - x[j])) * 459.0 / 1.2, (v[j] + w * (v[j + 1] - v[j])).imag, max(r["umax"][ii[j]], r["umax"][ii[j + 1]]), min(r["hmin"][ii[j]], r["hmin"][ii[j + 1]]))
            else:
                s += " %s levels: no zero within %+.2f to %+.2f;" % (nm, x[0], x[-1])
        print(s)
json.dump(out, open(sys.argv[2], "w"))
if len(sys.argv) > 3:
    d = json.load(open(sys.argv[3]))
    for ps, r in d.items():
        bad = {}
        for q, um, hm in zip(r["meta"], r["umax"], r["hmin"]):
            if um > 0.36 or hm < 0.45:
                key = q["group"] + ("" if q["group"] != "inner" else " outer %.2f" % q["o"])
                bad[key] = (max(um, bad.get(key, (0, 9))[0]), min(hm, bad.get(key, (0, 9))[1]))
        print("s1_free, %s ps: groups with a row outside the limits: %s" % (ps, "; ".join("%s (speed %.3f, density %.3f)" % (k, *v) for k, v in bad.items()) or "none"))
