# -*- coding: utf-8 -*-
"""Step 4 of the recount of the first code: the driver's result8_first.json against my blind recount (blind\\recount8_first.json).

Every leaf of the driver's file is either compared (counts must be equal; numbers: the difference is noted) or listed as not compared.
Output: compare8.json and a printed summary."""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
D = json.load(open(os.path.join(FIRST, "result8_first.json"), encoding="utf-8"))
M = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
W = json.load(open(os.path.join(HERE, "blind", "recount8_wrong_reads.json"), encoding="utf-8"))["wrong"]

nums, counts, notcmp = [], [], []          # (place, driver, recount)


def num(cat, place, a, b, scale=1.0):
    """a number: difference in its own unit (scale 1), noted under a category"""
    if a is None and b is None:
        nums.append((cat, place, None, None, 0.0))
    elif a is None or b is None:
        nums.append((cat, place, a, b, float("inf")))
    else:
        nums.append((cat, place, a, b, abs(a - b) * scale))


def cnt(cat, place, a, b):
    counts.append((cat, place, a, b, a == b))


def skip(place, why):
    notcmp.append((place, why))


ms = {s["name"]: s for s in M["sets"]}
for s in D["sets"]:
    n, m = s["name"], ms[s["name"]]
    seen = {"name", "friction_ps", "clock", "weights", "input", "size", "groups", "decoding_of_works", "unit", "read_end", "axis_from", "axis_frozen_at", "table_sha256", "table_frozen_at"}
    cnt("set data", n + " friction", s["friction_ps"], m["friction_ps"])
    cnt("set data", n + " clock", s["clock"], m["clock"])
    cnt("set data", n + " arm rows", s["arm_rows"], m["arm_rows"])
    cnt("set data", n + " rows lost", s["rows_lost"], m["rows_lost"])
    seen |= {"arm_rows", "rows_lost"}
    if n.startswith("A8"):
        r = [x for x in M["sets"] if x["name"] == "R-SG" + n[2:]][0]
        num("theta, degrees", n, s["theta_deg"], r["theta_deg"])
        num("step", n, s["step"], r["step"])
        num("speed, density", n + " speed", s["speed_with_noise"], m["speed_with_noise"])
        num("speed, density", n + " density", s["density_min_with_noise"], m["density_min_with_noise"])
        seen |= {"theta_deg", "step", "speed_with_noise", "density_min_with_noise", "per_K", "seconds_per_arm_row"}
        for e in s["per_K"]:
            f = [x for x in m["per_K"] if x["K"] == e["K"]][0]
            p = "%s K %d " % (n, e["K"])
            cnt("reads", p, e["reads"], f["reads"])
            for a, b, c in (("rms_e_noise_free", "rms_e_noise_free", "A8 error, steps"), ("rms_e_with_noise", "rms_e_with_noise", "A8 error, steps"), ("mean_e_noise_free", "mean_e_noise_free", "A8 error, steps"),
                            ("mean_e_with_noise", "mean_e_with_noise", "A8 error, steps"), ("largest_e_noise_free", "largest_abs_e_noise_free", "A8 error, steps"), ("largest_e_with_noise", "largest_abs_e_with_noise", "A8 error, steps"),
                            ("rms_of_the_sum", "rms_sum", "A8 rms of the sum"), ("ratio_dB_noise_free", "ratio_dB_noise_free", "A8 ratio without noise, dB"), ("ratio_dB_with_noise", "ratio_dB_with_noise", "A8 ratio with noise, dB")):
                num(c, p + a, e[a], f[b])
            for k in e:
                if k not in ("K", "reads", "rms_e_noise_free", "rms_e_with_noise", "mean_e_noise_free", "mean_e_with_noise", "largest_e_noise_free", "largest_e_with_noise", "rms_of_the_sum", "ratio_dB_noise_free", "ratio_dB_with_noise"):
                    skip(p + k, "no counterpart")
        for k in set(s) - seen:
            skip(n + " " + k, "no counterpart")
        continue
    num("theta, degrees", n, s["theta_deg"], m["theta_deg"])
    num("step", n, s["step"], m["step"])
    for X in s["a"]:
        for i in (0, 1):
            num("a_X", "%s a_%s %s" % (n, X, "re im".split()[i]), s["a"][X][i], m["a"][X][i])
    for L in "HL":
        for i in (0, 1):
            num("zeros, steps", "%s zero %s %d" % (n, L, i), s["zeros"][L][i], m["zeros"][L][i])
    if s["largest_y_at_g_0"] is not None or m.get("largest_y_at_g_0") is not None:
        num("largest output with no burst", n, s["largest_y_at_g_0"], m.get("largest_y_at_g_0"))
    num("seconds per arm row", n, s["seconds_per_arm_row"], m["seconds_per_arm_row"])
    num("speed, density", n + " speed noise-free", s["speed_noise_free"], m["speed_noise_free"])
    num("speed, density", n + " density noise-free", s["density_min_noise_free"], m["density_min_noise_free"])
    for w, g in s["groups"].items():
        cnt("groups", n + " " + w, g, m["groups"][w])
    seen |= {"theta_deg", "step", "a", "zeros", "largest_y_at_g_0", "seconds_per_arm_row", "speed_noise_free", "density_min_noise_free", "per_K"}
    if "g_1" in s:
        num("g_1, g_2", n + " g_1", s["g_1"], m["g_1"])
        num("g_1, g_2", n + " g_2", s["g_2"], m["g_2"])
        for e in s["without_table"]:
            f = [x for x in m["without_table"]["test_n1"] if x["K"] == e["K"]][0]
            cnt("reads", "%s K %d without table" % (n, e["K"]), e["reads"], f["reads"])
            cnt("wrong reads without the table", "%s K %d" % (n, e["K"]), e["wrong_noise_free"], f["wrong_parity_noise_free"] if "B2-SG" in n else f["wrong_plain_noise_free"])
            num("error without the table, thirds", "%s K %d largest" % (n, e["K"]), e["largest_error_thirds"], f["largest_error_thirds"])
            num("error without the table, thirds", "%s K %d rms" % (n, e["K"]), e["rms_error_thirds"], f["rms_error_thirds"])
        seen |= {"g_1", "g_2", "without_table"}
    par = s["decoding_of_works"] == "parity"
    for e in s["per_K"]:
        f = [x for x in m["per_K"] if x["K"] == e["K"]][0]
        p = "%s K %d " % (n, e["K"])
        es = {"K", "tests", "noise_free", "tuning_with_noise", "works", "tuning_reads", "spread", "F_plain", "F_parity", "spread_across", "mean_shift"}
        cnt("reads", p + "tuning", e["tuning_reads"] or 0, f["tuning_reads"])
        num("spread", p, e["spread"], f["spread"])
        num("F", p + "plain", e["F_plain"], f["F_plain"])
        if par or e.get("F_parity") is not None:
            num("F", p + "parity", e["F_parity"], f["F_parity"])
        if e.get("spread_across") is not None:
            num("spread across", p, e["spread_across"], f["spread_across"])
        if e.get("mean_shift") is not None:
            tn = f["noise_on_tuning_groups"]["mean_v_minus_c"] - f["noise_free"]["mean_v_minus_c"]
            num("mean shift by the noise", p, e["mean_shift"], tn)
        if f["spread"] is None:
            cnt("works", p + "(no tuning read of this K: driver null, recount by the test reads alone)", e["works"], None)
        else:
            cnt("works", p, e["works"], f["works"])
        if e.get("tuning_with_noise"):
            cnt("wrong plain", p + "tuning with noise", e["tuning_with_noise"]["wrong_plain"], f["noise_on_tuning_groups"]["wrong_plain"])
            if e["tuning_with_noise"].get("wrong_parity") is not None:
                cnt("wrong parity", p + "tuning with noise", e["tuning_with_noise"]["wrong_parity"], f["noise_on_tuning_groups"]["wrong_parity"])
        pairs = [(o, [x for x in f["tests"] if x["noise_scale"] == o["noise_scale"]][0], "scale %d" % o["noise_scale"]) for o in e["tests"]]
        cnt("reads", p + "number of test entries", len(e["tests"]), len(f["tests"]))
        if e.get("noise_free"):
            pairs.append((e["noise_free"], f["noise_free"], "noise-free"))
        for o, q, t in pairs:
            cnt("reads", p + t, o["reads"], q["reads"])
            if "groups" in o:
                cnt("groups", p + t, o["groups"], q["groups"])
            cnt("wrong plain", p + t, o["wrong_plain"], q["wrong_plain"])
            if o.get("wrong_parity") is not None or "wrong_parity" in q:
                cnt("wrong parity", p + t, o.get("wrong_parity"), q.get("wrong_parity"))
            for a, b, c in (("mean_v_minus_c", "mean_v_minus_c", "mean of v - c"), ("rms_v_minus_c", "rms_v_minus_c", "rms of v - c"), ("largest_abs_v_minus_c", "largest_abs_v_minus_c", "largest v - c"),
                            ("rms_across", "rms_w", "rms across"), ("lowest_right_plain", "lowest_right_plain", "lowest right"), ("lowest_right_parity", "lowest_right_parity", "lowest right"),
                            ("speed_with_noise", "speed_with_noise", "speed, density"), ("density_min_with_noise", "density_min_with_noise", "speed, density")):
                if o.get(a) is not None:
                    num(c, p + t + " " + a, o[a], q.get(b))
            if o.get("F_plain_from_rms"):
                num("F from the test reads", p + t + " plain", o["F_plain_from_rms"], 0.5 / q["rms_v_minus_c"])
                if o.get("F_parity_from_rms"):
                    num("F from the test reads", p + t + " parity", o["F_parity_from_rms"], 1.0 / q["rms_v_minus_c"])
            if "wrong_reads" in o:
                a = sorted((w["read"], w["slot"], w["count"], w["n"], bool(w["plain"]), bool(w["parity"])) for w in o["wrong_reads"])
                b = sorted((w["read"], w["slot"], w["c"], w["n"], w["plain"] != w["c"], (w["parity"] is not None and w["parity"] != w["c"])) for w in W
                           if w["set"] == n and w["K"] == e["K"] and w["noise_scale"] == o["noise_scale"])
                if not par:                                  # no parity decoding for bursts on or off: compare the places only
                    a, b = [x[:3] for x in a], [x[:3] for x in b]
                cnt("places of the wrong reads", p + t + ": %d" % len(a), a, b)
                for w in o["wrong_reads"]:
                    g = [x for x in W if x["set"] == n and x["K"] == e["K"] and x["noise_scale"] == o["noise_scale"] and x["read"] == w["read"] and x["slot"] == w["slot"]]
                    if g:
                        num("v of a wrong read", p + t + " read %d slot %d" % (w["read"], w["slot"]), w["v"], g[0]["v"])
            for k in o:
                if k not in ("reads", "groups", "noise_scale", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c", "rms_across", "lowest_right_plain", "lowest_right_parity",
                             "speed_with_noise", "density_min_with_noise", "F_plain_from_rms", "F_parity_from_rms", "wrong_reads"):
                    if k == "lost_reads":
                        cnt("lost reads", p + t, o[k], 0)
                    else:
                        skip(p + t + " " + k, "no counterpart")
        for k in set(e) - es:
            skip(p + k, "no counterpart")
    for k in set(s) - seen:
        skip(n + " " + k, "no counterpart")

