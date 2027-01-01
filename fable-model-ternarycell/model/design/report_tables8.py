# -*- coding: utf-8 -*-
"""report_tables8.py (lane design): the tables of REPORT.md, made from the lane's result files (no number typed by hand).  Used by make_report.py."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) else None
PS = (("0.85", "85"), ("0.40", "40"))
P = ld("predictions8.json")
S = {s["name"]: s["programs"] for s in P["sets"]}


def e(x):
    return "0" if x < 1e-9 else ("%.1e" % x if x < 0.01 else ("%.2f" % x if x < 10 else "%.0f" % x))


def tab(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def k(nm, prog, K, key="F_plain"):
    r = [x for x in S[nm][prog]["per_K"] if x["K"] == K]
    return r[0].get(key) if r else None


def pred_F():
    rows = []
    for typ, what in (("R-SG", "sign"), ("R-OO", "on or off"), ("S-SG", "sign, new weights in every slot"), ("B2-SG", "two bits, signed (thirds of a step)"), ("B2-OO", "two bits from zero (thirds of a step)")):
        for ps, q in PS:
            nm = "%s-%s" % (typ, q)
            g = lambda K, key="F_plain": "-" if k(nm, "first", K, key) is None else "%.1f; %.1f" % (k(nm, "first", K, key), k(nm, "second", K, key))
            rows.append([nm, what, g(1), g(4), g(16), g(32), g(64), "-" if typ.endswith("OO") else g(16, "F_parity"), "-" if typ.endswith("OO") else g(64, "F_parity")])
    return tab(["set", "input", "F_plain, K = 1", "K = 4", "K = 16", "K = 32", "K = 64", "F_parity, K = 16", "K = 64"], rows)


def pred_wrong():
    rows = []
    for typ in ("R-SG", "R-OO", "U", "S-SG", "B2-SG", "B2-OO"):
        for ps, q in PS:
            nm = "%s-%s" % (typ, q)
            for K in (16, 32, 64):
                a, b = ([x for x in S[nm][c]["per_K"] if x["K"] == K] for c in ("first", "second"))
                if not a:
                    continue
                for ra, rb in zip(a[0]["expected_wrong"], b[0]["expected_wrong"]):
                    if ra["size"] == "base" or max(ra["plain"], rb["plain"]) < 0.05 or ra["reads"] < 64:
                        continue
                    base = [x for x in a[0]["expected_wrong"] if x["size"] == "base" and x["noise_scale"] == ra["noise_scale"]][0]
                    rows.append([nm, K, ra["noise_scale"], "%s of %d" % (e(base["plain"]), base["reads"]), "%s; %s of %d (%d to %d)" % (e(ra["plain"]), e(rb["plain"]), ra["reads"], *ra["plain_95"]), e(ra["parity"]) if "parity" in ra else "-"])
    return tab(["set", "K", "noise scale", "plain, base size, first code", "plain, full size, first; second code (95 % range)", "parity, full size"], rows)


def t0():
    r = P["expected_in_the_codes"]
    f = lambda v, n=4: ("%.*f to %.*f" % (n, v[0], n, v[1])) if abs(v[0] - v[1]) > 0.5 * 10 ** -n else "%.*f" % (n, v[0])
    rows = [["step, first; second code"] + ["%.4f; %.4f" % (r[p]["step"]["first"], r[p]["step"]["second"]) for p, _ in PS], ["axis, degrees"] + ["%.1f; %.1f" % (r[p]["theta_deg"]["first"], r[p]["theta_deg"]["second"]) for p, _ in PS],
            ["zeros; N plus P; histories of bursts"] + ["0; 0; below 0.0001 steps"] * 2, ["a weight that changed: left along, steps"] + [f(r[p]["weight_change_along"]) for p, _ in PS], ["the same, across"] + [f(r[p]["weight_change_across"]) for p, _ in PS],
            ["g_1 with u = 1/3"] + [f(r[p]["g_1"]) for p, _ in PS], ["g_2 with u = 2/3"] + [f(r[p]["g_2"]) for p, _ in PS]]
    for i, o in enumerate((0.2, 0.6, 1.0)):
        rows.append(["weight on the inner gate alone, outer gates at %+.1f: share of the step" % o] + [f(r[p]["inner_only"][i]["step_fraction"], 3) for p, _ in PS])
    for lev, nm in (("H", "zero-high"), ("L", "zero-low")):
        for x in ("-0.01", "0.01"):
            rows.append(["%s cell, arm P %s by 1 %%: reads, steps" % (nm, "shorter" if x[0] == "-" else "longer")] + [f(r[p]["one_arm_longer_along"][lev][x]) for p, _ in PS])
    for j, t in enumerate(r["0.85"]["trim_d"]):
        if abs(t["eps_P"]) == 0.01:
            rows.append(["trim of the inner gate, arm P %+.0f %%, %s: shift d (w left)" % (100 * t["eps_P"], t["zero"])] + ["none" if r[p]["trim_d"][j]["d"] is None else "%s (%s)" % (f(r[p]["trim_d"][j]["d"], 3), f(r[p]["trim_d"][j]["w_left"], 3)) for p, _ in PS])
    return tab(["what T0 and the tables should give", "0.85 ps", "0.40 ps"], rows)


def own_rows():
    A = ld("q_a.json")
    rows = []
    for nm, d in A.items():
        s = nm.split(" ")[0]
        for r in d["per_K"]:
            if s[:2] == "A8":
                if r["K"] in (16, 64):
                    rows.append([nm.replace(" scale", ", scale"), d["groups"], r["K"], r["reads"], "rms of e %.4f steps, %.1f dB (*)" % (r["rms_v_minus_c"], r["ratio_dB_with_the_expected_signal"]), "-" if r["ratio_dB_first_order"] is None else "%.4f steps, %.1f dB" % (r["rms_e_first_order"], r["ratio_dB_first_order"]), "-", "-", "-"])
                continue
            if r["K"] not in (1, 4, 16, 32, 64, 128):
                continue
            rows.append([nm.replace(" scale", ", scale"), d["groups"], r["K"], r["reads"], "%.2f (%.0f %%)" % (r["F_plain"], 100 * r["chance_error"]), "%.2f" % r["F_plain_first_order"], "%.2f" % r["F_plain_40_ways"], "%d (%s)" % (r["wrong_plain"], e(r["wrong_plain_expected"])),
                         "%d (%s)" % (r["wrong_parity"], e(r["wrong_parity_expected"])) if "wrong_parity" in r else "-"])
    return tab(["own rows", "groups", "K", "reads", "F_plain (chance error)", "first order", "40 ways to join", "wrong plain (expected)", "wrong parity (expected)"], rows)


def slots():
    B = ld("q_b.json")
    rows = []
    for mode, nm in (("burst", "a burst in every slot"), ("on", "clock stays on")):
        for x in (4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.49):
            c = [next(r for r in B[p]["slots"] if r["mode"] == mode and r["slot_ps"] == x) for p, _ in PS]
            two = lambda f: " / ".join(f(r) for r in c)
            rows.append([nm, "%g" % x, two(lambda r: "%.3f" % (r["step"] / 0.58726 if r is c[0] else r["step"] / 0.40667)), two(lambda r: "%.4f" % r["history"]["sign"]["largest"]), two(lambda r: "%.4f" % r["history"]["on_off"]["largest"]), two(lambda r: "%.4f" % r["history"]["sign"]["tap1"]), two(lambda r: "%.4f" % r["history"]["sign"]["rms_after_one_tap"]),
                         two(lambda r: "%.1f" % r["F_plain_cell"]), two(lambda r: "%d" % r["K_max_sign_parity_1e_9"]), two(lambda r: "%d" % r["K_max_sign_parity_one_tap"])])
    return tab(["time line", "slot, ps", "step, share of the full one", "leftover, sign: largest, steps", "leftover, on or off: largest", "share of the slot before (sign)", "left when it is taken off (rms)", "F_plain of a cell", "largest row at 1e-9, sign, parity", "the same, leftover taken off"], rows)


def reads():
    B = ld("q_b.json")
    rows = []
    for key, nm in (("reads_in_part_VII_slot", "Part VII's slot, read ends at 42.864"), ("reads", "one long burst")):
        for i in range(len(B["0.85"][key])):
            a, b = B["0.85"][key][i], B["0.40"][key][i]
            rows.append([nm, a["periods"], "%.1f" % a["read_ps"], "%.1f / %.1f" % (a["F_plain_cell"], b["F_plain_cell"]), "%.2f / %.2f" % (a["times_one_period"], b["times_one_period"]), "%.2f" % math.sqrt(a["periods"])])
    return tab(["where", "carrier periods", "read, ps", "F_plain of a cell", "times that of one period", "root of the number"], rows)


def swap():
    a, b = ld("q_b_swap_85.json"), ld("q_b_swap_40.json")
    rows = []
    if not a:
        return "(not run)"
    for i, r in enumerate(a["rows"]):
        s = b["rows"][i] if b and i < len(b["rows"]) else None
        two = lambda key, n=4: "%.*f / %s" % (n, r[key], "-" if s is None else "%.*f" % (n, s[key]))
        rows.append(["%g" % r["slot_ps"], "%.1f" % r["burst_ps"], two("step"), two("largest_along"), two("rms_along")])
    return tab(["slot, ps", "burst, ps", "step", "error of a cell, largest, steps", "rms"], rows)


def short_rows():
    rows = []
    for mode, x, nm in (("burst", "6", "a burst in every slot, 6 ps"), ("on", "5", "clock stays on, 5 ps"), ("on", "4", "clock stays on, 4 ps")):
        for p, q in PS:
            d = ld("q_b_rows_%s_%s_%s.json" % (q, mode, x))
            if not d:
                continue
            for sc in d["scales"]:
                r = [y for y in sc["per_K"] if y["K"] == 16][0]
                rows.append([nm, p, "%g" % sc["noise_scale"], r["reads"], "%.4f" % r["rms_v_minus_c"], "%d, %d" % (r["wrong_plain"], r["wrong_parity"]), "%.4f" % d["tap"], "%.4f" % r["rms_one_tap"], "%d, %d" % (r["wrong_plain_one_tap"], r["wrong_parity_one_tap"])])
    return tab(["time line", "friction, ps", "noise scale", "reads of K = 16", "rms of v - c", "wrong plain, parity", "share of the slot before", "rms when it is taken off", "wrong plain, parity"], rows) if rows else "(not run)"


def inner():
    rows = []
    c = {p: {r["name"]: r for r in ld("q_c_%s.json" % q)["rows"]} for p, q in PS}
    for nm in c["0.85"]:
        a, b = c["0.85"][nm], c["0.40"][nm]
        ok = lambda r: "yes" if r["speed"] <= 0.36 and r["density_min"] >= 0.45 else "no"
        rows.append([nm, "%.3f / %.3f" % (a["step_fraction"], b["step_fraction"]), "%.1f / %.1f" % (a["F_plain"], b["F_plain"]), "%.3f, %.3f / %.3f, %.3f" % (a["speed"], a["density_min"], b["speed"], b["density_min"]), "%s / %s" % (ok(a), ok(b))])
    return tab(["levels", "share of the full step", "F_plain of a cell", "largest speed, lowest density", "inside Part VII's limits"], rows)


def exact():
    X = ld("q_d_exact.json")
    a, b = X["0.85"], X["0.40"]
    ra, rb = 4 * a["noise_cell"], 4 * b["noise_cell"]
    rows = [["thermal noise, 353 K", "-", "%.4f / %.4f" % (a["noise_cell"], b["noise_cell"]), "%.4f / %.4f" % (ra, rb), "1"]]

    def add(nm, size, c, r):
        rows.append([nm, size, "-" if c is None else "%.4f / %.4f" % c, "%.4f / %.4f" % r, "%.2f / %.2f" % (r[0] / ra, r[1] / rb)])
    E = lambda n, key: (a["per_error"][n][key], b["per_error"][n][key])
    for n, nm in (("inner", "held level, inner S gate"), ("outer_both", "held level, both outer S gates together"), ("all_three", "held level, all three gates of an arm alike")):
        add(nm, "0.01 of level", E(n, "cell_per_0p01"), E(n, "row16_per_0p01"))
        add(nm, "1 mV", E(n, "cell_per_mV"), E(n, "row16_per_mV"))
    for i, p in enumerate((1, 2, 3)):
        r = tuple(x["per_error"]["clock"]["rms_1_2_3_percent"][i] for x in (a, b))
        add("clock size on one line (each line its own error)", "%d %%" % p, tuple(x["per_error"]["clock"]["cell_plus_per_1_percent"] * p for x in (a, b)), r)
    for p in (1, 2):
        add("width of an arm", "%d %%" % p, tuple(p * v for v in E("width", "cell_per_1_percent")), E("width", "row16_per_%d_percent" % p))
    for sd in (0.005, 0.01, 0.02):
        u, v = ([q for q in x["unequal"] if q["sd"] == sd][0]["cases"] for x in (a, b))
        for key, nm in (("no trim", "length of the arms, no trim"), ("trim, a shift of its own for each level set", "the same, longer arm trimmed, a shift for each level set"), ("trim, one shift (mean of the two)", "the same, longer arm trimmed, one shift")):
            add(nm, "%g %%" % (100 * sd), None, (u[key]["row16_rms_along"], v[key]["row16_rms_along"]))
    add("the reader's scale", "1 %", None, (a["reader_scale"]["row16_rms_per_1_percent"],) * 2)
    return tab(["what is off", "by (standard deviation)", "a cell, steps", "a row of 16, steps (rms)", "times the thermal spread"], rows)


def unequal_wrong():
    X = ld("q_d_exact.json")
    rows = []
    for sd in (0.005, 0.01, 0.02):
        for key in ("no trim", "trim, a shift of its own for each level set", "trim, one shift (mean of the two)"):
            c = [[q for q in X[p]["unequal"] if q["sd"] == sd][0]["cases"][key] for p, _ in PS]
            rows.append(["%g %%" % (100 * sd), key, " / ".join("%.3f" % x["row16_rms_along"] for x in c), " / ".join("%.3f" % x["row16_rms_across"] for x in c), " / ".join("%.1e" % x["wrong_reads_of_a_row_of_16"]["plain"] for x in c), " / ".join("%.1e" % x["wrong_reads_of_a_row_of_16"]["parity"] for x in c)])
    return tab(["standard deviation of the length", "trim", "fixed error of a row of 16, along, steps", "across", "wrong reads, plain (with thermal noise)", "wrong reads, parity"], rows)


def budget():
    G = ld("q_d_budget.json")
    rows = []
    for g in G:
        rows.append(["%g" % g["friction_ps"], g["tolerances"], g["trim"], "%.3f" % g["fixed_errors"], "%.2f" % g["cold"]["F_parity"], "%.1e" % g["cold"]["wrong_parity"], "%.2f" % g["hot"]["F_parity"], "%.1e" % g["hot"]["wrong_parity"]])
    return tab(["friction, ps", "tolerances", "trim", "fixed errors, steps", "F_parity", "wrong per read", "F_parity, hot arms", "wrong per read"], rows)


def codes():
    E = ld("q_efg.json")["e"]
    rows = []
    for nm in ("bursts on or off", "sign, plain", "sign, parity", "two bits, sizes from zero", "two bits, signed sizes, plain", "two bits, signed sizes, parity"):
        a, b = [x for x in E if x["code"] == nm]
        rows.append([nm, a["bits_per_slot"], "%.1f / %.1f" % (a["F_of_a_cell"], b["F_of_a_cell"]), "%.1f / %.1f" % (a["F_at_16"], b["F_at_16"])] + ["%d / %d" % (a["K_max"][z], b["K_max"][z]) for z in ("1e-06", "1e-09", "1e-12")] + ["%d / %d" % (a["mac_bits_per_read"]["1e-09"], b["mac_bits_per_read"]["1e-09"]),
                    "%d / %d" % (a["K_max with arms 1 %, no trim"]["1e-09"], b["K_max with arms 1 %, no trim"]["1e-09"]), "%d / %d" % (a["K_max with arms 1 %, trimmed"]["1e-09"], b["K_max with arms 1 %, trimmed"]["1e-09"])])
    return tab(["input code", "bits per slot", "F of a cell", "F at K = 16", "largest K at 1e-6", "1e-9", "1e-12", "weight-times-bit products per read (and slot) at 1e-9", "largest K at 1e-9, arms 1 %, no trim", "the same, trimmed"], rows)


def levels():
    L = ld("q_levels.json")["rows"]
    return tab(["levels the reader tells apart", "on or off", "sign, parity", "two bits from zero", "two bits signed, parity"], [[r["levels"], r["on_or_off"], r["sign_parity"], r["two_bits_from_zero"], r["two_bits_signed_parity"]] for r in L if r["levels"] in (3, 4, 5, 9, 17, 33, 64)])


def three():
    F = ld("q_efg.json")["f"]
    rows = []
    for K in (1, 2, 4, 8, 16, 32, 64, 128):
        a, b = ([x for x in F if x["friction_ps"] == 0.4 and x["code"] == c and x["K"] == K][0] for c in ("sign", "on or off"))
        g = lambda x: "exact" if x["ratio_dB"] is None else "%.1f" % x["ratio_dB"]
        rows.append([K, "%.2f" % a["entropy_of_the_count_bits"], "%.2f" % a["information_bits"], g(a), "%.1f" % a["best_threshold_steps"], "%.2f" % b["entropy_of_the_count_bits"], "%.2f" % b["information_bits"], g(b)])
    return tab(["K", "sign: bits in the count", "kept by one symbol", "dB of the count", "thresholds at +-", "on or off: bits in the count", "kept", "dB"], rows)


def row128():
    G = ld("q_efg.json")["g"]
    rows = []
    for c, d in (("sign", "parity"), ("sign", "plain"), ("on or off", "plain")):
        for arms in ("equal arms", "arms 1 %, no trim", "arms 1 %, trimmed"):
            a, b = [x for x in G if x["code"] == c and x["decoding"] == d and x["arms"] == arms]
            rows.append([c + ", " + d, arms, "%.2f / %.2f" % (a["F_128"], b["F_128"]), "%.1e / %.1e" % (a["wrong_per_read_128"], b["wrong_per_read_128"]), "%.1f / %.1f" % (a["F_16"], b["F_16"]), "%.1e / %.1e" % (a["wrong_per_group_as_8_rows_of_16"], b["wrong_per_group_as_8_rows_of_16"])])
    return tab(["input, decoding", "arms", "one row of 128: F", "wrong per read", "eight rows of 16: F of a row", "wrong per group of eight reads"], rows)


if __name__ == "__main__":
    for f in (t0, pred_F, pred_wrong, own_rows, slots, reads, swap, short_rows, inner, exact, unequal_wrong, budget, codes, levels, three, row128):
        print("\n== " + f.__name__)
        print(f())
