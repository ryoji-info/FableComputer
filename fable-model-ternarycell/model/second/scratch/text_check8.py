# -*- coding: utf-8 -*-
"""Works out again, from the stored files, the numbers that report_text8.md states in its own words -> logs\\text_check8.txt.  No run."""
import glob, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP)
import numpy as np
import arms8 as A, tests_card8 as T
J = lambda f: json.load(open(os.path.join(TOP, f), encoding="utf-8")); P = []; p = lambda *a: P.append(" ".join(str(x) for x in a)); D = J("result8_second.json"); S = {s["name"]: s for s in D["sets"]}; t0 = J("t0.json")["T0"]; U = J("u8.json")
V7 = {0.85: (0.578, 0.570), 0.40: (0.400, 0.396)}
for t in t0:
    p("T0 %.2f ps: step %.5f, against Part VII %s; mirror %s; largest history (size) %.2e; weight change (size) %s; slot to slot %.1e" % (t["friction_ps"], t["step"], ["%+.2f %%" % (100 * (t["step"] / x - 1)) for x in V7[t["friction_ps"]]], t["mirror"], max(h["largest_size"] for h in t["histories"].values()), ["%.2e along, %.2e across, worst %s" % (w["largest_along"], w["largest_across"], math.hypot(w["worst"]["along"], w["worst"]["across"])) for w in t["weight_change"].values()], max(t["slot_to_slot_held"].values())))
R = [n for n in S if n.startswith("R-")]; get = lambda n, K, sc: next((t for k in S[n]["per_K"] if k["K"] == K for t in k["tests"] if t["noise_scale"] == sc), None)
p("K = 16, scale 1:", [(n, get(n, 16, 1)["reads"], get(n, 16, 1)["wrong_plain"], get(n, 16, 1)["wrong_parity"]) for n in R]); p("K = 16, scale 2: reads together", sum(get(n, 16, 2)["reads"] for n in R), "wrong plain", sum(get(n, 16, 2)["wrong_plain"] for n in R), "; at 0.40 ps plain", sum(get(n, 16, 2)["reads"] for n in R if n.endswith("40")))
p("all wrong plain reads:", [(n, k["K"], t["noise_scale"], t["wrong_plain"], t["reads"]) for n in R for k in S[n]["per_K"] for t in k["tests"] if t["wrong_plain"]], "parity:", [(n, k["K"], t["noise_scale"], t["wrong_parity"]) for n in R for k in S[n]["per_K"] for t in k["tests"] if t["wrong_parity"]]); p("arm rows at scale 2:", sum(32 * get(n, 1, 2)["groups"] for n in R), "lost", sum(get(n, 1, 2)["rows_lost"] for n in R), "; at scale 1:", sum(32 * get(n, 1, 1)["groups"] for n in R), "lost", sum(get(n, 1, 1)["rows_lost"] for n in R))
F = lambda n, K, sc=1: get(n, K, sc)["F_plain_test"]
for n in R:
    k = {x["K"]: x for x in S[n]["per_K"]}; e = 8.1 if n.endswith("85") else 5.8; p("%s: F of one cell %.2f (tuning %.2f); of 16: test %.2f (%+.0f %%), tuning %.2f (%+.0f %%); variance of 16 cells over 16 times that of one: test %.2f, tuning %.2f; F sqrt(K): %.1f to %.1f; largest noise-free deviation K 16 %.4f, K 64 %.4f; Gaussian rate K 64: plain %.2g, parity %.2g" % (n, F(n, 1), k[1]["F_plain"], F(n, 16), 100 * (F(n, 16) / e - 1), k[16]["F_plain"], 100 * (k[16]["F_plain"] / e - 1), (F(n, 1) / 4 / F(n, 16)) ** 2, (k[1]["F_plain"] / 4 / k[16]["F_plain"]) ** 2, min(F(n, K) * math.sqrt(K) for K in k), max(F(n, K) * math.sqrt(K) for K in k), k[16]["noise_free"]["largest_abs_v_minus_c"], k[64]["noise_free"]["largest_abs_v_minus_c"], math.erfc(F(n, 64) / math.sqrt(2)), math.erfc(2 * F(n, 64) / math.sqrt(2)) if S[n]["input"] == "sign" else float("nan")))
    p("   step and angle against T0: %+.5f, %+.3f deg" % (S[n]["step"] - [t for t in t0 if t["friction_ps"] == S[n]["friction_ps"]][0]["step"], S[n]["theta_deg"] - [t for t in t0 if t["friction_ps"] == S[n]["friction_ps"]][0]["theta_deg"]), "; rows by engine", {a: b["arm_rows"] for a, b in S[n]["seconds_per_arm_row_by_engine"].items()}, {a: b["seconds_per_arm_row"] for a, b in S[n]["seconds_per_arm_row_by_engine"].items()})
