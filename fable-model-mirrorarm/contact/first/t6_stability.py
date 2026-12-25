# -*- coding: utf-8 -*-
"""T6: rows of 17 slots with switching bits and noise at 200 and 1000 ohm um run through without blowing up, in both designs: at the published clocks (N 0.140, D 0.060) and at
the largest clocks of the lists (0.400, 0.320), with noise of Part VI's size (0.0038) and, harder, with 4 and 10 times that size.  Also 57.2 ohm um at the largest clocks.
usage: t6_stability.py run   (goes through with_gpu.py)   |   t6_stability.py read"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows_first as F
base = os.path.join(HERE, "t6_stability")
if sys.argv[1] == "run":
    rows, seed = [], 7700000                                        # seeds of this test only; not in plan_values.json and not in the package
    for d, clocks in (("N", (0.140, 0.400)), ("D", (0.060, 0.320))):
        for clk in clocks:
            for R in (57.2, 200.0, 1000.0) if clk > 0.2 else (200.0, 1000.0):
                for m in (1, 4, 10):
                    for a in "AB":
                        rows.append(F.row("%s_c%.3f_R%g_x%d_%s" % (d, clk, R, m, a), a, d, R, clk, m * F.A0, seed)); seed += 1
    json.dump(dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=rows), open(base + ".job.json", "w"))
    if os.path.exists(base + ".json"):
        os.remove(base + ".json")
    F.run([base])
d = json.load(open(base + ".json")); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"]); rows = d["job"]["rows"]
print("T6: %d rows of 17 slots, %.0f s; rows that failed (not finite or density below 1e-6 at any time): %d; all phasors finite: %s" % (len(rows), d["seconds"], sum(d["dead"]), bool(np.isfinite(Z).all())))
print("| design, clock | contact | noise / 0.0038 | failed | largest fluid speed of the two arms | size of bit 0, bit 1 in slots 1-8 | in slots 9-16 (read end 42.864) |")


def size(i, bit, slots):
    """mean size of the drain wave of one bit state over the given slots of both arms (rows i and i + 1), read end 42.864"""
    return np.mean([abs(Z[k][1][j]) for k in (i, i + 1) for j in slots if rows[k]["bits"][j] == bit])


for i in range(0, len(rows), 2):
    r = rows[i]; early, late = range(1, 9), range(9, 17)
    print("| %s, %.3f | %g | %.0f | %d | %.3f, %.3f | %.4f, %.4f | %.4f, %.4f |" % (r["tag"][0], r["A"], r["R"], r["noiseA"] / F.A0, sum(d["dead"][i:i + 2]), *d["umax"][i:i + 2], size(i, 0, early), size(i, 1, early), size(i, 0, late), size(i, 1, late)))
