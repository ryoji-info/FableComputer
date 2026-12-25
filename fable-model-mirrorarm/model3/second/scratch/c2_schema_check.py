# -*- coding: utf-8 -*-
# c2_result3_second.json against result_schema3.md, parts 1 and 4: every key there, with the right kind of value; no NaN or Infinity; part 1's sets unchanged.  After schema_check.py of part 1.
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []; num = (int, float)


def no(x):
    raise ValueError("NaN or Infinity in the file: " + x)


r = json.load(open(os.path.join(ROOT, "c2_result3_second.json"), encoding="utf-8"), parse_constant=no); old = json.load(open(os.path.join(ROOT, "result3_second.json"), encoding="utf-8"), parse_constant=no)


def need(o, keys, where):
    for k, t in keys.items():
        if k not in o:
            bad.append((where, k, "missing"))
        elif not isinstance(o[k], t):
            bad.append((where, k, type(o[k]).__name__))


need(r, dict(code=str, made_by=str, time=str, sets=list, analogue=dict), "file"); same = r["sets"][:len(old["sets"])] == old["sets"] and all(r[k] == old[k] for k in old if k not in ("sets", "analogue", "time"))
SET = dict(name=str, arm=str, friction_ps=num, clock=num, law=str, kappa=num, arms=list, read_end=num, theta_deg=num, thresholds=list, margins=list, levels_noise_free=list, spread=num, F=list, F_min=num, speed_noise_free=num, density_min_noise_free=num, tests=list, works=bool, other_read_ends=list, single_arm=dict, level_bounds=list, occurred_levels_inside_bounds=bool)
TEST = dict(kind=str, noise_scale=num, s_stage=num, groups=int, slots_planned=int, slots_read=int, rows_lost=int, slots_lost=int, wrong_level=int, wrong=dict, lowest_right=num, F=list, spread=num, speed_with_noise=num, density_min_with_noise=num)
for s in r["sets"][len(old["sets"]):]:
    w = s["name"]; need(s, SET, w); n = len(s["arms"])
    if "rule_1_1" not in s or not (s["rule_1_1"] is None or {"theta_deg", "thresholds", "margins"} <= set(s["rule_1_1"])):
        bad.append((w, "rule_1_1", "form"))
    if s["read_end"] != 42.864 or len(s["thresholds"]) != n or len(s["margins"]) != n or len(s["F"]) != n:
        bad.append((w, "read end or number of thresholds", ""))
    for o in s["other_read_ends"]:
        need(o, dict(read_end=num, margins=list, spread=num, F_min=num), w + " other read end")
    for t in s["tests"]:
        need(t, TEST, w + " " + t["kind"]); need(t, dict(updates=int, wrong_updates=int, reads_against_ideal_sequence=dict, rows_with_an_error=int) if w.startswith("ACC") else dict(sum_bits=int, wrong_sum_bits=int, carries_written=int, carries_decided=int, wrong_carries=int, words=int, wrong_words=int), w + " " + t["kind"])
a = r["analogue"]; need(a, dict(tables=list, Q1=list, Q2=list, Q3=list), "analogue")
for t in a["tables"]:
    need(t, {"arm": str, "W_over_W0": num, "friction_ps": num, "P0": list, "P1": list, "theta_deg": num, "M": num, "lambda": list, "u": list, "sha256": str, "frozen_at": str}, "table")
    if len(t["lambda"]) != 41 or len(t["u"]) != 41:
        bad.append(("table", "41 values", ""))
for q in a["Q1"]:
    need(q, dict(friction_ps=num, noise_scale=int, reads=int, per_x=list, thresholds=list, width_std_u_minus_x=num, shift_mean_u_minus_x=num), "Q1")
    for p in q["per_x"]:
        need(p, dict(x=num, reads=int, mean_u=num, std_u=num, mean_u_minus_x=num, std_u_minus_x=num), "Q1 per x")
    for t in q["thresholds"]:
        need(t, dict(r=num, inputs_on_the_slope=int), "Q1 threshold")
        if (t["x_star"] is None) != (t["inputs_on_the_slope"] < 3) or (t["width"] is None) != (t["inputs_on_the_slope"] < 3):
            bad.append(("Q1", "fit given or not", t["r"]))
for q in a["Q2"]:
    need(q, dict(friction_ps=num, w=num, sign_B=int, variant=str, noise_scale=int, points_counted=int, reads=int, right=int, v_unit=num, g=list, near_zero=dict, others=dict), "Q2"); [need(q[k], dict(points=int, reads=int, right=int), "Q2 " + k) for k in ("near_zero", "others")]
    if "largest_abs_y_of_a_miss" not in q or q["near_zero"]["reads"] + q["others"]["reads"] != q["reads"]:
        bad.append(("Q2", "near zero and others", ""))
for q in a["Q3"]:
    need(q, dict(friction_ps=num, w=num, grid=str, variant=str, arm=str, noise_scale=int, reads=int, wrong=int, first_8_per_point=dict, misses=list, v_unit=num, g=list), "Q3"); [need(m, dict(x_A=num, x_B=num, y=num, times=int), "Q3 miss") for m in q["misses"]]
text = "part 1's sets and keys unchanged: %s | new sets %s with %s tests | tables %d, Q1 %d (planned 4, and 2 without noise), Q2 %d of 36, Q3 %d of 34 | points that do not follow the schema: %s" % (same, [s["name"] for s in r["sets"][len(old["sets"]):]], [len(s["tests"]) for s in r["sets"][len(old["sets"]):]], len(a["tables"]), len(a["Q1"]), len(a["Q2"]), len(a["Q3"]), bad or "none"); print(text); open(os.path.join(ROOT, "logs", "c2_schema_check.txt"), "w", encoding="utf-8").write(text + "\n")
