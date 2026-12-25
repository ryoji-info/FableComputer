# -*- coding: utf-8 -*-
"""recount3.py - counts every set of round 3, first code, again from the stored outputs y (reader3.py).
Writes recount3_first.json (result_schema3.md, "made_by": "recount") and prints a table.
Opens only row files (rows\\, c2_rows\\, c2_held_*.json, round 2's four files for C0)."""
import datetime
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
ROUND2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "first", "rows")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "recount3_first.json")
SCALES = (1, 2)
FILES = {}                                          # every file that was read, with its hash


def load(folder, name, **kw):
    p = os.path.join(folder, name)
    FILES[name] = R.sha(p)
    return R.Rows(p, **kw)


def plain(x):
    """numpy -> json"""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, (np.bool_, bool)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        x = float(x)
        return x if math.isfinite(x) else None
    if isinstance(x, np.ndarray):
        return plain(x.tolist())
    return x


# --------------------------------------------------------------------------------------------------- sets of 2.0 to 2.2
def set_entry(name, arm, friction, clock, arm_names, cal, ends):
    """the SET of the schema from a frozen calibration (cal at 42.864, ends = the other two read ends)"""
    n = len(arm_names)
    e = dict(name=name, arm=arm, friction_ps=friction, clock=clock, law="G", kappa=0.45,
             arms=[dict(name=a, W_over_W0=1.0) for a in arm_names], read_end=42.864, theta_deg=cal["theta_deg"],
             thresholds=cal["thresholds"], margins=cal["margins"], levels_noise_free=cal["levels_noise_free"], spread=cal["spread"],
             F=cal["F"], F_min=cal["F_min"], single_arm=cal["single_arm"],
             level_bounds=[dict(level=j, L=cal["L"][j], U=cal["U"][j]) for j in range(n + 1)],
             occurred_levels_inside_bounds=cal["inside"], rule_1_1=cal["rule_1_1"],
             other_read_ends=[dict(read_end=r, theta_deg=c["theta_deg"], margins=c["margins"], spread=c["spread"], F_min=c["F_min"],
                                   occurred_levels_inside_bounds=c["inside"]) for r, c in ends],
             noise_free_tuning=cal["noise_free_wrong"],
             tuning_with_noise={k: v for k, v in cal["tuning_with_noise"].items()})
    return e


def test_entry(kind, scale, rows, noisy, quiet, cal, n, s_stage=None):
    """one TEST: groups with noise and their twins without noise, axis and thresholds frozen in cal"""
    lev = R.level_of(rows, noisy)[:, 1:]
    for a, b in zip(noisy, quiet):
        for k, q in zip(a, b):
            assert rows.desc[k]["levels"] == rows.desc[q]["levels"], "twin with other levels"
    Z, ok = R.ladder(rows, noisy, R.MAIN)
    Z0, ok0 = R.ladder(rows, quiet, R.MAIN)
    assert ok0.all()
    v, v0 = R.project(Z, cal["theta_deg"])[:, 1:], R.project(Z0, cal["theta_deg"])[:, 1:]
    ok = ok[:, 1:]
    r = R.batch(v, v0, lev, ok, cal, n)
    dec = r.pop("decoded")
    rq = R.batch(v0, None, lev, ok0[:, 1:], cal, n)
    rq.pop("decoded")
    x = R.extremes(rows, [k for g in noisy for k in g])
    t = dict(kind=kind, noise_scale=scale, s_stage=s_stage, groups=len(noisy), rows_lost=x["rows_lost"])
    t.update(r)
    t["speed_with_noise"], t["density_min_with_noise"] = x["speed"], x["density"]
    t["twins_without_noise"] = dict(wrong_level=rq["wrong_level"], wrong=rq["wrong"], slots=rq["slots_read"])
    return t, dec, lev, ok


def tests_part1(name, clock, cal, n, kinds):
    out = []
    for fkind, kind in kinds:
        for s in SCALES:
            rows = load(os.path.join(FIRST, "rows"), "%s%d_%s.json" % (fkind + ("_" if fkind.startswith("mode") else ""), s, name))
            noisy = R.groups(rows, rows.find(noise_scale=s, clock=clock), n)
            quiet = R.groups(rows, rows.find(noise_scale=0, twin_of_scale=s, clock=clock), n)
            assert (len(noisy) + len(quiet)) * n == rows.n
            t, dec, lev, ok = test_entry(kind, s, rows, noisy, quiet, cal, n)
            if fkind.startswith("mode"):
                p = np.array([R.bits_of(rows, g[2]) for g in noisy])
                a = np.array([R.bits_of(rows, g[0]) for g in noisy])
                b = np.array([R.bits_of(rows, g[1]) for g in noisy])
                gate = np.where(p == 1, a | b, a & b)[:, 1:]              # AND while p = 0, OR while p = 1
                bad = ok & ((dec >= 2) != (gate == 1))
                first = (p[:, 1:] != p[:, :-1])
                p1 = p[:, 1:]
                t["wrong_AND"], t["wrong_OR"] = int((bad & (p1 == 0)).sum()), int((bad & (p1 == 1)).sum())
                t["slots_AND"], t["slots_OR"] = int((ok & (p1 == 0)).sum()), int((ok & (p1 == 1)).sum())
                t["first_slots_after_a_change"] = dict(slots=int((ok & first).sum()), wrong=int((bad & first).sum()),
                                                       wrong_level=int((ok & first & (dec != lev)).sum()))
            out.append(t)
    return out


