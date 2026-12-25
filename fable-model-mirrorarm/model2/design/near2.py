# -*- coding: utf-8 -*-
"""near2.py (lane C, round 2): variants around given arms, law G, two slots with a change of the bit, 100 cells per half (32 bit), two clocks each, carried to the largest admissible clock (speed 0.36, density 0.45).
usage: near2.py <in.json> <out stem> <cells>      in.json: list of {"name", "friction_ps", "x": [a, g, o, lc, i0, i1, o0, o1], "A0": middle of the two clocks, "w": half width (share)}"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt2_eval as ev
from core2 import *            # noqa

L = json.load(open(sys.argv[1], encoding="utf-8-sig"))
stem, N = sys.argv[2], int(sys.argv[3])
t0, out = time.time(), []
for ps in sorted({x["friction_ps"] for x in L}, reverse=True):
    S = [x for x in L if x["friction_ps"] == ps]
    for k in range(0, len(S), 48):
        T = S[k:k + 48]
        r = ev.evaluate([ev.design(x["x"]) for x in T], np.array([x["A0"] for x in T]), N, ps, w=T[0].get("w", 0.08))
        for x, q in zip(T, r):
            out.append(dict(x, result=q))
        print("%d of %d at %.2f ps, %.0f s" % (min(k + 48, len(S)), len(S), ps, time.time() - t0), flush=True)
for x in sorted(out, key=lambda x: (-x["friction_ps"], -(x["result"]["score"] if x["result"] else -9))):
    q = x["result"]
    print("%.2f ps %-22s %s | " % (x["friction_ps"], x["name"], " ".join("%.4g" % v for v in x["x"])) + ("lost" if q is None else "D/noise %.2f at clock %.3f (%s), D %.4f, noise %.6f | clocks %.3f %.3f: D %.4f %.4f speed %.4f %.4f density %.4f %.4f" % (
        q["score"], q["clock"], q["limit"], q["D"], q["noise"], *q["A2"], *q["D2"], *q["u2"], *q["h2"])))
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), cells=N, rows=out), open(stem + ".json", "w"), indent=1)
print("done", time.strftime("%H:%M:%S"), "%.0f s" % (time.time() - t0))
