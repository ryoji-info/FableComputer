# -*- coding: utf-8 -*-
"""Puts the result file together from the files of T0, of the tests and of the sets, and makes the tables of the report.  Written 27 December 2026.
usage: result8.py json      writes result8_first.json (layout: common\\result_schema8.md)
       result8.py tables    prints the tables of the report as text (from result8_first.json alone)"""
import json
import os
import sys

import rows8 as W
from rows8 import HERE, now

have = lambda f: os.path.exists(os.path.join(HERE, f)); get = lambda f: W.jload(HERE, f)


def tests(T0):
    out = []; add = lambda name, passed, detail: out.append(dict(name=name, passed=bool(passed), detail=detail))
    if have("test_old.json"):
        d = get("test_old.json"); add("2.7 (i) stored rows of Part VII's sets HS once more, kind P, g = 1", d["passed"], "6 rows of 17 slots (0.85 and 0.40 ps; noise scale 0, 1, 2) with Part VII's random numbers on the processor: largest difference of an output %.1e (stored with 12 digits); largest speed and lowest density to the stored digits: %s" % (d["largest_difference"], all(r["speed_and_density_to_the_stored_digits"] for r in d["rows"])))
    if have("test_engines.json"):
        d = get("test_engines.json"); add("fast8.py against sim8.py (Part VII's step with the clock factor added)", d["passed"], "%d rows, both kinds, factors between -1 and 1, levels that change, lengths of -2, 0 and +2 %%, noise 0, 1, 2: largest difference %.1e" % (sum(c["rows"] for c in d["cases"]), d["largest_difference"]))
    if T0:
        m = max(v for t in T0 for v in t["mirror"].values()); add("2.7 (ii) mirror test, N against minus P", m < 1e-6, "largest |y_N + y_P| %.1e steps (H and L, three slots, both friction times)" % m)
    if have("test_grid.json"):
        d = get("test_grid.json")["friction"]; add("2.7 (iii) step on the coarse and on finer grids", all(abs(x["coarse_over_fine"]) < 0.03 for x in d), "; ".join("%.2f ps: step %s on %s cells, %.5f carried on to fine cells, so 214 cells give %+.2f %%" % (x["friction_ps"], ", ".join("%.5f" % g["step"] for g in x["grids"]), ", ".join(str(g["cells"]) for g in x["grids"]), x["step_carried_on_to_fine_cells"], 100 * x["coarse_over_fine"]) for x in d))
    if have("test_hand.json"):
        d = get("test_hand.json"); add("2.7 (iv) a read made by hand from two arm rows", d["passed"], "16 slots of one cell at 0.40 ps, noise scale 1: v within %.1e of the driver's reader, counts and decoded values the same: %s" % (d["largest_difference_of_v"], d["counts_and_decoded_the_same"]))
    if T0:
        a = max(max(h["largest_along"], h["largest_across"]) for t in T0 for h in t["histories"].values()); b = max(max(h["largest_along"], h["largest_across"]) for t in T0 for h in t["weight_change"].values()); add("expectation 1: histories and weight changes leave less than 0.005 steps", max(a, b) < 0.005, "histories at most %.1e, first slot after a change of weight at most %.4f steps" % (a, b))
    for f, name in (("sitting2_check.json", "second sitting: stored rows of the first sitting run again, engine files compared"), ("rows_again.json", "stored rows run again in other batches (rows_again.py fast)"), ("rows_again_slow.json", "stored rows with noise of the R sets through Part VII's step (rows_again.py slow)"), ("rows_again_slow_new.json", "stored rows with noise of S-SG, B2-SG and A8 through Part VII's step (rows_again.py slow new)"), ("fine8_test.json", "engine of the fine grid (addition) against sim8.py on the same grid"), ("check8.json", "second reader (check8.py) on the rows of the R, S and B2 sets"), ("check_u8.json", "second reader (check_u8.py) on set U"), ("check_a8.json", "second reader (check_a8.py) on the sets A8 and on g_1, g_2")) + ((("check8_base.json", "second reader (check8.py) on the base size of the S and B2 sets"), ("check_a8_base.json", "second reader (check_a8.py) on the base size of the sets A8")) if not have("check_a8.json") else ()):
        if have(f):
            d = get(f); add(name, d["passed"], d.get("detail") or "%d stored rows with noise 0, 1 and 2 run again in one batch: largest difference of an output %.1e (stored with 12 digits); %d row files, all made with the engine files that lie here: %s; hash of table8.json as noted" % (len(d["rows"]), d["largest_difference_of_y"], d["row_files"], not d["row_files_made_with_other_programs"]))
    if have("contact8.json"):
        d = get("contact8.json"); add("reading of the contact of an unequal arm (g_c with or without the factor 1 + eps)", d["largest_change_along_in_steps"] < 0.002, "for eps = -2 %% and +2 %% it changes an arm's output by at most %.4f steps (contact8.json)" % d["largest_change_along_in_steps"])
    return out