def works(cal, tests):
    quiet = cal["noise_free_wrong"]
    ok = min(cal["margins"]) > 0 and quiet["wrong_level"] == 0 and not any(quiet["wrong"].values())
    for t in tests:
        if t["noise_scale"] == 1:
            ok &= not any(t["wrong"].values()) and t["rows_lost"] == 0
        ok &= not any(t["twins_without_noise"]["wrong"].values())
    return bool(ok)


def part1():
    sets = []
    for name, arm, fr, clocks, nominal, arms, kinds in (
            ("HS-85", "A85S", 0.85, (0.236, 0.260, 0.267), 0.260, "ab", (("random", "random"),)),
            ("HS-40", "A85S", 0.40, (0.338, 0.375, 0.380), 0.375, "ab", (("random", "random"),)),
            ("G3-85", "A85", 0.85, (0.185,), 0.185, "abp", (("random", "random"), ("mode1", "program_mode_1"), ("mode2", "program_mode_2"))),
            ("G3-40", "A85", 0.40, (0.255,), 0.255, "abp", (("random", "random"), ("mode1", "program_mode_1"), ("mode2", "program_mode_2"))),
            ("G7-85", "A85", 0.85, (0.185,), 0.185, ["a%d" % (i + 1) for i in range(7)], (("random", "random"),)),
            ("G7-40", "A85", 0.40, (0.255,), 0.255, ["a%d" % (i + 1) for i in range(7)], (("random", "random"),))):
        n = len(arms)
        rows = load(os.path.join(FIRST, "rows"), "tune_%s.json" % name)
        per_clock = []
        for c in clocks:
            nf = R.groups(rows, rows.find(noise_scale=0, clock=c), n)
            no = R.groups(rows, rows.find(noise_scale=1, clock=c), n)
            assert len(nf) == 8 and len(no) == 8
            cals = [R.freeze(rows, nf, no, n, j) for j in range(3)]
            xq, xn = R.extremes(rows, [k for g in nf for k in g]), R.extremes(rows, [k for g in no for k in g])
            per_clock.append((c, cals, xq, xn))
        assert rows.n == len(clocks) * 16 * n
        i = clocks.index(nominal)
        cal = per_clock[i][1][R.MAIN]
        e = set_entry(name, arm, fr, nominal, list(arms), cal, [(R.ENDS[j], per_clock[i][1][j]) for j in (0, 2)])
        e["speed_noise_free"], e["density_min_noise_free"] = per_clock[i][2]["speed"], per_clock[i][2]["density"]
        e["tuning_speed_with_noise"], e["tuning_density_min_with_noise"] = per_clock[i][3]["speed"], per_clock[i][3]["density"]
        e["tuning_rows_lost"] = per_clock[i][2]["rows_lost"] + per_clock[i][3]["rows_lost"]
        if len(clocks) > 1:
            e["nominal_clock"] = nominal
            e["clocks"] = [dict(clock=c, read_end=42.864, theta_deg=k[1]["theta_deg"], thresholds=k[1]["thresholds"], margins=k[1]["margins"],
                                spread=k[1]["spread"], F=k[1]["F"], F_min=k[1]["F_min"], rule_1_1=k[1]["rule_1_1"],
                                occurred_levels_inside_bounds=k[1]["inside"], levels_noise_free=k[1]["levels_noise_free"],
                                wrong_tuning=k[1]["tuning_with_noise"]["wrong"], wrong_level_tuning=k[1]["tuning_with_noise"]["wrong_level"],
                                slots_tuning=k[1]["tuning_with_noise"]["slots_read"], rows_lost_tuning=a["rows_lost"] + b["rows_lost"],
                                wrong_noise_free=k[1]["noise_free_wrong"]["wrong"],
                                other_read_ends=[dict(read_end=R.ENDS[j], theta_deg=k[j]["theta_deg"], margins=k[j]["margins"],
                                                      spread=k[j]["spread"], F_min=k[j]["F_min"]) for j in (0, 2)],
                                speed_noise_free=a["speed"], density_min_noise_free=a["density"], speed_with_noise=b["speed"],
                                density_min_with_noise=b["density"],
                                inside_the_limits_of_1_6=bool(a["speed"] <= 0.36 and a["density"] >= 0.45)) for c, k, a, b in per_clock]
        e["tests"] = tests_part1(name, nominal, cal, n, kinds)
        e["works"] = works(cal, e["tests"]) and e["tuning_rows_lost"] == 0
        sets.append(e)
        print("done", name, flush=True)
    return sets


