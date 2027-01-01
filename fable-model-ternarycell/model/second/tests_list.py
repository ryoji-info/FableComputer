# -*- coding: utf-8 -*-
"""Collects the tests of PLAN8.md, 2.7 (and this code's own checks) with passed or not -> tests_list.json (key "tests" of the result file), logs\\tests_list.md.  Reads tests8.json, t0.json, the first row files and scratch\\*.json."""
import glob
import json
import os

import numpy as np

import arms8 as A
import reader8 as R

HERE = os.path.dirname(os.path.abspath(__file__)); L = []; get = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) else None; add = lambda n, ok, d: L.append(dict(name=n, passed=bool(ok), detail=d))
t, q = get("tests8.json"), get("t0.json")
if t:
    for d, name, lim in (("f8", "(i) rows of Part VII's sets HS-85 and HS-40 again, double precision", 2e-12), ("f4", "(i) the same rows in single precision (the precision of the rows with noise)", 6e-5)):
        x = [r for r in t["i_hs_rows"] if r["precision"] == d]
        if x:
            m = max(r["largest_difference_y"] for r in x); add(name, m < lim, "%d arm rows of 17 slots (%s), largest difference of any stored output y %.1e (limit %.0e%s)" % (sum(r["rows"] for r in x), ", ".join("%.2f ps scale %g: %d" % (r["friction_ps"], r["noise_scale"], r["rows"]) for r in x), m, lim, "; the stored numbers have 12 decimals" if d == "f8" else ", 1 % of the thermal noise of one arm"))
    if t.get("reference"):
        for d, lim in (("f8", 1e-11), ("f4", 6e-5)):
            x = [r for r in t["reference"] if r["precision"] == d]; m = max(r["largest_difference_y"] for r in x); add("clock factor, kinds P and N, other lengths: the fast program against cell4.py's own array version, %s precision" % dict(f8="double", f4="single")[d], m < lim, "2 x 6 rows over 1.3 slots, largest difference of y %.1e, of the state %.1e" % (m, max(max(r["largest_difference_state"]) for r in x)))
if q:
    for r in q["T0"]:
        m = max(r["mirror"].values()); add("(ii) mirror test at %.2f ps" % r["friction_ps"], m < 1e-9, "largest size of y_N + y_P over three counted slots: %.1e (H), %.1e (L) steps" % (r["mirror"]["H"], r["mirror"]["L"]))
if t:
    for r in t["iii_grid"]:
        x = r["step_fine_over_coarse"]; add("(iii) step on the normal and the fine grid at %.2f ps" % r["friction_ps"], abs(x - 1) < 0.02, "s = %.5f on %d cells, %.5f on %d cells: ratio %.4f; angle %+.3f deg (no limit in the plan; 2 %% taken here)" % (r["coarse"]["step"], r["coarse"]["cells"], r["fine"]["step"], r["fine"]["cells"], x, r["theta_difference_deg"]))
for f in sorted(glob.glob(os.path.join(HERE, "rows", "choice8_*.json"))):
    n = json.load(open(f))["set"]; g = os.path.join(HERE, "rows", n + "_tune1_g01.json")
    if os.path.exists(g):
        x = R.by_hand(g, f); m = max(max(abs(r["v_by_hand"] - r["v_reader"]), abs(r["w_by_hand"] - r["w_reader"]), abs(r["count"] - r["count_reader"])) for r in x); add("(iv) three reads of %s by hand from two arm rows each" % n, m < 1e-12, "largest difference to the driver's reader %.1e; cell 1, slot 1: v = %.6f, count %d" % (m, x[0]["v_by_hand"], x[0]["count"]))
c = get("tests_card8.json")                                                     # the card's engines (amendment A1, item 4)
if c:
    for e, n in (("f8", "double"), ("f4", "single")):
        x = [r for r in c["rows"] if r["engine"] == e]; h = [r for r in x if r["part"] == "hs"]; a, b = ([r for r in x if r["part"] != "hs" and r["stored_precision"] == q] for q in ("f8", "f4"))
        if h:
            m = max(r["largest_difference_steps"] for r in h); add("(i) on the graphics card, %s precision: rows of Part VII's sets HS-85 and HS-40 again" % n, m < 1e-6, "%d arm rows of 17 slots (both friction times, noise scales 0, 1, 2): largest difference of any output %.1e steps" % (sum(r["rows"] for r in h), m))
        if a:
            m = max(r["largest_difference_steps"] for r in a); add("amendment A1, item 4: the card in %s precision against noise-free rows that the processor had stored in double precision" % n, m < 1e-6, "%d arm rows (T0, R-SG-85 tuning group 1, set U's table; both kinds, clock factors from -1 to 1, levels that change, length errors from -2 to +2 %%): largest difference %.1e steps, root mean square %.1e" % (sum(r["rows"] for r in a), m, max(r["rms_difference_steps_main"] for r in a)))
        if b:
            m = max(r["largest_difference_steps"] for r in b); add("the card in %s precision against rows that the processor had stored in single precision" % n, m < 1e-5, "%d arm rows (tuning groups 1 of three sets without noise; R-SG-85 tuning groups 1 and 2 with noise, the same random numbers): largest difference %.1e steps; this is the rounding of the processor's 32-bit rows (test (i) in single precision: 2.1e-6 in y)" % (sum(r["rows"] for r in b), m))