def result():
    T0 = get("t0_first.json")["T0"] if have("t0_first.json") else None; sets = get("sets_first.json")["sets"] if have("sets_first.json") else []; tb = get("table8.json") if have("table8.json") else None
    d = dict(code="first", made_by="driver", time=now(), python=W.ENGINE["python"], libraries=dict(numpy=W.ENGINE["numpy"], scipy=W.ENGINE["scipy"]), device="processor", noise_numbers=W.fast8.GENERATOR, tests=tests(T0), T0=T0, sets=sets, U=get("u_first.json")["U"] if have("u_first.json") else {}, tables=dict(clock_sizes=dict(tb, sha256=W.sha(os.path.join(HERE, "table8.json")))) if tb else {})
    for s in d["sets"]:                                               # keys of the schema that a set cannot fill are null (S-SG at K = 64: two tuning groups give no read of 64 cells)
        for p in s["per_K"] if s["decoding_of_works"] != "none" else []:
            for k in ("tuning_reads", "spread", "F_plain", "F_parity", "noise_free", "works"):
                p.setdefault(k, None)
    W.dump(d, os.path.join(HERE, "result8_first.json"), indent=1); return d


def f(x, n=4, s=False):
    return "-" if x is None else ("%+.*f" if s else "%.*f") % (n, x)


