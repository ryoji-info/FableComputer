# -*- coding: utf-8 -*-
"""show3.py - prints a recount file as tables (no new numbers)."""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
f = lambda x, n=4: "-" if x is None else ("%.*f" % (n, x))
L = lambda xs, n=4: "[" + ", ".join(f(x, n) for x in xs) + "]"
print(d["time"])
for s in d["sets"]:
    print("=" * 130)
    print(s["name"], s["arm"], s["friction_ps"], "clock", s["clock"], "theta", s["theta_deg"], "works", s["works"])
    print("  thresholds", L(s["thresholds"], 5), " margins", L(s["margins"], 5), " spread", f(s["spread"], 6), " F", L(s["F"], 2), " F_min", f(s["F_min"], 2))
    print("  rule 1.1:", None if s["rule_1_1"] is None else (s["rule_1_1"]["theta_deg"], L(s["rule_1_1"]["margins"], 5)), " inside bounds:", s["occurred_levels_inside_bounds"])
    print("  occurred:", [(o["level"], o["slots"], f(o["v_min"]), f(o["v_max"])) for o in s["levels_noise_free"]])
    print("  bounds  :", [(o["level"], f(o["L"]), f(o["U"])) for o in s["level_bounds"]])
    print("  other read ends:", [(o["read_end"], o["theta_deg"], L(o["margins"], 4), f(o["spread"], 5), f(o["F_min"], 2)) for o in s["other_read_ends"]])
    print("  speed / density without noise", f(s["speed_noise_free"]), f(s["density_min_noise_free"]), " noise-free wrong", s["noise_free_tuning"], " tuning with noise wrong level", s["tuning_with_noise"]["wrong_level"], s["tuning_with_noise"]["wrong"], "lowest right", f(s["tuning_with_noise"]["lowest_right"], 3))
    for c in s.get("clocks", []):
        print("   clock", c["clock"], "theta", c["theta_deg"], "m", L(c["margins"], 5), "spread", f(c["spread"], 6), "F", L(c["F"], 2), "speed", f(c["speed_noise_free"]), "density", f(c["density_min_noise_free"]), "noisy", f(c["speed_with_noise"]), f(c["density_min_with_noise"]), "wrong", c["wrong_tuning"], c["wrong_noise_free"], "limits", c["inside_the_limits_of_1_6"], "1.1:", c["rule_1_1"]["theta_deg"], L(c["rule_1_1"]["margins"], 5))
    for t in s["tests"]:
        print("  %-22s n=%s s=%s groups %d slots %d/%d lost rows %d slots %d | wrong level %d %s | lowest %s | spread %s F %s | speed %s density %s" % (
            t["kind"], t["noise_scale"], t["s_stage"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["slots_lost"], t["wrong_level"], t["wrong"],
            f(t["lowest_right"], 3), f(t.get("spread"), 6), L(t["F"], 2) if t.get("F") else "-", f(t["speed_with_noise"]), f(t["density_min_with_noise"])))
        ex = {k: v for k, v in t.items() if k in ("wrong_AND", "wrong_OR", "slots_AND", "slots_OR", "first_slots_after_a_change", "updates", "wrong_updates", "updates_really_written",
              "wrong_updates_of_the_bits_really_written", "updates_all_slots", "wrong_updates_all_slots", "reads_against_ideal_sequence", "register_against_ideal_sequence",
              "rows_with_an_error", "rows_starting_with_a_1", "sum_bits", "wrong_sum_bits", "wrong_sum_bits_against_the_levels_held", "carries_decided", "wrong_carries",
              "wrong_carries_against_the_true_addition", "carries_written", "wrong_carries_written", "words", "wrong_words", "words_not_read") or k.startswith("check_")
              or k in ("lowest_right_without_the_stage_number", "wrong_level_without_the_stage_number", "twins_without_noise", "mean_shift")}
        if ex:
            print("       ", ex)
        if "part_VI_read" in t:
            for k, v in t["part_VI_read"].items():
                print("        Part VI's read", k, v["read_end"], "F", {a: f(b, 2) for a, b in v["F"].items()}, "wrong", v["wrong"], "lowest", {a: f(b, 3) for a, b in v["lowest_right"].items()}, "margin", {a: f(b, 5) for a, b in v["margin"].items()})
A = d["analogue"]
print("=" * 130)
print("TABLES")
for t in A["tables"]:
    print("  %-4s %-8s W %.4f fr %.2f clock %.3f theta %.4f M %.6f P0 %s P1 %s monotone %s u(0.5) %.4f" % (t["arm_kind"], t["arm"], t["W_over_W0"], t["friction_ps"], t["clock"], t["theta_deg"], t["M"], L(t["P0"], 6), L(t["P1"], 6), t["u_is_monotone"], t["u"][20]))
for z in A["measured_zeros"]:
    print("  zero", z["arm"], z["friction_ps"], z["W_over_W0"], z["variant"], "lam", f(z["lam"], 12), "from my table", f(z["lam_from_my_table"], 12), L(z["y"], 9))
print("largest |stored level - my table|:")
for k, v in A["largest_difference_of_a_stored_level_from_my_table"].items():
    print("   %-30s %.3g" % (k, v))
print("Q1")
for q in A["Q1"]:
    print("  fr %.2f scale %d rows %d reads %d width %.5f shift %+.5f  v0-mid %.2e M" % (q["friction_ps"], q["noise_scale"], q["rows"], q["reads"], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"], q["v0_minus_middle_over_M"]))
    for t in q["thresholds"]:
        print("       r %+.4f inputs on the slope %d x* %s width %s wrong side %d above %s" % (t["r"], t["inputs_on_the_slope"], f(t["x_star"], 4), f(t["width"], 4), t["wrong_side"], t["reads_above"]))
    print("       std per x", [round(p["std_u_minus_x"], 4) for p in q["per_x"]])
    print("       mean per x", [round(p["mean_u_minus_x"], 4) for p in q["per_x"]], "reads", sorted({p["reads"] for p in q["per_x"]}))
print("Q2")
for q in A["Q2"]:
    print("  fr %.2f w %.1f sign %+d %-11s scale %d: points %d reads %d right %d | near zero %s | others %s | v_unit %.5f g %s | largest |y| of a miss %s | dev mean %+.4f std %.4f max %.4f | per point %s | alt zero %s" % (
        q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"], q["points_counted"], q["reads"], q["right"], tuple(q["near_zero"].values()), tuple(q["others"].values()), q["v_unit"], L(q["g"], 5),
        f(q["largest_abs_y_of_a_miss"], 4), q["deviation_from_y"]["mean"], q["deviation_from_y"]["std"], q["deviation_from_y"]["largest"], q["reads_per_point"], q.get("right_with_the_zero_of_the_corrected_case")))
print("Q3")
for q in A["Q3"]:
    print("  %-4s fr %.2f w %.1f %s %-11s scale %d: reads %d wrong %d | first 8: %s | misses %s | smallest distance %.4f | dev mean %+.4f std %.4f max %.4f | per point %s | alt zero %s" % (
        q["arm"], q["friction_ps"], q["w"], q["grid"], q["variant"], q["noise_scale"], q["reads"], q["wrong"], q["first_8_per_point"] and tuple(q["first_8_per_point"].values()),
        [(m["x_A"], m["x_B"], round(m["y"], 4), m["times"]) for m in q["misses"]], q["smallest_distance_of_a_right_read_from_a_threshold"], q["deviation_from_y"]["mean"], q["deviation_from_y"]["std"], q["deviation_from_y"]["largest"],
        q["reads_per_point"], q.get("wrong_with_the_zero_of_the_corrected_case")))
