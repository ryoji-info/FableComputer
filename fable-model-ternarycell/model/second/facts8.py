# -*- coding: utf-8 -*-
"""The numbers that the report's text uses, from the stored files (result8_second.json, t0.json, tests8.json), and Gaussian estimates of wrong reads from the F of the test reads -> logs\\facts8.md"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); P = []; p = P.append; D = J("result8_second.json"); D["sets"] = [s for s in D["sets"] if s["name"].startswith("R-")]; T = J("t0.json")["T0"]; ST = {0.85: (0.578, 0.570), 0.40: (0.400, 0.396)}; EX = {0.85: (34, 8.1), 0.40: (24, 5.8)}
for t in T:
    p("- T0 %.2f ps: step %.5f (%+.1f %% and %+.1f %% against Part VII's %s), theta %.3f; mirror %s; histories %.1e / %.1e (on or off), %.1e / %.1e (sign); weight change g+ %.2e / %.2e, g- %.2e / %.2e; sizes changing %.2e" % (t["friction_ps"], t["step"], *[100 * (t["step"] / x - 1) for x in ST[t["friction_ps"]]], ST[t["friction_ps"]], t["theta_deg"], t["mirror"], t["histories"]["on_off"]["largest_along"], t["histories"]["on_off"]["largest_across"], t["histories"]["sign"]["largest_along"], t["histories"]["sign"]["largest_across"], t["weight_change"]["g_plus"]["largest_along"], t["weight_change"]["g_plus"]["largest_across"], t["weight_change"]["g_minus"]["largest_along"], t["weight_change"]["g_minus"]["largest_across"], t["clock_sizes"]["changing_largest_difference"]))
p("\n| set | K | noise scale | reads | F plain, parity: tuning rows (reads; chance) | F plain, parity: test reads (chance) | F x sqrt(K), plain, test reads | wrong plain: found, Gaussian estimate | wrong parity: found, estimate |\n|---|---|---|---|---|---|---|---|---|"); tail = lambda x: math.erfc(x / math.sqrt(2))
for s in D["sets"]:
    par = s["input"] == "sign"
    for k in s["per_K"]:
        for t in k["tests"]:
            ch = 100 / math.sqrt(2 * t["reads"]); one = t["noise_scale"] == 1; p("| %s | %d | %g | %d | %s | %.2f, %s (%.0f %%) | %.1f | %d, %.2g | %s |" % (s["name"], k["K"], t["noise_scale"], t["reads"], "%.2f, %s (%d; %.0f %%)" % (k["F_plain"], "%.2f" % k["F_parity"] if par else "-", k["tuning_reads"], 100 / math.sqrt(2 * k["tuning_reads"])) if one else "", t["F_plain_test"], "%.2f" % t["F_parity_test"] if par else "-", ch, t["F_plain_test"] * math.sqrt(k["K"]), t["wrong_plain"], t["reads"] * tail(t["F_plain_test"]), "%d, %.2g" % (t["wrong_parity"], t["reads"] * tail(t["F_parity_test"])) if par else "-"))
tot = {}
for s in D["sets"]:
    for t in s["per_K"][0]["tests"]:
        a = tot.setdefault(t["noise_scale"], [0, 0, 0.0, 9.0]); a[0] += 32 * t["groups"]; a[1] += t["rows_lost"]; a[2] = max(a[2], t["speed_with_noise"]); a[3] = min(a[3], t["density_min_with_noise"])
for k, a in sorted(tot.items()):
    p("\nTest arm rows at noise scale %g: %d, lost %d, largest speed %.4f, lowest density %.4f." % (k, *a))
p("Arm rows of the R sets: %d. Largest size of v - c without noise at K = 16: %s." % (sum(s["arm_rows"] for s in D["sets"]), ", ".join("%s %.4f" % (s["name"], [k for k in s["per_K"] if k["K"] == 16][0]["noise_free"]["largest_abs_v_minus_c"]) for s in D["sets"])))
# one line per R set for the report: logs\\summary8.md
Q = ["| set | step | F of one cell: tuning rows; test reads | F of 16 cells: test reads (expected by the plan) | wrong of the reads of 16 cells, noise scale 1; 2 | wrong of the reads of 64 cells, scale 1 | works up to | arm rows (lost) |", "|---|---|---|---|---|---|---|---|"]
for s in D["sets"]:
    if not s["name"].startswith("R-"):
        continue
    par = s["input"] == "sign"; k = {x["K"]: x for x in s["per_K"]}; T_ = lambda K, sc: next((t for t in k[K]["tests"] if t["noise_scale"] == sc), None); w = lambda t: "-" if t is None else "%d plain, %d parity of %d" % (t["wrong_plain"], t["wrong_parity"], t["reads"]) if par else "%d of %d" % (t["wrong_plain"], t["reads"]); a, b = T_(1, 1), T_(16, 1); ok = [K for K in sorted(k) if k[K]["works"]]
    Q.append("| %s | %.4f | %.1f; %.1f%s | %.2f%s (%.1f) | %s; %s | %s | %s | %d (%d) |" % (s["name"], s["step"], k[1]["F_plain"], a["F_plain_test"], " (parity %.1f; %.1f)" % (k[1]["F_parity"], a["F_parity_test"]) if par else "", b["F_plain_test"], " (parity %.2f)" % b["F_parity_test"] if par else "", EX[s["friction_ps"]][1], w(b), w(T_(16, 2)), w(T_(64, 1)), "K = %d" % ok[-1] if ok else "-", s["arm_rows"], s["rows_lost"]))
open(os.path.join(HERE, "logs", "summary8.md"), "w", encoding="utf-8").write("\n".join(Q) + "\n"); P += [""] + Q
t = "\n".join(P); open(os.path.join(HERE, "logs", "facts8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
