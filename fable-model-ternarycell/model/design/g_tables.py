# -*- coding: utf-8 -*-
"""g_tables.py (lane design, second sitting): the tables of REPORT_G.md from card\\g_*.json, as Markdown, one per part: card\\tables_<part>.md.  No number is typed by hand here.   Usage: python g_tables.py [part ...]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.join(HERE, "card")
J = lambda f: json.load(open(os.path.join(CARD, f), encoding="utf-8"))


def e(x):
    """a small expected number in short form"""
    if x is None:
        return "-"
    if x == 0 or x < 1e-9:
        return "0" if x == 0 else "< 1e-9"
    if x < 0.01:
        a, b = ("%.0e" % x).split("e")
        return "%se%d" % (a, int(b))
    return "%.2f" % x if x < 1 else "%.1f" % x if x < 100 else "%.0f" % x


def tab(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def g1():
    r = J("g_g1.json")["rows"]
    return tab(["set, groups 0 to 17 (same trits and inputs)", "K", "reads", "spread of v - c, processor", "card", "card / processor", "chance error", "off by"], [[q["set"], q["K"], q["reads"], "%.5f" % q["processor"]["spread"], "%.5f" % q["card"]["spread"], "%.3f" % q["card_over_processor"], "%.3f" % q["chance_error_of_the_ratio"], "%+.1f" % q["off_by_chance_errors"]] for q in r if q["K"] in (1, 16)])


def g3():
    o = []
    for c in J("g_g3.json")["cases"]:
        r, b = c["run"], c["budget"]
        o.append(["%.2f" % c["friction_ps"], c["tolerances"], "no" if c["trim"] == "no trim" else "yes", c["reads"], "%.3f ± %.3f (%.3f)" % (r["fixed_error"], r["fixed_error"] * r["fixed_error_chance_relative"], b["fixed_error"]), "%.3f (%.3f)" % (r["total"], b["total"]), "%.2f ± %.2f (%.2f)" % (r["F_parity"], r["F_parity"] * r["total_chance_relative"], b["F_parity"]),
                  "%d (%s)" % (r["wrong_plain"], e(b["expected_wrong_plain"])), "%d (%s)" % (r["wrong_parity"], e(b["expected_wrong_parity"])), "%.2f" % r["largest_v_minus_c"]])
    return tab(["friction, ps", "tolerances", "trim", "reads", "fixed error, steps (budget)", "with thermal noise (budget)", "F_parity (budget)", "wrong plain (budget)", "wrong parity (budget)", "largest error of a read"], o)


def g4():
    o = []
    for c in J("g_g4.json")["cases"]:
        if c["periods"] == 2 or (c["periods"] == 1 and c["noise_scale"] == 2):
            continue
        o.append(["%.2f" % c["friction_ps"], c["case"].replace("middle class of errors", "middle class"), "%g" % c["noise_scale"], c["periods"], c["reads"], "%.4f" % c["thermal_spread"], "%.4f" % c["fixed_error"], "%.4f" % c["total"], "%.2f ± %.2f (%.2f)" % (c["F_parity"], c["F_parity"] * c["total_chance_relative"], c["expected_F_parity"]), c["wrong_plain"], c["wrong_parity"], "%.2f" % c["largest_v_minus_c"]])
    return tab(["friction, ps", "arms", "noise scale", "periods in the read", "reads", "thermal spread", "fixed error", "all together, steps", "F_parity (expected)", "wrong plain", "wrong parity", "largest error of a read"], o)


def g2f():
    o = []
    for s in J("g_g2.json")["sets"]:
        if s["name"].startswith("A8"):
            continue
        k = {r["K"]: r for r in s["per_K"]}
        f = lambda K: "%.2f ± %.2f (%.2f)" % (k[K]["F_plain"], k[K]["F_plain"] * k[K]["chance_independent"], k[K]["predicted_F_plain"]) if K in k else "-"
        o.append([s["name"], "%g" % s["noise_scale"], s["groups"]] + [f(K) for K in (1, 2, 4, 8, 16, 32, 64, 128)])
    return tab(["set", "noise scale", "groups"] + ["K = %d" % K for K in (1, 2, 4, 8, 16, 32, 64, 128)], o)


def g2w():
    o = []
    for s in J("g_g2.json")["sets"]:
        if s["name"].startswith("A8"):
            continue
        k = {r["K"]: r for r in s["per_K"]}
        par = "wrong_parity" in s["per_K"][0]

        def f(K, w):
            if K not in k or (w == "parity" and not par):
                return "-"
            p = k[K].get("predicted_wrong")
            m = None if p is None else p[w] * k[K]["reads"] / p["reads"]
            rg = p.get(w + "_95") if p else None
            return "%d of %d (%s)" % (k[K]["wrong_" + w], k[K]["reads"], "-" if m is None else e(m) + (", %d to %d" % tuple(rg) if rg and w == "plain" else ""))
        o.append([s["name"], "%g" % s["noise_scale"]] + [f(K, "plain") for K in (16, 32, 64, 128)] + [f(K, "parity") for K in (32, 64, 128)])
    return tab(["set", "noise scale"] + ["plain, K = %d" % K for K in (16, 32, 64, 128)] + ["parity, K = %d" % K for K in (32, 64, 128)], o)


def g2a():
    o = []
    for s in J("g_g2.json")["sets"]:
        if s["name"].startswith("A8"):
            for r in s["per_K"]:
                if r["K"] in (1, 16, 64):
                    o.append([s["name"], r["K"], r["reads"], "%.4f" % r["rms_e_with_noise"], "%.1e" % r["rms_e_noise_free"], "%.2f ± %.2f" % (r["ratio_dB_expected_signal"], r["chance_dB"]), "%.2f" % r["ratio_dB_own_signal"], "%.2f" % r["predicted_dB"] if r["predicted_dB"] else "-"])
    return tab(["set", "K", "reads", "rms of e, steps", "without noise", "dB against the expected signal", "dB against the signal of these rows", "predicted, dB"], o)


def g5():
    o = []
    for c in J("g_g5.json")["cases"]:
        for r in c["per_K"]:
            if r["K"] in (64, 128, 256):
                o.append(["%.2f" % c["friction_ps"], "%g" % c["noise_scale"], r["K"], r["reads"], "%.3f ± %.3f" % (r["F_parity"], r["F_parity"] * r["chance_independent"]), "%d (%s; %s)" % (r["wrong_plain"], e(r["normal_estimate_plain_measured_spread"]), e(r["normal_estimate_plain_first_order_spread"])),
                          "%d (%s; %s)" % (r["wrong_parity"], e(r["normal_estimate_parity_measured_spread"]), e(r["normal_estimate_parity_first_order_spread"])), "%.1e" % r["per_read_parity_from_the_measured_arm_distributions"] if "per_read_parity_from_the_measured_arm_distributions" in r else "-", "%.3f" % r["the_same_over_normal_parity"] if "the_same_over_normal_parity" in r else "-", "%.2f" % r["largest"]])
    return tab(["friction, ps", "noise scale", "K", "reads", "F_parity", "wrong plain (normal, measured spread; normal, first order)", "wrong parity (the same two)", "wrong per read with parity, from the measured noise of single arms", "times the normal estimate", "largest error of a read, steps"], o)


def g5t():
    o = []
    for c in J("g_g5.json")["cases"]:
        for r in c["per_K"]:
            if r["K"] in (16, 128):
                t = {x["beyond_spreads"]: x for x in r["tail"]}
                o.append(["%.2f" % c["friction_ps"], "%g" % c["noise_scale"], r["K"], r["reads"]] + ["%d (%s)" % (t[b]["reads"], e(t[b]["normal"])) for b in (2.0, 3.0, 3.5, 4.0, 4.5)])
    return tab(["friction, ps", "noise scale", "K", "reads"] + ["beyond %g spreads (normal)" % b for b in (2, 3, 3.5, 4, 4.5)], o)


def g5m():
    o = []
    for c in J("g_g5.json")["cases"]:
        for k in "HL":
            m = c["arm"][k]
            o.append(["%.2f" % c["friction_ps"], "%g" % c["noise_scale"], k, m["n"], "%.5f" % m["sd"], "%+.4f ± %.4f" % (m["skewness"], m["skewness_chance"]), "%+.4f ± %.4f" % (m["excess_kurtosis"], m["excess_kurtosis_chance"])])
    return tab(["friction, ps", "noise scale", "arm at", "reads of one arm", "spread, steps", "skewness", "excess kurtosis"], o)


def g6():
    o, cs = [], J("g_g6.json")["cases"]
    for ps in (0.85, 0.40):
        for sd, tr in ((0.0, "-"), (0.005, "no trim"), (0.005, "longer arm trimmed"), (0.01, "no trim"), (0.01, "longer arm trimmed")):
            k = {c["periods"]: c for c in cs if abs(c["friction_ps"] - ps) < 1e-9 and c["scatter_of_the_lengths"] == sd and c["trim"] == tr}
            o.append(["%.2f" % ps, "equal arms" if sd == 0 else "%.1f %%, %s" % (100 * sd, tr)] + ["%.1f ± %.1f" % (k[n]["ratio_dB_from_single_cells"], k[n]["ratio_dB_from_single_cells_chance"]) for n in (1, 3, 8, 16, 29, 32, 52, 64)] + ["%.1f" % k[64]["ratio_dB_fixed_error_alone"] if sd else "%.0f" % k[64]["ratio_dB_fixed_error_alone"]])
    return tab(["friction, ps", "arms"] + ["%d periods" % n for n in (1, 3, 8, 16, 29, 32, 52, 64)] + ["fixed error alone"], o)


def g6x():
    return tab(["friction, ps", "periods", "rows of 16, dB", "single cells, dB", "first sitting, dB", "that was"], [["%.2f" % c["friction_ps"], c["periods"], "%.2f ± %.2f" % (c["ratio_dB"], c["ratio_dB_chance"]), "%.2f ± %.2f" % (c["ratio_dB_from_single_cells"], c["ratio_dB_from_single_cells_chance"]), "%.2f" % c["first_sitting_dB"], c["first_sitting_is"]] for c in J("g_g6.json")["cases"] if c["scatter_of_the_lengths"] == 0])


def g7():
    return tab(["friction, ps", "noise", "step, 200 / 100 cells", "spread of a cell, 200; 100 cells, steps", "ratio, 16 slots", "ratio, slots 1 to 4", "first order", "spread of a row of 16, 200; 100", "ratio", "F_parity K = 16, 200; 100", "wrong (plain, parity) of the reads, 200 cells"], [["%.2f" % c["friction_ps"], c["noise"], "%.4f" % c["step_ratio"], "%.5f; %.5f" % (c["spread_cell_200"], c["spread_cell_100"]), "%.4f ± %.4f" % (c["ratio_cell"], c["ratio_cell_chance"]), "%.4f ± %.4f" % (c["ratio_cell_slots_1_to_4"], c["ratio_cell_slots_1_to_4_chance"]), "%.4f" % c["first_order_ratio_in_steps"], "%.4f; %.4f" % (c["spread_row16_200"], c["spread_row16_100"]), "%.4f ± %.4f" % (c["ratio_row16"], c["ratio_row16_chance"]), "%.2f; %.2f" % (c["F_parity_K16_200"], c["F_parity_K16_100"]), "%d, %d of %d" % (c["wrong_plain"][1], c["wrong_parity"][1], c["reads_of_16"])] for c in J("g_g7.json")["cases"]])


def g8():
    return tab(["run", "friction, noise scale", "made by", "rows", "largest difference of y", "of the speed, the density", "same gates, levels, seed"], [[r["run"], "%s ps, %d" % ("0.85" if "85" in r["run"] else "0.40", 2 if "x2" in r["run"] else 1), r["by"], r["rows"], "%.1e" % r["largest_difference_of_y"], "%.1e, %.1e" % (r["largest_difference_of_speed"], r["largest_difference_of_density"]), "yes" if r["same_gates_levels_and_seed"] else "no"] for r in J("g_g8.json")["runs"]])


ALL = dict(g1=[g1], g3=[g3], g4=[g4], g2=[g2f, g2w, g2a], g5=[g5, g5t, g5m], g6=[g6, g6x], g7=[g7], g8=[g8])
if __name__ == "__main__":
    for p in sys.argv[1:] or ALL:
        if os.path.exists(os.path.join(CARD, "g_%s.json" % p)):
            s = "\n".join(f() for f in ALL[p])
            open(os.path.join(CARD, "tables_%s.md" % p), "w", encoding="utf-8", newline="\n").write(s)
            print(p, "\n" + s if sys.argv[1:] else "written")
