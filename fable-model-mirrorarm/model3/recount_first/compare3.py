# -*- coding: utf-8 -*-
"""compare3.py - step 3: every number of the driver's result file (c2_result3_first.json, which holds part 1 too) against mine.
Shared numbers come from recount3_first.json (frozen before the driver's file was opened). For numbers that only the driver
gives I calculate my own value here from the rows with reader3.py. At the end: which leaves of the driver's file were compared,
which are words or constants, and which were not compared."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
ROUND2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "first", "rows")
D = json.load(open(os.path.join(FIRST, "c2_result3_first.json"), encoding="utf-8"))
D1 = json.load(open(os.path.join(FIRST, "result3_first.json"), encoding="utf-8"))
M = json.load(open(os.path.join(HERE, "recount3_first.json"), encoding="utf-8"))
seen = set()                                                      # paths of the driver's leaves that were compared
big = {}                                                          # largest difference per kind of number
count = dict(exact=0, exact_bad=0, floats=0, floats_bad=0)
notes = []
TOL = 1e-9


def cmp(path, theirs, mine, kind=None, tol=TOL):
    """compares a leaf or a list of leaves of the driver's file at `path` with my value"""
    kind = kind or path.split("/")[-1]
    if isinstance(theirs, dict):
        for k in theirs:
            cmp(path + "/" + str(k), theirs[k], mine[k] if isinstance(mine, dict) and k in mine else "(missing)", kind, tol)
        return
    if isinstance(theirs, list):
        if not isinstance(mine, (list, tuple, np.ndarray)) or len(mine) != len(theirs):
            seen.add(path)
            count["exact"] += 1
            count["exact_bad"] += 1
            print("DIFFERS", path, "lengths or kind:", str(theirs)[:200], str(mine)[:200])
            return
        if not theirs:
            seen.add(path)
            count["exact"] += 1
        for i, (a, b) in enumerate(zip(theirs, mine)):
            cmp("%s/%d" % (path, i), a, b, kind, tol)
        return
    seen.add(path)
    if isinstance(theirs, float) and isinstance(mine, (float, int, np.floating)) and not isinstance(mine, bool):
        count["floats"] += 1
        d = abs(float(theirs) - float(mine))
        if d > big.get(kind, (-1, ""))[0]:
            big[kind] = (d, path)
        if d > tol * max(1.0, abs(theirs)):
            count["floats_bad"] += 1
            print("DIFFERS", path, "driver", theirs, "mine", mine)
    else:
        count["exact"] += 1
        if theirs != (mine.item() if isinstance(mine, np.generic) else mine):
            count["exact_bad"] += 1
            print("DIFFERS", path, "driver", theirs, "mine", mine)


# ---------------------------------------------------------------------------------- part 1 in both files of the driver
same = [s for s in D["sets"] if s["name"] not in ("ACC-85", "ACC-40", "SER-85", "SER-40")] == D1["sets"]
print("part 1 is the same in result3_first.json and c2_result3_first.json:", same)
print("the 'part_1' entry names the hash of result3_first.json:", D["part_1"]["sha256"] == R.sha(os.path.join(FIRST, "result3_first.json")))

mine = {}
for s in M["sets"]:
    n = s["name"]
    mine["C0, A85-G-85 at 0.185" if n == "C0 A85-G-85" else "C0, A40-G-40 at 0.255" if n == "C0 A40-G-40" else n] = s


# -------------------------------------------------------------------------------------------------- raw arrays again
def tuning_arrays(rows, n, clock):
    nf = R.groups(rows, rows.find(noise_scale=0, clock=clock), n)
    no = R.groups(rows, rows.find(noise_scale=1, clock=clock), n)
    return nf, no


def sizes(rows, nf, end=R.MAIN):
    """sizes of the two bits, angle between them, wave for unequal bits: from the counted slots of the noise-free arm rows"""
    z0, z1 = [], []
    for g in nf:
        for k in g:
            for s in range(1, rows.slots):
                (z1 if rows.desc[k]["levels"][s] == 1 else z0).append(rows.y[k, end, s])
    z0, z1 = np.array(z0), np.array(z1)
    m0, m1 = z0.mean(), z1.mean()
    return dict(size0=float(abs(m0)), size1=float(abs(m1)), angle_deg=float(np.degrees(np.angle(m1 / m0))), wave_unequal=float(abs(m1 - m0)),
                slots_bit0=len(z0), slots_bit1=len(z1), size0_mean_of_sizes=float(np.abs(z0).mean()), size1_mean_of_sizes=float(np.abs(z1).mean()))


