# Prints a recount file of this folder in short tables. Reads only files of this folder.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def f(x, n=5):
    if x is None:
        return "-"
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return str(x)
    return ("%." + str(n) + "f") % x


def main(path):
    d = json.load(open(path, encoding="utf8"))
    print(d["time"], "arm rows", d["arm_rows"], "files", d["files"])
    for t in d["T0"]:
        print("\nT0", t["friction_ps"], "step", f(t["step"], 6), "theta", f(t["theta_deg"], 4), "zeros H", [f(x, 6) for x in t["zeros"]["H"]], "L", [f(x, 6) for x in t["zeros"]["L"]])
        o = t["with_the_axis_of_R_SG"]
        print("   from", t["step_and_axis_from"], "| axis of R-SG:", f(o["step"], 6), f(o["theta_deg"], 4), " mirror", t["mirror"], t["mirror_g_minus"])
        for k, v in t["histories"].items():
            print("   history", k, v)
        print("   weight change", t["weight_change"])
        c = t["clock_sizes"]
        print("   u", [f(x, 4) for x in c["u"]]); print("   w", [f(x, 4) for x in c["w"]])
        print("   ", {k: v for k, v in c.items() if k not in ("g", "u", "w", "u_mean_of_three_slots", "w_mean_of_three_slots", "changing_sizes")})
        for i in t["inner_only"]:
            print("   inner", i)
        print("   speed", t["speed"], "dmin", t["density_min"], "held", t["speed_held"], t["density_min_held"], "rows", t["rows"], "lost", t["rows_lost"])
    for s in d["sets"] + d["U"]["counted"]:
        if s["name"].startswith("A8"):
            print("\n", s["name"], s["size"], "step", f(s["step"], 6), "speed", s["speed_noise_free"], s["speed_with_noise"], "dmin", s["density_min_noise_free"], s["density_min_with_noise"], "lost", s["rows_lost"], "twins same", s["twins_have_the_same_inputs"])
            for k in s["per_K"]:
                print("    K", k["K"], "reads", k["reads"], "rms sum", f(k["rms_sum"], 4), "rms e free", f(k["rms_e_noise_free"], 6), "noisy", f(k["rms_e_with_noise"], 5), "dB free", f(k["ratio_dB_noise_free"], 2), "noisy", f(k["ratio_dB_with_noise"], 2),
                      "base", (f(k["base_groups_only"]["ratio_dB_noise_free"], 2), f(k["base_groups_only"]["ratio_dB_with_noise"], 2), k["base_groups_only"]["reads"]) if k.get("base_groups_only") else "")
            continue
        print("\n%s  size %s  groups %s  step %s theta %s  zeros H %s L %s  y(g=0) %s  lost %s  slots lost %s" % (
            s["name"], s["size"], s["groups"], f(s["step"], 6), f(s["theta_deg"], 4), [f(x, 5) for x in s["zeros"]["H"]], [f(x, 5) for x in s["zeros"]["L"]],
            s.get("largest_y_at_g_0"), s["rows_lost_by_part"], s["slots_lost_by_part"]))
        print("   speed/dmin noise free", s.get("speed_noise_free"), s.get("density_min_noise_free"), "sec", s["seconds_per_arm_row_by_engine"])
        for k in s["per_K"]:
            nf = k.get("noise_free")
            print("  K %2d tuning reads %4d spread %s F_plain %s F_par %s | noise free reads %s wrong %s/%s largest %s | works %s" % (
                k["K"], k["tuning_reads"], f(k["spread"], 5), f(k["F_plain"], 2), f(k["F_parity"], 2),
                nf and nf["reads"], nf and nf["wrong_plain"], nf and nf["wrong_parity"], nf and f(nf["largest_abs_v_minus_c"], 5), k["works"]))
            if "spread_against_table" in k:
                print("       spread against table", f(k["spread_against_table"], 5), "noise-free table: mean", f(nf["mean_v_minus_c"], 5), "rms", f(nf["rms_v_minus_c"], 5))
            for t in k["tests"]:
                print("       scale %d groups %d reads %d (lost %d) wrong plain %d parity %s mean %s rms %s +- %s largest %s lowest right %s / %s speed %s dmin %s clip %s" % (
                    t["noise_scale"], t["groups"], t["reads"], t["reads_lost"], t["wrong_plain"], t["wrong_parity"], f(t["mean_v_minus_c"], 5),
                    f(t["rms_v_minus_c"], 5), f(t["chance_error_of_rms"], 5), f(t["largest_abs_v_minus_c"], 4), f(t["lowest_right_plain"], 4), f(t["lowest_right_parity"], 4),
                    f(t["speed_with_noise"], 4), f(t["density_min_with_noise"], 4), t["wrong_plain_if_clipped_to_range"]))
                b = t["base_groups_only"]
                print("           base groups %s: reads %s wrong %s/%s rms %s" % (b and b["groups"], b and b["reads"], b and b["wrong_plain"], b and b["wrong_parity"], b and f(b["rms_v_minus_c"], 5)),
                      " engines:", {e: (v["reads"], v["wrong_plain"], v["wrong_parity"], round(v["rms_v_minus_c"], 5)) for e, v in t["by_engine"].items() if v})
        if "without_table" in s:
            print("   g_1", s["g_1"], "g_2", s["g_2"], "sizes used", s["clock_sizes_used"])
            print("   without table", s["without_table"])
        if "eps_drawn" in s:
            print("   eps drawn", s["eps_drawn"])
    print("\nTRIM")
    for t in d["U"]["trim"]:
        print("  ", {k: (round(v, 6) if isinstance(v, float) else v) for k, v in t.items()})
    print("\nOTHER READ ENDS")
    for n, v in d["other_read_ends"].items():
        for r in v:
            print("  ", n, r["read_end"], "step", f(r["step"], 5), "theta", f(r["theta_deg"], 3), [(p["K"], f(p.get("F_plain"), 2), p["reads"], p["wrong_plain"], p["wrong_parity"]) for p in r["per_K"]])


main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "recount8_second.json"))