# --------------------------------------------------------------------------------------------------------------- C0
def c0():
    out = []
    for stored, fr, clock in (("A85-G-85", 0.85, 0.185), ("A40-G-40", 0.40, 0.255)):
        tune = load(ROUND2, "tune_%s.json" % stored, key="Z")
        test = load(ROUND2, "test_%s_c%.3f.json" % (stored, clock), key="Z")
        for rows in (tune, test):
            for r in rows.desc:                       # give round 2's rows the names that reader3 uses
                r.setdefault("group", r["pair"])
                r.setdefault("arm_number", {"A": 0, "B": 1}[r["arm"]])
                r.setdefault("W_over_W0", 1.0)
                r.setdefault("levels", [float(b) for b in r["bits"]])
        nf = R.groups(tune, tune.find(noise_scale=0, clock=clock), 2)
        no = R.groups(tune, tune.find(noise_scale=1, clock=clock), 2)
        assert len(nf) == 1 and len(no) == 8

        def fr_eeze(end):
            """round 2 has one noise-free pair with the fixed order of the bits; all 8 tuning pairs carry the same bits"""
            cal = R.freeze(tune, nf, None, 2, end)
            lev = R.level_of(tune, no)[:, 1:]
            Z0, _ = R.ladder(tune, nf * 8, end)
            Zn, ok = R.ladder(tune, no, end)
            r = R.batch(R.project(Zn, cal["theta_deg"])[:, 1:], R.project(Z0, cal["theta_deg"])[:, 1:], lev, ok[:, 1:], cal, 2)
            r.pop("decoded")
            cal["tuning_with_noise"], cal["spread"], cal["F"], cal["F_min"] = r, r["spread"], r["F"], r["F_min"]
            return cal

        cals = [fr_eeze(j) for j in range(3)]
        cal = cals[R.MAIN]
        e = set_entry("C0 " + stored, "A85", fr, clock, ["a", "b"], cal, [(R.ENDS[j], cals[j]) for j in (0, 2)])
        x = R.extremes(tune, [k for g in nf for k in g])
        e["speed_noise_free"], e["density_min_noise_free"] = x["speed"], x["density"]
        e["tests"] = []
        a, b = np.array(R.bits_of(tune, nf[0][0])), np.array(R.bits_of(tune, nf[0][1]))
        # Part VI's read on the same rows, at every read end of round 2; round 2 chose the end with the largest smaller F
        p6 = {}
        for j in range(5):
            za0, zb0 = tune.y[nf[0][0], j, 1:], tune.y[nf[0][1], j, 1:]
            ax = R.part6_axes(za0, zb0, a[1:], b[1:])
            c = R.part6_count(np.array([tune.y[g[0], j, 1:] for g in no]), np.array([tune.y[g[1], j, 1:] for g in no]),
                              np.array([tune.ok[g[0], j, 1:] & tune.ok[g[1], j, 1:] for g in no]), za0, zb0, a[1:], b[1:], ax)
            p6[j] = (ax, c, za0, zb0)
        chosen = max(range(5), key=lambda j: min(p6[j][1]["F"]["SUM"], p6[j][1]["F"]["CARRY"]))
        for s in SCALES:
            grp = R.groups(test, test.find(noise_scale=s, clock=clock), 2)
            lev = R.level_of(test, grp)[:, 1:]
            Z, ok = R.ladder(test, grp, R.MAIN)
            Z0, _ = R.ladder(tune, nf * len(grp), R.MAIN)
            assert all(R.bits_of(test, g[i]) == R.bits_of(tune, nf[0][i]) for g in grp for i in (0, 1))
            r = R.batch(R.project(Z, cal["theta_deg"])[:, 1:], R.project(Z0, cal["theta_deg"])[:, 1:], lev, ok[:, 1:], cal, 2)
            r.pop("decoded")
            x = R.extremes(test, [k for g in grp for k in g])
            t = dict(kind="round 2's test rows", noise_scale=s, s_stage=None, groups=len(grp), rows_lost=x["rows_lost"])
            t.update(r)
            t["speed_with_noise"], t["density_min_with_noise"] = x["speed"], x["density"]
            t["part_VI_read"] = {}
            for j, label in ((chosen, "at round 2's own read end"), (R.MAIN, "at 42.864")):
                ax, _, za0, zb0 = p6[j]
                c = R.part6_count(np.array([test.y[g[0], j, 1:] for g in grp]), np.array([test.y[g[1], j, 1:] for g in grp]),
                                  np.array([test.ok[g[0], j, 1:] & test.ok[g[1], j, 1:] for g in grp]), za0, zb0, a[1:], b[1:], ax)
                c["read_end"] = float(test.job["read_ends"][j])
                t["part_VI_read"][label] = c
            t["twins_without_noise"] = dict(wrong_level=cal["noise_free_wrong"]["wrong_level"], wrong=cal["noise_free_wrong"]["wrong"],
                                            slots=cal["noise_free_wrong"]["slots"])
            e["tests"].append(t)
        e["part_VI_read_tuning"] = {("%.3f" % tune.job["read_ends"][j]): p6[j][1] for j in range(5)}
        e["part_VI_read_end_of_round_2"] = float(tune.job["read_ends"][chosen])
        e["works"] = works(cal, e["tests"])
        out.append(e)
        print("done C0", stored, flush=True)
    return out


