# Writes the tables of REPORT.md from the stored files of this folder (recount8_second.json, compare8_*.json, checks8_*.json, rerun8_result.json).
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf8"))
A = J("recount8_second.json"); S = {s["name"]: s for s in A["sets"]}; S.update({s["name"]: s for s in A["U"]["counted"]})
R_ = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"]; SS = ["S-SG-85", "S-SG-40"]; U = ["U-85", "U-40"]; B = ["B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40"]
n_ = lambda x: format(x, ",")
o = []
w = o.append


def k_of(n, K):
    return ([k for k in S[n]["per_K"] if k["K"] == K] or [None])[0]


def test(n, K, sc):
    k = k_of(n, K); return ([t for t in k["tests"] if t["noise_scale"] == sc] or [None])[0] if k else None


def cell(t):
    if t is None:
        return "-"
    p = "" if t["wrong_parity"] is None else "%d; " % t["wrong_parity"]
    return "%s%d of %s" % (p, t["wrong_plain"], n_(t["reads"]))


KK = (1, 2, 4, 8, 16, 32, 64)
w("### Table 1. Wrong reads at thermal noise (scale 1), full size\n\nSign input, unequal arms and signed digits: wrong with parity; wrong with the nearest count, of the reads. Bursts on or off and digits from zero: nearest count.\n")
w("| set | " + " | ".join("K = %d" % K for K in KK) + " | works up to |\n|" + "---|" * 9)
for n in R_ + U + SS + B:
    wk = [k["K"] for k in S[n]["per_K"] if k["works"]]
    up = "-"
    if not n.startswith("U"):
        up = 0
        for k in S[n]["per_K"]:
            if not k["works"]:
                break
            up = k["K"]
        up = "K = %d%s" % (up, " (largest counted)" if up == S[n]["per_K"][-1]["K"] else "")
    w("| %s | " % n + " | ".join(cell(test(n, K, 1)) for K in KK) + " | %s |" % up)
w("\n### Table 2. Wrong reads at twice the thermal noise (scale 2)\n\n| set | " + " | ".join("K = %d" % K for K in KK) + " | arm rows, lost; slots lost |\n|" + "---|" * 9)
for n in R_ + SS:
    w("| %s | " % n + " | ".join(cell(test(n, K, 2)) for K in KK) + " | %s, %d; %d |" % (n_(S[n]["groups"]["test2"] * 32), S[n]["rows_lost_by_part"]["test2"], S[n]["slots_lost_by_part"]["test2"]))
w("\n### Table 3. Step, axis, spread and F\n\nF as the plan defines it: from the tuning groups with noise. Beside it 0.5 (parity: 1) over the root mean square of v - c of the test reads at scale 1. B2: thirds of a step.\n")
w("| set | step | angle (deg) | tuning reads K = 1; 16 | spread K = 1; 16 | F plain K = 1; 16 (plan) | F parity K = 16 (plan) | root mean square of v - c, tests, K = 1; 16 (chance error) | 0.5 over it, K = 1; 16 |\n|" + "---|" * 9)
for n in R_ + SS + B:
    a, b = k_of(n, 1), k_of(n, 16); t, u = test(n, 1, 1), test(n, 16, 1)
    w("| %s | %.5f | %.3f | %s; %s | %.5f; %.5f | %.2f; %.2f | %s | %.5f (%.5f); %.5f (%.5f) | %.2f; %.2f |" % (n, S[n]["step"], S[n]["theta_deg"], n_(a["tuning_reads"]), b["tuning_reads"], a["spread"], b["spread"], a["F_plain"], b["F_plain"],
      "%.2f" % b["F_parity"] if b["F_parity"] else "-", t["rms_v_minus_c"], t["chance_error_of_rms"], u["rms_v_minus_c"], u["chance_error_of_rms"], 0.5 / t["rms_v_minus_c"], 0.5 / u["rms_v_minus_c"]))
w("\nZeros (zero-high, zero-low; along, across): at most %.1e steps in every set. Largest y at g = 0: %.1e (R-OO-85), %.1e (R-OO-40). Largest v - c without noise at K = 16: %s." % (
    max(abs(x) for n in R_ + SS + B for z in S[n]["zeros"].values() for x in z), S["R-OO-85"]["largest_y_at_g_0"], S["R-OO-40"]["largest_y_at_g_0"], ", ".join("%s %.4f" % (n, k_of(n, 16)["noise_free"]["largest_abs_v_minus_c"]) for n in R_ + SS + B)))