for t, u in zip(D["T0"], M["T0"]):
    n = "T0 %.2f " % t["friction_ps"]
    num("T0 theta, degrees", n, t["theta_deg"], u["theta_deg"])
    num("T0 step", n, t["step"], u["step"])
    for X in t["a"]:
        for i in (0, 1):
            num("T0 a_X", n + X, t["a"][X][i], u["a"][X][i])
    for L in "HL":
        num("T0 mirror, steps", n + L, t["mirror"][L], u["mirror"][L])
        for i in (0, 1):
            num("T0 zeros, steps", n + L, t["zeros"][L][i], u["zeros"][L][i])
    for f in ("on_off", "sign"):
        for k in ("largest_along", "largest_across"):
            num("T0 histories, steps", n + f + " " + k, t["histories"][f][k], u["histories"][f][k])
        cnt("T0 rows", n + "histories " + f, t["histories"][f]["rows"], u["histories"][f]["rows"])
    for f in ("g_plus", "g_minus"):
        for k in ("largest_along", "largest_across"):
            num("T0 weight change, steps", n + f + " " + k, t["weight_change"][f][k], u["weight_change"][f][k])
        cnt("T0 rows", n + "weight changes " + f, t["weight_change"][f]["changes"], u["weight_change"][f]["pairs_of_cell_states"])
    c, d = t["clock_sizes"], u["clock_sizes"]
    for i in range(21):
        cnt("T0 sizes g", n + str(i), round(c["g"][i], 6), d["g"][i])
        num("T0 u(g)", n + "g %.2f" % d["g"][i], c["u"][i], d["u"][i])
        num("T0 w(g)", n + "g %.2f" % d["g"][i], c["w"][i], d["w"][i])
    r1 = [x for x in d["changing_rows"] if x["row"] == "1"][0]
    num("T0 changing sizes, steps", n + "row 1 along", c["changing_largest_along"], r1["largest_along"])
    num("T0 changing sizes, steps", n + "row 1 across", c["changing_largest_across"], r1["largest_across"])
    num("T0 changing sizes, steps", n + "row 1 'largest difference' (the larger of the two)", c["changing_largest_difference"], max(r1["largest_along"], r1["largest_across"]))
    num("T0 changing sizes, steps", n + "4 rows along", c["changing_over_4_rows"]["largest_along"], d["changing_largest_difference"])
    num("T0 changing sizes, steps", n + "4 rows across", c["changing_over_4_rows"]["largest_across"], d["changing_largest_difference_across"])
    skip(n + "changing_over_4_rows rms_along", "not in the recount")
    for a, b in zip(t["inner_only"], u["inner_only"]):
        q = n + "inner only, outer %.1f " % a["outer_level"]
        num("T0 inner only, fraction", q, a["step_fraction"], b["step_fraction"])
        num("T0 inner only, degrees", q, a["angle_deg"], b["angle_deg"])
        for L in "HL":
            for i in (0, 1):
                num("T0 inner only, zeros", q + L, a["zeros"][L][i], b["zeros"][L][i])
        skip(q + "sizes, speed, density_min", "not in the blind recount; see compare8b")
    num("T0 speed, density", n + "speed", t["speed"], u["speed"])
    num("T0 speed, density", n + "density", t["density_min"], u["density_min"])
    cnt("T0 rows", n + "arm rows", t["arm_rows"], u["arm_rows"])
    cnt("T0 rows", n + "lost", t["rows_lost"], u["rows_lost"])
    skip(n + "other_read_ends", "not in the blind recount; see compare8b")
    skip(n + "minus_g_against_the_other_kind", "not in the blind recount; see compare8b")