# ------------------------------------------------------------------------------------------------------- stored state
def loops():
    out = []
    for name, fr, clock, arms in (("ACC-85", 0.85, 0.185, "ab"), ("ACC-40", 0.40, 0.255, "ab"), ("SER-85", 0.85, 0.185, "abc"),
                                  ("SER-40", 0.40, 0.255, "abc")):
        n = len(arms)
        folder = os.path.join(FIRST, "c2_rows")
        tune = load(folder, "c2_tune_%s.json" % name)
        nf = R.groups(tune, tune.find(noise_scale=0), n)
        no = R.groups(tune, tune.find(noise_scale=1), n)
        assert len(nf) == len(no) == 8 and tune.n == 16 * n
        cals = [R.freeze(tune, nf, no, n, j) for j in range(3)]
        cal = cals[R.MAIN]
        e = set_entry(name, "A85", fr, clock, list(arms), cal, [(R.ENDS[j], cals[j]) for j in (0, 2)])
        x = R.extremes(tune, [k for g in nf for k in g])
        e["speed_noise_free"], e["density_min_noise_free"] = x["speed"], x["density"]
        e["tuning_rows_lost"] = R.extremes(tune, range(tune.n))["rows_lost"]
        e["loop"] = "a <- SUM" if n == 2 else "c <- CARRY, 0 before each word"
        e["tests"] = []
        files = [("c2_loop_%s.json" % name, "c2_twin_%s.json" % name)]
        if n == 2:
            files.append(("c2_loop96_%s.json" % name, "c2_twin96_%s.json" % name))
        for fl, ft in files:
            rows, twin = load(folder, fl), load(folder, ft)
            by_levels = {tuple(r["levels"]): k for k, r in enumerate(twin.desc)}
            info = rows.groups_info
            assert rows.n == n * len(info)
            batches = {}
            for i, g in enumerate(info):
                mem = tuple(range(n * i, n * i + n))
                for a, k in enumerate(mem):
                    r = rows.desc[k]
                    assert r["arm_number"] == a and r["group"] == i and r["noise_scale"] == g["noise_scale"], r["tag"]
                    assert (r["seed"] == 0) == (g["noise_scale"] == 0)
                batches.setdefault((g["kind"], g["noise_scale"], g["s_stage"]), []).append((mem, g))
            for key in sorted(batches, key=lambda k: (k[1], str(k[0]), k[2])):
                e["tests"].append(loop_batch(key, batches[key], rows, twin, by_levels, cal, n))
        e["works"] = bool(min(cal["margins"]) > 0 and cal["noise_free_wrong"]["wrong_level"] == 0 and e["tuning_rows_lost"] == 0 and all(
            t["rows_lost"] == 0 and not any(t["wrong"].values()) and all(t[k] == 0 for k in WRONG_KEYS[n]) for t in e["tests"]
            if t["noise_scale"] in (0, 1)))
        out.append(e)
        print("done", name, flush=True)
    return out


WRONG_KEYS = {2: ("wrong_updates",), 3: ("wrong_sum_bits", "wrong_carries", "wrong_words")}