def common_set(p, d, m, rows, nf, no, n, cal):
    """leaves that every SET has"""
    for k in ("arm", "friction_ps", "clock", "law", "kappa", "read_end", "theta_deg", "thresholds", "margins", "occurred_levels_inside_bounds", "spread", "F", "F_min",
              "speed_noise_free", "density_min_noise_free", "works"):
        cmp(p + k, d[k], m[k])
    cmp(p + "arms", d["arms"], m["arms"])
    if "smallest_margin" in d:
        cmp(p + "smallest_margin", d["smallest_margin"], min(m["margins"]))
    sz = sizes(rows, nf)
    for k in d["single_arm"]:
        cmp(p + "single_arm/" + k, d["single_arm"][k], sz[k] if k.startswith("slots") else m["single_arm"][k])
    cmp(p + "level_bounds", d["level_bounds"], m["level_bounds"])
    cmp(p + "levels_noise_free", d["levels_noise_free"], m["levels_noise_free"])
    cmp(p + "rule_1_1", d["rule_1_1"], m["rule_1_1"]) if d["rule_1_1"] else cmp(p + "rule_1_1", d["rule_1_1"], m["rule_1_1"])
    w = dict(m["noise_free_tuning"]["wrong"], level=m["noise_free_tuning"]["wrong_level"])
    cmp(p + "wrong_noise_free", d["wrong_noise_free"], w)
    w = dict(m["tuning_with_noise"]["wrong"], level=m["tuning_with_noise"]["wrong_level"])
    cmp(p + "wrong_tuning", d["wrong_tuning"], w)
    if "slots_noise_free" in d:
        cmp(p + "slots_noise_free", d["slots_noise_free"], m["noise_free_tuning"]["slots"])
    cmp(p + "slots_tuning", d["slots_tuning"], m["tuning_with_noise"]["slots_read"])
    cmp(p + "rows_lost_tuning", d["rows_lost_tuning"], sum(rows.lost[k] for g in nf + no for k in g))
    for i, o in enumerate(d["other_read_ends"]):
        for k in o:
            cmp(p + "other_read_ends/%d/%s" % (i, k), o[k], m["other_read_ends"][i][k])
    for k in ("size0", "size1", "angle_deg", "wave_unequal"):
        if k in d:
            cmp(p + k, d[k], sz[k])
    xn = R.extremes(rows, [k for g in no for k in g])
    for k, v in (("speed_with_noise", xn["speed"]), ("density_min_with_noise", xn["density"])):
        if k in d:
            cmp(p + k, d[k], v)
    if "inside_the_limits_of_plan_2" in d:
        cmp(p + "inside_the_limits_of_plan_2", d["inside_the_limits_of_plan_2"], bool(m["speed_noise_free"] <= 0.36 and m["density_min_noise_free"] >= 0.45))
    for k, v in (("noise_sigma_nm", 15.0), ("W_um", 0.686), ("cells", rows.job["cells"])):
        if k in d:
            cmp(p + k, d[k], v)


def test_common(p, dt, mt):
    for k in ("noise_scale", "s_stage", "groups", "slots_planned", "slots_read", "rows_lost", "slots_lost", "wrong_level", "wrong", "lowest_right", "speed_with_noise",
              "density_min_with_noise"):
        cmp(p + k, dt[k], mt[k])
    if dt.get("spread") is not None and mt.get("spread") is not None:
        cmp(p + "spread", dt["spread"], mt["spread"])
        cmp(p + "F", dt["F"], mt["F"])
        if "F_min" in dt:
            cmp(p + "F_min", dt["F_min"], mt["F_min"])
        if "mean_shift" in dt:
            cmp(p + "mean_shift", dt["mean_shift"], mt["mean_shift"])