def tables(d):
    L = []; P = L.append
    P("### Tests\n\n| test | passed | numbers |\n|---|---|---|")
    for t in d["tests"]:
        P("| %s | %s | %s |" % (t["name"], "yes" if t["passed"] else "**no**", t["detail"]))
    if d["T0"]:
        T = d["T0"]; P("\n### T0\n\n| what | %s |\n|---|%s" % (" | ".join("%.2f ps" % t["friction_ps"] for t in T), "---|" * len(T))); row = lambda n, g: P("| %s | %s |" % (n, " | ".join(g(t) for t in T))); la = lambda h: "%.1e, %.1e" % (h["largest_along"], h["largest_across"])
        row("clock", lambda t: "%.3f" % t["clock"]); row("step s", lambda t: "%.5f" % t["step"]); row("axis theta (deg)", lambda t: "%.3f" % t["theta_deg"])
        for k in ("PH", "PL", "NH", "NL"):
            row("held output of %s (re, im)" % k, lambda t: "%.5f, %.5f" % tuple(t["a"][k]))
        row("zeros o_H and o_L, largest part (steps)", lambda t: "%.1e" % max(abs(x) for z in t["zeros"].values() for x in z)); row("(a) largest \\|y_N + y_P\\|, H; L (steps)", lambda t: "%.1e; %.1e" % (t["mirror"]["H"], t["mirror"]["L"]))
        row("(b) histories, bursts on or off: along, across (steps)", lambda t: la(t["histories"]["on_off"])); row("(b) histories, sign: along, across", lambda t: la(t["histories"]["sign"])); row("(c) first slot after a change of weight, g = +1: along, across", lambda t: "%.4f, %.4f" % (t["weight_change"]["g_plus"]["largest_along"], t["weight_change"]["g_plus"]["largest_across"])); row("(c) the same, g = -1", lambda t: "%.4f, %.4f" % (t["weight_change"]["g_minus"]["largest_along"], t["weight_change"]["g_minus"]["largest_across"]))
        row("(d) sizes that change in every slot: largest difference (steps), planned row; 4 rows", lambda t: "%.1e; %.1e" % (t["clock_sizes"]["changing_largest_difference"], max(t["clock_sizes"]["changing_over_4_rows"]["largest_along"], t["clock_sizes"]["changing_over_4_rows"]["largest_across"])))
        for i, o in enumerate(x["outer_level"] for x in T[0]["inner_only"]):
            row("(e) weight on the inner gate alone, outer gates at %+.2f: step / s, angle to theta (deg)" % o, lambda t: "%.4f, %+.2f" % (t["inner_only"][i]["step_fraction"], t["inner_only"][i]["angle_deg"]))
        row("largest speed, lowest density ((a) to (d))", lambda t: "%.4f, %.4f" % (t["speed"], t["density_min"])); row("rows, lost", lambda t: "%d, %d" % (t["arm_rows"], t["rows_lost"]))
        P("\nTable of clock sizes (2.1 d), held +1 cell:\n\n| g | %s |\n|---|%s" % (" | ".join("u, %.2f ps | w, %.2f ps" % (t["friction_ps"], t["friction_ps"]) for t in T), "---|" * 2 * len(T)))
        for i, g in enumerate(T[0]["clock_sizes"]["g"]):
            P("| %.2f | %s |" % (g, " | ".join("%.5f | %.5f" % (t["clock_sizes"]["u"][i], t["clock_sizes"]["w"][i]) for t in T)))
        for fr, x in (d["tables"].get("clock_sizes") or {}).get("tables", {}).items():
            P("\n%s ps: g_1 = %.5f (u = 1/3), g_2 = %.5f (u = 2/3)." % (fr, x["g_1"], x["g_2"]))
    counted, a8 = [s for s in d["sets"] if s["decoding_of_works"] != "none"], [s for s in d["sets"] if s["decoding_of_works"] == "none"]          # A8 has no counts
    if counted:
        P("\n### Sets: axis\n\n| set | size (groups) | step s | theta (deg) | zeros o_H; o_L (along, across, steps) | largest \\|y\\| at g = 0 | arm rows, lost | seconds of one thread per arm row | speed, density without noise |\n|---|---|---|---|---|---|---|---|---|")
        for s in counted:
            P("| %s | %s (%s) | %.5f | %.3f | %+.1e, %+.1e; %+.1e, %+.1e | %s | %d, %d | %.2f | %s, %s |" % (s["name"], s["size"], ", ".join("%s %d" % (k, v) for k, v in s["groups"].items()), s["step"], s["theta_deg"], *s["zeros"]["H"], *s["zeros"]["L"], "%.1e" % s["largest_y_at_g_0"] if s["largest_y_at_g_0"] is not None else "-", s["arm_rows"], s["rows_lost"], s["seconds_per_arm_row"], f(s["speed_noise_free"]), f(s["density_min_noise_free"])))
        P("\n### Sets: counts\n\n%s|" % ("For the B2 sets spread, v and c are in thirds of a step.\n\n" if any(s["name"].startswith("B2") for s in counted) else "") + " set | K | spread (tuning reads) | F plain | F parity | without noise: wrong plain / parity of reads, largest \\|v - c\\| | noise scale | wrong plain | wrong parity | reads (groups) | mean of v - c | rms of v - c | largest \\|v - c\\| | lowest right plain; parity | works |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for s in counted:
            for p in s["per_K"]:
                for i, t in enumerate(p["tests"] or [None]):
                    nf = p.get("noise_free"); first = "| %s | %d | %s | %s | %s | %s" % (s["name"], p["K"], "%.4f (%d)" % (p["spread"], p["tuning_reads"]) if p.get("spread") is not None else "-", f(p.get("F_plain"), 2), f(p.get("F_parity"), 2), "%d / %s of %d, %.4f" % (nf["wrong_plain"], f(nf["wrong_parity"], 0), nf["reads"], nf["largest_abs_v_minus_c"]) if nf else "-") if i == 0 else "| | | | | |"
                    P(first + (" | %d | %d | %s | %d (%d) | %s | %.4f | %.4f | %s; %s | %s |" % (t["noise_scale"], t["wrong_plain"], f(t["wrong_parity"], 0), t["reads"], t["groups"], f(t["mean_v_minus_c"], 4, True), t["rms_v_minus_c"], t["largest_abs_v_minus_c"], f(t["lowest_right_plain"], 3), f(t["lowest_right_parity"], 3), ("yes" if p["works"] else "**no**") if i == 0 and p["works"] is not None else "") if t else " | - | - | - | - | - | - | - | - | |"))
        P("\n### Where a row fails: the smallest K with a wrong read in the test rows (wrong of reads)\n\n| set | plain, noise scale 1 | plain, scale 2 | parity, scale 1 | parity, scale 2 |\n|---|---|---|---|---|")

        def first_wrong(per, scale, key):
            x = [(p["K"], t[key], t["reads"]) for p in per for t in p["tests"] if t["noise_scale"] == scale and t.get(key) is not None]; bad = [q for q in x if q[1]]
            return "-" if not x else "%d (%d of %d)%s" % (*bad[0], "".join("; %d (%d of %d)" % q for q in x if q[0] > bad[0][0])) if bad else "none up to %d (0 of %d)" % (x[-1][0], x[-1][2])
        for n, per in [(s["name"], s["per_K"]) for s in counted] + [(c["name"] + " (unequal arms)", c["per_K"]) for c in (d["U"] or {}).get("counted", [])]:
            P("| %s | %s | %s | %s | %s |" % (n, *(first_wrong(per, q, k) for k in ("wrong_plain", "wrong_parity") for q in (1, 2))))
        from math import erfc, sqrt
        P("\n### Sets: room and Gaussian estimate of the error rate\n\nF here is 0.5 (plain) or 1.0 (parity) over the rms of v - c of the test rows, which have four times as many reads as the tuning rows. The rate is a Gaussian estimate, erfc(F / sqrt 2), not a count.\n\n| set | K | scale 1: reads, F plain, rate; F parity, rate | scale 2: the same |\n|---|---|---|---|")
        g = lambda x: "%.1e" % erfc(x / sqrt(2)) if x < 11 else "below 1e-27"
        for s in counted:
            for p in s["per_K"]:
                t = {x["noise_scale"]: x for x in p.get("tests", [])}; k = 3 if s.get("unit", "").startswith("third") else 1
                if t:
                    P("| %s | %d | %s |" % (s["name"], p["K"], " | ".join("%d: %.2f, %s%s" % (t[q]["reads"], t[q]["F_plain_from_rms"], g(t[q]["F_plain_from_rms"]), "; %.2f, %s" % (t[q]["F_parity_from_rms"], g(t[q]["F_parity_from_rms"])) if t[q].get("F_parity_from_rms") else "") if q in t else "-" for q in (1, 2))))
        P("\n### Sets: speed and density with noise\n\n| set | noise scale 1: largest speed, lowest density | noise scale 2 |\n|---|---|---|")
        for s in counted:
            t = {x["noise_scale"]: x for x in s["per_K"][0]["tests"]}; P("| %s | %s | %s |" % (s["name"], *("%.4f, %.4f" % (t[k]["speed_with_noise"], t[k]["density_min_with_noise"]) if k in t else "-" for k in (1, 2))))
    two = [s for s in counted if "without_table" in s]
    if two:
        P("\n### B2: what the same rows would give without the table (g = |d|/3; arithmetic, no run)\n\n| set | g_1, g_2 | K | reads | largest, rms error of 3v (thirds of a step) | wrong reads without noise |\n|---|---|---|---|---|---|")
        for s in two:
            for x in s["without_table"]:
                P("| %s | %.4f, %.4f | %d | %d | %.3f, %.3f | %d |" % (s["name"], s["g_1"], s["g_2"], x["K"], x["reads"], x["largest_error_thirds"], x["rms_error_thirds"], x["wrong_noise_free"]))
    if a8:
        P("\n### A8: one slot per activation, read without rounding (e = v - sum of t x, in steps)\n\n| set | size (groups) | K | reads | rms of e without noise; with | mean of e with noise | rms of the sum | ratio in dB without noise; with |\n|---|---|---|---|---|---|---|---|")
        for s in a8:
            for p in s["per_K"]:
                P("| %s | %s (%d) | %d | %d | %.4f; %.4f | %+.4f | %.3f | %.1f; %.1f |" % (s["name"], s["size"], s["groups"]["test_n1"], p["K"], p["reads"], p["rms_e_noise_free"], p["rms_e_with_noise"], p["mean_e_with_noise"], p["rms_of_the_sum"], p["ratio_dB_noise_free"], p["ratio_dB_with_noise"]))
    U = d["U"]
    if U:
        P("\n### U: held arms with a length error (2.3 a), slot factor +1\n\nOutput of arm P against the nominal arm, in steps, along and across the axis of R-SG; arm N gives the opposite. The rows with factor -1 give the opposite too (all 80 outputs: `u_first.json`).\n\n| friction (ps) | level set | eps -2 % | -1 % | +1 % | +2 % | largest speed, lowest density, eps -2 % and +2 % |\n|---|---|---|---|---|---|---|")
        T0 = {x["friction_ps"]: x for x in U["counted"]}; import cmath
        for fr in sorted({x["friction_ps"] for x in U["table"]}, reverse=True):
            ax = T0[fr]; r = cmath.exp(-1j * ax["theta_deg"] * cmath.pi / 180) / ax["step"]; g = {(x["level_set"], x["eps"]): x for x in U["table"] if x["friction_ps"] == fr and x["kind"] == "P" and x["g"] == 1}
            for lv in "HL":
                z = {e: (complex(*g[lv, e]["y"]) - complex(*g[lv, 0.0]["y"])) * r for e in (-0.02, -0.01, 0.01, 0.02)}; P("| %.2f | %s | %s | %.4f, %.4f; %.4f, %.4f |" % (fr, lv, " | ".join("%+.4f, %+.4f" % (v.real, v.imag) for v in z.values()), g[lv, -0.02]["speed"], g[lv, -0.02]["density_min"], g[lv, 0.02]["speed"], g[lv, 0.02]["density_min"]))
        P("\n### U: trim of the inner S gate of arm P (2.3 b), arm N nominal\n\n| friction (ps) | eps of P | zero cell | v, w without trim | shift d of the inner gate | w left | largest speed, lowest density of the trimmed arm | v of the +1 and -1 cells with this d (without trim) |\n|---|---|---|---|---|---|---|---|")
        for x in U["trim"]:
            P("| %.2f | %+.2f | %s | %+.4f, %+.4f | %s | %s | %s | %s |" % (x["friction_ps"], x["eps_P"], x["zero"], x["v_untrimmed"], x["w_untrimmed"], "%+.4f" % x["d"] if x["d"] is not None else "**none within -0.25 to +0.25** (v is %+.4f and %+.4f at the ends)" % tuple(x["v_at_the_ends_of_the_range"]), f(x["w_left"], 4, True), "%.4f, %.4f" % (x["speed"], x["density_min"]) if x["d"] is not None else "-", "%.4f, %.4f (%.4f, %.4f)" % (x["v_plus_cell"], x["v_minus_cell"], x["v_untrimmed_plus_cell"], x["v_untrimmed_minus_cell"]) if x["d"] is not None else "-"))
        P("\n### U: counted rows (2.3 c), no trim, noise scale 1\n\nA held row keeps its arms for all 16 slots, so the reads of a set stand for few independent rows (last column but one). The share expected is arithmetic from the table of (a): rows with trits, signs and length errors drawn at random, a Gaussian number of the measured spread added; it is not a count.\n\n| set (size) | K | reads | with noise: wrong plain, parity | rms, largest \\|v - c\\| | without noise, from the table: wrong plain, parity | rms, mean of v - c | spread of the noise | works | rows of K cells | arithmetic: rms without and with noise; share of wrong reads with noise, plain; parity |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for c in U["counted"]:
            q = {x["K"]: x for x in c["from_the_table_with_random_draws"]}
            for p in c["per_K"]:
                t, n = p["tests"][0], p["noise_free"]; a = q[p["K"]]; P("| %s (%s) | %d | %d | %d, %d | %.4f, %.4f | %d, %d | %.4f, %+.4f | %.4f | %s | %d | %.3f, %.3f; %.1e; %s |" % (c["name"], c["size"], p["K"], t["reads"], t["wrong_plain"], t["wrong_parity"], t["rms_v_minus_c"], t["largest_abs_v_minus_c"], n["wrong_plain"], n["wrong_parity"], n["rms_v_minus_c"], n["mean_v_minus_c"], p["spread_of_the_noise"], "yes" if p["works"] else "**no**", t["reads"] // 16, a["rms_noise_free"], a["rms_with_noise"], a["wrong_plain_with_noise"], "%.1e" % a["wrong_parity_with_noise"] if a["wrong_parity_with_noise"] else "0 of %d" % a["reads"]))
    X = get("extra8.json") if have("extra8.json") else None
    if X and d["T0"] and U:
        from scipy.interpolate import PchipInterpolator
        V = W.A.V8["cloud_record"]["design_program_numbers_for_comparison"]; T = {"%.2f" % t["friction_ps"]: t for t in d["T0"]}; sg = {k[-2:]: s for s in X["pooled"] if s["noise_scale"] == 1 and (k := s["set"]).startswith("R-SG")}; oo = {k[-2:]: s for s in X["pooled"] if s["noise_scale"] == 1 and (k := s["set"]).startswith("R-OO")}; fr = ("0.85", "0.40")
        P("\n### This code beside the design program's numbers of the cloud record\n\nThe cloud record's numbers are those that the plan quotes (`common\\plan8_values.json`, `cloud_record`): one program, no second code. F of this code is 0.5 over the rms of v - c of the test rows at noise scale 1 (sign; on or off).\n\n| what | cloud record: 0.85; 0.40 ps | this code: 0.85; 0.40 ps |\n|---|---|---|")
        P("| step s | %.4f; %.4f | %.4f; %.4f |" % (*(V["step"][k] for k in fr), *(T[k]["step"] for k in fr)))
        P("| F plain, one cell | %.1f; %.1f (burst on) | %.1f, %.1f; %.1f, %.1f |" % (*(V["F_plain_cell_burst_on"][k] for k in fr), *(0.5 / q[k[-2:]]["cell"] for k in fr for q in (sg, oo))))
        for K, v in V["F_plain_row"].items():
            P("| F plain, row of %s | %.1f; %.1f | %.1f, %.1f; %.1f, %.1f |" % (K, *v, *(0.5 / (q[k[-2:]]["over_root_K"][K] * int(K) ** 0.5) for k in fr for q in (sg, oo))))
        P("| first slot after a change of weight, largest (steps) | %.4f; %.4f | %.4f; %.4f |" % (*(V["weight_change_residue_steps"][k] for k in fr), *(max(h["largest_along"] for h in T[k]["weight_change"].values()) for k in fr)))
        z = V["clock_size_table_along"]; P("| u at the clock sizes %s | %s; %s | %s; %s |" % (", ".join("%.2f" % x for x in z["sizes"]), *(", ".join("%.3f" % x for x in z[k]) for k in fr), *(", ".join("%.3f" % float(PchipInterpolator(T[k]["clock_sizes"]["g"], T[k]["clock_sizes"]["u"])(x)) for x in z["sizes"]) for k in fr)))
        c = lambda k: [abs(x["v"]) for x in U["cells"] if "%.2f" % x["friction_ps"] == k and x["trit"].startswith("0") and x["g"] == 1 and sorted((abs(x["eps_P"]), abs(x["eps_N"]))) == [0.0, 0.01]]; P("| zero cell with one arm 1 %% longer or shorter (steps) | %.3f; %.3f | %s |" % (*V["zero_left_per_1_percent_length_along_steps"], "; ".join("%.3f to %.3f" % (min(c(k)), max(c(k))) for k in fr)))
    if X:
        P("\n### Addition: how large a row may be (Gaussian estimate, no count; `extra8.json`)\n\nThe largest K for which the share of wrong reads stays below a rate, from the spread of one cell in the test rows at noise scale 1, taken to grow as the root of K. For U the length errors of 1 % are in it (arithmetic of `u8.py`).\n\n| set | rms of one cell (steps) | plain: rate below 1e-3; 1e-6; 1e-9; 1e-12 | parity: the same |\n|---|---|---|---|")
        for s in X["largest_row"]["sets"]:
            P("| %s | %.4f | %s | %s |" % (s["set"], s["cell"], "; ".join(str(v) for v in s["plain"].values()), "; ".join(str(v) for v in s["parity"].values()) if s["parity"] else "-"))
        P("\n### Addition: rms of v - c of the test rows over the root of K (steps; `extra8.json`)\n\n| set | noise scale (groups) | K = 1 (chance) | 2 | 4 | 8 | 16 | 32 | 64 |\n|---|---|---|---|---|---|---|---|---|")
        for s in X["pooled"]:
            P("| %s | %d (%d) | %.5f (%.1f %%) | %s |" % (s["set"], s["noise_scale"], s["groups"], s["cell"], 100 * s["chance"], " | ".join("%.5f" % s["over_root_K"][k] for k in ("2", "4", "8", "16", "32", "64"))))
        if X["k128"]:
            P("\n### Addition: reads of 128 cells (one weight group of the language model; groups 8m-7 to 8m joined; not in the plan)\n\n| set | noise scale | reads | wrong plain | wrong parity | rms, largest \\|v - c\\| | F plain, parity (from the rms) |\n|---|---|---|---|---|---|---|")
            for s in X["k128"]:
                P("| %s | %d | %d | %d | %s | %.4f, %.4f | %.2f, %s |" % (s["set"], s["noise_scale"], s["reads"], s["wrong_plain"], f(s["wrong_parity"], 0), s["rms_v_minus_c"], s["largest_abs_v_minus_c"], s["F_plain_from_rms"], f(s["F_parity_from_rms"], 2)))
        if X.get("tails"):
            P("\n### Addition: how Gaussian the test rows are far out (R and S sets, both noise scales; `extra8.json`)\n\nReads with |v - c| beyond so many times the rms, found (in brackets: what a Gaussian gives). The reads of different K share their arm rows.\n\n| K | reads | %s |\n|---|---|%s" % (" | ".join("%.1f" % b["times"] for b in X["tails"][0]["beyond"]), "---|" * len(X["tails"][0]["beyond"])))
            for e in X["tails"]:
                P("| %d | %s | %s |" % (e["K"], format(e["reads"], ","), " | ".join("%d (%.1f)" % (b["found"], b["gaussian"]) for b in e["beyond"])))
        if X.get("weight_error"):
            P("\n### Addition: unequal arms as an error of the weight (arithmetic from the table of held arms; `extra8.json`)\n\nWith the input g = +1 or -1 a cell with unequal arms reads g (t + delta) with a fixed delta (the reads with g = -1 are minus those with g = +1 to %.0e steps). Length errors drawn as in set U (standard deviation 1 %%), no trim, no noise, in steps.\n\n| friction (ps) | weight +1: mean, rms, largest delta | weight -1 | 0, zero-high | 0, zero-low | all cells, rms |\n|---|---|---|---|---|---|" % X["weight_error"][0]["largest_v_of_minus_g_plus_v_of_plus_g"])
            for e in X["weight_error"]:
                P("| %.2f | %s | %.4f |" % (e["friction_ps"], " | ".join("%+.4f, %.4f, %.3f" % (v["mean"], v["rms"], v["largest"]) for v in e["states"].values()), e["all_cells_rms"]))
        P("\n### Addition: the three read ends (test rows, scale 1; each end with its own axis and step)\n\n| set | read end | step | theta (deg) | F plain from the rms, K = 1; K = 16 | wrong plain, K = 1; K = 16 (of reads) |\n|---|---|---|---|---|---|")
        for s in X["read_ends"]:
            for e in s["ends"]:
                a, b = e["per_K"]; P("| %s | %.3f | %.5f | %.2f | %.2f; %.2f | %d; %d (%d; %d) |" % (s["set"], e["read_end"], e["step"], e["theta_deg"], a["F_plain_from_rms"], b["F_plain_from_rms"], a["wrong_plain"], b["wrong_plain"], a["test_reads"], b["test_reads"]))
        P("\n### Addition: noise of a cell against the size of the burst (rows with noise less the same rows without it, scale 1, steps)\n\n| set | size of the burst \\|g\\|: noise of a cell (its chance) |\n|---|---|")
        for s in X["noise_of_g"]:
            P("| %s | %s |" % (s["set"], "; ".join(("%.2f to %.2f" % (q["size_from"], q["size_to"]) if q["size_to"] > q["size_from"] + 0.02 else "%.0f" % q["size_to"]) + ": %.4f (%.1f %%)" % (q["cell"], 141.4 * q["chance"]) for q in s["bins"])))
    N = get("noise8.json")["sets"] if have("noise8.json") else []
    if N:
        P("\n### Addition: the noise of single arms and cells (tuning rows, scale 1, in steps, along the axis; `noise8.json`)\n\n| set | arm at H: burst; no burst | arm at L: burst; no burst | linear program of Part VII at rest: H, L | cell, weight +-1: burst; no burst | cell, weight 0: burst; no burst | correlation of neighbouring slots; of the two arms of a cell | test rows, scale 1: skewness, excess kurtosis (chance) | the step with noise less the step without, scale 1; scale 2 (chance) |\n|---|---|---|---|---|---|---|---|---|")
        two = lambda s, lv, w: (lambda v: "%.4f" % (sum(x["along"] ** 2 * x["reads"] for x in v) / sum(x["reads"] for x in v)) ** 0.5 if v else "-")([x for k, x in s["arm"].items() if k[1] == lv and k.endswith(" " + w) and ("no" in k) == ("no" in w)]); c = lambda s, k: "%.4f" % s["cell"][k]["along"] if k in s["cell"] else "-"
        for s in N:
            a, b = s["shape"].get("test_n1"), s["shape"].get("test_n2"); P("| %s | %s; %s | %s; %s | %.4f, %.4f | %s; %s | %s; %s | %+.3f; %+.3f | %+.3f, %+.3f (%.3f, %.3f) | %+.2f %%; %+.2f %% (%.2f, %.2f) |" % (s["set"], two(s, "H", "burst"), two(s, "H", "no burst"), two(s, "L", "burst"), two(s, "L", "no burst"), s["linear_noise_at_rest"]["H"], s["linear_noise_at_rest"]["L"], c(s, "weight +-1, burst"), c(s, "weight +-1, no burst"), c(s, "weight 0, burst"), c(s, "weight 0, no burst"), s["neighbouring_slots"], s["arms_of_a_cell"], a["skewness"], a["excess_kurtosis"], *a["chance"], 100 * a["gain_less_1"], 100 * b["gain_less_1"], 100 * a["chance_of_the_gain"], 100 * b["chance_of_the_gain"]))
    return "\n".join(L)


if __name__ == "__main__":
    if sys.argv[1] == "json":
        d = result(); print("result8_first.json", d["time"], "tests", [(t["name"][:40], t["passed"]) for t in d["tests"]], "sets", [(s["name"], s["size"]) for s in d["sets"]])
    else:
        print(tables(get("result8_first.json")))