key = lambda x: (x["friction_ps"], x["kind"], x["level_set"], round(x["eps"], 4), x["g"])
mt = {key(x): x for x in M["U"]["table"]}
for x in D["U"]["table"]:
    y = mt.pop(key(x))
    for i in (0, 1):
        num("U table y", str(key(x)), x["y"][i], y["y"][i])
    num("U table speed, density", str(key(x)), x["speed"], y["speed"])
    num("U table speed, density", str(key(x)), x["density_min"], y["density_min"])
    cnt("U table lost", str(key(x)), x["lost"], y["lost"])
cnt("U rows of the table left over", "", len(mt), 0)
key = lambda x: (x["friction_ps"], round(x["eps_P"], 4), round(x["eps_N"], 4), x["trit"], x["g"])
mt = {key(x): x for x in M["U"]["cells"]}
for x in D["U"]["cells"]:
    y = mt.pop(key(x))
    num("U cells, v, steps", str(key(x)), x["v"], y["v"])
    num("U cells, w, steps", str(key(x)), x["w"], y["w"])
cnt("U cells left over", "", len(mt), 0)
key = lambda x: (x["friction_ps"], round(x["eps_P"], 4), x["zero"])
mt = {key(x): x for x in M["U"]["trim"]}
for x in D["U"]["trim"]:
    y = mt[key(x)]
    cnt("U trim: a zero in the range", str(key(x)), x["d"] is None, y["d"] is None)
    if x["d"] is not None and y["d"] is not None:
        num("U trim d", str(key(x)), x["d"], y["d"])
        for a in ("v_left", "w_left", "v_plus_cell", "v_minus_cell", "w_plus_cell", "w_minus_cell"):
            num("U trim v and w, steps", str(key(x)) + " " + a, x[a], y[a])
        num("U trim speed, density", str(key(x)), x["speed"], y["speed"])
        num("U trim speed, density", str(key(x)), x["density_min"], y["density_min"])
    for a in ("v_untrimmed", "w_untrimmed"):
        num("U trim v and w, steps", str(key(x)) + " " + a, x[a], y[a])
    for k in x:
        if k not in ("friction_ps", "eps_P", "zero", "d", "v_untrimmed", "w_untrimmed", "v_left", "w_left", "speed", "density_min", "v_plus_cell", "v_minus_cell", "w_plus_cell", "w_minus_cell"):
            skip("U trim %s %s" % (key(x), k), "value %s" % (json.dumps(x[k])))