def loop_batch(key, members, rows, twin, by_levels, cal, n):
    kind, scale, s_stage = key
    grp = [m for m, _ in members]
    lev = R.level_of(rows, grp)
    bit = np.array([[R.bits_of(rows, k) for k in g] for g in grp])                   # [group][arm][slot], really held
    Z, ok = R.ladder(rows, grp, R.MAIN)
    v = R.project(Z, cal["theta_deg"])
    num = np.array([g["stage_number"] for _, g in members], float)
    unit = np.array([g["stage_unit_normal"] for _, g in members], float)
    v0 = np.zeros_like(v)
    for i, g in enumerate(grp):
        for k in g:
            v0[i] += rows.desc[k]["W_over_W0"] * R.project(twin.y[by_levels[tuple(rows.desc[k]["levels"])], R.MAIN], cal["theta_deg"])
    r = R.batch(v[:, 1:], v0[:, 1:] if scale > 0 else None, lev[:, 1:], ok[:, 1:], cal, n, number=num[:, 1:])
    r.pop("decoded")
    dec = R.decode(np.where(ok, v + num, 0.0), cal["thresholds"])                    # all slots, slot 0 too
    x = R.extremes(rows, [k for g in grp for k in g])
    t = dict(kind=kind, noise_scale=scale, s_stage=s_stage, groups=len(grp), rows_lost=x["rows_lost"])
    t.update(r)
    t["speed_with_noise"], t["density_min_with_noise"] = x["speed"], x["density"]
    alone = R.batch(v[:, 1:], None, lev[:, 1:], ok[:, 1:], cal, n)
    t["lowest_right_without_the_stage_number"] = alone["lowest_right"]
    t["wrong_level_without_the_stage_number"] = alone["wrong_level"]
    S = rows.slots
    # what the driver wrote down against what follows from y and the stage's number
    dv = np.abs(v - np.array([g["v"] for _, g in members], float))
    t["check_v_of_the_stage_max_difference"] = float(dv[ok].max())
    t["check_decoded_level_differences"] = int((dec != np.array([g["decoded_level"] for _, g in members], int))[ok].sum())
    t["check_stage_number_max_difference_from_s_x_spread_x_normal"] = float(np.abs(num - s_stage * cal["spread"] * unit).max())
    if n == 2:
        a, b = bit[:, 0], bit[:, 1]
        written = (dec == 1).astype(int)                        # SUM: level 1
        held_xor = a ^ b
        start = a[:, 0]
        ideal_next = np.zeros_like(a)                           # what a should be after the slot, from the start value and b alone
        s = start.copy()
        for k in range(S):
            s = s ^ b[:, k]
            ideal_next[:, k] = s
        ideal_held = np.concatenate([start[:, None], ideal_next[:, :-1]], axis=1)
        reg = np.concatenate([a[:, 1:] == written[:, :-1]], axis=1)
        t["check_register_levels_that_are_not_the_decision"] = int((~reg)[ok[:, :-1]].sum())
        t["check_written_for_next_slot_differences"] = sum(
            (g["written_for_next_slot"][k] != (int(written[i, k]) if k < S - 1 else None)) for i, (_, g) in enumerate(members) for k in range(S))
        c = ok[:, 1:]
        bad = (written != held_xor)
        t["updates"] = int(c.sum())
        t["wrong_updates"] = int((bad[:, 1:] & c).sum())                                  # decisions of the counted slots 1 ... S-1
        t["updates_really_written"] = int(ok[:, :-1].sum())
        t["wrong_updates_of_the_bits_really_written"] = int((bad[:, :-1] & ok[:, :-1]).sum())   # decisions of slots 0 ... S-2
        t["updates_all_slots"], t["wrong_updates_all_slots"] = int(ok.sum()), int((bad & ok).sum())
        t["reads_against_ideal_sequence"] = dict(reads=int(c.sum()), wrong=int(((written != ideal_next)[:, 1:] & c).sum()))
        t["register_against_ideal_sequence"] = dict(slots=int(c.sum()), wrong=int(((a != ideal_held)[:, 1:] & c).sum()))
        t["rows_with_an_error"] = int((((bad | (written != ideal_next)) & ok).any(axis=1)).sum())
        t["rows_starting_with_a_1"] = int(start.sum())
    else:
        a, b, c = bit[:, 0], bit[:, 1], bit[:, 2]
        held = a + b + c
        sum_read, carry_read = (dec % 2 == 1), (dec >= 2)
        word_slots = [list(range(1, 9)), list(range(9, 17))]
        nw = dict(sum_bits=0, wrong_sum_bits=0, wrong_sum_bits_against_the_levels_held=0, carries_decided=0, wrong_carries=0,
                  wrong_carries_against_the_true_addition=0, carries_written=0, wrong_carries_written=0, words=0, wrong_words=0, words_not_read=0)
        reg_wrong = 0
        for i, (_, g) in enumerate(members):
            words = g["words"]
            for w, ws in enumerate(word_slots):
                va = sum(words[w][0][q] << q for q in range(8))
                vb = sum(words[w][1][q] << q for q in range(8))
                assert [int(a[i, k]) for k in ws] == words[w][0] and [int(b[i, k]) for k in ws] == words[w][1], "levels are not the words"
                total = va + vb
                carry = 0
                wrong_word = False
                complete = True
                for q, k in enumerate(ws):
                    if not ok[i, k]:
                        complete = False
                        continue
                    true_sum = (total >> q) & 1
                    s3 = words[w][0][q] + words[w][1][q] + carry
                    carry = int(s3 >= 2)
                    assert true_sum == s3 % 2
                    nw["sum_bits"] += 1
                    nw["carries_decided"] += 1
                    ws_bad = int(sum_read[i, k]) != true_sum
                    nw["wrong_sum_bits"] += ws_bad
                    nw["wrong_sum_bits_against_the_levels_held"] += int(sum_read[i, k]) != int(held[i, k] % 2)
                    wc = int(carry_read[i, k]) != int(held[i, k] >= 2)
                    nw["wrong_carries"] += wc
                    nw["wrong_carries_against_the_true_addition"] += int(carry_read[i, k]) != carry
                    if q < 7:
                        nw["carries_written"] += 1
                        nw["wrong_carries_written"] += wc
                    wrong_word |= ws_bad or (q == 7 and int(carry_read[i, k]) != carry)
                if complete:
                    nw["words"] += 1
                    nw["wrong_words"] += bool(wrong_word)
                else:
                    nw["words_not_read"] += 1
            for k in range(S - 1):
                want = 0 if (k + 1) in (1, 9) else int(carry_read[i, k])
                reg_wrong += int(c[i, k + 1]) != want
                reg_wrong += g["written_for_next_slot"][k] != want
            reg_wrong += g["written_for_next_slot"][S - 1] is not None
            assert c[i, 0] == 0 and a[i, 0] == 0 and b[i, 0] == 0
        t.update(nw)
        t["check_register_levels_that_are_not_the_decision"] = reg_wrong
    return t


# ----------------------------------------------------------------------------------------------------- analogue unit
def error_function_fit(xs, above, reads):
    """largest-likelihood fit of share = Phi((x - x*) / width)"""
    from scipy.optimize import minimize
    from scipy.stats import norm
    xs, above, reads = map(lambda q: np.asarray(q, float), (xs, above, reads))
    share = above / reads
    on = (share > 0.02) & (share < 0.98)
    if on.sum() < 3:
        return int(on.sum()), None, None

    def nll(p):
        q = np.clip(norm.cdf((xs - p[0]) / math.exp(p[1])), 1e-12, 1 - 1e-12)
        return -(above * np.log(q) + (reads - above) * np.log(1 - q)).sum()

    k = int(np.argmin(np.abs(share - 0.5)))
    best = min((minimize(nll, [xs[k], math.log(w)], method="Nelder-Mead", options=dict(xatol=1e-9, fatol=1e-10, maxiter=4000)) for w in (0.01, 0.03, 0.1)),
               key=lambda r: r.fun)
    return int(on.sum()), float(best.x[0]), float(math.exp(best.x[1]))


