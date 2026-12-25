# -*- coding: utf-8 -*-
"""Statements in the text of the driver's two reports (REPORT.md section 1, REPORT_C2.md section 1) worked out again from my recount and the rows."""
import json, math, os, time

import numpy as np

import reader3 as R

M = json.load(open(os.path.join(R.HERE, "recount3_second.json"), encoding="utf-8"))
S = {s["name"]: s for s in M["sets"]}
A = M["analogue"]
bad = n = 0


def say(what, theirs, mine, tol=0.0):
    global bad, n
    n += 1
    ok = all(abs(a - b) <= tol + 1e-12 for a, b in zip(theirs, mine)) and len(theirs) == len(mine)
    bad += not ok
    print("%s %s: report %s, mine %s" % ("ok    " if ok else "DIFFERS", what, ", ".join("%g" % x for x in theirs), ", ".join("%.6g" % x for x in mine)))


T1 = [t for k in ("C0-85", "C0-40", "HS-85", "HS-40", "G3-85", "G3-40", "G7-85", "G7-40") for t in S[k]["tests"]]
say("part 1: counted slots at scale 1 and 2, wrong levels", (10240, 10240, 0), (*[sum(t["slots_read"] for t in T1 if t["noise_scale"] == s) for s in (1, 2)], sum(t["wrong_level"] for t in T1)))
P = [t for k in ("G3-85", "G3-40") for t in S[k]["tests"] if t["kind"].startswith("program")]
say("G3: AND slots, OR slots, first slots after a change per scale", (1024, 1024, 1280), (sum(t["slots_AND"] for t in P if t["noise_scale"] == 1), sum(t["slots_OR"] for t in P if t["noise_scale"] == 1), sum(t["first_slots_after_a_change"]["slots"] for t in P if t["noise_scale"] == 1)))
r = lambda k, s: next(t["F_min"] for t in S[k]["tests"] if t["noise_scale"] == s and t["kind"] in ("random", "part_VI_sequence"))
say("smallest F of 2, 3, 7 arms, scale 1", (36.96, 28.88, 18.60, 24.01, 20.45, 13.05), [r(k, 1) for k in ("C0-85", "G3-85", "G7-85", "C0-40", "G3-40", "G7-40")], 0.006)
say("the same, scale 2", (17.81, 14.73, 8.77, 12.39, 9.85, 6.31), [r(k, 2) for k in ("C0-85", "G3-85", "G7-85", "C0-40", "G3-40", "G7-40")], 0.006)
say("HS: smallest margins; F tuning; F test", (0.2853, 0.1977, 31.89, 22.81, 33.26, 25.72), (min(S["HS-85"]["margins"]), min(S["HS-40"]["margins"]), S["HS-85"]["F_min"], S["HS-40"]["F_min"], r("HS-85", 1), r("HS-40", 1)), 0.006)
say("HS by the rule of 1.1", (0.2855, 0.1978), (min(S["HS-85"]["rule_1_1"]["margins"]), min(S["HS-40"]["rule_1_1"]["margins"])), 6e-5)
say("G7-40 at the read end 46.864: smallest F, margins from, to", (1.12, 0.018, 0.020), (S["G7-40"]["other_read_ends"][1]["F_min"], min(S["G7-40"]["other_read_ends"][1]["margins"]), max(S["G7-40"]["other_read_ends"][1]["margins"])), 0.006)
Q3 = lambda **k: [q for q in A["Q3"] if all(q[a] == b for a, b in k.items())]
Q2 = lambda **k: [q for q in A["Q2"] if all(q[a] == b for a, b in k.items())]
say("Q3 corrected without noise: reads, wrong", (312, 0), (sum(q["reads"] for q in Q3(variant="corrected", noise_scale=0)), sum(q["wrong"] for q in Q3(variant="corrected", noise_scale=0))))
say("Q3, 5 x 5 on A85, scale 1: reads, wrong uncorrected, corrected", (4000, 240, 7), (sum(q["reads"] for q in Q3(variant="corrected", noise_scale=1, grid="5x5", arm="A85")), sum(q["wrong"] for q in Q3(variant="uncorrected", noise_scale=1)), sum(q["wrong"] for q in Q3(variant="corrected", noise_scale=1, grid="5x5", arm="A85"))))
say("those 7 misses at (+-0.5, 0) only", (7,), (sum(m["times"] for q in Q3(variant="corrected", noise_scale=1, grid="5x5", arm="A85") for m in q["misses"] if abs(m["x_A"]) == 0.5 and m["x_B"] == 0),))
c1, c2 = Q2(variant="corrected", noise_scale=1), Q2(variant="corrected", noise_scale=2)
w = lambda L, k=None: sum((q["reads"] - q["right"]) if k is None else (q[k]["reads"] - q[k]["right"]) for q in L)
say("Q2 corrected: noise-free reads, wrong", (700, 0), (sum(q["reads"] for q in Q2(variant="corrected", noise_scale=0)), w(Q2(variant="corrected", noise_scale=0))))
say("Q2 corrected scale 1: reads, wrong, near zero reads, wrong, others, wrong", (5600, 32, 64, 25, 5536, 7), (sum(q["reads"] for q in c1), w(c1), sum(q["near_zero"]["reads"] for q in c1), w(c1, "near_zero"), sum(q["others"]["reads"] for q in c1), w(c1, "others")))
say("Q2 corrected scale 2: wrong, near zero, others; largest abs(y) of a miss at 1, 2", (70, 30, 40, 0.064, 0.141), (w(c2), w(c2, "near_zero"), w(c2, "others"), max(q["largest_abs_y_of_a_miss"] or 0 for q in c1), max(q["largest_abs_y_of_a_miss"] or 0 for q in c2)), 6e-4)
u0, u1, u2 = (Q2(variant="uncorrected", noise_scale=s) for s in (0, 1, 2))
say("Q2 uncorrected: wrong at 0, 1, 2; without the points near zero at 1, 2; largest abs(y)", (10, 98, 125, 79, 108, 0.213), (w(u0), w(u1), w(u2), w(u1, "others"), w(u2, "others"), max(q["largest_abs_y_of_a_miss"] or 0 for q in u1 + u2)), 6e-4)
say("Q2, w 0.7 corrected: negative against positive weight, wrong at 1 and 2", (12, 20, 31, 38), [w([q for q in L if q["w"] == 0.7 and q["sign_B"] == s]) for L in (c1, c2) for s in (-1, 1)])
q1 = {(q["friction_ps"], q["noise_scale"]): q for q in A["Q1"]}
say("Q1 widths", (0.0207, 0.0425, 0.0300, 0.0578), [q1[f, s]["width_std_u_minus_x"] for f in (0.85, 0.4) for s in (1, 2)], 6e-5)
say("Q1 levels six widths apart on a range of 2", (17, 8, 12, 6), [int(2 / (6 * q1[f, s]["width_std_u_minus_x"])) + 1 for f in (0.85, 0.4) for s in (1, 2)])
e = json.load(open(os.path.join(R.HERE, "compare3_rest.json"), encoding="utf-8"))["expected"]
say("Q2 and Q3 with noise: entries, misses counted, expected", (46, 673, 666), (len(e), sum(x[2] for x in e), sum(x[1] for x in e)), 0.6)
L = [t for k in ("ACC-85", "ACC-40", "SER-85", "SER-40") for t in S[k]["tests"]]
say("loops: decisions, updates, words, slot-0 decisions, wrong levels", (18944, 10752, 1024, 400, 0), (sum(t["slots_read"] for t in L), sum(t.get("updates", 0) for t in L), sum(t.get("words", 0) for t in L), sum(t["slot_0"]["updates"] for t in L if "slot_0" in t), sum(t["wrong_level"] for t in L)))
say("loops: smallest F of the tuning rows; lowest right level of all", (34.8, 23.2, 32.2, 21.1, 0.66), [S[k]["F_min"] for k in ("ACC-85", "ACC-40", "SER-85", "SER-40")] + [min(t["lowest_right"] for t in L)], 0.06)
rows, _ = R.load("c2_*_[0-9][0-9].json")
rows = [r for r in rows if not r["file"].startswith("c2_replay")]
d2 = sorted((r["density_min"], r["set"], r["kind"], r["group"], r["arm"]) for r in rows if r["noise_scale"] == 2); d1 = min(r["density_min"] for r in rows if r["noise_scale"] == 1)
say("part 2: three lowest densities at scale 2; lowest at scale 1", (0.012, 0.064, 0.173, 0.381), (d2[0][0], d2[1][0], d2[2][0], d1), 6e-4)
print("   ", d2[:3])
rows, _ = R.load("t*_[0-9][0-9].json")
d2 = sorted((r["density_min"], r["set"], r["kind"], r["group"], r["arm"]) for r in rows if r["noise_scale"] == 2); d1 = min(r["density_min"] for r in rows if r["noise_scale"] == 1)
say("part 1: five lowest densities at scale 2; lowest at scale 1", (0.0044, 0.139, 0.163, 0.189, 0.190, 0.371), [x[0] for x in d2[:5]] + [d1], 6e-4)
print("   ", d2[:5])
g = sorted(abs(abs(math.sqrt(0.7) * a + math.sqrt(0.3) * b) - (math.sqrt(0.7) + math.sqrt(0.3)) / 3) for a in np.arange(-4, 5) / 4 for b in np.arange(-4, 5) / 4)
say("distance of the nearest point from a threshold: 9 x 9 grid", (0.022,), (g[0],), 5e-4)
print(time.strftime("%Y-%m-%d %H:%M:%S"), "statements", n, "differ", bad)
