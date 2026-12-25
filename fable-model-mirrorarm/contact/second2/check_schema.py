# -*- coding: utf-8 -*-
"""Do the three result files have the layout of common/result_schema.md, and is every set, clock and test of the plan in them?  Reads only.
usage: python check_schema.py"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ADD = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))["added_2026_12_23"]; ok = True


def bad(x):
    raise ValueError("not a JSON number: " + x)


load = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"), parse_constant=bad)           # NaN and Infinity are refused
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
three = lambda d: isinstance(d, dict) and set(d) == {"SUM", "CARRY", "OR"} and all(num(v) for v in d.values())


def tell(text, x):
    global ok
    ok &= bool(x); print("%s  %s" % ("yes" if x else "NO ", text))


h = load("held2_second.json"); tell("held2_second.json: code, cells, read ends", h["code"] == "second" and h["cells"] == 240 and h["read_ends"] == [38.864, 42.864, 46.864, 50.864, 54.864])
tell("  %d rows with the keys and kinds of the layout" % len(h["rows"]), len(h["rows"]) == 286 and all(r["design"] in "ND" and all(num(r[k]) for k in ("R", "law", "R_bit", "clock", "bit", "cells", "J", "umax")) and r["failed"] is False and len(r["Z"]) == 5 and all(len(z) == 2 and num(z[0]) and num(z[1]) for z in r["Z"]) for r in h["rows"]))
s = load("small2_second.json"); tell("small2_second.json: %d rows with the keys and kinds of the layout" % len(s["rows"]), s["code"] == "second" and s["clock"] == 0.002 and len(s["rows"]) == 12 and all(all(num(r[k]) for k in ("R", "level", "J", "size_per_clock", "phase_deg", "gain_dB_against_J0")) and r["steady"] is True and r["J"] == 0.123 for r in s["rows"]))
r = load("result_second.json"); S = r["sets"]; tell("result_second.json: code, made_by, %d sets" % len(S), r["code"] == "second" and r["made_by"] == "driver" and len(S) == 14)
B = ADD["noise_sizes_rule_B"]; want = [(x["design"], x["R"], x["law"], x["rule"]) for x in ADD["sets_with_noise"]]
tell("  the sets are those of the plan, in the plan's order", [(x["design"], x["R"], x["law"], x["noise_rule"]) for x in S] == want)
for x, p in zip(S, ADD["sets_with_noise"]):
    k = "%g" % p["R"] + (" law %g" % p["law"] if p["law"] else ""); t = [] if p.get("tuning_rows_only") else list(p.get("test_multiples", [1, 2])); y = {q["noise_scale"]: q for q in x["test"]}
    fail1 = bool(t) and max(y[1]["wrong"].values()) > 0; t += [0.5, 0.25] if fail1 else []; a = 0.00384 if p["rule"] == "A" else B[k]["second"]
    good = x["A_n"] == a and [c["clock"] for c in x["clocks"]] == p["clocks"] and list(y) == t and all(q["pairs"] == (32 if q["noise_scale"] in (3, 4) else 64) and q["slots"] == 16 * q["pairs"] and abs(q["A_n"] - q["noise_scale"] * a) < 1e-15 and three(q["wrong"]) and three(q["lowest_right"]) and three(q["F"]) and num(q["speed"]) and q["rows_failed"] == 0 for q in x["test"])
    good &= all(all(num(c[k]) for k in ("clock", "read_end", "size0", "size1", "angle_deg", "wave_unequal", "speed_thermal", "speed_noise_free", "slowest_wave")) and all(three(c[k]) for k in ("margin", "F", "wrong_tuning", "wrong_noise_free")) and c["slots_tuning"] == 128 and c["rows_failed"] == 0 and isinstance(c["admissible"], bool) and isinstance(c["why_not"], str) and c["admissible"] == (c["why_not"] == "") for c in x["clocks"])
    adm = [c for c in x["clocks"] if c["admissible"]]; best = max(adm, key=lambda c: min(c["F"]["SUM"], c["F"]["CARRY"])); good &= x["chosen_clock"] == best["clock"] and x["chosen_note"] == ("at the end of the list" if len(x["clocks"]) > 1 and best is x["clocks"][-1] else "")
    good &= x["works"] is (None if not p.get("test_multiples") and p.get("tuning_rows_only") else not fail1) and all(c["speed_thermal"] <= 0.386 for c in adm) and all(c["speed_thermal"] > 0.386 for c in x["clocks"] if not c["admissible"])
    tell("  %-16s noise size %.6f, %d clocks, chosen %.3f, tests at %s times the noise, works: %s" % (x["set"], x["A_n"], len(x["clocks"]), x["chosen_clock"], ", ".join("%g" % q for q in y) or "-", {None: "null", True: "yes", False: "no"}[x["works"]]), good)
import re                                                                       # the smallest density and the largest speed in all rows
lo = []; hi = []; n = 0
for f in sorted(os.listdir(os.path.join(HERE, "rows"))):
    if re.match(r"(tune|test|less)_\d+\.json$", f):
        for q in json.load(open(os.path.join(HERE, "rows", f), encoding="utf-8"), parse_constant=bad)["rows"]:
            t = "%s, clock %.3f, noise x %g, pair %d, arm %s" % (q["set"], q["clock"], q["scale"], q["pair"], q["arm"]); lo.append((q["density_min"], t)); hi.append((q["umax"], t)); n += 1; ok &= not q["failed"]
tell("all %d rows of 17 slots: finite numbers, none failed; smallest density %.3f (%s); largest fluid speed %.3f (%s)" % (n, *min(lo), *max(hi)), n == 5742 and min(lo)[0] > 0)
print("passed" if ok else "FAILED"); sys.exit(0 if ok else 1)
