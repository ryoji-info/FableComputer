# -*- coding: utf-8 -*-
"""Builds c2_result3_first.json: everything of part 1's result3_first.json unchanged, plus the sets ACC and SER (c2_loops.json) and the part "analogue" (c2_analogue.json).  Checks the keys of common\\result_schema3.md and that part 1's sets are the same objects.
usage: c2_full.py            Run c2_analogue.py count and c2_loop.py count first.  Written 24 December 2026."""
import hashlib
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()
old = J("result3_first.json"); new = J("c2_loops.json")["sets"]; an = J("c2_analogue.json"); assert old["analogue"] == {} and not {s["name"] for s in old["sets"]} & {s["name"] for s in new}
SET = "name arm friction_ps clock law kappa arms read_end theta_deg thresholds margins levels_noise_free spread F F_min speed_noise_free density_min_noise_free tests works other_read_ends single_arm level_bounds occurred_levels_inside_bounds rule_1_1".split()
TEST = "kind noise_scale s_stage groups slots_planned slots_read rows_lost slots_lost wrong_level wrong lowest_right F spread speed_with_noise density_min_with_noise".split()
MORE = dict(A="updates wrong_updates reads_against_ideal_sequence rows_with_an_error".split(), S="sum_bits wrong_sum_bits carries_written carries_decided wrong_carries words wrong_words".split())
miss = []; need = lambda d, keys, where: miss.extend("%s: %s" % (where, k) for k in keys if k not in d)
for s in new:
    need(s, SET, s["name"]); [need(t, TEST + MORE[s["name"][0]], "%s %s %s %s" % (s["name"], t["kind"], t["noise_scale"], t["s_stage"])) for t in s["tests"]]
for t in an["tables"]:
    need(t, "arm W_over_W0 friction_ps P0 P1 theta_deg M lambda u sha256 frozen_at".split(), "table"); assert len(t["u"]) == len(t["lambda"]) == 41
for e in an["Q1"]:
    need(e, "friction_ps noise_scale reads per_x thresholds width_std_u_minus_x shift_mean_u_minus_x".split(), "Q1"); [need(p, "x reads mean_u std_u mean_u_minus_x std_u_minus_x".split(), "Q1 per_x") for p in e["per_x"]]; [need(p, "r x_star width inputs_on_the_slope".split(), "Q1 thresholds") for p in e["thresholds"]]
for e in an["Q2"]:
    need(e, "friction_ps w sign_B variant noise_scale points_counted reads right v_unit g largest_abs_y_of_a_miss near_zero others".split(), "Q2")
for e in an["Q3"]:
    need(e, "friction_ps w grid variant arm noise_scale reads wrong misses v_unit g".split() + (["first_8_per_point"] if e["noise_scale"] == 1 and e["grid"] == "5x5" else []), "Q3")
out = dict({k: v for k, v in old.items() if k not in ("sets", "analogue", "time")}, time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=old["sets"] + new, analogue={k: v for k, v in an.items() if k != "time"}, part_1=dict(file="result3_first.json", sha256=sha("result3_first.json"), time=old["time"], sets=len(old["sets"])))
f = "c2_result3_first.json"; json.dump(out, open(os.path.join(HERE, f), "w", encoding="utf-8"), indent=1, allow_nan=False); back = J(f); assert back["sets"][:len(old["sets"])] == old["sets"] and all(back[k] == old[k] for k in ("code", "made_by"))
print("%s: sets %s; analogue: %d tables, Q1 %d, Q2 %d, Q3 %d entries; missing keys: %s; part 1's sets unchanged: True; written %s; sha256 %s" % (f, [s["name"] for s in out["sets"]], len(an["tables"]), len(an["Q1"]), len(an["Q2"]), len(an["Q3"]), miss or "none", out["time"], sha(f)))
