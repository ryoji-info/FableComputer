# -*- coding: utf-8 -*-
"""Extra to step 5: does the spread of the read depend on the grid of the second code?  The driver's own grid check (second\\gridcheck_read.json: test rows on the plan's cells, 1,024 slots, and 512 slots on another
number of cells, new seeds), only the arithmetic is mine: spread on the finer grid over spread on the coarser one, SUM and CARRY taken as independent, chance 1/sqrt(2 n) each."""
import json, math, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(os.path.join(H, "..", "second", "gridcheck_read.json"), encoding="utf-8")); out = {}
for read in ("Z", "Z_part6"):
    for name, sets in (("mirrored arm, 480 cells over 240", ("M50", "M220", "MC1", "MC2")), ("quarter cell, 480 cells over 240", ("QB0", "QB150", "QV150"))):
        v, w = [], []
        for s in sets:
            r = {x["cells"]: x for x in d if x["set"] == s and x["read"] == read}
            for i in (0, 1):
                a, b = r[480], r[240]; v.append(a["spread"][i] / b["spread"][i]); w.append(math.hypot(1 / math.sqrt(2 * a["n"]), 1 / math.sqrt(2 * b["n"])) * v[-1])
        v, w = np.array(v), np.array(w); m = float((v / w ** 2).sum() / (1 / w ** 2).sum()); e = float((1 / w ** 2).sum() ** -0.5); out[read + " " + name] = (m, e, v.tolist()); print("read %-8s %s: %.3f +- %.3f   single ones %s" % (read, name, m, e, " ".join("%.3f" % x for x in v)))
C = json.load(open(os.path.join(H, "noise.json"), encoding="utf-8"))["lane_C"]; print("noise of one arm, this code over lane C's program (100 cells per half), by clock (bit 0, bit 1):")
for r in C:
    if r["bit0"][2]:
        print("   %-5s %.3f  %.2f %.2f" % (r["set"], r["clock"], r["bit0"][0] / r["bit0"][1], r["bit1"][0] / r["bit1"][1]))
ch = [(r["bit%d" % b][0] / r["bit%d" % b][1]) for r in C for b in (0, 1) if (r["set"], r["clock"]) in (("M50", 0.1), ("M220", 0.14), ("MC1", 0.14), ("MC2", 0.13))]; out["chosen clocks, over lane C"] = (float(np.mean(ch)), float(np.std(ch, ddof=1) / math.sqrt(len(ch))), ch); print("at the chosen clocks: mean %.3f +- %.3f, %s" % (np.mean(ch), np.std(ch, ddof=1) / math.sqrt(len(ch)), " ".join("%.2f" % x for x in ch)))
for word, pick in (("weakest", min), ("strongest compared", max)):
    c = {s: pick(r["clock"] for r in C if r["set"] == s and r["bit0"][2]) for s in ("M50", "M220", "MC1", "MC2")}; v = [r["bit%d" % b][0] / r["bit%d" % b][1] for r in C for b in (0, 1) if r["clock"] == c[r["set"]]]
    out[word] = (float(np.mean(v)), float(np.std(v, ddof=1) / math.sqrt(len(v))), c); print("at the %s clock of each set %s: mean %.3f +- %.3f" % (word, c, *out[word][:2]))
json.dump(out, open(os.path.join(H, "grid_noise.json"), "w"), indent=1)
