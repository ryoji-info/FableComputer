# -*- coding: utf-8 -*-
"""schema3.py - are the driver's files as result_schema3.md asks? No NaN or Infinity in any JSON file; the keys of sections 1 and 4 of the schema are there."""
import json
import os

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
HERE = os.path.dirname(os.path.abspath(__file__))
hits = []


def load(p):
    return json.load(open(p, encoding="utf-8"), parse_constant=lambda c: hits.append((os.path.basename(p), c)))


n = 0
for a in ("rows", "c2_rows"):
    for f in sorted(os.listdir(os.path.join(F, a))):
        load(os.path.join(F, a, f))
        n += 1
for f in ("result3_first.json", "c2_result3_first.json", "c2_held_raw.json", "c2_held_raw_strip.json", "c2_held_x.json", "c2_tables.json", "c2_tables_strip.json", "c2_cases.json"):
    load(os.path.join(F, f))
    n += 1
mine = load(os.path.join(HERE, "recount3_first.json"))
print("%d files of the driver and my recount file read; NaN or Infinity found: %s" % (n, hits or "none"))
D = load(os.path.join(F, "c2_result3_first.json"))
SET = ["name", "arm", "friction_ps", "clock", "law", "kappa", "arms", "read_end", "theta_deg", "thresholds", "margins", "levels_noise_free", "spread", "F", "F_min", "speed_noise_free", "density_min_noise_free", "tests", "works",
       "other_read_ends", "single_arm", "level_bounds", "occurred_levels_inside_bounds", "rule_1_1"]
TEST = ["kind", "noise_scale", "s_stage", "groups", "slots_planned", "slots_read", "rows_lost", "slots_lost", "wrong_level", "wrong", "lowest_right", "F", "spread", "speed_with_noise", "density_min_with_noise"]
EXTRA = {"G3": ["wrong_AND", "wrong_OR", "first_slots_after_a_change"], "ACC": ["updates", "wrong_updates", "reads_against_ideal_sequence", "rows_with_an_error"], "SER": ["sum_bits", "wrong_sum_bits", "carries_written", "carries_decided", "wrong_carries", "words", "wrong_words"]}
AN = {"tables": ["arm", "W_over_W0", "friction_ps", "P0", "P1", "theta_deg", "M", "lambda", "u", "sha256", "frozen_at"], "Q1": ["friction_ps", "noise_scale", "reads", "per_x", "thresholds", "width_std_u_minus_x", "shift_mean_u_minus_x"],
      "Q2": ["friction_ps", "w", "sign_B", "variant", "noise_scale", "points_counted", "reads", "right", "v_unit", "g", "largest_abs_y_of_a_miss", "near_zero", "others"],
      "Q3": ["friction_ps", "w", "grid", "variant", "arm", "noise_scale", "reads", "wrong", "misses", "v_unit", "g"]}
for who, d in (("driver", D), ("recount", mine)):
    miss = []
    for s in d["sets"]:
        miss += [(s["name"], k) for k in SET if k not in s]
        if s["name"].startswith("HS"):
            miss += [(s["name"], k) for k in ("clocks", "nominal_clock") if k not in s]
        for t in s["tests"]:
            quiet = t["noise_scale"] == 0
            miss += [(s["name"], t["kind"], t["noise_scale"], k) for k in TEST if k not in t and not (quiet and k in ("F", "spread"))]
            for g, ks in EXTRA.items():
                if s["name"].startswith(g) and (g != "G3" or t["kind"].startswith("program")):
                    miss += [(s["name"], t["kind"], k) for k in ks if k not in t]
            if s["name"].startswith("C0") and "part_VI_read" not in t:
                miss.append((s["name"], "part_VI_read"))
    for part, ks in AN.items():
        for e in d["analogue"][part]:
            miss += [(part, k) for k in ks if k not in e]
    print("%s: made_by %s, code %s, %d sets, keys of the schema that are missing: %s" % (who, d["made_by"], d["code"], len(d["sets"]), miss[:8] or "none"))
