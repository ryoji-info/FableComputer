# -*- coding: utf-8 -*-
"""compare_recount.py -- sets the numbers of recount.py (recount/recount.json) beside

  1. what the two codes stored themselves: contact/first2/result_first.json, contact/second2/result_second.json,
     model/first/result2_first.json, model/second/result_second.json, model2/first/result_first.json and stageB_first.json,
     model2/second/result_second.json and stageB_second.json, model3/first/c2_result3_first.json,
     model3/second/c2_result3_second.json;
  2. what the paper prints: its tables that rest on counted rows (recount/paper_values.json, cell by cell as printed) and the
     sentences listed at the end of this file.

usage (Python 3.8 or later, standard library only, a second):   python recount/compare_recount.py
It ends with exit code 1 if anything differs.  Run recount.py first if a row file was changed.

A whole number has to be equal.  A decimal number of the codes has to agree to one part in a million (the codes stored their
rows with 12 digits or decimals and worked on with more).  A number of the paper is right if the recount's number, rounded to
the digits that are printed, is the printed one.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
CODES = ("first", "second")
OUT = ("SUM", "CARRY", "OR")


def load(*path):
    with open(os.path.join(TOP, *path), encoding="utf-8") as f:
        return json.load(f)


MINE = load("recount", "recount.json")
wrong = []                                                     # every difference, as a sentence


# ====================================================================================================== 1. the codes' own results
tally = {}


def same(part, where, mine, theirs):
    """compares a number, a list of numbers or a dictionary of numbers"""
    if isinstance(mine, dict):
        for k in mine:
            same(part, "%s, %s" % (where, k), mine[k], theirs[k])
    elif isinstance(mine, list):
        if len(mine) != len(theirs):
            wrong.append("%s | %s: %d and %d values" % (part, where, len(mine), len(theirs)))
        for i, (a, b) in enumerate(zip(mine, theirs)):
            same(part, "%s [%d]" % (where, i), a, b)
    else:
        t = tally.setdefault(part, dict(whole=0, decimal=0, largest=0.0))
        if mine is None or theirs is None or isinstance(mine, bool):
            t["whole"] += 1
            ok = mine == theirs
        elif isinstance(mine, int) and float(theirs).is_integer():
            t["whole"] += 1
            ok = mine == theirs
        else:
            t["decimal"] += 1
            d = abs(mine - theirs) / max(abs(theirs), 1e-3)
            t["largest"] = max(t["largest"], d)
            ok = d <= 1e-6
        if not ok:
            wrong.append("%s | %s: recount %s, stored %s" % (part, where, mine, theirs))


def clocks_and_tests(part, name, e, s, names, tests):
    """e: a set of the recount for one code; s: the same set in the code's own file; names: (recount's key, stored key) of a tuning clock"""
    for c in e["clocks"]:
        q = next(x for x in s["clocks"] if abs(x["clock"] - c["clock"]) < 1e-9)
        for a, b in names:
            if a in c:
                same(part, "%s, clock %.3f, %s" % (name, c["clock"], a), c[a], q[b])
        if "tuning" in c:
            same(part, "%s, clock %.3f, tuning F" % (name, c["clock"]), c["tuning"]["F"], q["F"])
            same(part, "%s, clock %.3f, tuning wrong" % (name, c["clock"]), c["tuning"]["wrong"], q["wrong_tuning"])
    same(part, "%s, chosen clock" % name, e["chosen_clock"], s["chosen_clock"])
    for n, t in e["tests"].items():
        tests(part, "%s, test %s" % (name, n), n, t, s)


SIZES = [("read_end", "read_end"), ("size_bit0", "size0"), ("size_bit1", "size1"), ("angle_deg", "angle_deg"), ("wave", "wave_unequal"), ("margin", "margin"),
         ("wrong_without_noise", "wrong_noise_free"), ("admissible", "admissible")]


def codes():
    stored = dict(contact=[load("contact", "first2", "result_first.json"), load("contact", "second2", "result_second.json")],
                  round1=[load("model", "first", "result2_first.json"), load("model", "second", "result_second.json")],
                  arms=[load("model2", "first", "result_first.json"), load("model2", "second", "result_second.json")],
                  old=[load("model2", "first", "stageB_first.json"), load("model2", "second", "stageB_second.json")],
                  round3=[load("model3", "first", "c2_result3_first.json"), load("model3", "second", "c2_result3_second.json")])

    def simple(part, where, n, t, s, slots="slots"):                       # tests of the contact test and of round 1
        q = next(x for x in s["test"] if x["noise_scale"] == float(n[1:]))
        same(part, where + ", rows lost", t["rows_lost"], q["rows_failed"])
        if t["rows_lost"]:                                                 # each code counted the slots of lost rows in its own way
            if not q["slots"]:                                             # every row was lost: the second code stored no counts
                return
            for way in ("missing_waves_read_as_zero", "whole_pairs_only"):
                if t[way]["slots"] == q["slots"] and (q["slots"] or t["rows_lost"] == 128):
                    same(part, where + ", wrong (%s)" % way.replace("_", " "), t[way]["wrong"], q["wrong"])
                    break
            else:
                wrong.append("%s | %s: %s slots stored, no way of counting fits" % (part, where, q["slots"]))
            return
        for a, b in (("slots", slots), ("wrong", "wrong"), ("lowest_right", "lowest_right"), ("F", "F"), ("speed", "speed")):
            same(part, where + ", " + a, t[a], q[b])

    def variants(part, where, n, t, s):                                    # tests of round 2
        scale = int(n[1])
        clock = float(n.split("clock ")[1]) if "clock" in n else s["nominal_clock"]
        kind = "" if "clock" in n or "," not in n else n.split(", ")[1]
        q = next(x for x in s["tests"] if abs(x["clock"] - clock) < 1e-9 and x["noise_scale"] == scale and (x.get("variant") or "") == kind)
        for a, b in (("slots", "slots_read"), ("rows_lost", "rows_lost"), ("wrong", "wrong"), ("lowest_right", "lowest_right"), ("F", "F")) + (
                (("speed", "speed_with_noise"), ("density", "density_min_with_noise")) if not t["rows_lost"] else ()):
            same(part, where + ", " + a, t[a], q[b])

    for k, code in enumerate(CODES):
        for s in MINE["contact"]:
            q = next(x for x in stored["contact"][k]["sets"] if [x["design"], x["R"], x["law"], x["noise_rule"]] == s["key"])
            clocks_and_tests("contact test, %s code" % code, s["name"], s[code], q, SIZES + [("speed", "speed_noise_free"), ("speed_with_noise", "speed_thermal")], simple)
        for s in MINE["round1"]:
            q = next(x for x in stored["round1"][k]["sets"] if x["name"] == s["key"])
            clocks_and_tests("round 1, %s code" % code, s["name"], s[code], q, SIZES + [("speed", "speed_noise_free")], simple)
        extra = [("speed", "speed_noise_free"), ("density", "density_min_noise_free")]
        for s in MINE["arms"]:
            q = next(x for x in stored["arms"][k]["sets"] if x["name"] == s["key"])
            lost = [c["clock"] for c in s[code]["clocks"] if "wave" not in c]        # a clock at which the pair without noise was lost has no numbers
            q["clocks"] = [c for c in q["clocks"] if c["clock"] not in lost]
            clocks_and_tests("round 2, the arms, %s code" % code, s["name"], dict(s[code], clocks=[c for c in s[code]["clocks"] if "wave" in c]), q, SIZES + extra, variants)
        for s in MINE["old"]:
            q = next(x for x in stored["old"][k]["B1"] if x["name"] == s["key"])
            old = [x for x in SIZES if x[0] != "admissible"]                         # limits of speed and density were not used for a choice there
            clocks_and_tests("round 2, Part VI again, %s code" % code, s["name"], dict(s[code], chosen_clock=s[code]["main_clock"]), dict(q, chosen_clock=q["nominal_clock"]), old + extra, variants)
        # round 3
        part = "round 3, %s code" % code
        sets = {}
        for x in stored["round3"][k]["sets"]:
            sets["C0-85" if x["name"].startswith("C0") and "85-G-85" in x["name"] else "C0-40" if x["name"].startswith("C0") else x["name"]] = x
        kinds = {"random bits": "random", "program bit changes every slot": "program_mode_1", "program bit changes every 4 slots": "program_mode_2", "Part V's sequence": "toggle", "hold": "hold",
                 "hold over 96 slots": "hold_96", "words": "words"}
        for s in MINE["gates"] + MINE["state"]:
            q = sets[s["key"]]
            for c in s[code]["clocks"]:
                p = next((x for x in q.get("clocks", []) if abs(x["clock"] - c["clock"]) < 1e-9), q)
                for a, b in (("axis", "theta_deg"), ("thresholds", "thresholds"), ("margins", "margins"), ("F_tuning", "F_min"), ("speed", "speed_noise_free"), ("density", "density_min_noise_free"),
                             ("rows_lost", "rows_lost_tuning")) + ((("wave", "wave_unequal"),) if "wave_unequal" in p else ()):
                    same(part, "%s, clock %.3f, %s" % (s["name"], c["clock"], a), c[a], p[b])
            for n, t in s[code]["tests"].items():
                kind = kinds[n.split(", ")[0]]
                stage = None if "stage" not in n else 0 if ": none" in n else 1
                p = next(x for x in q["tests"] if x["kind"] == kind and x["noise_scale"] == int(n[-1]) and x["s_stage"] == stage)
                w = "%s, %s, " % (s["name"], n)
                pairs = [("slots", "slots_read"), ("rows_lost", "rows_lost"), ("wrong_levels", "wrong_level"), ("F", "F_min"), ("speed", "speed_with_noise"), ("density", "density_min_with_noise")]
                pairs += [(a, b) for a, b in (("updates", "updates"), ("wrong_updates", "wrong_updates"), ("sum_bits", "sum_bits"), ("wrong_sum_bits", "wrong_sum_bits"),
                                              ("wrong_carries", "wrong_carries"), ("words", "words"), ("wrong_words", "wrong_words"), ("wrong_AND", "wrong_AND"), ("wrong_OR", "wrong_OR"),
                                              ("F_with_the_noise_of_the_stage", "F_min_with_the_stage")) if a in t and b in p]
                p = dict(p, F_min=p.get("F_min", min(p["F"])))                      # the first code gives F for each threshold in some places
                for a, b in pairs:
                    same(part, w + a, t[a], p[b])
                if "first_slots_after_a_change" in t:
                    same(part, w + "first slots after a change", [t["first_slots_after_a_change"], t["wrong_in_them"]], [p["first_slots_after_a_change"][x] for x in ("slots", "wrong")])
                if "reads_off_the_ideal_sequence" in t:
                    same(part, w + "reads off the ideal sequence", t["reads_off_the_ideal_sequence"], p["reads_against_ideal_sequence"]["wrong"])
        part, a = "analogue unit, %s code" % code, stored["round3"][k]["analogue"]
        for e in MINE["analogue"]["comparator"]:
            p = next(x for x in a["Q1"] if (x["friction_ps"], x["noise_scale"]) == (e["friction"], e["noise"]))
            same(part, "comparator, %.2f ps, x%d" % (e["friction"], e["noise"]), e[code], dict(reads=p["reads"], width=p["width_std_u_minus_x"], shift=p["shift_mean_u_minus_x"]))
        for e in MINE["analogue"]["sign"]:
            p = [x for x in a["Q2"] if (x["friction_ps"], x["variant"], x["noise_scale"]) == (e["friction"], e["variant"], e["noise"])]
            same(part, "sign, %.2f ps, %s, x%d" % (e["friction"], e["variant"], e["noise"]), e[code], dict(reads=sum(x["reads"] for x in p), wrong=sum(x["reads"] - x["right"] for x in p)))
        for e in MINE["analogue"]["ladder"]:
            p = [x for x in a["Q3"] if (x["friction_ps"], x["w"], x["variant"], x["noise_scale"], x["arm"], x["grid"]) ==
                 (e["friction"], e["weight"], e["variant"], e["noise"], e["arm"], {25: "5x5", 81: "9x9"}[e["pairs"]])]
            same(part, "ladder, %.2f ps, %s, %d pairs, weight %.1f, %s, x%d" % tuple(e[x] for x in ("friction", "arm", "pairs", "weight", "variant", "noise")), e[code], dict(reads=p[0]["reads"], wrong=p[0]["wrong"]))


# ====================================================================================================== 2. the paper
PAPER = load("recount", "paper_values.json")
printed = {}


def numbers(text):
    """the numbers in a cell as printed, in their order"""
    return re.findall(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?", text.replace("\u2212", "-"))


def right(text, value):
    """is the value, rounded to the digits printed, the printed number?"""
    digits = len(text.split(".")[1]) if "." in text else 0
    return abs(float(text.replace(",", "")) - value) <= 0.5 * 10 ** -digits * (1 + 1e-9) + 1e-12


def cell(where, what, text, values):
    """values: the recount's numbers in the order in which the cell prints them; an empty list: the cell should hold no number"""
    p = numbers(text)
    printed[where] = printed.get(where, 0) + len(values)
    if len(p) != len(values) or not all(right(a, b) for a, b in zip(p, values)):
        wrong.append("%s | %s: printed %s, recount %s" % (where, what, text, ["%.6g" % v for v in values]))