z = [r for r in U["cells"] if r["g"] == 1.0 and r["trit"].startswith("0") and sorted(map(abs, (r["eps_P"], r["eps_N"]))) == [0.0, 0.01]]; p("U: one arm 1 %% off, zero cells: |v| %.4f to %.4f, |w| up to %.4f" % (min(abs(r["v"]) for r in z), max(abs(r["v"]) for r in z), max(abs(r["w"]) for r in z)))
for zz in ("zero-high", "zero-low"):
    for f in (0.85, 0.40):
        q = [r for r in U["trim"] if r["zero"] == zz and r["friction_ps"] == f]; ok = [r for r in q if r["d"] is not None]; p("   trim %s %.2f: d per 1 %%: %s; left across %s; lowest density %.4f, largest speed %.4f; no zero: %d" % (zz, f, ["%.3f" % (r["d"] / (100 * r["eps_P"])) for r in ok], ["%.4f" % abs(r["w_left"]) for r in ok], min(r["density_min"] for r in ok), max(r["speed"] for r in ok), len(q) - len(ok)))
for q in U["counted"]:
    k = [x for x in q["per_K"] if x["K"] == 16][0]; p("   %s K 16: rms with noise %.4f, without %.4f; wrong plain %d and %d, parity %d and %d of %d; drawn eps: %s; speed %.4f density %.4f" % (q["name"], k["tests"][0]["rms_v_minus_c"], k["noise_free"]["rms_v_minus_c"], k["tests"][0]["wrong_plain"], k["noise_free"]["wrong_plain"], k["tests"][0]["wrong_parity"], k["noise_free"]["wrong_parity"], k["tests"][0]["reads"], q["eps"][-6:], q["speed_with_noise"], q["density_min_with_noise"]))
cl = json.load(open(os.path.join(TOP, "..", "common", "plan8_values.json"), encoding="utf-8"))["cloud_record"]["design_program_numbers_for_comparison"]; col = lambda n: 0 if n.endswith("85") else 1      # the cloud record's numbers as the plan's file of values quotes them
p("against the design program's numbers in plan8_values.json: step", ["%s %+.1f %%" % (n, 100 * (S[n]["step"] / cl["step"]["0.85" if n.endswith("85") else "0.40"] - 1)) for n in R], "; F of one cell", ["%+.0f %%" % (100 * (F(n, 1) / cl["F_plain_cell_burst_on"]["0.85" if n.endswith("85") else "0.40"] - 1)) for n in R])
for K in ("4", "8", "16", "32", "64"):
    p("   F of rows of %s cells, test reads:" % K, ["%s %.2f (%.1f, %+.0f %%, chance %.0f %%)" % (n, F(n, int(K)), cl["F_plain_row"][K][col(n)], 100 * (F(n, int(K)) / cl["F_plain_row"][K][col(n)] - 1), 100 / math.sqrt(2 * get(n, int(K), 1)["reads"])) for n in R])
for t in t0:
    e = "%.2f" % t["friction_ps"]; u = np.interp(cl["clock_size_table_along"]["sizes"], t["clock_sizes"]["g"], t["clock_sizes"]["u"]); p("   table of clock sizes, %s ps: " % e, ["%.2f: %.3f (%.3f)" % x for x in zip(cl["clock_size_table_along"]["sizes"], u, cl["clock_size_table_along"][e])])
c = J("tests_card8.json")["rows"]
for e in ("f8", "f4"):
    x = [r for r in c if r["engine"] == e and (r["part"] == "hs" or r["stored_precision"] == "f8")]; p("card %s against rows stored in double precision: %d rows, largest %.2e steps" % (e, sum(r["rows"] for r in x), max(r["largest_difference_steps"] for r in x)))
n = m = 0; big = 0.0
for part in T.PARTS:
    N = A.load(os.path.join(TOP, "raw", "card_f8_%s.json" % part))["rows"]; name = lambda r: json.dumps({k: r[k] for k in sorted(r) if k not in T.DROP}); at = {name(json.loads(json.dumps(a))): b for a, b in T.old(part)}
    for r in N:
        if part != "hs" and r["from_precision"] != "f8":
            continue
        d = np.abs(A.unpack(A.pack(r["y"])) - at[name(r)]["y"]); n += int(np.isfinite(d).sum()); m += int((d > 0).sum()); big = max(big, float(np.nanmax(d)))
p("card in double precision: %d of %d values differ from the stored ones, largest difference %.1e in y" % (m, n, big))
p("chance of 5 or more wrong of 128 at a rate of 2 %%: %.3f" % (1 - sum(math.comb(128, k) * 0.02 ** k * 0.98 ** (128 - k) for k in range(5)))); p("noise of one cell over the largest rounding of the single-precision engine: %.0f" % (S["R-SG-85"]["per_K"][0]["tests"][0]["rms_v_minus_c"] / max(r["largest_difference_steps"] for r in c if r["engine"] == "f4" and (r["part"] == "hs" or r["stored_precision"] == "f8")))); p("trimmed arm: +1 and -1 cells", sorted("%.4f" % r[k] for r in U["trim"] for k in ("v_plus_cell", "v_minus_cell") if r[k] is not None)[::9], "...; most left across, zero-low, d = None:", [r["v_at_ends"] for r in U["trim"] if r["d"] is None])
f = J("scratch\\f4_against_f8.json"); p("f4 against f8:", sum(r["rows"] for r in f["rows"]), "rows, largest", max(r["largest"] for r in f["rows"]), "steps; seconds per arm row %.3f" % f["seconds_per_arm_row"]); t = "\n".join(P); open(os.path.join(TOP, "logs", "text_check8.txt"), "w", encoding="utf-8").write(t + "\n"); print(t)