f = get(os.path.join("scratch", "f4_against_f8.json"))
if f:
    m = max(r["largest"] for r in f["rows"]); add("the card's two engines on whole groups of the R-OO sets: the same rows with the same random numbers", all(r["missing_the_same"] for r in f["rows"]), "%d arm rows at noise scales 1 and 2: largest difference %.1e steps, root mean square %.1e, lost rows %s (double), %s (single)" % (sum(r["rows"] for r in f["rows"]), m, max(r["rms"] for r in f["rows"]), sum(r["lost"][0] for r in f["rows"]), sum(r["lost"][1] for r in f["rows"])))
k = [json.load(open(x)) for x in sorted(glob.glob(os.path.join(HERE, "scratch", "takeover_*.json")))]
if k:
    add("take-over: stored rows of the first subagent run again with its processor engine", all(x["largest_difference_y"] == 0 and x["same_missing"] for x in k), "%d arm rows (%s), one of them lost: largest difference of any stored number %.1e" % (sum(x["rows"][1] - x["rows"][0] + 1 for x in k), "; ".join("%s, %s" % (x["file"][:-5], dict(f8="double", f4="single")[x["precision"]]) for x in k), max(max(x["largest_difference_y"], x["largest_difference_speed"], x["largest_difference_density"]) for x in k)))
g = [json.loads(z) for x in sorted(glob.glob(os.path.join(HERE, "logs", "*again*.log"))) for z in open(x, encoding="utf-8-sig") if z.startswith("{")]
if g:
    add("again8.py: stored files run again with their own engine", all(x["largest_difference_y"] < 2e-12 and x["missing_the_same"] and x["same_losses"] for x in g), "; ".join("%s, %d rows (%s): %.0e" % (x["file"][:-5], x["rows"], x["engine"], x["largest_difference_y"]) for x in g) + " (largest difference of y; 12 decimals are stored)")
x = [json.load(open(z, encoding="utf-8")) for z in sorted(glob.glob(os.path.join(HERE, "scratch", "cross_*.json")))]      # rows of the card's single-precision engine run once more on the processor in double precision (second sitting)
if x:
    m = max(r["largest_difference_steps"] for r in x); add("the card in single precision against the processor in double precision, whole rows whose levels change from slot to slot (the same random numbers)", m < 1e-6 and all(r["missing_the_same"] for r in x), "; ".join("%s, %d rows, %d level changes, noise scale %g: largest %.1e, root mean square %.1e steps" % (r["file"][:-5], r["rows"], r["level_changes"], r["noise_scale"], r["largest_difference_steps"], r["rms_difference_steps"]) for r in x))
x = get(os.path.join("scratch", "f8_new_sets.json"))                               # whole groups of the full sizes once more in double precision (second sitting)
if x:
    m = max(r["largest_steps"] for r in x["files"]); add("the card in single precision against the card in double precision, whole groups of the full sizes with the same random numbers (swapped weights, two bits per slot, one slot per activation, unequal arms, lost rows)", m < 1e-6 and all(r["missing_the_same"] and r["lost"][0] == r["lost"][1] for r in x["files"]), "%d arm rows: " % sum(r["rows"] for r in x["files"]) + "; ".join("%s %.1e%s" % (r["file"], r["largest_steps"], " (%d row lost in both, at %.1f and %.1f)" % (r["lost"][0], r["lost_at"][0][0], r["lost_at"][1][0]) if r["lost"][0] else "") for r in x["files"]) + " (largest difference in steps)")
x = [json.load(open(z, encoding="utf-8")) for z in sorted(glob.glob(os.path.join(HERE, "scratch", "u_twin_*.json")))]      # set U: the read built from the table against the same rows without noise (second sitting)
if x:
    w = {(q["name"], k["K"]): [y for y in q["wrong_reads"] if y["K"] == k["K"] and not y["noise"] and y["plain"] != y["count"]] for q in get("u8.json")["counted"] for k in q["per_K"]}; m = max(r["row_of_16_largest_difference_along"] for r in x)
    add("set U: the noise-free reads that the plan builds from the table of held arms, against the same rows run without noise", m < 0.02 and all(r["wrong_plain_twin"] == sum(y["groups"] == [r["group"]] for y in w[r["set"], 16]) for r in x), "; ".join("%s group %d, 32 rows: a cell differs by at most %.4f steps along the axis, the row of 16 by at most %.4f (root mean square %.4f); wrong with the nearest count: %d of 16 in both" % (r["set"], r["group"], r["largest_difference_of_a_cell_along"], r["row_of_16_largest_difference_along"], r["row_of_16_rms_difference_along"], r["wrong_plain_twin"]) for r in x) + " (the plan gives no limit; 0.02 steps taken here)")
for f in ("precision_check.json", "recheck8.json", "rows_check8.json", "recheck_u8.json", "recheck8b.json"):
    x = get(os.path.join("scratch", f))
    if x:
        L += x if isinstance(x, list) else [x]
json.dump(L, open(os.path.join(HERE, "tests_list.json"), "w"), indent=1); P = ["| test | passed | detail |", "|---|---|---|"] + ["| %s | %s | %s |" % (x["name"], "yes" if x["passed"] else "**NO**", x["detail"]) for x in L]; open(os.path.join(HERE, "logs", "tests_list.md"), "w", encoding="utf-8").write("\n".join(P) + "\n"); print("\n".join(P))