def analogue():
    held = {}
    for name in ("c2_held_raw.json", "c2_held_raw_strip.json", "c2_held_x.json"):
        p = os.path.join(FIRST, name)
        FILES[name] = R.sha(p)
        with open(p, encoding="utf-8") as fh:
            held[name] = json.load(fh)
    tab = {}
    tables = []
    for arm, name in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json")):
        raw = held[name]["rows"]
        for fr in (0.85, 0.40):
            for W in sorted({r["W_over_W0"] for r in raw}):
                t = R.make_table(raw, fr, W)
                tab[arm, fr, W] = t
                tables.append(dict(arm="W%.4f" % W, arm_kind=arm, W_over_W0=W, friction_ps=fr, clock=t["clock"][0], P0=[t["P0"].real, t["P0"].imag],
                                   P1=[t["P1"].real, t["P1"].imag], theta_deg=math.degrees(t["theta"]) % 360.0, M=t["M"], **{"lambda": t["lam"]},
                                   u=t["u"], u_is_monotone=bool((np.diff(t["u"]) > 0).all()), sha256=FILES[name],
                                   sha256_of="the file of held rows " + name, frozen_at=held[name]["time"]))
    zero = {}
    for r in held["c2_held_x.json"]["rows"]:
        if r["x"] is None or r["x"] == 0:
            zero[r["arm"], r["friction_ps"], r["W_over_W0"], "uncorrected" if r["x"] is None else "corrected"] = (complex(*r["y"]), r["lam"])
    zero_rows = []
    for (arm, fr, W, var), (y, lam) in sorted(zero.items(), key=str):
        want = 0.5 if var == "uncorrected" else float(tab[arm, fr, W]["inv"](0.0))
        zero_rows.append(dict(arm=arm, friction_ps=fr, W_over_W0=W, variant=var, lam=lam, lam_from_my_table=want, y=[y.real, y.imag]))

    def set_of(arm, fr, w, variant):
        # the widths as the plan prints them (plan3_values.json, "widths_over_W0"); its formula c sqrt(w), c = 2/(sqrt(w)+sqrt(1-w)),
        # gives 1.20871 and 0.79129 for w = 0.7, 0.0001 away from the printed 1.2088 and 0.7912
        WA, WB = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}[w]
        c = 2 / (math.sqrt(w) + math.sqrt(1 - w))
        assert abs(WA - c * math.sqrt(w)) < 1.1e-4 and abs(WB - c * math.sqrt(1 - w)) < 1.1e-4
        tA, tB = tab[arm, fr, WA], tab[arm, fr, WB]
        U = R.unit(w, tA, tB)
        g = U["g"] if variant == "corrected" else [1.0, 1.0]
        z = WA * zero[arm, fr, WA, variant][0] + WB * zero[arm, fr, WB, variant][0]
        v0 = float((z * np.exp(-1j * U["theta"])).real)
        zc = WA * zero[arm, fr, WA, "corrected"][0] + WB * zero[arm, fr, WB, "corrected"][0]
        return dict(tA=tA, tB=tB, WA=WA, WB=WB, U=U, g=g, v0=v0, v0_corrected=float((zc * np.exp(-1j * U["theta"])).real))

    lam_err = {}

    def reads_of(name, arm, fr, w, sign, variant, points):
        """all counted reads of a file of pairs: dict scale -> arrays"""
        rows = load(os.path.join(FIRST, "c2_rows"), name)
        S = set_of(arm, fr, w, variant)
        U = S["U"]
        res = {}
        worst = 0.0
        for scale in sorted({r["noise_scale"] for r in rows.desc}):
            grp = R.groups(rows, rows.find(noise_scale=scale), 2)
            Z, ok = R.ladder(rows, grp, R.MAIN)
            d = R.project(Z, math.degrees(U["theta"])) - S["v0"]
            rec = []
            lost = 0
            for i, (kA, kB) in enumerate(grp):
                rA, rB = rows.desc[kA], rows.desc[kB]
                assert (rA["W_over_W0"], rB["W_over_W0"]) == (S["WA"], S["WB"]) and rA["counted"] == rB["counted"] and rA["read_number"] == rB["read_number"]
                for r in (rA, rB):
                    assert r["w"] == w and r["variant"] == variant and r["sign_B"] == sign, r["tag"]
                xa, xb = np.array(rA["x_of_slot"]), np.array(rB["x_of_slot"])
                # the level of every slot against the plan's formula
                if variant == "corrected":
                    la, lb = S["tA"]["inv"](S["g"][0] * xa), S["tB"]["inv"](S["g"][1] * sign * xb)
                else:
                    la, lb = (xa + 1) / 2, (sign * xb + 1) / 2
                worst = max(worst, np.abs(la - np.array(rA["levels"])).max(), np.abs(lb - np.array(rB["levels"])).max())
                for s in range(rows.slots):
                    if rA["counted"][s]:
                        assert s > 0
                        if not ok[i, s]:
                            lost += 1
                            continue
                        rec.append((xa[s], xb[s], d[i, s], rA["read_number"][s] // points))
            rec = np.array(rec)
            yy = U["a"][0] * rec[:, 0] + sign * U["a"][1] * rec[:, 1]
            res[scale] = dict(xA=rec[:, 0], xB=rec[:, 1], y=yy, d=rec[:, 2], rep=rec[:, 3].astype(int), lost=lost,
                              lost_rows=sum(rows.lost[k] for g in grp for k in g),
                              speed=max(rows.umax[k] for g in grp for k in g), density=min(rows.hmin[k] for g in grp for k in g))
            n_points = {}
            for p in zip(rec[:, 0].round(6), rec[:, 1].round(6)):
                n_points[p] = n_points.get(p, 0) + 1
            res[scale]["reads_per_point"] = sorted(set(n_points.values()))
            res[scale]["points"] = len(n_points)
        lam_err[name] = float(worst)
        return res, S

    common = lambda S: dict(v_unit=S["U"]["v_unit"], g=S["g"], theta_deg=math.degrees(S["U"]["theta"]) % 360.0, v0=S["v0"], G=S["U"]["G"], T=S["U"]["T"])

    # Q1 ------------------------------------------------------------------------------------------------------------
    Q1 = []
    for fr in (0.85, 0.40):
        name = "c2_Q1_%s.json" % ("85" if fr == 0.85 else "40")
        rows = load(os.path.join(FIRST, "c2_rows"), name)
        t = tab["A85", fr, 1.0]
        e = np.exp(-1j * t["theta"])
        v0 = float((zero["A85", fr, 1.0, "corrected"][0] * e).real)
        mid = float((0.5 * (t["P0"] + t["P1"]) * e).real)
        worst = 0.0
        for scale in (0, 1, 2):
            xs, vs = [], []
            for k in rows.find(noise_scale=scale):
                r = rows.desc[k]
                x = np.array(r["x_of_slot"])
                worst = max(worst, float(np.abs(t["inv"](x) - np.array(r["levels"])).max()))
                for s in range(1, rows.slots):
                    assert r["counted"][s] == 1
                    if rows.ok[k, R.MAIN, s]:
                        xs.append(x[s])
                        vs.append((rows.y[k, R.MAIN, s] * e).real)
            xs, vs = np.array(xs), np.array(vs)
            u = (vs - mid) / t["M"]
            err = u - xs
            grid = [round(-1 + 0.1 * i, 1) for i in range(21)]
            per = []
            for g in grid:
                m = np.abs(xs - g) < 1e-9
                per.append(dict(x=g, reads=int(m.sum()), mean_u=float(u[m].mean()), std_u=float(u[m].std()), mean_u_minus_x=float(err[m].mean()),
                                std_u_minus_x=float(err[m].std()), std_u_minus_x_n_minus_1=float(err[m].std(ddof=1))))
            assert sum(p["reads"] for p in per) == len(xs)
            q = dict(friction_ps=fr, noise_scale=scale, rows=len(rows.find(noise_scale=scale)), reads=len(xs), v0=v0, v0_minus_middle_over_M=(v0 - mid) / t["M"], M=t["M"],
                     width_std_u_minus_x=float(err.std()), width_n_minus_1=float(err.std(ddof=1)), shift_mean_u_minus_x=float(err.mean()),
                     root_mean_square_u_minus_x=float(np.sqrt((err ** 2).mean())), per_x=per)
            q["thresholds"] = []
            for r3 in (-2, -1, 0, 1, 2):
                r = r3 / 3
                above = [int(((vs > v0 + r * t["M"]) & (np.abs(xs - g) < 1e-9)).sum()) for g in grid]
                n_on, xstar, width = error_function_fit(grid, above, [p["reads"] for p in per]) if scale > 0 else (0, None, None)
                q["thresholds"].append(dict(r=r, x_star=xstar, width=width, inputs_on_the_slope=n_on, reads_above=above,
                                            wrong_side=int(((vs > v0 + r * t["M"]) != (xs > r)).sum())))
            Q1.append(q)
        lam_err[name] = worst
    # Q2 ------------------------------------------------------------------------------------------------------------
    Q2 = []
    for fr in (0.85, 0.40):
        ft = "85" if fr == 0.85 else "40"
        for w, sign, code in ((0.7, 1, "w0.7p"), (0.7, -1, "w0.7m"), (0.5, 1, "w0.5p")):
            for variant, vc in (("corrected", "cor"), ("uncorrected", "unc")):
                res, S = reads_of("c2_Q2_%s_%s_%s.json" % (ft, code, vc), "A85", fr, w, sign, variant, 121)
                for scale in (0, 1, 2):
                    q = res[scale]
                    cnt = np.abs(q["y"]) > 1e-9
                    right = (q["d"] > 0) == (q["y"] > 0)
                    near = cnt & (np.abs(q["y"]) < 0.02)
                    far = cnt & ~near
                    miss = cnt & ~right
                    pts = lambda m: len({(round(a, 6), round(b, 6)) for a, b in zip(q["xA"][m], q["xB"][m])})
                    ent = dict(friction_ps=fr, w=w, sign_B=sign, variant=variant, noise_scale=scale, points_counted=pts(cnt), reads=int(cnt.sum()), right=int((cnt & right).sum()))
                    ent.update(common(S))
                    ent["largest_abs_y_of_a_miss"] = float(np.abs(q["y"][miss]).max()) if miss.any() else None
                    ent["near_zero"] = dict(points=pts(near), reads=int(near.sum()), right=int((near & right).sum()))
                    ent["others"] = dict(points=pts(far), reads=int(far.sum()), right=int((far & right).sum()))
                    dev = q["d"] / S["U"]["v_unit"] - q["y"]
                    ent["deviation_from_y"] = dict(mean=float(dev.mean()), std=float(dev.std()), largest=float(np.abs(dev).max()))
                    ent["lost_reads"], ent["lost_rows"] = q["lost"], q["lost_rows"]
                    ent["speed"], ent["density_min"] = q["speed"], q["density"]
                    ent["all_points"], ent["reads_per_point"] = q["points"], q["reads_per_point"]
                    tally = {}
                    for a, b, y in zip(q["xA"][miss], q["xB"][miss], q["y"][miss]):
                        tally[(round(a, 6), round(b, 6), float(y))] = tally.get((round(a, 6), round(b, 6), float(y)), 0) + 1
                    ent["misses"] = [dict(x_A=a, x_B=b, y=y, times=k) for (a, b, y), k in sorted(tally.items())]
                    if variant == "uncorrected":
                        d2 = q["d"] + S["v0"] - S["v0_corrected"]
                        ent["right_with_the_zero_of_the_corrected_case"] = int((cnt & ((d2 > 0) == (q["y"] > 0))).sum())
                    Q2.append(ent)
    # Q3 ------------------------------------------------------------------------------------------------------------
    Q3 = []
    jobs = []
    for fr in (0.85, 0.40):
        ft = "85" if fr == 0.85 else "40"
        for w in (0.7, 0.5):
            for variant, vc in (("corrected", "cor"), ("uncorrected", "unc")):
                jobs.append(("c2_Q3_%s_w%.1f_%s.json" % (ft, w, vc), "A85", fr, w, variant, "5x5", 25))
        jobs.append(("c2_Q3n_%s_w0.7_cor.json" % ft, "A85", fr, 0.7, "corrected", "9x9", 81))
        jobs.append(("c2_Q3S_%s_w0.7_cor.json" % ft, "A85S", fr, 0.7, "corrected", "5x5", 25))
    for name, arm, fr, w, variant, grid, points in jobs:
        res, S = reads_of(name, arm, fr, w, 1, variant, points)
        T, vu = S["U"]["T"], S["U"]["v_unit"]
        for scale in sorted(res):
            q = res[scale]
            sym = lambda z, t: (z > -t).astype(int) + (z > t).astype(int)
            true, got = sym(q["y"], T), sym(q["d"], T * vu)
            assert (np.abs(np.abs(q["y"]) - T) > 1e-6).all()
            bad = got != true
            ent = dict(friction_ps=fr, w=w, grid=grid, variant=variant, arm=arm, noise_scale=scale, reads=len(bad), wrong=int(bad.sum()))
            f8 = q["rep"] < 8
            ent["first_8_per_point"] = dict(reads=int(f8.sum()), wrong=int((bad & f8).sum())) if max(q["reads_per_point"]) >= 8 else None
            tally = {}
            for a, b, y in zip(q["xA"][bad], q["xB"][bad], q["y"][bad]):
                k = (round(float(a), 6), round(float(b), 6), float(y))
                tally[k] = tally.get(k, 0) + 1
            ent["misses"] = [dict(x_A=a, x_B=b, y=y, times=k) for (a, b, y), k in sorted(tally.items())]
            ent.update(common(S))
            dev = q["d"] / vu - q["y"]
            ent["deviation_from_y"] = dict(mean=float(dev.mean()), std=float(dev.std()), largest=float(np.abs(dev).max()))
            dist = np.minimum(np.abs(q["d"] / vu - T), np.abs(q["d"] / vu + T))
            ent["smallest_distance_of_a_right_read_from_a_threshold"] = float(dist[~bad].min())
            ent["lost_reads"], ent["lost_rows"] = q["lost"], q["lost_rows"]
            ent["speed"], ent["density_min"] = q["speed"], q["density"]
            ent["all_points"], ent["reads_per_point"] = q["points"], q["reads_per_point"]
            if variant == "uncorrected":
                d2 = q["d"] + S["v0"] - S["v0_corrected"]
                ent["wrong_with_the_zero_of_the_corrected_case"] = int((sym(d2, T * vu) != true).sum())
            Q3.append(ent)
    print("done analogue", flush=True)
    return dict(tables=tables, measured_zeros=zero_rows, Q1=Q1, Q2=Q2, Q3=Q3, largest_difference_of_a_stored_level_from_my_table=lam_err)


if __name__ == "__main__":
    t0 = datetime.datetime.now()
    res = dict(code="first", made_by="recount", time=None,
               what="Recount of the rows of round 3, first code, from the stored outputs y with a reader written from the plan (reader3.py, recount3.py)")
    res["sets"] = c0() + part1() + loops()
    res["analogue"] = analogue()
    res["files_read"] = FILES
    res["readings_taken"] = [
        "Q2, Q3 uncorrected: 'all inputs at x = 0' is lambda = 1/2 in every arm; beside it the counts with the zero of the corrected case",
        "ACC: an update is the decision of a counted slot (1 ... n-1); beside it the bits really written (decisions of slots 0 ... n-2)",
        "SER: a sum bit is wrong against the true sum of the two words; beside it against the levels held; a carry against the levels held",
        "lowest right of a slot with a stage number: distance of (v + number) from the nearest threshold; beside it v alone",
        "spread of the loop rows: v alone, without the stage's number"]
    res["time"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(plain(res), fh, indent=1, allow_nan=False)
    print(OUT, res["time"], os.path.getsize(OUT), R.sha(OUT), "seconds", (datetime.datetime.now() - t0).total_seconds())
