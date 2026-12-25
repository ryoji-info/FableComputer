# -*- coding: utf-8 -*-
"""The numbers in the text of REPORT_C2.md (sections 1, 3 and 8) worked out again from c2_result3_second.json, the row files and the side tables; every line: statement, value, whether the text's number agrees.   -> logs\\c2_text_check.txt
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import glob, json, math, os, re
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = json.load(open(os.path.join(HERE, "c2_result3_second.json"), encoding="utf-8")); A = R["analogue"]; OUT = []; bad = 0


def is_(what, value, text, tol=0.0):
    global bad
    ok = value == text if tol == 0 else abs(value - text) <= tol; bad += not ok; OUT.append("%-4s %s: %s (text: %s)" % ("ok" if ok else "BAD", what, value if isinstance(value, (int, str, tuple)) else "%.5f" % value, text)); print(OUT[-1])


q3 = lambda **k: [x for x in A["Q3"] if all(x[a] == b for a, b in k.items())]; q2 = lambda **k: [x for x in A["Q2"] if all(x[a] == b for a, b in k.items())]; W = lambda L: sum(x["wrong"] for x in L); N = lambda L: sum(x["reads"] for x in L); M = lambda L: sum(x["reads"] - x["right"] for x in L); S = {s["name"]: s for s in R["sets"]}
is_("corrected noise-free reads of the ladder, wrong", (N(q3(variant="corrected", noise_scale=0)), W(q3(variant="corrected", noise_scale=0))), (312, 0))
for f, w, n in ((0.85, 0.7, 4), (0.40, 0.7, 2), (0.85, 0.5, 0), (0.40, 0.5, 0)):
    is_("uncorrected noise-free wrong of 25, %.2f ps, w %.1f" % (f, w), W(q3(variant="uncorrected", noise_scale=0, friction_ps=f, w=w)), n)
t = {(x["friction_ps"]): x["u"][20] for x in A["tables"] if x["arm"] == "W1.0000"}; is_("u at level 1/2, 0.85 ps", t[0.85], -0.117, 5e-4); is_("u at level 1/2, 0.40 ps", t[0.40], 0.047, 5e-4)
L = q3(variant="corrected", noise_scale=1, grid="5x5", arm="A85"); is_("corrected, scale 1, 5x5, A85", (W(L), N(L)), (7, 4000)); is_("their misses lie at", str(sorted({(m["x_A"], m["x_B"]) for x in L for m in x["misses"]})), "[(-0.5, 0.0), (0.5, 0.0)]"); L = q3(variant="uncorrected", noise_scale=1, grid="5x5", arm="A85"); is_("uncorrected", (W(L), N(L)), (240, 4000))
for f, w, a, b in ((0.85, 0.7, 3, 3), (0.40, 0.7, 4, 5), (0.85, 0.5, 0, 1), (0.40, 0.5, 0, 5)):
    is_("corrected %.2f ps w %.1f scale 1, 2" % (f, w), tuple(W(q3(variant="corrected", noise_scale=s, grid="5x5", arm="A85", friction_ps=f, w=w)) for s in (1, 2)), (a, b))
sp = lambda f, g="5x5", arm="A85", w=0.7: q3(variant="corrected", noise_scale=1, grid=g, arm=arm, friction_ps=f, w=w)[0]; T = sp(0.85)["T"]; is_("T", T, 0.4615, 5e-5); y = math.sqrt(0.7) / 2; is_("abs(y) of the point", y, 0.4183, 5e-5); is_("distance in spreads 0.85", (T - y) / sp(0.85)["spread_about_the_noise_free_read"], 2.0, 0.05); is_("distance in spreads 0.40", (T - y) / sp(0.40)["spread_about_the_noise_free_read"], 1.6, 0.05)
for f, n, d in ((0.85, 3, 1.0), (0.40, 6, 0.7)):
    x = sp(f, "9x9"); is_("9x9 %.2f ps scale 1" % f, (x["wrong"], x["reads"], W(q3(grid="9x9", friction_ps=f, noise_scale=0))), (n, 324, 0)); is_("nearest point, in spreads", x["nearest_point_to_a_threshold"] / x["spread_about_the_noise_free_read"], d, 0.05); is_("nearest point", x["nearest_point_to_a_threshold"], 0.022, 5e-4)
for f, n, v, s in ((0.85, 3, 6, 3), (0.40, 8, 5, 7)):
    x, a = sp(f, arm="A85S"), sp(f); is_("A85S %.2f ps scale 1, without noise" % f, (x["wrong"], W(q3(arm="A85S", friction_ps=f, noise_scale=0))), (n, 0)); is_("v_unit smaller by percent", 100 * (1 - x["v_unit"] / a["v_unit"]), v, 0.5); is_("spread larger by percent", 100 * (x["spread_about_the_noise_free_read"] / a["spread_about_the_noise_free_read"] - 1), s, 0.5)
near = lambda L: (sum(x["near_zero"]["reads"] - x["near_zero"]["right"] for x in L), sum(x["near_zero"]["reads"] for x in L)); oth = lambda L: (sum(x["others"]["reads"] - x["others"]["right"] for x in L), sum(x["others"]["reads"] for x in L)); big = lambda L: max(x["largest_abs_y_of_a_miss"] or 0 for x in L)
for v, sc, m, n, o, b in (("corrected", 0, (0, 700), (0, 8), (0, 692), 0), ("corrected", 1, (32, 5600), (25, 64), (7, 5536), 0.064), ("corrected", 2, (70, 5600), (30, 64), (40, 5536), 0.141), ("uncorrected", 0, (10, 700), (2, 8), (8, 692), 0.141), ("uncorrected", 1, (98, 5600), (19, 64), (79, 5536), 0.213), ("uncorrected", 2, (125, 5600), (17, 64), (108, 5536), 0.213)):
    L = q2(variant=v, noise_scale=sc); is_("Q2 %s scale %d: wrong; near zero; others" % (v, sc), (M(L), N(L)) + near(L) + oth(L), m + n + o); is_("  largest abs(y) of a miss", big(L), b, 6e-4)
is_("Q2 w 0.7 corrected: negative, positive weight at scale 1, 2", tuple(M(q2(variant="corrected", w=0.7, sign_B=s, noise_scale=c)) for c in (1, 2) for s in (-1, 1)), (12, 20, 31, 38))
for f, sc, w, d, k, lv in ((0.85, 1, 0.0207, -0.0015, 97, 17), (0.40, 1, 0.0300, -0.0021, 67, 12), (0.85, 2, 0.0425, -0.0069, None, 8), (0.40, 2, 0.0578, -0.0052, None, 6)):
    q = [x for x in A["Q1"] if x["friction_ps"] == f and x["noise_scale"] == sc][0]; w_ = q["width_std_u_minus_x"]; is_("Q1 %.2f ps scale %d width" % (f, sc), w_, w, 6e-5); is_("  shift", q["shift_mean_u_minus_x"], d, 6e-5); is_("  levels six widths apart", int(2 / (6 * w_)) + 1, lv)
    if k:
        is_("  range in widths", round(2 / w_), k)
E = [x for x in A["Q3"] + A["Q2"] if x["noise_scale"]]; is_("entries with noise", len(E), 46); is_("misses counted", sum(x["wrong"] if "wrong" in x else x["reads"] - x["right"] for x in E), 673); is_("misses expected", sum(x["wrong_expected_from_noise_free_read_and_spread"] for x in E), 666, 0.5)
tot = bad_ = 0
for n, k in (("ACC-85", 5376), ("ACC-40", 5376), ("SER-85", 4096), ("SER-40", 4096)):
    s = S[n]; d = sum(t["slots_read"] for t in s["tests"]); e = sum(t["wrong_level"] + sum(t["wrong"].values()) + t.get("wrong_updates", 0) + t.get("wrong_words", 0) + t.get("wrong_sum_bits", 0) + t.get("wrong_carries", 0) + t.get("reads_against_ideal_sequence", {}).get("wrong", 0) + t["rows_lost"] for t in s["tests"]); is_(n + " decisions, everything wrong, works", (d, e, s["works"]), (k, 0, True)); tot += d
is_("decisions in all", tot, 18944); is_("updates", sum(t["updates"] for n in ("ACC-85", "ACC-40") for t in S[n]["tests"]), 10752); is_("words", sum(t["words"] for n in ("SER-85", "SER-40") for t in S[n]["tests"]), 1024); is_("slot 0: decisions, wrong", (sum(t["update_of_slot_0"]["updates"] for n in ("ACC-85", "ACC-40") for t in S[n]["tests"]), sum(t["update_of_slot_0"]["wrong"] for n in ("ACC-85", "ACC-40") for t in S[n]["tests"])), (400, 0)); is_("96 slots in ns", 96 * 58.581193853837874 * 0.24735e-3, 1.39, 0.005)
is_("smallest F", tuple(round(S[n]["F_min"], 1) for n in ("ACC-85", "ACC-40", "SER-85", "SER-40")), (34.8, 23.2, 32.2, 21.1)); is_("lowest right", min((t["lowest_right"], n, t["noise_scale"], t["s_stage"]) for n in ("ACC-85", "ACC-40", "SER-85", "SER-40") for t in S[n]["tests"])[1:], ("SER-40", 2, 1)); is_("  its value", min(t["lowest_right"] for n in ("ACC-85", "ACC-40", "SER-85", "SER-40") for t in S[n]["tests"]), 0.66, 0.005)
is_("toggle decisions per scale and friction time", sum(t["slots_read"] for t in S["ACC-85"]["tests"] if t["kind"] == "toggle" and t["noise_scale"] == 2), 1536); low = []
for f in glob.glob(os.path.join(HERE, "rows", "c2_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    low += [(r["density_min"], r["noise_scale"], r["seed"]) for r in d["rows"] if r["noise_scale"]] if isinstance(d.get("rows"), list) else []
low.sort(); is_("lowest densities", tuple(round(x[0], 3) for x in low[:3]), (0.012, 0.064, 0.173)); is_("their seeds", tuple(x[2] for x in low[:2]), (7074000060, 7079100021)); is_("lowest at scale 1", min(x[0] for x in low if x[1] == 1), 0.381, 5e-4)
h = [r.split("|") for r in open(os.path.join(HERE, "logs", "c2_held_changing.md"), encoding="utf-8").read().splitlines()[2:]]; is_("held against changing: one arm, of M", max(float(r[5].split(",")[1]) for r in h), 0.0098, 1e-9); is_("  pair, of v_unit", max(float(r[6].split(",")[2]) for r in h), 0.0089, 1e-9)
c = [x for x in A["cases"]["cases"] if x["name"] == "pair"]; r = lambda a: max((x["v0_over_the_counted_slots"][1] - x["v0_over_the_counted_slots"][0]) / x["v_unit"] for x in c if x["arm_type"] == a); is_("v0 over the slots, A85", r("A85"), 0.0029, 6e-5); is_("  A85S", r("A85S"), 0.0042, 6e-5)
OUT.append("%d statements, %d do not agree" % (len(OUT), bad)); print(OUT[-1]); open(os.path.join(HERE, "logs", "c2_text_check.txt"), "w", encoding="utf-8").write("\n".join(OUT) + "\n"); raise SystemExit(1 if bad else 0)