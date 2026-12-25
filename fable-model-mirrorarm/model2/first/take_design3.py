# -*- coding: utf-8 -*-
"""Takes the arms, clocks and nominal clocks of lane C (design\\design_choice2.json, status READY) into design_taken.json for rows3.py.  Written 24 December 2026."""
import hashlib
import json
import os
import time

import cell3 as M
from arms3 import DESIGN, load

d = load(DESIGN); assert d["status"] == "READY"
A = {a["name"]: a for a in d["arms"]}; keep = ("geometry", "stack_nm", "lengths_nm", "contact", "levels", "clock"); arms = {k: {x: a[x] for x in keep} for k, a in A.items()}
sets = {k: dict(nominal=float(v)) for k, v in d["nominal_clocks"].items()}
sets["A85-G-85"] = dict(clocks=A["A85"]["clocks"], nominal=float(A["A85"]["nominal_clock"]))
sets["A40-G-40"] = dict(clocks=A["A40"]["clocks"], nominal=float(A["A40"]["nominal_clock"]))
sets["A85-G-40"] = dict(clocks=A["A85"]["clocks_at_040"], nominal=float(A["A85"]["nominal_clock_at_040"]))
same = arms["A85"] == arms["A40"] and sets["A40-G-40"] == sets["A85-G-40"]
assert same == bool(d["A40_is_A85"])
if same:
    sets["A85-G-40"]["same_rows_as"] = "A40-G-40"
out = dict(taken=time.strftime("%Y-%m-%d %H:%M:%S"), source=DESIGN, source_time=d["time"], source_sha256=hashlib.sha256(open(DESIGN, "rb").read()).hexdigest(), A40_is_A85=same, arms=arms, sets=sets, expected={k: dict(at_nominal=a.get("expected"), at_040=a.get("expected_at_040")) for k, a in A.items()}, expected_known=d["expected_of_the_known_arms"])
f = os.path.join(M.HERE, "design_taken.json"); assert not os.path.exists(f) or load(f)["source_sha256"] == out["source_sha256"], "design_taken.json was made from another file"
json.dump(out, open(f, "w", encoding="utf-8"), indent=1)
for k, v in sets.items():
    print(k, v)
for k, a in arms.items():
    ln = a["lengths_nm"]; c = M.Cell("mirror", (ln["inner_S"], ln["gap"], ln["outer_S"])); gc = 169.75 * 2 * a["contact"]["l_c_nm"] * 1e-3 / (150 * 0.686); print(k, "cells", c.N, "dx %.4f nm" % (c.dx * M.LU), "g_c by the plan's formula %.4f (file %.4f)" % (gc, a["contact"]["g_c"]))