w("\n### Table 4. Unequal arms (U), scale 1, and the same groups without noise from the table of 2.3 (a)\n\n| set | K | reads | wrong plain; parity: with noise | without noise | mean of v - c: with; without | root mean square of v - c: with; without | noise alone | largest | lowest right plain; parity |\n|" + "---|" * 10)
for n in U:
    for k in S[n]["per_K"]:
        t, z = k["tests"][0], k["noise_free"]
        w("| %s | %d | %s | %d; %d | %d; %d | %+.4f; %+.4f | %.4f; %.4f | %.4f | %.4f | %.3f; %.3f |" % (n, k["K"], n_(t["reads"]), t["wrong_plain"], t["wrong_parity"], z["wrong_plain"], z["wrong_parity"], t["mean_v_minus_c"], z["mean_v_minus_c"], t["rms_v_minus_c"], z["rms_v_minus_c"],
          k["spread_against_table"], t["largest_abs_v_minus_c"], t["lowest_right_plain"], t["lowest_right_parity"]))
w("\n### Table 5. Trims of 2.3 (b): shift d of the inner S gate of arm P (arm N nominal), slot 3, g = +1\n\n| friction (ps) | eps of P | zero cell | d of the last row | my own zero of the curve | all zeros in the range | v left; w left | speed; density | v of the +1 or -1 cell |\n|" + "---|" * 9)
for t in A["U"]["trim"]:
    if t["d"] is None:
        w("| %.2f | %+.2f | %s | none | none | none (v from %+.4f at -0.25 to %+.4f at +0.25, smallest %.4f at %+.2f) | - | - | - |" % (t["friction_ps"], t["eps_P"], t["zero"], *t["v_at_the_ends_of_the_range"], t["smallest_abs_v_in_range"], t["d_there"]))
    else:
        v = t["v_plus_cell"] if t["v_plus_cell"] is not None else t["v_minus_cell"]
        w("| %.2f | %+.2f | %s | %+.5f | %+.5f | %s | %.0e; %+.4f | %.4f; %.4f | %+.4f |" % (t["friction_ps"], t["eps_P"], t["zero"], t["d"], t["d_by_my_interpolation"], ", ".join("%+.4f" % x for x in t["all_zeros_in_range"]), t["v_left"], t["w_left"], t["speed"], t["density_min"], v))
w("\n### Table 6. Two bits per slot without the table (g = size / 3), arithmetic from the frozen table, inputs of the test groups, no noise\n\n| set | " + " | ".join("K = %d" % K for K in (2, 4, 8, 16)) + " |\n|" + "---|" * 5)
for n in B:
    q = {x["K"]: x for x in S[n]["without_table"]["test1"]}
    w("| %s | " % n + " | ".join(("%d; " % q[K]["wrong_parity"] if q[K]["wrong_parity"] is not None else "") + "%d of %s" % (q[K]["wrong_plain"], n_(q[K]["reads"])) for K in (2, 4, 8, 16)) + " |")
w("\n### Table 7. One slot per activation (A8), e = v - sum of t x\n\n| set | K | reads | root mean square of the sum | of e without noise | of e with noise | ratio without noise (dB) | ratio with noise (dB) |\n|" + "---|" * 8)
for n in ("A8-85", "A8-40"):
    for k in S[n]["per_K"]:
        if k["K"] in (1, 16, 64):
            w("| %s | %d | %s | %.3f | %.5f | %.4f | %.1f | %.1f |" % (n, k["K"], n_(k["reads"]), k["rms_sum"], k["rms_e_noise_free"], k["rms_e_with_noise"], k["ratio_dB_noise_free"], k["ratio_dB_with_noise"]))
