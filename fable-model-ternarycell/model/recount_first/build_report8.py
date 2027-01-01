# -*- coding: utf-8 -*-
"""REPORT.md of the recount of the first code = report_head.md (written by hand) + tables made here from the result files + report_tail.md (by hand).
Numbers come from blind\\recount8_first.json, compare8.json, compare8b.json, check_report8.json, check_claims8.json, extra_checks8.json, rerun8.json, tests_again_*.json."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
M = J("blind", "recount8_first.json")
S = {s["name"]: s for s in M["sets"]}
U = {s["name"]: s for s in M["U"]["counted"]}
L = []
p = L.append
n_ = lambda x: format(x, ",")


def per(s, K):
    return [e for e in s["per_K"] if e["K"] == K][0]


def test(e, ns=1):
    t = [o for o in e["tests"] if o["noise_scale"] == ns]
    return t[0] if t else None


p("## Tables\n")
p("All numbers are those of the blind recount (`blind\\recount8_first.json`); the driver's are the same. F is given twice: **plan** = 0.5 (parity: 1.0) over the spread of the tuning rows, as the plan's Section 1.3 defines it;")
p("**test** = the same over the rms of v - c of the test rows at noise scale 1, which the driver's answers use. In brackets: the chance error of the plan's F in per cent.\n")
p("### Table 1. Sign input and bursts on or off, held and changing weights\n")
p("| set | K | step units: spread (tuning reads) | F plain: plan; test | F parity: plan; test | scale 1: reads; wrong plain; parity | scale 2: reads; wrong plain; parity | works by the plan's rule |")
p("|---|---|---|---|---|---|---|---|")
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
    par = "OO" not in n
    for K in (1, 2, 4, 8, 16, 32, 64):
        e = per(S[n], K)
        a, b = test(e), test(e, 2)
        r = a["rms_v_minus_c"]
        ch = 100 / math.sqrt(2 * e["tuning_reads"]) if e["tuning_reads"] else 0
        p("| %s | %d | %s | %s; %.2f | %s | %s; %d; %s | %s; %d; %s | %s |" % (
            n, K, "%.4f (%d)" % (e["spread"], e["tuning_reads"]) if e["spread"] else "- (0)", "%.2f (%.0f)" % (e["F_plain"], ch) if e["spread"] else "-", 0.5 / r,
            ("%s; %.2f" % ("%.2f" % e["F_parity"] if e["spread"] else "-", 1 / r)) if par else "-", n_(a["reads"]), a["wrong_plain"], a["wrong_parity"] if par else "-",
            n_(b["reads"]), b["wrong_plain"], b["wrong_parity"] if par else "-", "not decided (no noise-free read)" if not e["spread"] else "yes" if e["works"] else "**no**"))
p("\n### Table 2. Two bits per slot (v, c and spread in thirds of a step; noise scale 1)\n")
p("| set | K | spread (tuning reads) | F plain: plan; test | F parity: plan; test | reads | wrong plain | wrong parity | without the table, no noise: wrong | works |")
p("|---|---|---|---|---|---|---|---|---|---|")
for n in ("B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40"):
    par = "SG" in n
    for e in S[n]["per_K"]:
        a = test(e)
        r = a["rms_v_minus_c"]
        w = [x for x in S[n]["without_table"]["test_n1"] if x["K"] == e["K"]][0]
        p("| %s | %d | %.4f (%d) | %.2f; %.2f | %s | %s | %d | %s | %d | %s |" % (n, e["K"], e["spread"], e["tuning_reads"], e["F_plain"], 0.5 / r, "%.2f; %.2f" % (e["F_parity"], 1 / r) if par else "-", n_(a["reads"]),
                                                                                       a["wrong_plain"], a["wrong_parity"] if par else "-", w["wrong_parity_noise_free"] if par else w["wrong_plain_noise_free"], "yes" if e["works"] else "**no**"))
p("\n### Table 3. One slot per activation, not rounded (A8; error e = v - sum of t x, in steps)\n")
p("| set | K | reads | rms of e without noise; with | rms of the sum | ratio in dB without noise; with |")
p("|---|---|---|---|---|---|")
for n in ("A8-85", "A8-40"):
    for K in (16, 64):
        e = per(S[n], K)
        p("| %s | %d | %d | %.6f; %.4f | %.3f | %.1f; %.1f |" % (n, K, e["reads"], e["rms_e_noise_free"], e["rms_e_with_noise"], e["rms_sum"], e["ratio_dB_noise_free"], e["ratio_dB_with_noise"]))
p("\n### Table 4. Unequal arms (length errors with a standard deviation of 1 %, no trim, noise scale 1)\n")
p("| set | K | reads (rows with different arms) | with noise: wrong plain; parity | from the table, no noise: wrong plain; parity | rms of v - c with noise; from the table; noise alone | mean of v - c |")
p("|---|---|---|---|---|---|---|")
for n in ("U-85", "U-40"):
    for e in U[n]["per_K"]:
        o, f = e["tests"][0], e["noise_free"]
        p("| %s | %d | %s (%d) | %d; %d | %d; %d | %.3f; %.3f; %.3f | %+.4f |" % (n, e["K"], n_(o["reads"]), o["reads"] // 16, o["wrong_plain"], o["wrong_parity"], f["wrong_plain"], f["wrong_parity"], o["rms_v_minus_c"], f["rms_v_minus_c"], o["rms_v_minus_v_of_the_table"], o["mean_v_minus_c"]))
p("\n### Table 5. Trim of arm P's inner S gate (arm N nominal): every zero of v within -0.25 to +0.25\n")
p("| friction (ps) | length error of P | zero cell | v, w without trim | zeros of v found in the scan of 21 points | shift taken (driver and recount) | w left there |")
p("|---|---|---|---|---|---|---|")
for t in M["U"]["trim"]:
    z = t.get("roots_in_the_range", [])
    p("| %.2f | %+.0f %% | %s | %+.4f, %+.4f | %s | %s | %s |" % (t["friction_ps"], 100 * t["eps_P"], t["zero"], t["v_untrimmed"], t["w_untrimmed"], "**none** (smallest size of v: %.4f)" % t["smallest_abs_v_in_range"] if not z else
                                                                      ("**two:** " if len(z) > 1 else "") + ", ".join("%+.4f" % q["d_from_the_scan_alone"] for q in z), "-" if t["d"] is None else "%+.4f" % t["d"], "-" if t["d"] is None else "%+.4f" % t["w_left"]))
p("\n### Table 6. T0\n")
p("| what | 0.85 ps | 0.40 ps |")
p("|---|---|---|")
a, b = M["T0"]
two = lambda name, f: p("| %s | %s | %s |" % (name, f(a), f(b)))
two("step; axis (degrees)", lambda t: "%.5f; %.3f" % (t["step"], t["theta_deg"]))
two("largest size of y_N + y_P (steps), H; L", lambda t: "%.1e; %.1e" % (t["mirror"]["H"], t["mirror"]["L"]))
two("histories, along: on or off; sign (steps)", lambda t: "%.1e; %.1e" % (t["histories"]["on_off"]["largest_along"], t["histories"]["sign"]["largest_along"]))
two("first slot after a change of weight, along; across (steps)", lambda t: "%.4f; %.4f" % (t["weight_change"]["g_plus"]["largest_along"], t["weight_change"]["g_plus"]["largest_across"]))
two("sizes that change in every slot, largest size of the difference (steps, 4 rows)", lambda t: "%.1e" % t["clock_sizes"]["changing_largest_size"])
two("g_1; g_2", lambda t: "%.5f; %.5f" % (t["clock_sizes"]["g_1"], t["clock_sizes"]["g_2"]))
two("weight on the inner gate alone, outer gates at +0.2; +0.6; +1.0: share of the step", lambda t: "; ".join("%.4f" % e["step_fraction"] for e in t["inner_only"]))
p("\n### Table 7. Stored rows run again with the code's own engine\n")
r = J("rerun8.json")
p("| set | rows run again | kinds of row | largest difference of an output |")
p("|---|---|---|---|")
for n, v in r["by_set"].items():
    p("| %s | %d | %s | %.1e |" % (n, v["rows"], ", ".join("%s %d" % q for q in v["kinds_of_row"].items()), v["largest_difference_of_an_output"]))
p("\nSamples: " + "; ".join("%s: %d rows, outputs %.1e, speed %.1e, density %.1e" % (k, v["rows"], v["largest_difference_of_an_output"], v["of_speed"], v["of_density"]) for k, v in r["samples"].items()) + ". %d of %d batches of the plan are done. The stored outputs have 12 digits, so 5e-13 for the real and for the imaginary part (7.1e-13 for the size) is their rounding. The density difference of 4.7e-12 is one held row without a burst: its lowest density is above 1, so 12 digits leave 11 decimals.\n" % (r["batches_done"], r["batches"]))
p("### Table 8. What was compared\n")
c = J("compare8.json")
p("| check | program | result |")
p("|---|---|---|")
nc, nd = sum(v["compared"] for v in c["counts"].values()), sum(v["different"] for v in c["counts"].values())
p("| counts and facts of `result8_first.json` against the blind recount | `compare8.py` | %s compared, %d different |" % (n_(nc), nd))
p("| numbers of `result8_first.json` against the blind recount | `compare8.py` | %s compared; largest difference of a spread, F, rms, mean or extreme of v - c %.0e |" % (n_(sum(v["compared"] for v in c["numbers"].values())), max(c["numbers"][k]["largest_difference"] for k in ("spread", "F", "rms of v - c", "mean of v - c", "largest v - c", "lowest right"))))
for f, t in (("check_rows8", "rows against the plan (blind)"), ("compare8b", "seeds and draws made anew, frozen axes, base size, additions (not blind)"), ("extra_checks8", "small checks (not blind)")):
    q = J(f + ".json")["checks"]
    p("| %s | `%s.py` | %d checks, %d failed |" % (t, f, sum(x["passed"] is not None for x in q), sum(x["passed"] is False for x in q)))
q = J("check_report8.json")
p("| numbers printed in the tables of the driver's `REPORT.md` | `check_report8.py` | %s checked, %d not the same (all explained above) |" % (n_(sum(v["checked"] for v in q["tables"].values())), len(q["wrong"])))
q = J("check_claims8.json")["claims"]
p("| statements of `FOR_THE_PAPER.md` and of the answers | `check_claims8.py` | %d checked, %d not right as it stands |" % (len(q), sum(not x["right"] for x in q)))
for f, t in (("old", "plan 2.7 (i), other stored rows of Part VII's sets HS"), ("slow", "stored rows with noise through `sim8.py`, random numbers drawn by my own lines"), ("fine", "stored rows of the addition `fine`")):
    fn = os.path.join(HERE, "tests_again_%s.json" % f)
    if os.path.exists(fn):
        q = J("tests_again_%s.json" % f)
        p("| %s | `tests_again8.py` | %d rows, largest difference of an output %.1e |" % (t, q["number"], q["largest_difference_of_an_output"]))
if os.path.exists(os.path.join(HERE, "tests_again_grid.json")):
    for q in J("tests_again_grid.json")["friction"]:
        p("| plan 2.7 (iii), step on 214, 428, 642 cells, %.2f ps | `tests_again8.py` | %s; on fine cells %.5f, so 214 cells give %+.2f %%; largest difference from the driver %.0e |" % (q["friction_ps"], ", ".join("%.5f" % x for x in q["step"]), q["step_on_fine_cells"], q["coarse_too_large_percent"], q["largest_difference_from_the_driver"]))
T = "\n".join(L) + "\n"
open(os.path.join(HERE, "report_tables.md"), "w", encoding="utf-8").write(T)
h, t = (os.path.join(HERE, f) for f in ("report_head.md", "report_tail.md"))
if os.path.exists(h) and os.path.exists(t):
    open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8").write(open(h, encoding="utf-8").read().rstrip("\n") + "\n\n" + T + "\n" + open(t, encoding="utf-8").read())
    print("REPORT.md written")
print("tables: %d lines" % len(L))
