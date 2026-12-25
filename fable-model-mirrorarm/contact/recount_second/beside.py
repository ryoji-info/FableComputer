# -*- coding: utf-8 -*-
"""Numbers for the report that stand beside the counts: how close the choices were, the speed at x = 0, which rows pass the ceiling."""
import json, os
import numpy as np
import reader as R, recount as Q
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); T = json.load(open(os.path.join(HERE, "recount_second_details.json"), encoding="utf-8"))
rows, _ = Q.read_files()
print("set | chosen clock | read end | smaller F at the five read ends | next admissible clock: its smaller F | speed thermal tuning, in the cells / at x = 0")
for m, t in zip(M["sets"], T["sets"]):
    i = [c["clock"] for c in m["clocks"]].index(m["chosen_clock"]); f = [max(c["smaller_F_at_the_read_ends"]) for c in t["clocks"]]
    others = [(f[k], m["clocks"][k]["clock"]) for k in range(len(f)) if k != i and m["clocks"][k]["admissible"]]; o = max(others) if others else None
    d = t["clocks"][i]
    print("%-14s %.3f  %.3f  %s  | %s | %.4f / %.4f" % (t["names_in_the_rows"][0], m["chosen_clock"], t["frozen_read_end"], " ".join("%.2f" % x for x in d["smaller_F_at_the_read_ends"]), "%.2f at %.3f (chosen %.2f)" % (*o, f[i]) if o else "none", m["clocks"][i]["speed_thermal"], d["speed_x0_thermal"]))
print("\nclocks whose admissibility would change with the speed at x = 0 itself:", [(t["names_in_the_rows"][0], c["clock"], round(c["speed_thermal"], 4), round(e["speed_x0_thermal"], 4)) for m, t in zip(M["sets"], T["sets"]) for c, e in zip(m["clocks"], t["clocks"]) if (c["speed_thermal"] <= 0.386) != (e["speed_x0_thermal"] <= 0.386)])
print("batches of test rows with a speed over 0.386 / over 0.429 in the cells or at x = 0:")
for m, t in zip(M["sets"], T["sets"]):
    for x, y in zip(m["test"], t["test"]):
        if max(x["speed"], y["speed_x0"]) > 0.386:
            r = [q for q in rows if q["set"] == t["names_in_the_rows"][0] and q["what"] != "tune" and q["scale"] == x["noise_scale"]]
            print("  %-14s noise %g x: %.4f in the cells, %.4f at x = 0; rows over 0.429 in the cells: %d of %d%s" % (t["names_in_the_rows"][0], x["noise_scale"], x["speed"], y["speed_x0"], sum(q["umax"] > 0.429 for q in r), len(r), "   OVER THE CEILING" if max(x["speed"], y["speed_x0"]) > 0.429 else ""))
print("\nthe other close read end (38.864 or 42.864), everything else the same: wrong S/C/O of the test rows at the plain noise size and at twice, frozen read end | other")
for m, t in zip(M["sets"], T["sets"]):
    if not m["test"]:
        continue
    n = t["names_in_the_rows"][0]; c = m["chosen_clock"]; nf = {r["arm"]: r["Z"] for r in rows if r["set"] == n and r["clock"] == c and r["scale"] == 0}; res = {}
    for j in (0, 1):
        ax = R.axes(nf["A"][:, j], nf["B"][:, j])
        for s in (1, 2):
            P = Q.pairs_in([r for r in rows if r["set"] == n and r["what"] == "test" and r["scale"] == s]); x = R.read_level(ax, (nf["A"][:, j], nf["B"][:, j]), [(a["Z"][:, j], b["Z"][:, j]) for a, b in P.values()])
            res[j, s] = "/".join(str(x["wrong"][o]) for o in R.OUTPUTS)
    jf = R.READ_ENDS.index(t["frozen_read_end"]); print("  %-14s %s, %s | %s, %s" % (n, res[jf, 1], res[jf, 2], res[1 - jf, 1], res[1 - jf, 2]))
print("\nspeed at x = 0 minus speed in the cells, over all 63 clocks (thermal tuning rows) and 38 batches of test rows:")
for des in "ND":
    v = [(e["speed_x0_thermal"] - c["speed_thermal"], t["names_in_the_rows"][0], "clock %.3f" % c["clock"]) for m, t in zip(M["sets"], T["sets"]) if m["design"] == des for c, e in zip(m["clocks"], t["clocks"])]
    v += [(y["speed_x0"] - x["speed"], t["names_in_the_rows"][0], "test rows, noise %g x" % x["noise_scale"]) for m, t in zip(M["sets"], T["sets"]) if m["design"] == des for x, y in zip(m["test"], t["test"])]
    print("  design %s: %d values, from %+.4f (%s, %s) to %+.4f (%s, %s)" % (des, len(v), *min(v), *max(v)))
print("smaller F of SUM and CARRY of the test rows at the plain noise size:", ", ".join("%s %.2f" % (n, f) for f, n in sorted(((min(x["F"]["SUM"], x["F"]["CARRY"]), t["names_in_the_rows"][0]) for m, t in zip(M["sets"], T["sets"]) for x in m["test"] if x["noise_scale"] == 1), reverse=True)))