def frozen(rows, nf, no, n):
    return [R.freeze(rows, nf, no, n, j) for j in range(3)]


# ----------------------------------------------------------------------------------------------------- the sets again
for si, d in enumerate(D["sets"]):
    name, m = d["name"], mine[d["name"]]
    p = "sets/%s/" % name
    n = len(d["arms"])
    if name.startswith("C0"):
        stored = d["rows_of"]
        rows = R.Rows(os.path.join(ROUND2, "tune_%s.json" % stored), key="Z")
        for r in rows.desc:
            r["group"], r["arm_number"], r["W_over_W0"], r["levels"] = r["pair"], "AB".index(r["arm"]), 1.0, [float(b) for b in r["bits"]]
        nf, no = tuning_arrays(rows, 2, d["clock"])
        common_set(p, d, m, rows, nf, no, n, None)
        for t, mt in zip(d["tests"], m["tests"]):
            q = p + "tests/n%s/" % t["noise_scale"]
            test_common(q, t, mt)
            for label, own in (("as_stored_in_round_2", "at round 2's own read end"), ("at_42_864", "at 42.864")):
                for k in t["part_VI_read"][label]:
                    cmp(q + "part_VI_read/%s/%s" % (label, k), t["part_VI_read"][label][k], mt["part_VI_read"][own][k])
        r2 = json.load(open(os.path.join(ROUND2, "..", "result_first.json"), encoding="utf-8"))
        for label in d["part_VI_read"]:
            e = d["part_VI_read"][label]
            end = "%.3f" % (e.get("read_end") or 42.864)
            own = dict(m["part_VI_read_tuning"][end], read_end=float(end), slots=128)
            for k in e:
                cmp(p + "part_VI_read/%s/%s" % (label, k), e[k], own[k])
        continue
    loop = name[:3] in ("ACC", "SER")
    folder, pre = (os.path.join(FIRST, "c2_rows"), "c2_tune_") if loop else (os.path.join(FIRST, "rows"), "tune_")
    rows = R.Rows(os.path.join(folder, pre + name + ".json"))
    nf, no = tuning_arrays(rows, n, d["clock"])
    common_set(p, d, m, rows, nf, no, n, None)
    cals = frozen(rows, nf, no, n)
    cal = cals[R.MAIN]
    if "clocks" in d:
        cmp(p + "nominal_clock", d["nominal_clock"], m["nominal_clock"])
        for i, (c, mc) in enumerate(zip(d["clocks"], m["clocks"])):
            q = p + "clocks/%s/" % c["clock"]
            a, b = tuning_arrays(rows, n, c["clock"])
            kc = frozen(rows, a, b, n)
            for k in ("clock", "read_end", "theta_deg", "thresholds", "margins", "occurred_levels_inside_bounds", "rule_1_1", "spread", "F_min", "levels_noise_free", "speed_noise_free",
                      "density_min_noise_free", "speed_with_noise", "density_min_with_noise", "slots_tuning", "rows_lost_tuning"):
                cmp(q + k, c[k], mc[k])
            cmp(q + "smallest_margin", c["smallest_margin"], min(mc["margins"]))
            sz = sizes(rows, a)
            for k in c["single_arm"]:
                cmp(q + "single_arm/" + k, c["single_arm"][k], sz[k] if k.startswith("slots") else kc[1]["single_arm"][k])
            cmp(q + "level_bounds", c["level_bounds"], [dict(level=j, L=kc[1]["L"][j], U=kc[1]["U"][j]) for j in range(n + 1)])
            cmp(q + "mean_shift", c["mean_shift"], kc[1]["tuning_with_noise"]["mean_shift"])
            # margin and F by output: OR stands at the first threshold, CARRY at the second, SUM needs both
            mm = {"OR": mc["margins"][0], "CARRY": mc["margins"][1], "SUM": min(mc["margins"])}
            cmp(q + "margin", c["margin"], mm)
            cmp(q + "F", c["F"], {k: v / mc["spread"] for k, v in mm.items()})
            cmp(q + "F_of_the_thresholds", c["F_of_the_thresholds"], mc["F"])
            cmp(q + "wrong_noise_free", c["wrong_noise_free"], dict(mc["wrong_noise_free"], level=kc[1]["noise_free_wrong"]["wrong_level"]))
            cmp(q + "wrong_tuning", c["wrong_tuning"], dict(mc["wrong_tuning"], level=mc["wrong_level_tuning"]))
            cmp(q + "slots_noise_free", c["slots_noise_free"], kc[1]["noise_free_wrong"]["slots"])
            cmp(q + "lost_rows", c["lost_rows"], [])
            for k in ("size0", "size1", "angle_deg", "wave_unequal"):
                cmp(q + k, c[k], sz[k])
            for j, o in enumerate(c["other_read_ends"]):
                for k in o:
                    cmp(q + "other_read_ends/%d/%s" % (j, k), o[k], mc["other_read_ends"][j][k])
            ok = bool(mc["speed_noise_free"] <= 0.36 and mc["density_min_noise_free"] >= 0.45)
            cmp(q + "inside_the_limits_of_plan_2", c["inside_the_limits_of_plan_2"], ok)
            cmp(q + "admissible", c["admissible"], ok and mc["rows_lost_tuning"] == 0 and not any(mc["wrong_noise_free"].values()))
    if not loop:
        files = {"random": "random%d_%s.json", "program_mode_1": "mode1_%d_%s.json", "program_mode_2": "mode2_%d_%s.json"}
        for t in d["tests"]:
            mt = [x for x in m["tests"] if x["kind"] == t["kind"] and x["noise_scale"] == t["noise_scale"]][0]
            q = p + "tests/%s_n%d/" % (t["kind"], t["noise_scale"])
            test_common(q, t, mt)
            cmp(q + "kind", t["kind"], mt["kind"])
            rw = R.Rows(os.path.join(FIRST, "rows", files[t["kind"]] % (t["noise_scale"], name)))
            noisy, quiet = R.groups(rw, rw.find(noise_scale=t["noise_scale"]), n), R.groups(rw, rw.find(noise_scale=0), n)
            lev = R.level_of(rw, noisy)[:, 1:]
            cmp(q + "slots_per_level", t["slots_per_level"], [int((lev == j).sum()) for j in range(n + 1)])
            cmp(q + "lost_rows", t["lost_rows"], [])
            cmp(q + "wrong_slots", t["wrong_slots"], [])
            v0 = R.project(R.ladder(rw, quiet, R.MAIN)[0], cal["theta_deg"])[:, 1:]
            out = max(0.0, max(max(cal["L"][j] - v0[lev == j].min(), v0[lev == j].max() - cal["U"][j]) for j in range(n + 1) if (lev == j).any()))
            x = R.extremes(rw, [k for g in quiet for k in g])
            tw = t["twins_without_noise"]
            cmp(q + "twins_without_noise/wrong_level", tw["wrong_level"], mt["twins_without_noise"]["wrong_level"])
            cmp(q + "twins_without_noise/wrong", tw["wrong"], mt["twins_without_noise"]["wrong"])
            cmp(q + "twins_without_noise/speed", tw["speed"], x["speed"])
            cmp(q + "twins_without_noise/density_min", tw["density_min"], x["density"])
            cmp(q + "twins_without_noise/largest_distance_outside_the_bounds", tw["largest_distance_outside_the_bounds"], out)
            cmp(q + "twins_without_noise/inside_the_bounds_of_the_tuning_rows", tw["inside_the_bounds_of_the_tuning_rows"], bool(out < 1e-12))
            for i, (o, j) in enumerate(zip(t["other_read_ends"], (0, 2))):
                Z, ok = R.ladder(rw, noisy, j)
                Z0, _ = R.ladder(rw, quiet, j)
                r = R.batch(R.project(Z, cals[j]["theta_deg"])[:, 1:], R.project(Z0, cals[j]["theta_deg"])[:, 1:], lev, ok[:, 1:], cals[j], n)
                for k in o:
                    cmp(q + "other_read_ends/%d/%s" % (i, k), o[k], R.ENDS[j] if k == "read_end" else r[k])
            for k in ("wrong_AND", "wrong_OR", "slots_AND", "slots_OR", "first_slots_after_a_change"):
                if k in t:
                    cmp(q + k, t[k], mt[k])
            if "inputs_times_program" in t:
                own = {}
                for g in noisy:
                    b = [R.bits_of(rw, k) for k in g]
                    for s in range(1, 17):
                        key = "a%d b%d p%d" % (b[0][s], b[1][s], b[2][s])
                        own[key] = own.get(key, 0) + 1
                cmp(q + "inputs_times_program", t["inputs_times_program"], own)
        continue
    # ---------------------------------------------------------------------------------------------------- loops
    cmp(p + "loop", d["loop"], m["loop"])
    for t in d["tests"]:
        mt = [x for x in m["tests"] if (x["kind"], x["noise_scale"], x["s_stage"]) == (t["kind"], t["noise_scale"], t["s_stage"])][0]
        q = p + "tests/%s_n%d_s%d/" % (t["kind"], t["noise_scale"], t["s_stage"])
        cmp(q + "kind", t["kind"], mt["kind"])
        test_common(q, t, mt)
        rw = R.Rows(os.path.join(folder, ("c2_loop96_%s.json" if t["kind"] == "hold_96" else "c2_loop_%s.json") % name))
        tw = R.Rows(os.path.join(folder, ("c2_twin96_%s.json" if t["kind"] == "hold_96" else "c2_twin_%s.json") % name))
        idx = [i for i, g in enumerate(rw.groups_info) if (g["kind"], g["noise_scale"], g["s_stage"]) == (t["kind"], t["noise_scale"], t["s_stage"])]
        grp = [tuple(range(n * i, n * i + n)) for i in idx]
        lev = R.level_of(rw, grp)[:, 1:]
        cmp(q + "slots_per_level", t["slots_per_level"], [int((lev == j).sum()) for j in range(n + 1)])
        cmp(q + "decisions_as_stored", t["decisions_as_stored"], mt["check_decoded_level_differences"] == 0)
        cmp(q + "levels_written_as_decided", t["levels_written_as_decided"], mt["check_register_levels_that_are_not_the_decision"] == 0)
        cmp(q + "largest_difference_of_v_stored_and_v_from_y", t["largest_difference_of_v_stored_and_v_from_y"], mt["check_v_of_the_stage_max_difference"])
        num = np.array([rw.groups_info[i]["stage_number"] for i in idx], float)
        by = {tuple(r["levels"]): k for k, r in enumerate(tw.desc)}
        v = R.project(R.ladder(rw, grp, R.MAIN)[0], cal["theta_deg"])
        v0 = np.array([sum(R.project(tw.y[by[tuple(rw.desc[k]["levels"])], R.MAIN], cal["theta_deg"]) for k in g) for g in grp])
        full = float(np.sqrt(np.mean((v + num - v0)[:, 1:] ** 2)))
        if t["stage_number_rms"] is not None:
            cmp(q + "stage_number_rms", t["stage_number_rms"], float(np.sqrt(np.mean(num[:, 1:] ** 2))))
        if t["noise_scale"]:
            cmp(q + "spread_with_the_stage", t["spread_with_the_stage"], full)
            cmp(q + "F_min_with_the_stage", t["F_min_with_the_stage"], min(cal["margins"]) / full)
        else:
            for k in ("spread", "F", "F_min", "spread_with_the_stage", "F_min_with_the_stage", "mean_shift"):
                if k in t:
                    notes.append("%s%s without noise: driver writes %s" % (q, k, t[k]))
                    seen.add(q + k)
        if n == 2:
            cmp(q + "updates", t["updates"], mt["updates"])
            cmp(q + "wrong_updates", t["wrong_updates"], mt["wrong_updates"])
            # written from counted slots: the decisions of slots 1 ... S-2 (the last slot has no next one); first write: the decision of slot 0
            S = rw.slots
            dec = R.decode(v + num, cal["thresholds"])
            a = np.array([[R.bits_of(rw, k) for k in g] for g in grp])
            bad = (dec == 1).astype(int) != (a[:, 0] ^ a[:, 1])
            cmp(q + "updates_written_from_counted_slots", t["updates_written_from_counted_slots"], len(grp) * (S - 2))
            cmp(q + "wrong_updates_written_from_counted_slots", t["wrong_updates_written_from_counted_slots"], int(bad[:, 1:-1].sum()))
            cmp(q + "first_writes", t["first_writes"], len(grp))
            cmp(q + "wrong_first_writes", t["wrong_first_writes"], int(bad[:, 0].sum()))
            cmp(q + "reads_against_ideal_sequence", t["reads_against_ideal_sequence"], mt["reads_against_ideal_sequence"])
            cmp(q + "register_against_ideal_sequence", t["register_against_ideal_sequence"], mt["register_against_ideal_sequence"])
            cmp(q + "rows_with_an_error", t["rows_with_an_error"], mt["rows_with_an_error"])
            cmp(q + "rows_starting_with_a_1", t["rows_starting_with_a_1"], mt["rows_starting_with_a_1"])
            cmp(q + "wrong_update_slots", t["wrong_update_slots"], [])
        else:
            for a, b in (("sum_bits", "sum_bits"), ("wrong_sum_bits", "wrong_sum_bits"), ("carries_decided", "carries_decided"), ("carries_written", "carries_written"),
                         ("wrong_carries_written", "wrong_carries_written"), ("words", "words"), ("wrong_words", "wrong_words"),
                         ("wrong_sum_bits_against_the_held_bits", "wrong_sum_bits_against_the_levels_held"), ("wrong_carries_against_the_held_bits", "wrong_carries")):
                cmp(q + a, t[a], mt[b])
            cmp(q + "wrong_carries", t["wrong_carries"], mt["wrong_carries_against_the_true_addition"])
            last = ones = 0
            for i in idx:
                for A, B in rw.groups_info[i]["words"]:
                    va, vb = sum(x << j for j, x in enumerate(A)), sum(x << j for j, x in enumerate(B))
                    last += (va + vb) >> 8
                    c = 0
                    for j in range(8):
                        c = int(A[j] + B[j] + c >= 2)
                        ones += c
            cmp(q + "sums_with_a_last_carry", t["sums_with_a_last_carry"], last)
            cmp(q + "carries_that_are_1", t["carries_that_are_1"], ones)
    own = {str(s): all(t["rows_lost"] == 0 and t["wrong_level"] == 0 and not any(t["wrong"].values()) for t in m["tests"] if t["noise_scale"] == 1 and t["s_stage"] == s) for s in (0, 1)}
    cmp(p + "works_with_s_stage", d["works_with_s_stage"], own)

