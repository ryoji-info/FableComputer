# -*- coding: utf-8 -*-
"""Claim 3, the gap that lane D names: an even 1-THz clock for 1-THz bits in closed cells with a far top gate.  Scan: cell (run B's, my cell U, a third one, the plan's 5/5/5 and 2/2/2), all lengths x 0.7 to 1.3, clock on Si, on both So,
on T, or on Si and So in antiphase, four strengths.  Counted: the odd wave that repeats after one clock period (turn near 0: 1 THz) and the one that repeats after two (turn near 180: 0.5 THz)."""
import os; import json
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
H = os.path.dirname(os.path.abspath(__file__)) if False else os.path.dirname(os.path.abspath(__file__))
U = json.load(open(H + r"\search_c2_U.json"))["best"]["row"]
cells = [("run B", dict(stack=(28, 6, 50), len=(339.503, 201.978, 57.797), lev={"T": 0.2242})), ("U", dict(stack=U["stack"], len=U["len"], lev=U["lev"])), ("5/5/5", dict(stack=(5, 5, 5), len=MAIN)), ("2/2/2", dict(stack=(2, 2, 2), len=PART5))]
drives = [("Si", {"Si": 1}), ("So", {"So": 1}), ("T", {"T": 1}), ("Si-So", {"Si": 1, "So": -1})]
rows, info = [], []
for cn, c in cells:
    for f in (0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3):
        for dn, dv in drives:
            for a in (0.0, 0.15, 0.3, 0.45, 0.6) if dn == "Si" else (0.15, 0.3, 0.45, 0.6):
                rows.append(dict(c, len=tuple(f * v for v in c["len"]), form="V", kw=20, dr=[(e, 1, abs(s) * a, 0.0 if s > 0 else 180.0, "cw") for e, s in dv.items()]))
                info.append((cn, f, dn, a))
t = time.time()
out = []
for i in range(0, len(rows), 64):
    r, d = floquet(rows[i:i + 64], nset=12, nkry=6, ne=(4, 3, 1), p=3, grade=0.0)
    for k, v in zip(info[i:i + 64], r):
        one = [a for a in v["all"] if abs(a[1]) < 90]
        half = [a for a in v["all"] if abs(a[1]) >= 90]
        out.append(dict(cell=k[0], scale=k[1], drive=k[2], amp=k[3], speed=v["speed"], hmin=v["hmin"], dead=v["dead"], one=one[0] if one else None, half=half[0] if half else None))
print("%d rows, %.0f s" % (len(rows), time.time() - t))
json.dump(out, open(H + r"\c3_scan.json", "w"), indent=1)
for lim in (0.386, 0.429):
    ok = [o for o in out if not o["dead"] and o["speed"] <= lim]
    print("speed up to %.3f: %d rows; growing 1-THz waves: %d; growing 0.5-THz waves: %d" % (lim, len(ok), sum(1 for o in ok if o["one"] and o["one"][0] > 0), sum(1 for o in ok if o["half"] and o["half"][0] > 0)))
    for key, nm in (("one", "1 THz"), ("half", "0.5 THz")):
        for cn, _ in cells:
            b = sorted([o for o in ok if o["cell"] == cn and o[key]], key=lambda o: -o[key][0])[:2]
            print("   best %-8s %-6s " % (nm, cn) + "; ".join("%.3f (turn %.0f, lengths x %.1f, %s %.2f, speed %.3f)" % (o[key][0], o[key][1], o["scale"], o["drive"], o["amp"], o["speed"]) for o in b))