mc = {s["name"]: s for s in M["U"]["counted"]}
for s in D["U"]["counted"]:
    n, m = s["name"], mc[s["name"]]
    cnt("set data", n + " arm rows", s["arm_rows"], m["arm_rows"])
    cnt("set data", n + " rows lost", s["rows_lost"], m["rows_lost"])
    cnt("U length errors drawn", n, s["eps_of_the_arms"], m["eps_drawn"])
    r = ms["R-SG" + n[1:]]
    num("theta, degrees", n, s["theta_deg"], r["theta_deg"])
    num("step", n, s["step"], r["step"])
    num("U rms of the length errors", n, s["eps_rms"], math.sqrt(m["eps_std"] ** 2 + m["eps_mean"] ** 2))
    for e in s["per_K"]:
        f = [x for x in m["per_K"] if x["K"] == e["K"]][0]
        p = "%s K %d " % (n, e["K"])
        for o, q, t in ((e["tests"][0], f["tests"][0], "with noise"), (e["noise_free"], f["noise_free"], "from the table")):
            cnt("reads", p + t, o["reads"], q["reads"])
            cnt("wrong plain", p + t, o["wrong_plain"], q["wrong_plain"])
            cnt("wrong parity", p + t, o["wrong_parity"], q["wrong_parity"])
            for a, c in (("mean_v_minus_c", "mean of v - c"), ("rms_v_minus_c", "rms of v - c"), ("largest_abs_v_minus_c", "largest v - c"), ("lowest_right_plain", "lowest right"), ("lowest_right_parity", "lowest right")):
                num(c, p + t + " " + a, o[a], q[a])
        num("speed, density", p + "speed", e["tests"][0]["speed_with_noise"], f["tests"][0]["speed_with_noise"])
        num("speed, density", p + "density", e["tests"][0]["density_min_with_noise"], f["tests"][0]["density_min_with_noise"])
        num("U spread of the noise", p, e["spread_of_the_noise"], f["tests"][0]["rms_v_minus_v_of_the_table"])
        cnt("works", p, e["works"], f["works"])
        for k in set(e) - {"K", "tests", "noise_free", "spread_of_the_noise", "works"}:
            skip(p + k, "no counterpart")
    skip(n + " from_the_table_with_random_draws", "a further calculation of the driver, not a count of stored rows; see compare8b")
