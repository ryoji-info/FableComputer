# -*- coding: utf-8 -*-
"""Held rows whose phasors at the read ends 38.864 and 42.864 (clock fully on) differ between the second and the third slot by more than 1e-4, and rows in which the fluid is faster than the waves could be."""
import json, os
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "held_first.json"), encoding="utf-8"))["rows"]
for r in D:
    if r["dead"]:
        continue
    d = [abs(complex(*a) - complex(*b)) for a, b in list(zip(r["Z"], r["Z_slot_before"]))[:2]]
    if max(d) > 1e-4:
        print(r["design"], "contact", r["contact"], "clock", r["clock"], "bit", r["bit"], "cells", r["cells"], r["variant"], "umax %.3f" % r["umax"], "| slot 2:", " ".join("%.4f" % abs(complex(*z)) for z in r["Z_slot_before"]), "| slot 3:", " ".join("%.4f" % abs(complex(*z)) for z in r["Z"]))
print("rows above the ceiling 0.429 (not failed):", sum(r["umax"] > 0.429 and not r["dead"] for r in D), " above 0.55:", [(r["design"], r["contact"], r["clock"], r["bit"], r["cells"], round(r["umax"], 3)) for r in D if r["umax"] > 0.55 and not r["dead"]])
