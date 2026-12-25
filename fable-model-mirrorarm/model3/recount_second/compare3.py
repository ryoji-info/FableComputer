# -*- coding: utf-8 -*-
"""Step 3: every entry of the driver's two result files against recount3_second.json.  Whole numbers, texts and yes/no must be equal; other numbers may differ by rounding.
Entries that only one side has are listed by name, so that nothing is passed over in silence."""
import collections, json, math, os, time

import numpy as np

import reader3 as R

ME = json.load(open(os.path.join(R.HERE, "recount3_second.json"), encoding="utf-8"))
P1 = json.load(open(os.path.join(R.SECOND, "result3_second.json"), encoding="utf-8"))
P2 = json.load(open(os.path.join(R.SECOND, "c2_result3_second.json"), encoding="utf-8"))
TOL = 1e-7
n = collections.Counter()
worst = collections.defaultdict(lambda: (0.0, None))
differ, only_driver, only_me = [], collections.Counter(), collections.Counter()


def cmp(a, b, where, group):
    """a: driver, b: recount"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                cmp(a[k], b[k], where + "." + k, group)
            else:
                only_driver[group + ": " + where.split("|")[-1] + "." + k] += 1
        for k in b:
            if k not in a:
                only_me[group + ": " + where.split("|")[-1] + "." + k] += 1
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            differ.append((where, "length", len(a), len(b))); n["length differs"] += 1
        for i, (p, q) in enumerate(zip(a, b)):
            cmp(p, q, where + "[%d]" % i, group)
    elif isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str):
        n["texts, yes/no, empty"] += 1
        if a != b:
            differ.append((where, "text", a, b))
    elif isinstance(a, int) and isinstance(b, int):
        n["whole numbers"] += 1
        if a != b:
            differ.append((where, "whole", a, b))
    else:
        n["other numbers"] += 1
        d = abs(a - b)
        if d > worst[group][0]:
            worst[group] = (d, where)
        if not d <= TOL * max(1.0, abs(b)):
            differ.append((where, "number", a, b))


def rename(d, m, drop=()):
    return {m.get(k, k): v for k, v in d.items() if k not in drop}


SETMAP = dict(wrong_level_tuning="wrong_level_tuning_with_noise", speed_with_noise_tuning="speed_tuning_with_noise", density_min_with_noise_tuning="density_min_tuning_with_noise", noise_free_loop_rows="tests_without_noise")
NAMES = {"C0: A85-G-85": "C0-85", "C0: A40-G-40": "C0-40"}
TESTMAP = dict(slots_per_level="levels_seen", update_of_slot_0="slot_0")


def tests_side_by_side(td, tm, name, group):
    key = lambda t: (t["kind"] if not name.startswith("C0") else "x", t["noise_scale"], t["s_stage"])
    D, M = {}, {}
    for t in td:
        assert key(t) not in D; D[key(t)] = t
    for t in tm:
        M.setdefault(key(t), []).append(t)
    if set(D) != set(M):
        differ.append((name, "batches", sorted(map(str, set(D) - set(M))), sorted(map(str, set(M) - set(D)))))
    for k in D:
        if k in M:
            t = rename(D[k], TESTMAP, drop=("kind",) if name.startswith("C0") else ())
            m = dict(M[k][0]); m.pop("kind") if name.startswith("C0") else None
            if "wrong" in t and "wrong" in m:                       # an output that one side names once more under another name
                for q in set(t["wrong"]) - set(m["wrong"]):
                    only_driver["%s: wrong.%s" % (group, q)] += 1
                t["wrong"] = {q: v for q, v in t["wrong"].items() if q in m["wrong"]}
            cmp(t, m, "%s|test %s" % (name, " ".join(map(str, k))), group + " tests")


def compare_sets(P, label):
    M = {s["name"]: s for s in ME["sets"]}
    seen = []
    for s in P["sets"]:
        nm = NAMES.get(s["name"], s["name"]); m = M[nm]; seen.append(nm)
        d = rename(s, SETMAP, drop=("tests", "clocks", "name", "arms", "rows_of", "tests_without_noise", "part_VI_read", "part_VI_read_at_42864"))
        d.pop("tests_without_noise", None)
        me = {k: v for k, v in m.items() if k not in ("tests", "clocks", "name", "arms", "rows_of", "tests_without_noise", "part_VI_read")}
        cmp(d, me, nm + "|set", label + nm.split("-")[0])
        cmp([a["W_over_W0"] for a in s["arms"]], [a["W_over_W0"] for a in m["arms"]], nm + "|widths", label + nm.split("-")[0])
        tests_side_by_side(s["tests"], m["tests"], nm, label + nm.split("-")[0])
        if "noise_free_loop_rows" in s:
            tests_side_by_side(s["noise_free_loop_rows"], m["tests_without_noise"], nm, label + nm.split("-")[0] + " without noise")
        if "clocks" in s:
            for c, q in zip(s["clocks"], m["clocks"]):
                cmp(rename(c, dict(wrong_level_tuning="wrong_level_tuning_with_noise", wrong_tuning="wrong_tuning_with_noise")), q, "%s|clock %.3f" % (nm, c["clock"]), label + "HS clocks")
        if "part_VI_read" in s:
            for p, q in ((s["part_VI_read"], m["part_VI_read"][0]), (s["part_VI_read_at_42864"], m["part_VI_read"][1])):
                for o in ("SUM", "CARRY", "OR"):
                    cmp(p["margin"][o], q["frozen"][o]["margin"], nm + "|Part VI margin", label + "C0 Part VI's read"); cmp(p["F_tuning"][o], q["tuning"][o]["F"], nm + "|Part VI F tuning", label + "C0 Part VI's read")
                p6.append((nm, p))
    print(label, "sets compared:", len(seen), seen)


p6 = []
compare_sets(P1, "part 1 file, ")
compare_sets(P2, "part 2 file, ")

# ------------------------------------------------------------------------------------------------ the analogue unit
A, B = P2["analogue"], ME["analogue"]
T = {(t["arm_type"], t["W_over_W0"], t["friction_ps"]): t for t in B["tables"]}
for t in A["tables"]:
    cmp(t, T[t["arm_type"], t["W_over_W0"], t["friction_ps"]], "table %s %s %s|" % (t["arm_type"], t["arm"], t["friction_ps"]), "tables")
assert len(A["tables"]) == len(T)


def side(LD, LM, key, name, m={}):
    D, M = ({key(q): q for q in L} for L in (LD, LM)); assert len(D) == len(LD) and len(M) == len(LM)
    if set(D) != set(M):
        differ.append((name, "cases", sorted(map(str, set(D) - set(M))), sorted(map(str, set(M) - set(D)))))
    for k in D:
        if k in M:
            d, q = rename(D[k], m, drop=("per_point", "misses")), {a: b for a, b in M[k].items() if a != "misses"}
            cmp(d, q, "%s %s|" % (name, k), name)
            if "misses" in D[k]:
                f = lambda L: sorted((round(x["x_A"], 6), round(x["x_B"], 6), x["times"]) for x in L)
                n["lists of misses"] += 1
                if f(D[k]["misses"]) != f(M[k]["misses"]):
                    differ.append(("%s %s" % (name, k), "misses", f(D[k]["misses"]), f(M[k]["misses"])))
    return len(D)


print("Q1", side(A["Q1"], B["Q1"], lambda q: (q["friction_ps"], q["noise_scale"]), "Q1"), "Q2", side(A["Q2"], B["Q2"], lambda q: (q["friction_ps"], q["w"], q["sign_B"], q["variant"], q["noise_scale"]), "Q2", dict(mean_error="error_mean_in_y")),
      "Q3", side(A["Q3"], B["Q3"], lambda q: (q["friction_ps"], q["grid"], q["arm"], q["w"], q["variant"], q["noise_scale"]), "Q3", dict(mean_error="error_mean_in_y")))

print("\n", time.strftime("%Y-%m-%d %H:%M:%S"), dict(n))
print("largest difference of a number that is not whole, per group:")
for k, (d, w) in sorted(worst.items()):
    print("  %-45s %.2e  %s" % (k, d, w))
print("\nentries that differ:", len(differ))
for q in differ:
    print("  ", str(q)[:260])
print("\nentries only in the driver's files:")
for k, c in sorted(only_driver.items()):
    print("  %4d x %s" % (c, k))
print("\nentries only in the recount:")
for k, c in sorted(only_me.items()):
    print("  %4d x %s" % (c, k))
print("\nPart VI's read, as the driver's file gives it:")
for nm, p in p6[:4]:
    print("  ", nm, json.dumps(p)[:900])
json.dump(dict(counts=dict(n), largest={k: v[0] for k, v in worst.items()}, differ=[[str(x) for x in q] for q in differ]), open(os.path.join(R.HERE, "compare3.json"), "w", encoding="utf-8"), indent=1)
