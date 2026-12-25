# -*- coding: utf-8 -*-
"""Review, test 8: what both drivers do when stored rows are missing or failed.  Uses the made-up phasors and the two layouts of t4_reading.py (its text up to the comparison).
a) a part of the tuning rows is missing (a run that was stopped): one whole clock, or four of eight pairs of the best clock
b) a row blew up and holds NaN, and no clock of the set is admissible
c) a part of the test rows is missing.   Numpy only."""
import io, json, os, shutil, sys, contextlib, copy
import numpy as np
REV = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(REV, "t4_reading.py"), encoding="utf-8").read().split("# ---- compare")[0]
exec(compile(src, "t4_reading.py, first part", "exec"))
full = json.load(open(os.path.join(o2, "tune_01.json"))); ftest = json.load(open(os.path.join(o2, "test_01.json")))


def second(rows, test=None, R=100.0):
    json.dump(dict(rows=rows), open(os.path.join(o2, "tune_01.json"), "w")); json.dump(dict(rows=test if test is not None else ftest["rows"]), open(os.path.join(o2, "test_01.json"), "w"))
    f = io.StringIO()
    try:
        with contextlib.redirect_stdout(f):
            r = R2.read(T2)
    except Exception as ex:
        return "stops: %s %s" % (type(ex).__name__, ex), ""
    c = [x for x in r["choice"] if float(x["contact"]) == R][0]; t = [x for x in r["test"] if float(x["contact"]) == R]
    return "chooses %.2f, F %.2f, end_of_list %s, marked '%s', pairs %d, slots %d; test rows %s" % (c["clock"], c["min_F"], c["end_of_list"], c["marked"], c["pairs"], c["n"], [(x["noise"], x["n"], x["wrong"]) for x in t[0]["rows"]] if t else "none"), f.getvalue()


def words(s):
    return [l for l in s.splitlines() if any(w in l.lower().replace("admissible", "") for w in ("miss", "incomplete", "not stored", "fewer", "warning"))]


sel = lambda r, R, c: float(r["contact"]) == R and r["clock"] == c
print("second driver, set N 100 (right choice: 0.40, at the end of the list, 8 pairs, 128 slots)")
a, s = second(full["rows"]); print("  all rows:                       ", a)
a, s = second([r for r in full["rows"] if not sel(r, 100.0, 0.4)]); print("  clock 0.40 not stored:          ", a, "| a word about it:", words(s) or "none")
a, s = second([r for r in full["rows"] if not (sel(r, 100.0, 0.4) and r["pair"] > 4)]); print("  4 of 8 pairs of 0.40 not stored:", a, "| a word about it:", words(s) or "none")
a, s = second(full["rows"], [r for r in ftest["rows"] if not (float(r["contact"]) == 100.0 and r["pair"] > 40)]); print("  24 of 64 test pairs not stored: ", a, "| a word about it:", words(s) or "none")
print("second driver, set N 150 (no clock admissible, best one 0.40), one tuning row of a clock holds NaN and bad = true")
for c in (0.14, 0.32, 0.4):
    q = copy.deepcopy(full["rows"])
    for r in q:
        if sel(r, 150.0, c) and r["pair"] == 3 and r["arm"] == "A":
            r["bad"] = True; r["umax"] = float("nan"); r["Z"] = [[[float("nan")] * 2 for _ in zk] for zk in r["Z"]]
    a, s = second(q, R=150.0); print("  NaN at clock %.2f:" % c, a)
print("first driver, a tuning row is missing")
d = json.load(open(os.path.join(o1, "tune_0.json"))); k = [i for i, r in enumerate(d["job"]["rows"]) if r["tag"] == "N_R100_B_c0.400_A_t5"][0]
for n in ("Zre", "Zim", "umax", "slow0", "slow1", "dead"):
    d[n].pop(k)
d["job"]["rows"].pop(k); json.dump(d, open(os.path.join(o1, "tune_0.json"), "w"))
try:
    with contextlib.redirect_stdout(io.StringIO()):
        R1.choose(T1, o1)
    print("  goes on without a word")
except Exception as ex:
    print("  stops:", type(ex).__name__, ex)
for o in (o1, o2):
    shutil.rmtree(o, ignore_errors=True)