# --------------------------------------------------------------------------------------------------- analogue unit
A, B = D["analogue"], M["analogue"]
held = {a: json.load(open(os.path.join(FIRST, f), encoding="utf-8"))["rows"] for a, f in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
norm = lambda x: x % 360.0
for t in A["tables"]:
    p = "analogue/tables/%s_%s_%s/" % (t["geometry"], t["friction_ps"], t["W_over_W0"])
    o = [x for x in B["tables"] if (x["arm_kind"], x["friction_ps"], x["W_over_W0"]) == (t["geometry"], t["friction_ps"], t["W_over_W0"])][0]
    for k in ("arm", "W_over_W0", "friction_ps", "clock", "P0", "P1", "M", "lambda", "u"):
        cmp(p + k, t[k], o[k])
    cmp(p + "theta_deg", norm(t["theta_deg"]), o["theta_deg"])
    cmp(p + "g_c", t["g_c"], 0.5279 / t["W_over_W0"], tol=1e-4)
    T = R.make_table(held[t["geometry"]], t["friction_ps"], t["W_over_W0"])
    cmp(p + "across", t["across"], ((T["y"] - 0.5 * (T["P0"] + T["P1"])) * np.exp(-1j * T["theta"])).imag / T["M"])
    hr = [r for r in held[t["geometry"]] if (r["friction_ps"], r["W_over_W0"]) == (t["friction_ps"], t["W_over_W0"])]
    cmp(p + "speed", t["speed"], max(r["umax"] for r in hr))
    cmp(p + "density_min", t["density_min"], min(r["hmin"] for r in hr))
    cmp(p + "sha256", t["sha256"], R.sha(os.path.join(FIRST, t["file"])))
    cmp(p + "frozen_at", t["frozen_at"], o["frozen_at"])
zero = {}
for r in json.load(open(os.path.join(FIRST, "c2_held_x.json"), encoding="utf-8"))["rows"]:
    if r["x"] in (None, 0.0):
        zero[r["arm"], r["friction_ps"], r["W_over_W0"], "uncorrected" if r["x"] is None else "corrected"] = complex(*r["y"])
for c in A["cases"]:
    p = "analogue/cases/%s_%s_%s_%s/" % (c["arm"], c["friction_ps"], c["w"], c["variant"])
    WA, WB = c["widths"]
    tA, tB = R.make_table(held[c["arm"]], c["friction_ps"], WA), R.make_table(held[c["arm"]], c["friction_ps"], WB)
    U = R.unit(c["w"], tA, tB)
    e = np.exp(-1j * U["theta"])
    v0 = float(((WA * zero[c["arm"], c["friction_ps"], WA, c["variant"]] + WB * zero[c["arm"], c["friction_ps"], WB, c["variant"]]) * e).real)
    cmp(p + "a", c["a"], U["a"])
    cmp(p + "theta_deg", c["theta_deg"], math.degrees(U["theta"]))
    cmp(p + "v0", c["v0"], v0)
    cmp(p + "G", c["G"], U["G"])
    cmp(p + "v_unit", c["v_unit"], U["v_unit"])
    cmp(p + "g", c["g"], U["g"] if c["variant"] == "corrected" else [1.0, 1.0])
    cmp(p + "T", c["T"], U["T"])
    cmp(p + "thresholds", c["thresholds"], [v0 - U["T"] * U["v_unit"], v0 + U["T"] * U["v_unit"]])
    cmp(p + "middle_of_the_bits", c["middle_of_the_bits"], float((0.5 * (WA * (tA["P0"] + tA["P1"]) + WB * (tB["P0"] + tB["P1"])) * e).real))
    cmp(p + "clock", c["clock"], tA["clock"][0])
    cmp(p + "widths", c["widths"], {0.7: [1.2088, 0.7912], 0.5: [1.0, 1.0]}[c["w"]])
for q in A["Q1"]:
    p = "analogue/Q1/%s_n%d/" % (q["friction_ps"], q["noise_scale"])
    o = [x for x in B["Q1"] if (x["friction_ps"], x["noise_scale"]) == (q["friction_ps"], q["noise_scale"])][0]
    for k in ("rows", "reads", "width_std_u_minus_x", "shift_mean_u_minus_x", "M", "v0"):
        cmp(p + k, q[k], o[k])
    cmp(p + "reads_planned", q["reads_planned"], o["rows"] * 16)
    for i, (a, b) in enumerate(zip(q["per_x"], o["per_x"])):
        for k in a:
            cmp(p + "per_x/%d/%s" % (i, k), a[k], b[k])
    for i, (a, b) in enumerate(zip(q["thresholds"], o["thresholds"])):
        r = p + "thresholds/%d/" % i
        cmp(r + "r", a["r"], b["r"])
        cmp(r + "threshold", a["threshold"], o["v0"] + b["r"] * o["M"])
        cmp(r + "above", a["above"], b["reads_above"])
        cmp(r + "reads", a["reads"], [x["reads"] for x in o["per_x"]])
        cmp(r + "share_above", a["share_above"], [y / x["reads"] for x, y in zip(o["per_x"], b["reads_above"])])
        share = [y / x["reads"] for x, y in zip(o["per_x"], b["reads_above"])]
        cmp(r + "inputs_on_the_slope", a["inputs_on_the_slope"], sum(0.02 <= s <= 0.98 for s in share))
        cmp(r + "x_star", a["x_star"], b["x_star"], tol=1e-4)
        cmp(r + "width", a["width"], b["width"], tol=1e-4)
        at = [abs(x["x"] - b["r"]) < 1e-9 for x in o["per_x"]]
        wrong = sum((y if x["x"] < b["r"] else x["reads"] - y) for x, y, z in zip(o["per_x"], b["reads_above"], at) if not z)
        cmp(r + "reads_on_the_wrong_side", a["reads_on_the_wrong_side"], wrong)
        cmp(r + "reads_with_x_not_at_the_threshold", a["reads_with_x_not_at_the_threshold"], sum(x["reads"] for x, z in zip(o["per_x"], at) if not z))
for kind in ("Q2", "Q3"):
    for q in A[kind]:
        same_case = lambda x: all(x.get(k, q[k]) == q[k] for k in ("friction_ps", "w", "variant", "noise_scale")) and (
            x["sign_B"] == q["sign_B"] if kind == "Q2" else (x["grid"], x["arm"]) == (q["grid"], q["arm"]))
        o = [x for x in B[kind] if same_case(x)]
        assert len(o) == 1
        o = o[0]
        p = "analogue/%s/%s_%s_w%s_%s_%s_%s_n%d/" % (kind, q["arm"], q["friction_ps"], q["w"], q["sign_B"], q["grid"], q["variant"], q["noise_scale"])
        for k in ("v_unit", "g", "G", "v0", "T", "reads", "reads_per_point", "speed", "density_min"):
            cmp(p + k, q[k], o[k])
        cmp(p + "theta_deg", norm(q["theta_deg"]), o["theta_deg"])
        cmp(p + "rows_lost", q["rows_lost"], o["lost_rows"])
        cmp(p + "lost_rows", q["lost_rows"], [])
        cmp(p + "mean_of_the_read_less_y", q["mean_of_the_read_less_y"], o["deviation_from_y"]["mean"])
        cmp(p + "largest_of_the_read_less_y", q["largest_of_the_read_less_y"], o["deviation_from_y"]["largest"])
        cmp(p + "rms_of_the_read_less_y", q["rms_of_the_read_less_y"], math.sqrt(o["deviation_from_y"]["mean"] ** 2 + o["deviation_from_y"]["std"] ** 2))
        if kind == "Q2":
            for k in ("points_counted", "right", "near_zero", "others", "largest_abs_y_of_a_miss"):
                cmp(p + k, q[k], o[k])
            cmp(p + "wrong", q["wrong"], o["reads"] - o["right"])
            cmp(p + "reads_planned", q["reads_planned"], o["all_points"] * o["reads_per_point"][0])
        else:
            cmp(p + "wrong", q["wrong"], o["wrong"])
            cmp(p + "reads_planned", q["reads_planned"], o["reads"])
            if "first_8_per_point" in q:
                cmp(p + "first_8_per_point", q["first_8_per_point"], o["first_8_per_point"])
        key = lambda z: (z["x_A"], z["x_B"])
        for a, b in zip(sorted(q["misses"], key=key), sorted(o["misses"], key=key)):
            for k in ("x_A", "x_B", "y", "times"):
                cmp(p + "misses/%s_%s/%s" % (a["x_A"], a["x_B"], k), a[k], b[k])
        cmp(p + "number_of_points_missed", len(q["misses"]), len(o["misses"]))

# ------------------------------------------------------------------------------------------------------- coverage
leaves = {}


def walk(x, path):
    if isinstance(x, dict):
        for k, v in x.items():
            walk(v, path + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, path + "/" + str(i))
    else:
        leaves[path] = x


n_all = 0
for s in D["sets"]:
    walk(s, "sets/" + s["name"])
walk(D["analogue"], "analogue")
n_all = len(leaves)
print("\nexact things compared: %d, different: %d;   other numbers compared: %d, different by more than %.0e (relative above 1): %d" % (
    count["exact"], count["exact_bad"], count["floats"], TOL, count["floats_bad"]))
print("leaves in the driver's file: %d; leaves of mine compared with it: %d" % (n_all, len(seen)))
print("\nlargest difference per kind of number:")
for k, (v, w) in sorted(big.items(), key=lambda z: -z[1][0]):
    print("   %-48s %.2e   %s" % (k, v, w))
print("\nnotes:")
for x in notes:
    print("  ", x)
json.dump(dict(big={k: v[0] for k, v in big.items()}, count=count), open(os.path.join(HERE, "compare3.json"), "w"), indent=1)