w("\n### Table 8. T0, without noise (steps of T0's own held rows)\n\n| what | 0.85 ps | 0.40 ps |\n|---|---|---|")
a, b = A["T0"]
f = lambda t, *k: t[k[0]] if len(k) == 1 else f(t[k[0]], *k[1:])
for nm, fm, *k in (("step", "%.5f", "step"), ("angle (deg)", "%.3f", "theta_deg"), ("mirror, H", "%.1e", "mirror", "H"), ("mirror, L", "%.1e", "mirror", "L"), ("histories on or off: along", "%.1e", "histories", "on_off", "largest_along"), ("histories on or off: across", "%.1e", "histories", "on_off", "largest_across"),
                   ("histories sign: along", "%.1e", "histories", "sign", "largest_along"), ("histories sign: across", "%.1e", "histories", "sign", "largest_across"), ("changed weight: along", "%.5f", "weight_change", "g_plus", "largest_along"), ("changed weight: across", "%.5f", "weight_change", "g_plus", "largest_across"),
                   ("sizes changing at random: along", "%.5f", "clock_sizes", "changing_largest_difference"), ("sizes changing at random: across", "%.5f", "clock_sizes", "changing_largest_difference_across"), ("g_1", "%.6f", "clock_sizes", "g_1_from_g_of_u"), ("g_2", "%.6f", "clock_sizes", "g_2_from_g_of_u")):
    w("| %s | %s | %s |" % (nm, fm % f(a, *k), fm % f(b, *k)))
for i, j in zip(a["inner_only"], b["inner_only"]):
    w("| inner gate alone, outer gates at %+.1f: step over s, angle | %.4f, %+.2f deg | %.4f, %+.2f deg |" % (i["outer_level"], i["step_fraction"], i["angle_deg"], j["step_fraction"], j["angle_deg"]))
w("\n### Table 9. Reads per engine at scale 1 (amendment A1, item 5): wrong plain of the reads; root mean square of v - c (chance error)\n\n| set | K | processor, single | card, double | card, single | together |\n|---|---|---|---|---|---|")
for n in R_:
    for K in (1, 16):
        t = test(n, K, 1); e = t["by_engine"]; g = lambda x: "-" if x not in e else "%d of %s; %.5f (%.5f)" % (e[x]["wrong_plain"], n_(e[x]["reads"]), e[x]["rms_v_minus_c"], e[x]["chance_error_of_rms"])
        w("| %s | %d | %s | %s | %s | %d of %s; %.5f (%.5f) |" % (n, K, g("processor f4"), g("card f8"), g("card f4"), t["wrong_plain"], n_(t["reads"]), t["rms_v_minus_c"], t["chance_error_of_rms"]))
if os.path.exists(os.path.join(HERE, "rerun8_result.json")):
    w("\n### Table 10. Arm rows run again with the code's own engines\n\n| rows | engine | arm rows | outputs compared | largest difference (steps) | rows with no difference in any output | same missing outputs, same losses | largest difference of speed; density |\n|" + "---|" * 8)
    for r in J("rerun8_result.json")["results"]:
        if ", sets " in r["what"]:
            continue                                        # set by set only in the file
        w("| %s | %s | %d | %s | %.1e | %d | %s, %s%s | %.1e; %.1e |" % (r["what"], r["engine"], r["rows"], n_(r["outputs_compared"]), r["largest_difference_steps"], r["rows_with_no_difference_in_any_output"], "yes" if r["same_missing_outputs"] else "NO", "yes" if r["same_losses"] else "NO",
          " (%d lost)" % r["lost_rows"] if r["lost_rows"] else "", r["largest_difference_speed"], r["largest_difference_density"]))
c = J("compare8_second.json")
w("\n### Table 11. Recount against the driver's `result8_second.json`\n\n| part | whole numbers and words compared | real numbers compared | largest difference of a real number |\n|---|---|---|---|")
for k, v in c["by_section"].items():
    w("| %s | %s | %s | %.1e |" % (k, n_(v["whole"]), n_(v["real"]), v["largest_difference"]))
w("| **all** | **%s** | **%s** | **%.1e** |" % (n_(c["whole"]), n_(c["real"]), c["largest_difference"]))
q = J("checks8_rows.json")
w("\n### Table 12. Checks of the stored rows against the plan (`checks8_rows.json`)\n\n| check | passed | detail |\n|---|---|---|")
for t in q["tests"]:
    d = t["detail"]; w("| %s | %s | %s |" % (t["name"], "yes" if t["passed"] else "**no**", (d if len(d) < 420 else d[:400] + " ... (all of it in the file)").replace("|", "\\|")))
open(os.path.join(HERE, "tables_for_report.md"), "w", encoding="utf8", newline="\n").write("\n".join(o) + "\n")
print("written", len(o), "lines")
