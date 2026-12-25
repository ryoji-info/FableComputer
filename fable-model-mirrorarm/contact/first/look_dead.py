# -*- coding: utf-8 -*-
"""Lists the held rows of held_first.json that failed, and the rows next to them (same design, level; all contacts at the largest clocks)."""
import json, os
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "held_first.json"), encoding="utf-8")); R = D["rows"]
print("rows", len(R), "failed", sum(r["dead"] for r in R))
for r in R:
    if r["dead"]:
        print("FAILED", r["design"], "contact", r["contact"], "clock", r["clock"], "bit", r["bit"], "cells", r["cells"], r["variant"], "umax %.3g" % r["umax"], "|Z| slot 2 %.4g, slot 3 %.4g" % tuple(abs(complex(*r[k][1])) for k in ("Z_slot_before", "Z")))
for d, clocks in (("N", (0.26, 0.32, 0.4)), ("D", (0.2, 0.26, 0.32))):
    for b in (0, 1):
        for A in clocks:
            q = [r for r in R if r["design"] == d and r["bit"] == b and r["clock"] == A and r["cells"] == 99 and r["variant"] == "density"]
            print(d, "bit", b, "clock", A, " ".join("%g:%s%.3f/%.3f" % (r["contact"], "X" if r["dead"] else "", abs(complex(*r["Z"][1])), min(r["umax"], 99)) for r in q))
