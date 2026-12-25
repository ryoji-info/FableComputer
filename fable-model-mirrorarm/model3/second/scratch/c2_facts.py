# -*- coding: utf-8 -*-
"""Collects from c2_result3_second.json (and the row files, for the number of rows) the numbers that the text of REPORT_C2.md quotes.   -> logs\\c2_facts.txt
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import collections
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = json.load(open(os.path.join(HERE, "c2_result3_second.json"), encoding="utf-8")); A = R["analogue"]; OUT = []


def say(t):
    OUT.append(t); print(t)


say("Q3 (A85, 5x5): wrong of reads, and where")
for x in A["Q3"]:
    near = [m for m in x["misses"] if abs(abs(m["y"]) - x["T"]) < 0.15]; s = x.get("spread_about_the_noise_free_read"); d = x["nearest_point_to_a_threshold"]
    say("  %.2f ps w %.1f %s %-4s %-11s scale %d: %d of %d = %.4f; first 8: %d of %d; mean error %+.4f, spread about the noise-free read %s; nearest point %.4f from T%s; expected %s; misses at points nearer than 0.15 to T: %d; at others: %d; points with a miss: %d" % (
        x["friction_ps"], x["w"], x["grid"], x["arm"], x["variant"], x["noise_scale"], x["wrong"], x["reads"], x["wrong"] / x["reads"], x["first_8_per_point"]["wrong"], x["first_8_per_point"]["reads"], x["mean_error"], "-" if s is None else "%.4f" % s, d, "" if s is None else " = %.2f spreads" % (d / s),
        "-" if s is None else "%.1f" % x["wrong_expected_from_noise_free_read_and_spread"], sum(m["times"] for m in near), x["wrong"] - sum(m["times"] for m in near), len(x["misses"])))
say("Q2: right of reads; the four smallest |y| with their misses")
for x in A["Q2"]:
    M = collections.Counter()
    for m in x["misses"]:
        M[round(abs(m["y"]), 4)] += m["times"]
    N = collections.Counter()
    for p in x["per_point"]:
        N[round(abs(p["y"]), 4)] += p["reads"]
    s = x.get("spread_about_the_noise_free_read"); say("  %.2f ps w %.1f sign %+d %-11s scale %d: wrong %d of %d; near zero %d of %d; others %d of %d; largest |y| of a miss %s; mean error %+.4f; spread %s; expected wrong %s; per |y|: %s" % (
        x["friction_ps"], x["w"], x["sign_B"], x["variant"], x["noise_scale"], x["reads"] - x["right"], x["reads"], x["near_zero"]["reads"] - x["near_zero"]["right"], x["near_zero"]["reads"], x["others"]["reads"] - x["others"]["right"], x["others"]["reads"], x["largest_abs_y_of_a_miss"] and "%.4f" % x["largest_abs_y_of_a_miss"], x["mean_error"], "-" if s is None else "%.4f" % s,
        "-" if s is None else "%.1f" % x["wrong_expected_from_noise_free_read_and_spread"], ", ".join("%.4f: %d of %d" % (y, M[y], N[y]) for y in sorted(N) if y > 0 and (M[y] or y < 0.06))))
say("Q2 pooled over the friction times and cases")
for v in ("corrected", "uncorrected"):
    for sc in (0, 1, 2):
        L = [x for x in A["Q2"] if x["variant"] == v and x["noise_scale"] == sc]
        if L:
            say("  %-11s scale %d: %d entries, wrong %d of %d; near zero %d of %d; others %d of %d" % (v, sc, len(L), sum(x["reads"] - x["right"] for x in L), sum(x["reads"] for x in L), sum(x["near_zero"]["reads"] - x["near_zero"]["right"] for x in L), sum(x["near_zero"]["reads"] for x in L), sum(x["others"]["reads"] - x["others"]["right"] for x in L), sum(x["others"]["reads"] for x in L)))
say("Counted misses against what normal noise of the measured spread about the noise-free reads gives on average")
for kind in ("Q3", "Q2"):
    for v in ("corrected", "uncorrected"):
        for sc in (1, 2):
            L = [x for x in A[kind] if x["variant"] == v and x["noise_scale"] == sc and "wrong_expected_from_noise_free_read_and_spread" in x]
            if L:
                w = sum(x["wrong"] if kind == "Q3" else x["reads"] - x["right"] for x in L); e = sum(x["wrong_expected_from_noise_free_read_and_spread"] for x in L); say("  %s %-11s scale %d: %d entries, %d reads, counted %d, expected %.1f" % (kind, v, sc, len(L), sum(x["reads"] for x in L), w, e))
say("Q1")
for q in A["Q1"]:
    s = [p["std_u_minus_x"] for p in q["per_x"] if p["reads"]]; w = q["width_std_u_minus_x"]; say("  %.2f ps scale %d: %d reads, width %.5f, shift %+.5f, largest |u - x| %.4f; steps of x (0.1) are %.1f widths; range 2 over the width %.0f; per x width %.4f to %.4f; reads on the wrong side of a threshold: %s; fits: %s" % (q["friction_ps"], q["noise_scale"], q["reads"], w, q["shift_mean_u_minus_x"], q["largest_abs_u_minus_x"], 0.1 / w, 2 / w, min(s), max(s),
        ", ".join("%+.2f: %d" % (t["r"], t["wrong_side"]) for t in q["thresholds"]), ", ".join("%+.2f: %s" % (t["r"], "no fit" if t["x_star"] is None else "%+.4f, %.4f" % (t["x_star"], t["width"])) for t in q["thresholds"])))
say("Stored state")
tot = collections.Counter()
for s in R["sets"]:
    if s["name"][:3] not in ("ACC", "SER"):
        continue
    say("  %s works: %s; margins %s, F %s" % (s["name"], s["works"], ["%.4f" % m for m in s["margins"]], ["%.2f" % f for f in s["F"]]))
    for sc in (1, 2):
        T = [t for t in s["tests"] if t["noise_scale"] == sc]
        if T:
            n = sum(t["slots_read"] for t in T); w = sum(t["wrong_level"] for t in T); tot[s["name"][:3], sc, "slots"] += n; tot[s["name"][:3], sc, "wrong"] += w; tot[s["name"][:3], sc, "rows lost"] += sum(t["rows_lost"] for t in T); q = min(T, key=lambda t: t["lowest_right"]); say("     scale %d: %d decisions, wrong levels %d, rows lost %d; lowest right decision %.3f of the margin (%s, s_stage %d); smallest F of the rows %.2f; spread of v %.5f to %.5f, of v + stage %.5f to %.5f; largest speed %.4f, lowest density %.4f" % (
                sc, n, w, sum(t["rows_lost"] for t in T), q["lowest_right"], q["kind"], q["s_stage"], min(min(t["F"]) for t in T if t["F"]), min(t["spread"] for t in T), max(t["spread"] for t in T), min(t["spread_with_the_stage"] for t in T), max(t["spread_with_the_stage"] for t in T), max(t["speed_with_noise"] for t in T), min(t["density_min_with_noise"] for t in T)))
say("  together: " + "; ".join("%s scale %d %s %d" % (*k, v) for k, v in sorted(tot.items())))
n = collections.Counter(); lost = 0
for f in sorted(glob.glob(os.path.join(HERE, "rows", "c2_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    if "rows" in d and isinstance(d["rows"], list):
        n[os.path.basename(f).split("_")[1]] += len(d["rows"]); lost += sum(r["lost"] for r in d["rows"])
say("arm rows stored in part 2: %d (%s); lost: %d" % (sum(n.values()), ", ".join("%s %d" % x for x in sorted(n.items())), lost)); t = A["tables"]; say("speeds and densities of Q2, Q3: largest speed %.4f, lowest density %.4f" % (max(x["speed"] for x in A["Q3"] + A["Q2"]), min(x["density_min"] for x in A["Q3"] + A["Q2"])))
open(os.path.join(HERE, "logs", "c2_facts.txt"), "w", encoding="utf-8").write("\n".join(OUT) + "\n")
