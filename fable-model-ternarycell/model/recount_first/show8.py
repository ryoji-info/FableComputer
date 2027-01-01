# -*- coding: utf-8 -*-
"""Print recount8_first.json as tables."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "recount8_first.json"), encoding="utf-8"))
print("time", R["time"], "manifest", R["rows_manifest"])


def z(p):
    return "(%+.5f, %+.5f)" % tuple(p)


for t in R["T0"]:
    print("\n### T0 friction %.2f ps, clock %.3f: step %.6f theta %.4f deg; zeros H %s L %s; rows %d lost %d" % (t["friction_ps"], t["clock"], t["step"], t["theta_deg"], z(t["zeros"]["H"]), z(t["zeros"]["L"]), t["arm_rows"], t["rows_lost"]))
    print("  a", {k: [round(x, 6) for x in v] for k, v in t["a"].items()}, "largest deviation of a slot (steps)", {k: "%.1e" % v for k, v in t["largest_deviation_from_the_mean_in_steps"].items()} if "largest_deviation_from_the_mean_in_steps" in t else "")
    print("  mirror", t["mirror"], t["mirror_g_minus"], "y(-g)+y(g)", t["sign_test_y_of_minus_g_plus_y"])
    print("  histories", t["histories"], "different rows", t["histories_different_rows"])
    print("  weight change", t["weight_change"])
    c = t["clock_sizes"]
    print("  sizes u", " ".join("%.5f" % x for x in c["u"]))
    print("  sizes w", " ".join("%+.5f" % x for x in c["w"]))
    print("  changing: along %.2e across %.2e size %.2e; g_1 %.9f g_2 %.9f; by solving %.9f %.9f; u(1/3) %.5f u(2/3) %.5f" % (c["changing_largest_difference"], c["changing_largest_difference_across"], c["changing_largest_size"], c["g_1"], c["g_2"], c["g_1_by_solving_u_of_g"], c["g_2_by_solving_u_of_g"], c["u_of_one_third"], c["u_of_two_thirds"]))
    for e in t["inner_only"]:
        print("  inner only, outer %.2f: step %.4f of s, angle %+.2f deg, zeros (own frame) H %s L %s; (nominal steps) H %s L %s; +1 cell %s" % (e["outer_level"], e["step_fraction"], e["angle_deg"], z(e["zeros"]["H"]), z(e["zeros"]["L"]), z(e["zeros_in_nominal_steps"]["H"]), z(e["zeros_in_nominal_steps"]["L"]), z(e["plus_cell_along_across_in_nominal_steps"])))
    print("  speed %.4f density %.4f (held rows %.4f %.4f)" % (t["speed"], t["density_min"], t["speed_held"], t["density_min_held"]))
for s in R["sets"]:
    if s["name"].startswith("A8"):
        print("\n### %s rows %d lost %d speed %.4f density %.4f" % (s["name"], s["arm_rows"], s["rows_lost"], s["speed_with_noise"], s["density_min_with_noise"]))
        for nm in ("per_K", "per_K_base"):
            for e in s[nm]:
                print("  %-10s K %2d groups %2d reads %4d: rms sum %.4f; e noise-free rms %.5f mean %+.5f max %.5f %6.2f dB; with noise rms %.5f mean %+.5f max %.5f %6.2f dB; noise part %.5f" % (
                    nm, e["K"], e["groups"], e["reads"], e["rms_sum"], e["rms_e_noise_free"], e["mean_e_noise_free"], e["largest_abs_e_noise_free"], e["ratio_dB_noise_free"],
                    e["rms_e_with_noise"], e["mean_e_with_noise"], e["largest_abs_e_with_noise"], e["ratio_dB_with_noise"], e["rms_noise_part"]))
        continue
    print("\n### %s unit %s frame %s: step %.6f theta %.4f; zeros H %s L %s; y at g=0 %s; rows %d lost %d; groups %s; noise-free speed %.4f density %.4f" % (
        s["name"], s["unit"], s["frame_from"], s["step"], s["theta_deg"], z(s["zeros"]["H"]), z(s["zeros"]["L"]), s.get("largest_y_at_g_0_in_steps"), s["arm_rows"], s["rows_lost"], s["groups"], s["speed_noise_free"], s["density_min_noise_free"]))
    print("  slots per state", s.get("slots_per_state"), "largest deviation of a slot (steps)", {k: "%.1e" % v for k, v in s.get("largest_deviation_from_the_mean_in_steps", {}).items()}, "own frame", s.get("own_tuning_rows_for_comparison"), "s/row", s.get("seconds_per_arm_row"))
    for e in s["per_K"]:
        f = lambda x, d=4: "-" if x is None else "%.*f" % (d, x)
        n = e.get("noise_free")
        print("  K %2d: tuning reads %4d spread %s +- %s (across %s) F %s / %s; works %s plain %s; noise-free: %s" % (
            e["K"], e["tuning_reads"], f(e["spread"], 5), f(e["spread_chance_error"], 5), f(e["spread_across"], 5), f(e["F_plain"], 2), f(e["F_parity"], 2), e.get("works"), e.get("works_plain"),
            None if n is None else "wrong %s/%s max %.4f" % (n["wrong_plain"], n.get("wrong_parity"), n["largest_abs_v_minus_c"])))
        for nm in ("tests", "tests_base"):
            for o in e[nm]:
                print("      %-10s scale %d groups %2d reads %5d: wrong %3d / %s (gauss %.2f / %s) mean %+.4f rms %.4f max %.3f lowest right %.3f / %s; w rms %.4f; speed %.3f density %.3f" % (
                    nm, o["noise_scale"], o["groups"], o["reads"], o["wrong_plain"], o.get("wrong_parity", "-"), o.get("gauss_wrong_plain", float("nan")), f(o.get("gauss_wrong_parity"), 3), o["mean_v_minus_c"], o["rms_v_minus_c"],
                    o["largest_abs_v_minus_c"], o["lowest_right_plain"], f(o.get("lowest_right_parity"), 3), o["rms_w"], o.get("speed_with_noise", float("nan")), o.get("density_min_with_noise", float("nan"))))
    if "without_table" in s:
        print("  g_1 %.9f g_2 %.9f" % (s["g_1"], s["g_2"]))
        for w, L in s["without_table"].items():
            print("  without table (%s):" % w, L)
for s in R["U"]["counted"]:
    print("\n### %s rows %d lost %d groups %d eps %s mean %+.5f std %.5f" % (s["name"], s["arm_rows"], s["rows_lost"], s["groups"], s["eps_drawn"], s["eps_mean"], s["eps_std"]))
    for e in s["per_K"]:
        for nm, nf in (("tests", "noise_free"), ("tests_base", "noise_free_base")):
            for o in e[nm]:
                n = e[nf]
                print("  K %2d %-10s groups %2d reads %5d: wrong %3d / %d mean %+.4f rms %.4f max %.3f lowest %.3f / %.3f | table, no noise: wrong %3d / %d mean %+.4f rms %.4f max %.3f | v - table rms %.4f | speed %.3f density %.3f works %s" % (
                    e["K"], nm, o["groups"], o["reads"], o["wrong_plain"], o["wrong_parity"], o["mean_v_minus_c"], o["rms_v_minus_c"], o["largest_abs_v_minus_c"], o["lowest_right_plain"], o["lowest_right_parity"],
                    n["wrong_plain"], n["wrong_parity"], n["mean_v_minus_c"], n["rms_v_minus_c"], n["largest_abs_v_minus_c"], o["rms_v_minus_v_of_the_table"], o["speed_with_noise"], o["density_min_with_noise"], e.get("works")))
print("\n### U trim")
for t in R["U"]["trim"]:
    print("  ", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in t.items()})
print("\n### U cells (g = +1)")
for c in R["U"]["cells"]:
    if c["g"] == 1 and (c["eps_N"] == 0 or c["eps_P"] == 0 or c["eps_P"] == -c["eps_N"]):
        print("   %.2f ps eps_P %+.2f eps_N %+.2f trit %-12s v %+.4f w %+.4f" % (c["friction_ps"], c["eps_P"], c["eps_N"], c["trit"], c["v"], c["w"]))