both = lambda s, f: [f(s["first"]), f(s["second"])]
flat = lambda x: [v for y in x for v in y]
three = lambda d: [d[o] for o in OUT]
low = lambda t: min(t["F"]["SUM"], t["F"]["CARRY"])
at = lambda e: next(c for c in e["clocks"] if c["clock"] == e["main_clock"])
of_kind = lambda e, n: [t for k, t in e["tests"].items() if k.endswith(", x%d" % n)]
smallest = lambda n: lambda e: min(t["F"] for t in of_kind(e, n))


def paper():
    T = {k: v["rows"] for k, v in PAPER["tables"].items()}
    rows = lambda n, count: T[n] if len(T[n]) == count else wrong.append("Table %s has %d rows, %d are expected" % (n, len(T[n]), count)) or []
    C = MINE["contact"]
    # ---- Table 1
    for r, i in zip(rows("1", 9), (0, 2, 3, 4, 5, 6, 1, 9, 10)):
        s, w = C[i], "Table 1"
        cell(w, s["name"] + ", clock", r[2], [s["first"]["main_clock"]])
        for c in CODES:
            cell(w, s["name"] + ", per cent, %s code" % c, r[3], [s[c]["wave_left_percent"]])
        cell(w, s["name"] + ", F", r[4], both(s, lambda e: low(e["tests"]["x1"])))
        cell(w, s["name"] + ", wrong", r[5], flat(both(s, lambda e: three(e["tests"]["x1"]["wrong"]))))
        cell(w, s["name"] + ", wrong at half the noise", r[6], flat(three(s[c]["tests"]["x0.5"]["wrong"]) for c in CODES if "x0.5" in s[c]["tests"]))
    # ---- Table 2, the half adder of Part VI
    q = {s["key"]: s for s in MINE["old"]}
    if rows("2", 8):
        for i, d in ((0, "N"), (2, "D")):
            for j, law in ((2, "M"), (3, "G")):
                s = q["P6%s-%s" % (d, law)]
                cell("Table 2", s["name"] + ", wave", T["2"][i][j], both(s, lambda e: at(e)["wave"]))
                cell("Table 2", s["name"] + ", F", T["2"][i + 1][j], both(s, lambda e: low(e["tests"]["x1"])))
                if not all(v == 0 for c in CODES for v in s[c]["tests"]["x1"]["wrong"].values()) or "none" not in T["2"][i + 1][j]:
                    wrong.append("Table 2 | %s: wrong outputs" % s["name"])
    # ---- Tables 6, B3, B4, B5
    A = MINE["arms"]
    for r, b3, b4, s in zip(rows("6", 7), rows("B3", 7), rows("B4", 7), A):
        n = s["name"]
        cell("Table 6", n + ", clock", r[2], [s["first"]["main_clock"]])
        cell("Table 6", n + ", wave", r[3], both(s, lambda e: at(e)["wave"]))
        cell("Table 6", n + ", F", r[4], both(s, lambda e: low(e["tests"]["x1"])))
        cell("Table 6", n + ", F at twice the noise", r[5], both(s, lambda e: low(e["tests"]["x2"])))
        cell("Table 6", n + ", wrong", r[6], flat(both(s, lambda e: [e["tests"]["x1"]["wrong"][o] + e["tests"]["x2"]["wrong"][o] for o in OUT])))
        cell("Table B3", n + ", clock", b3[1], [s["first"]["main_clock"]])
        for j, k in ((2, "size_bit0"), (3, "size_bit1"), (4, "angle_deg"), (5, "speed"), (6, "density")):
            cell("Table B3", "%s, %s" % (n, k), b3[j], both(s, lambda e: at(e)[k]))
        cell("Table B4", n + ", F", b4[1], flat(both(s, lambda e: three(e["tests"]["x1"]["F"]))))
        cell("Table B4", n + ", F at twice the noise", b4[2], flat(both(s, lambda e: three(e["tests"]["x2"]["F"]))))
        for j, x, k in ((3, "x1", "speed"), (4, "x1", "density"), (5, "x2", "density")):
            cell("Table B4", "%s, %s at %s" % (n, k, x), b4[j], both(s, lambda e: e["tests"][x][k]))
    q = {s["key"]: s for s in A}
    for r, (k, n) in zip(rows("B5", 7), (("A85-G-85", "x1, kappa 1"), ("A40-G-40", "x1, kappa 1"), ("A85-G-85", "x1, twice the cells"), ("MC2-M-85", "x1, clock 0.150"),
                                         ("MC2-M-85", "x2, clock 0.150"), ("M220-M-85", "x1, noise of round 1"), ("MC2-M-85", "x1, noise of round 1"))):
        for j, c in ((2, "first"), (3, "second")):
            t = q[k][c]["tests"].get(n)
            cell("Table B5", "%s, %s, %s code" % (k, n, c), r[j], three(t["F"]) if t else [])
            if t and (any(t["wrong"].values()) or t["rows_lost"]):
                wrong.append("Table B5 | %s, %s, %s code: wrong outputs or lost rows" % (k, n, c))
    # ---- Table B1
    for r, s in zip(rows("B1", 12), C):
        n = s["name"]
        cell("Table B1", n + ", clock", r[1], [s["first"]["main_clock"]])
        cell("Table B1", n + ", wave", r[2], both(s, lambda e: at(e)["wave"]))
        cell("Table B1", n + ", F", r[3], both(s, lambda e: low(e["tests"]["x1"])))
        for j, x in ((4, "x1"), (5, "x2"), (6, "x0.5")):
            cell("Table B1", "%s, wrong at %s" % (n, x), r[j], flat(three(s[c]["tests"][x]["wrong"]) for c in CODES if x in s[c]["tests"]))
    # ---- Table B2
    for r, s in zip(rows("B2", 7), MINE["round1"]):
        n, c = s["name"], both(s, lambda e: e["main_clock"])
        cell("Table B2", n + ", clock", r[1], c if c[0] != c[1] else c[:1])
        cell("Table B2", n + ", wave", r[2], both(s, lambda e: at(e)["wave"]))
        cell("Table B2", n + ", F", r[3], both(s, lambda e: low(e["tests"]["x1"])))
        cell("Table B2", n + ", wrong at x1", r[4], flat(both(s, lambda e: three(e["tests"]["x1"]["wrong"]))))
        two = []
        for code, way in (("first", "missing_waves_read_as_zero"), ("second", "whole_pairs_only")):
            t = s[code]["tests"]["x2"]
            if t["rows_lost"] == 128:
                two += [128]
            elif t["rows_lost"]:
                two += three(t[way]["wrong"]) + ([t[way]["slots"]] if code == "second" else []) + [t["rows_lost"]]
            else:
                two += three(t["wrong"])
        cell("Table B2", n + ", wrong at x2", r[5], two)
        cell("Table B2", n + ", wrong at x0.5", r[6], flat(three(s[code]["tests"]["x0.5"]["wrong"]) for code in CODES if "x0.5" in s[code]["tests"]))
    # ---- Tables 8, 9, B8 and the first part of B9
    G = {s["key"]: s for s in MINE["gates"]}
    for r, k in zip(rows("8", 4), ("HS-85", "HS-40", "C0-85", "C0-40")):
        s = G[k]
        cell("Table 8", k + ", clock", r[1], [s["first"]["main_clock"]])
        cell("Table 8", k + ", margin", r[2], both(s, lambda e: at(e)["smallest_margin"]))
        cell("Table 8", k + ", F", r[3], both(s, smallest(1)))
        cell("Table 8", k + ", F at twice the noise", r[4], both(s, smallest(2)))
        cell("Table 8", k + ", wrong", r[5], flat(both(s, lambda e: [sum(t["wrong"][o] for t in e["tests"].values()) for o in OUT])))
    for r, k in zip(rows("9", 4), ("G3-85", "G3-40", "G7-85", "G7-40")):
        s = G[k]
        cell("Table 9", k + ", margin", r[2], both(s, lambda e: at(e)["smallest_margin"]))
        cell("Table 9", k + ", F", r[3], both(s, smallest(1)))
        cell("Table 9", k + ", F at twice the noise", r[4], both(s, smallest(2)))
        w = both(s, lambda e: sum(t["wrong_levels"] + sum(t["wrong"].values()) + t.get("wrong_AND", 0) + t.get("wrong_OR", 0) for t in e["tests"].values()))
        cell("Table 9", k + ", wrong levels and outputs", r[5], w + [sum(t["slots"] for t in of_kind(s["first"], 1))])
    for r, k in zip(rows("B8", 8), ("C0-85", "C0-40", "HS-85", "HS-40", "G3-85", "G3-40", "G7-85", "G7-40")):
        s = G[k]
        a = both(s, lambda e: at(e)["axis"])
        cell("Table B8", k + ", axis", r[1], a if a[0] != a[1] else a[:1])
        for j, c in ((2, "first"), (3, "second")):
            cell("Table B8", "%s, thresholds, %s code" % (k, c), r[j], at(s[c])["thresholds"])
        for j, x in ((4, "smallest_margin"), (5, "speed"), (6, "density")):
            cell("Table B8", "%s, %s" % (k, x), r[j], both(s, lambda e: at(e)[x]))
    S = {s["key"]: s for s in MINE["state"]}
    order = [("C0-85", "random bits"), ("C0-40", "random bits")]
    order += [(k, t) for k in ("G3-85", "G3-40") for t in ("random bits", "program bit changes every slot", "program bit changes every 4 slots")]
    order += [(k, "random bits") for k in ("G7-85", "G7-40", "HS-85", "HS-40")]
    order += [(k, t + ", noise of the stage: " + n) for k in ("ACC-85", "ACC-40") for t, n in (("Part V's sequence", "none"), ("hold", "none"), ("Part V's sequence", "as the read's"), ("hold", "as the read's"),
                                                                                             ("hold over 96 slots", "as the read's"))]
    order += [(k, "words, noise of the stage: " + n) for k in ("SER-85", "SER-40") for n in ("none", "as the read's")]
    for r, (k, t) in zip(rows("B9", 26), order):
        s = G.get(k) or S[k]
        cell("Table B9", "%s, %s, slots" % (k, t), r[3], [s["first"]["tests"][t + ", x1"]["slots"]])
        for j, n in ((4, 1), (5, 2)):
            cell("Table B9", "%s, %s, F at x%d" % (k, t, n), r[j], both(s, lambda e: e["tests"]["%s, x%d" % (t, n)]["F"]))
    # ---- Table 11
    for r, k in zip(rows("11", 4), ("ACC-85", "ACC-40", "SER-85", "SER-40")):
        s = S[k]
        n = sum(t["slots"] for t in of_kind(s["first"], 1))
        cell("Table 11", k + ", counted", r[1], [n] if k.startswith("ACC") else [n, n])
        keys = ("wrong_levels", "wrong_updates", "reads_off_the_ideal_sequence", "wrong_sum_bits", "wrong_carries", "wrong_words")
        cell("Table 11", k + ", wrong", r[2], [sum(t.get(x, 0) for c in CODES for t in of_kind(s[c], m) for x in keys) for m in (1, 2)])
        cell("Table 11", k + ", F", r[3], both(s, smallest(1)))
        cell("Table 11", k + ", F at twice the noise", r[4], both(s, smallest(2)))
        cell("Table 11", k + ", F with the noise of the stage", r[5], [min(t["F_with_the_noise_of_the_stage"] for t in of_kind(s["first"], 1) if "F_with_the_noise_of_the_stage" in t)])
    # ---- Tables 14 and B10
    U = MINE["analogue"]
    pick = lambda table, **key: next(e for e in U[table] if all(e[k] == v for k, v in key.items()))
    count = lambda e: both(e, lambda x: x["wrong"]) + [e["first"]["reads"]]
    ladder = lambda fr, w, variant, n, arm="A85", pairs=25: count(pick("ladder", friction=fr, weight=w, variant=variant, noise=n, arm=arm, pairs=pairs))
    lines = [lambda fr: both(pick("comparator", friction=fr, noise=1), lambda e: e["width"]), lambda fr: both(pick("comparator", friction=fr, noise=2), lambda e: e["width"]),
             lambda fr: count(pick("sign", friction=fr, variant="uncorrected", noise=1)), lambda fr: count(pick("sign", friction=fr, variant="corrected", noise=1)),
             lambda fr: ladder(fr, 0.7, "corrected", 0), lambda fr: ladder(fr, 0.7, "corrected", 1), lambda fr: ladder(fr, 0.7, "corrected", 2), lambda fr: ladder(fr, 0.7, "uncorrected", 0),
             lambda fr: ladder(fr, 0.7, "uncorrected", 1), lambda fr: ladder(fr, 0.7, "corrected", 1, pairs=81), lambda fr: ladder(fr, 0.5, "corrected", 1), lambda fr: ladder(fr, 0.7, "corrected", 1, arm="A85S")]
    for r, f in zip(rows("14", 12), lines):
        for j, fr in ((1, 0.85), (2, 0.40)):
            cell("Table 14", "%s, %.2f ps" % (r[0], fr), r[j], f(fr))
    for r in rows("B10", 16):
        fr = float(numbers(r[2])[0])
        variant = "uncorrected" if "uncorrected" in r[1] else "corrected"
        for j, n in ((3, 0), (4, 1), (5, 2)):
            if r[0].startswith("sign"):
                v = count(pick("sign", friction=fr, variant=variant, noise=n))
            else:
                pairs = 81 if r[1].startswith("81") else 25
                v = [] if pairs == 81 and n == 2 else ladder(fr, 0.5 if "w = 0.5" in r[1] else 0.7, variant, n, "A85S" if "strip-read" in r[1] else "A85", pairs)
            cell("Table B10", "%s, %s, %s, noise %d" % (r[0], r[1], r[2], n), r[j], v)
    # ---- Table B11, the columns "found"
    for r, k in zip(rows("B11", 12), ("C0-85", "HS-85", "G3-85", "G7-85", "ACC-85", "SER-85", "C0-40", "HS-40", "G3-40", "G7-40", "ACC-40", "SER-40")):
        s = G.get(k) or S[k]
        for j, f in ((2, lambda e: at(e)["smallest_margin"]), (4, smallest(1)), (6, smallest(2))):
            cell("Table B11", "%s, column %d" % (k, j), r[j], both(s, f))
    # ---- Table B13
    order = [("A85-G-85", c) for c in at_clocks(q["A85-G-85"])] + [("A40-G-40", c) for c in at_clocks(q["A40-G-40"])] + [("HS-85", c) for c in at_clocks(G["HS-85"])] + [("HS-40", c) for c in at_clocks(G["HS-40"])]
    for r, (k, c) in zip(rows("B13", 16), order):
        s = q.get(k) or G[k]
        e = [next(x for x in s[code]["clocks"] if x["clock"] == c) for code in CODES]
        cell("Table B13", "%s, clock" % k, r[1], [c])
        for j, f in ((2, lambda x: x["wave"]), (3, lambda x: x["F_tuning"] if "F_tuning" in x else low(x["tuning"])), (4, lambda x: x["speed"]), (5, lambda x: x["density"])):
            cell("Table B13", "%s, clock %.3f, column %d" % (k, c, j), r[j], [f(x) for x in e])
        if r[6] != "; ".join("yes" if x["speed"] <= 0.36 and x["density"] >= 0.45 else "no" for x in e):
            wrong.append("Table B13 | %s, clock %.3f: inside the limits" % (k, c))
    # ---- Table D2, the column "found"
    R1 = {s["key"]: s for s in MINE["round1"]}
    total = lambda i: both(C[i], lambda e: sum(e["tests"]["x1"]["wrong"].values()))
    triple = lambda k: flat(both(R1[k], lambda e: three(e["tests"]["x1"]["wrong"])))
    sums = lambda k: both(q[k], lambda e: e["tests"]["x1"]["F"]["SUM"])
    found = [total(4), total(5), total(6), total(10), triple("QB150"), triple("QV150"), both(R1["M220"], lambda e: low(e["tests"]["x1"])), both(R1["MC2"], lambda e: low(e["tests"]["x1"])),
             sums("A85-G-85"), sums("A40-G-40"), sums("MC2-G-85")]
    for r, v in zip(rows("D2", 11), found):
        cell("Table D2", r[0], r[2], v)
    # ---- sentences: the numbers as they stand in the text
    arm = lambda width, fr, kind="A85": pick("arms", arm=kind, width=width, friction=fr)
    say = lambda where, text, values: cell("sentences", where, text, values)
    half = [low(s[c]["tests"]["x0.5"]) for s in C for c in CODES if "x0.5" in s[c]["tests"]]
    say("2.1, half the noise: smallest and largest F", "3.2 7.4", [min(half), max(half)])
    unchanged = [low(at(s[c])["tuning"]) for s in C if s["key"][3] == "A" for c in CODES]
    say("2.1, Part VI's noise size left unchanged, 57.2 and 100 ohm um: smallest and largest F of 128 tuning slots", "9 10", [min(unchanged), max(unchanged)])
    say("2.1, 65 ohm um that fall with the root of the density", "44 44 7.1 7.1", both(C[7], lambda e: e["wave_left_percent"]) + both(C[7], lambda e: low(e["tests"]["x1"])))
    say("4.2, outputs at 0.85 ps, bit 0", "0.618 0.616 -147.0 -147.1", both(arm(1.0, 0.85), lambda e: e["size_bit0"]) + both(arm(1.0, 0.85), lambda e: e["angle_bit0"]))
    say("4.2, outputs at 0.85 ps, bit 1", "0.683 0.678 -90.6 -90.8", both(arm(1.0, 0.85), lambda e: e["size_bit1"]) + both(arm(1.0, 0.85), lambda e: e["angle_bit1"]))
    say("4.2, angle between the bits", "56 56 38 38", flat(both(arm(1.0, fr), lambda e: e["angle_bit1"] - e["angle_bit0"]) for fr in (0.85, 0.40)))
    say("6.1, contacts 220 and 50 nm: F; OR of the second code with 50 nm", "6.5 6.3 4.1 3.5 3.0", both(R1["M220"], lambda e: low(e["tests"]["x1"])) + both(R1["M50"], lambda e: low(e["tests"]["x1"])) + [R1["M50"]["second"]["tests"]["x1"]["F"]["OR"]])
    say("6.1, first new arm, and Part VI's cell with its ideal end", "14.2 12.8 9.9 8.9", both(R1["MC2"], lambda e: low(e["tests"]["x1"])) + both(R1["QB0"], lambda e: low(e["tests"]["x1"])))
    say("6.3, thresholds in place of two ports", "35.7 37.0 25.7 24.0", both(G["C0-85"], smallest(1)) + both(G["C0-40"], smallest(1)))
    say("6.3, lowest density of the second code at 0.40 ps and twice the noise", "0.096", [q["A40-G-40"]["second"]["tests"]["x2"]["density"]])
    say("7.1, three arms, random bits alone", "30.0 28.9 19.9 20.4", flat(both(G[k], lambda e: e["tests"]["random bits, x1"]["F"]) for k in ("G3-85", "G3-40")))
    say("8.3, near-empty cells of the second code at 0.40 ps and twice the noise", "0.012 0.064 0.004",
        [S["ACC-40"]["second"]["tests"]["Part V's sequence, noise of the stage: as the read's, x2"]["density"], S["ACC-40"]["second"]["tests"]["hold over 96 slots, noise of the stage: as the read's, x2"]["density"],
         min(t["density"] for t in of_kind(G["G3-40"]["second"], 2))])
    say("10.2, distance of the output from a straight line", "0.19 0.10", [max(both(arm(1.0, fr), lambda e: e["largest_distance_from_a_straight_line"])) for fr in (0.85, 0.40)])
    say("10.4, uncorrected, both codes together at 0.85 ps", "309 2,000", [sum(ladder(0.85, 0.7, "uncorrected", 1)[:2]), 2 * ladder(0.85, 0.7, "uncorrected", 1)[2]])
    say("Table B2, note: first code, slots really read", "0 0 0 11 10 10 1 0 3 0 0 0", flat(three(R1[k]["first"]["tests"]["x2"]["wrong"]) for k in ("QB0", "M50", "M220", "MC2")))


def at_clocks(s):
    return [c["clock"] for c in s["first"]["clocks"]]


if __name__ == "__main__":
    codes()
    n = len(wrong)
    print("The recount against the codes' own result files")
    for k, t in tally.items():
        print("  %-34s %5d whole numbers, %5d decimal numbers, largest relative difference %.1e" % (k, t["whole"], t["decimal"], t["largest"]))
    print("  together: %d whole and %d decimal numbers; differences: %d" % (sum(t["whole"] for t in tally.values()), sum(t["decimal"] for t in tally.values()), n))
    paper()
    print("The recount against the paper as printed\n  %s" % PAPER["text"])
    print("  numbers compared: " + ", ".join("%s %d" % (k, v) for k, v in printed.items()))
    print("  together: %d numbers; differences: %d" % (sum(printed.values()), len(wrong) - n))
    for w in wrong:
        print("  DIFFERENT  " + w)
    sys.exit(1 if wrong else 0)