for fr, t in D["tables"]["clock_sizes"]["tables"].items():
    u = [x for x in M["T0"] if x["friction_ps"] == float(fr)][0]["clock_sizes"]
    for k in t:
        if k in ("u", "w"):
            for i in range(21):
                num("T0 %s(g)" % k, "table %s g %.2f" % (fr, u["g"][i]), t[k][i], u[k][i])
        elif k in ("g_1", "g_2"):
            num("g_1, g_2", "table %s %s" % (fr, k), t[k], u[k])
        elif k == "g":
            for i in range(21):
                cnt("T0 sizes g", "table %s %d" % (fr, i), round(t["g"][i], 6), u["g"][i])
        else:
            skip("table %s %s" % (fr, k), "value %s" % json.dumps(t[k])[:200])

out = {"what": "driver's result8_first.json against the blind recount", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "driver_time": D["time"], "counts": {}, "numbers": {}, "differences": [], "not_compared": [list(x) for x in notcmp]}
print("driver's file of %s" % D["time"])
print("\nCOUNTS AND FACTS (must be equal)")
for c in sorted(set(x[0] for x in counts)):
    L = [x for x in counts if x[0] == c]
    bad = [x for x in L if not x[4]]
    out["counts"][c] = {"compared": len(L), "different": len(bad)}
    print("  %-40s %4d compared, %d different" % (c, len(L), len(bad)))
    for x in bad:
        out["differences"].append({"category": c, "place": x[1], "driver": x[2], "recount": x[3]})
        print("       DIFFERENT %s: driver %s, recount %s" % x[1:4])
print("\nNUMBERS (largest difference)")
for c in sorted(set(x[0] for x in nums)):
    L = [x for x in nums if x[0] == c]
    w = max(L, key=lambda x: x[4])
    out["numbers"][c] = {"compared": len(L), "largest_difference": w[4] if math.isfinite(w[4]) else None, "where": w[1], "driver": w[2], "recount": w[3]}
    print("  %-34s %4d compared, largest difference %.2e at %s (driver %s, recount %s)" % (c, len(L), w[4], w[1], w[2], w[3]))
print("\nNOT COMPARED: %d entries" % len(notcmp))
for x in notcmp:
    if "-v" in sys.argv:
        print("   %s: %s" % x)
print("\ntotal: %d counts and facts, %d different; %d numbers" % (len(counts), sum(not x[4] for x in counts), len(nums)))
json.dump(out, open(os.path.join(HERE, "compare8.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
