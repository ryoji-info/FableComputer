# -*- coding: utf-8 -*-
"""own3_grid.py - held bits with my own program (own3.py) on 214, 428 and 642 cells, third slot, read end 42.864, carried on to fine cells (error ~ cell^2):
  A85S  clocks 0.260 (0.85 ps) and 0.375 (0.40 ps): strip read and wall read, wave between the bits, to be laid beside the driver's grid check (REPORT.md, section 3)
  A85   widths 1, 1.2088, 0.7912 at both friction times: how P1 - P0 changes with the width, beside the driver's tables"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own3 as O  # noqa: E402

TAU = {0.85: 3.4359, 0.40: 1.6169}
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
held = {a: json.load(open(os.path.join(FIRST, f), encoding="utf-8"))["rows"] for a, f in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
stored = lambda a, fr, W, lam: [complex(*r["y"][1]) for r in held[a] if (r["friction_ps"], r["W_over_W0"], r["lam"]) == (fr, W, lam)][0]
CL = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
grids = [int(x) for x in sys.argv[1].split(",")]
res = {}
print("own3_grid start", time.strftime("%H:%M:%S"), flush=True)
for arm in ("A85S", "A85"):
    keys = [(fr, W, b) for fr in (0.85, 0.40) for W in (1.0, 1.2088, 0.7912) for b in (0.0, 1.0)]
    rows = [dict(clock=CL[arm, fr], tau=TAU[fr], gc=0.5279 / W, lam=[b] * 3, noise=0.0, W=0.686 * W, kappa=0.45) for fr, W, b in keys]
    for N in grids:
        r = O.run(rows, N=N, npp=400 * N // 214, **(dict(strip=60.0, slit=10.0) if arm == "A85S" else {}))
        for i, k in enumerate(keys):
            res[(arm, N) + k] = (complex(r["Z"][i, 1, 2]), complex(r["wall"][i, 1, 2]))
        print("%s %d cells: %.0f s %s" % (arm, N, r["seconds"], time.strftime("%H:%M:%S")), flush=True)


def fine(f):
    """value carried on to fine cells from the two finest grids (error ~ cell^2)"""
    a, b = grids[-2], grids[-1]
    q = (b / a) ** 2
    return (q * f(b) - f(a)) / (q - 1)


out = []
for arm, kinds in (("A85S", ((0, "strip read"), (1, "wall read"))), ("A85", ((0, "wall read"),))):
    for fr in (0.85, 0.40):
        for W in (1.0, 1.2088, 0.7912):
            for j, label in kinds:
                d = lambda N: res[arm, N, fr, W, 1.0][j] - res[arm, N, fr, W, 0.0][j]
                vals = [abs(d(N)) for N in grids]
                st = abs(stored(arm, fr, W, 1.0) - stored(arm, fr, W, 0.0)) if j == 0 and any((r["friction_ps"], r["W_over_W0"]) == (fr, W) for r in held[arm]) else None
                sizes = [fine(lambda N, b=b: abs(res[arm, N, fr, W, b][j])) for b in (0.0, 1.0)]
                out.append(dict(arm=arm, friction=fr, W=W, read=label, cells=grids, wave=vals, fine=float(fine(lambda N: abs(d(N)))), stored_214=st, sizes_fine=sizes))
                print("%-4s %.2f ps W/W0 %.4f %-10s wave between the bits: %s cells: %s; carried on to fine cells %.4f; stored (driver, 214 cells) %s; sizes of the bits, fine: %.4f %.4f" % (
                    arm, fr, W, label, "/".join(map(str, grids)), " ".join("%.4f" % v for v in vals), out[-1]["fine"], "-" if st is None else "%.4f" % st, *sizes), flush=True)
print()
for arm in ("A85", "A85S"):
    for fr in (0.85, 0.40):
        o = {x["W"]: x for x in out if x["arm"] == arm and x["friction"] == fr and x["read"] == ("strip read" if arm == "A85S" else "wall read")}
        a = o[1.2088]["fine"] / o[0.7912]["fine"]
        s = o[1.2088]["stored_214"] / o[0.7912]["stored_214"]
        print("%-4s %.2f ps: wave of the wide arm over that of the narrow one: mine %.4f on 214 cells, %.4f carried on; stored %.4f" % (arm, fr, o[1.2088]["wave"][0] / o[0.7912]["wave"][0], a, s))
json.dump(out, open(os.path.join(HERE, "own3_grid.json"), "w"), indent=1)
print("done", time.strftime("%H:%M:%S"))
