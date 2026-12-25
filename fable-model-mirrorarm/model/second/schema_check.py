# -*- coding: utf-8 -*-
"""held_second.json and result_second.json against common\\result_schema.md and plan_values.json: every key of the layout there, numbers as numbers, every state and set of the plan there.  No run."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(os.path.dirname(HERE), "common"); pv = json.load(open(os.path.join(C, "plan_values.json"), encoding="utf-8")); bad = []
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)


def need(o, keys, where):
    for k in keys:
        if k not in o:
            bad.append("%s: key %s missing" % (where, k))


def text_numbers(o, where):
    if isinstance(o, dict):
        [text_numbers(v, where + "." + str(k)) for k, v in o.items()]
    elif isinstance(o, list):
        [text_numbers(v, where) for v in o[:50]]
    elif isinstance(o, str):
        try:
            float(o); bad.append("number as text at " + where)
        except ValueError:
            pass
    elif isinstance(o, float) and o != o:
        bad.append("NaN at " + where)


h = json.load(open(os.path.join(HERE, "held_second.json"))); r = json.load(open(os.path.join(HERE, "result_second.json")))
for i, x in enumerate(h["rows"]):
    need(x, ("geometry", "design", "contact", "R_ohm_um", "form", "clock", "bit", "cells", "Z", "second_harmonic", "umax", "failed"), "held row %d" % i); assert len(x["Z"]) == 5 and all(len(z) == 2 and num(z[0]) and num(z[1]) for z in x["Z"])
    if x["geometry"] == "mirror":
        need(x, ("Z_ends",), "held row %d" % i); e = max(abs(x["Z"][j][k] - 0.5 * (x["Z_ends"]["right"][j][k] - x["Z_ends"]["left"][j][k])) for j in range(5) for k in (0, 1)); assert e < 1e-9, e
    need(x["second_harmonic"], ("centre", "left_end", "right_end"), "held row %d harmonics" % i)
print("held: %d rows, code %s; mirror %d, quarter %d, failed %d" % (len(h["rows"]), h["code"], sum(x["geometry"] == "mirror" for x in h["rows"]), sum(x["geometry"] == "quarter" for x in h["rows"]), sum(x["failed"] for x in h["rows"])))
have = {(x["contact"], x["form"], round(x["clock"], 6), x["bit"]) for x in h["rows"] if x["geometry"] == "mirror"}; print("   mirror: contacts, forms, clocks:", sorted({a for a, *_ in have}), sorted({b for _, b, *_ in have}), sorted({c for _, _, c, _ in have}), "all combinations there:", len(have) == len({a for a, *_ in have}) * 2 * len({c for _, _, c, _ in have}) * 2)
three = ("SUM", "CARRY", "OR"); sets = r["sets"]; plan = {s["name"]: s for s in pv["sets_with_noise"]}
for s in sets:
    w = "set " + s["name"]; need(s, ("name", "geometry", "design", "contact", "R_ohm_um", "form", "noise", "W_um", "clocks", "chosen_clock", "chosen_note", "test", "works"), w)
    for c in s["clocks"]:
        need(c, ("clock", "read_end", "size0", "size1", "angle_deg", "wave_unequal", "margin", "F", "wrong_tuning", "slots_tuning", "wrong_noise_free", "speed_thermal", "speed_noise_free", "rows_failed", "admissible", "why_not"), w); [need(c[k], three, w + " " + k) for k in ("margin", "F", "wrong_tuning", "wrong_noise_free")]
    for t in s["test"]:
        need(t, ("noise_scale", "W_um", "pairs", "slots", "wrong", "lowest_right", "F", "speed", "rows_failed"), w + " test"); assert abs(t["W_um"] - 0.686 / t["noise_scale"] ** 2) < 1e-9
    print("%-6s clocks %s, chosen %.3f, test scales %s, works %s%s" % (s["name"], [c["clock"] for c in s["clocks"]], s["chosen_clock"], [t["noise_scale"] for t in s["test"]], s["works"], "" if s["name"] not in plan else ", clocks as in the plan: %s" % (list(map(float, plan[s["name"]]["clocks"])) == [float(c["clock"]) for c in s["clocks"]])))
print("sets of the plan missing:", sorted(set(plan) - {s["name"] for s in sets})); text_numbers(h, "held"); text_numbers(r, "result"); print("problems:", bad[:10] or "none"); print("keys of result_second.json:", [k for k in r])
