# -*- coding: utf-8 -*-
"""Does drive2.py find its way through the whole plan?  Nothing is run on the graphics card: the batches are replaced by MADE-UP rows (this morning's held states plus random numbers).
They feed the book-keeping only.  No value that comes out of them is printed or kept.
Tested: rows built, stored, read; choice of the clocks; frozen axes; test rows; step 4b only where the test rows at the plain noise size show a wrong output; rows that fail; the case that no clock
is admissible; a second call; the layout of result_second.json; and the second read (read_again.py) against the driver's.
usage: python t_book.py"""
import contextlib
import io
import json
import os
import shutil
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
TMP = os.path.join(HERE, "rows_made_up"); os.environ["DRIVE2_ROWS"] = TMP
import numpy as np
import drive2 as D2
import read_again as RA

H = {}
for r in json.load(open(os.path.join(HERE, "..", "second", "held_second.json"), encoding="utf-8"))["rows"]:
    if r["cells"] == 240 and r["variant"] == "main" and not r["blown_up"]:
        H[r["design"], float(r["contact"]), r["clock"], r["bit"]] = (np.array([complex(*z) for z in r["Z"]]), r["umax"])


def held(d, R, c, b):
    R = {65.0: 57.2}.get(float(R), float(R))
    if (d, R, c, b) in H:
        return H[d, R, c, b]
    return tuple(0.5 * x + 0.5 * y for x, y in zip(H[d, R, 0.100, b], H[d, R, 0.140, b]))                  # 0.120 without a contact


CALLS, DEAD, LOUD, FAST = [], set(), {}, set()                               # LOUD: more noise in some sets, so that outputs go wrong; FAST: sets whose fluid is too fast at every clock


def made_up(cmd, **kw):
    fn = cmd[-1]; job = json.load(open(fn, encoding="utf-8")); rows = []; CALLS.append((os.path.basename(fn), len(job["rows"])))
    for i, r in enumerate(job["rows"]):
        g = np.random.default_rng([5, r["seed"] or i]); amp = r["noise"] * LOUD.get(r["set"], 0.1); Z = [held(r["design"], r["R"], r["clock"], b)[0] + amp * (g.standard_normal(5) + 1j * g.standard_normal(5)) for b in D2.BITS[r["arm"]]]
        u = max(held(r["design"], r["R"], r["clock"], b)[1] for b in (0, 1)) + r["noise"] + (0.4 if r["set"] in FAST else 0); dead = (r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"]) in DEAD
        if dead:
            u = float("nan"); Z = [z if k < 9 else z * float("nan") for k, z in enumerate(Z)]
        rows.append(dict(r, Z=[[[x.real, x.imag] for x in z] for z in Z], umax=u, umax_x0=u, umax_run=u, umax_slot=[u] * 17, density_min=0.0 if dead else 0.5, failed=dead))
    json.dump(dict(rows=rows), open(fn.replace(".job.json", ".json"), "w")); return types.SimpleNamespace(returncode=0)


ok = True


def tell(text, x):
    global ok
    ok &= bool(x); print("%s  %s" % ("yes" if x else "NO ", text), flush=True)


def mute(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


def everything():
    """the driver's own order of work"""
    S = D2.SETS; mute(D2.run, "tune", [x for s in S.values() for x in D2.tuning_rows(s)]); mute(D2.freeze); fz = D2.frozen(); mute(D2.run, "test", [x for n, s in S.items() for x in D2.test_rows(s, fz[n]["clock"])])
    D = D2.stored(); who = [n for n, s in S.items() if D2.needs_less(D, s, fz[n])]; mute(D2.run, "less", [x for n in who for x in D2.less_rows(S[n], fz[n]["clock"])]); rec = D2.result(); json.dump(rec, open(os.path.join(TMP, "result_second.json"), "w"))
    return fz, who, json.load(open(os.path.join(TMP, "result_second.json")))


def clean():
    if os.path.isdir(TMP):
        shutil.rmtree(TMP)


clean(); D2.subprocess = types.SimpleNamespace(run=made_up, STDOUT=-2)
try:
    LOUD.update({"D_150": 12.0, "N_150": 1.2}); fz, who, rec = everything(); n = [c for c in CALLS]
    t = sum(k for f, k in n if f.startswith("tune")); e = sum(k for f, k in n if f.startswith("test")); l = sum(k for f, k in n if f.startswith("less"))
    tell("tuning rows %d, test rows %d, step 4b %d for %d set(s); largest batch %d rows" % (t, e, l, len(who), max(k for f, k in n)), t == 1134 and e == 3328 and l == 256 * len(who) and max(k for f, k in n) <= 768)
    by = {s["set"]: s for s in rec["sets"]}; tell("14 sets, clocks as in the plan", len(by) == 14 and all([c["clock"] for c in by[n]["clocks"]] == D2.SETS[n]["clocks"] for n in by))
    wr1 = {n: [y for y in s["test"] if y["noise_scale"] == 1] for n, s in by.items()}
    tell("step 4b only for sets with a wrong output at the plain noise size: %s" % ", ".join(who), len(who) >= 1 and all((max(y[0]["wrong"].values()) > 0) == (n in who) for n, y in wr1.items() if y))
    tell("slots: 128 per tuning clock; tests 1,024 and 1,024 (and 512, 512 without a contact); step 4b 1,024 and 1,024", all(c["slots_tuning"] == 128 for s in by.values() for c in s["clocks"]) and all([(y["noise_scale"], y["slots"]) for y in s["test"]] ==
         ([] if s["noise_rule"] == "A" else [(1, 1024), (2, 1024)] + ([(3, 512), (4, 512)] if s["R"] == 0 else []) + ([(0.5, 1024), (0.25, 1024)] if n in who else [])) for n, s in by.items()))
    tell("works: no wrong output at the plain size; null for rule A", all(s["works"] is (None if s["noise_rule"] == "A" else max(wr1[n][0]["wrong"].values()) == 0) for n, s in by.items()))
    want = ["design", "R", "law", "R_bit0", "R_bit1", "noise_rule", "A_n", "clocks", "chosen_clock", "chosen_note", "test", "works"]; wc = ["clock", "read_end", "size0", "size1", "angle_deg", "wave_unequal", "margin", "F", "wrong_tuning", "slots_tuning", "wrong_noise_free", "speed_thermal", "speed_noise_free", "slowest_wave", "rows_failed", "admissible", "why_not"]
    wt = ["noise_scale", "A_n", "pairs", "slots", "wrong", "lowest_right", "F", "speed", "rows_failed"]
    tell("every key of result_schema.md is there", all(k in s for s in rec["sets"] for k in want) and all(k in c for s in rec["sets"] for c in s["clocks"] for k in wc) and all(k in y for s in rec["sets"] for y in s["test"] for k in wt) and rec["code"] == "second" and rec["made_by"] == "driver")
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        same = RA.main(TMP, os.path.join(TMP, "result_second.json"))
    tell("second read against the driver's: " + b.getvalue().split(";")[0].replace("second read: ", ""), same)
    if not same:
        print(b.getvalue()[:3000])
    k = len(CALLS); everything(); tell("a second call runs nothing again and keeps the choice", len(CALLS) == k)
    mute(D2.tables, rec); tell("the tables are written without an error", True)
    st = D2.SETS["N_100"]; old = st["A_n"]; st["A_n"] = 0.02
    try:
        mute(D2.run, "tune", D2.tuning_rows(st)); tell("a changed noise size is refused", False)
    except SystemExit as x:
        tell("a changed noise size is refused", "another seed or noise size" in str(x))
    st["A_n"] = old
    for text, dead, fast in (("a noisy tuning row of N_20 at 0.200 fails", ("N_20", 0.200, "tune", 1, 3, "B"), ()), ("a noise-free row of N_20 at 0.200 fails", ("N_20", 0.200, "tune", 0, 0, "A"), ()), ("a test row of D_57.2 at the plain noise fails", None, ()), ("no clock of N_57.2 is admissible", None, ("N_57.2",))):
        clean(); CALLS.clear(); DEAD.clear(); LOUD.clear(); FAST.clear(); FAST.update(fast)
        if dead:
            DEAD.add(dead)
        elif not fast:
            DEAD.add(("D_57.2", by["D_57.2"]["chosen_clock"], "test", 1, 5, "A")); DEAD.update({("D_57.2", c, "test", 1, 5, "A") for c in D2.SETS["D_57.2"]["clocks"]})
        fz, who, rec = everything(); s = {x["set"]: x for x in rec["sets"]}; b = io.StringIO()
        with contextlib.redirect_stdout(b):
            same = RA.main(TMP, os.path.join(TMP, "result_second.json"))
        if dead:
            c = [x for x in s["N_20"]["clocks"] if x["clock"] == 0.200][0]; good = not c["admissible"] and c["rows_failed"] == 1 and "N_20, clock 0.200" in c["why_not"] and s["N_20"]["chosen_clock"] != 0.200
        elif not fast:
            y = [x for x in s["D_57.2"]["test"] if x["noise_scale"] == 1][0]; good = y["rows_failed"] == 1 and y["slots"] == 1008 and s["D_57.2"]["works"] is False and "D_57.2" in who
        else:
            good = s["N_57.2"]["chosen_note"] == "none admissible, best one anyway" and not any(c["admissible"] for c in s["N_57.2"]["clocks"])
        mute(D2.tables, rec); tell(text + ": named, not hidden; the choice and the read go through; the second read agrees", good and same)
        if not same:
            print(b.getvalue()[:3000])
finally:
    clean()
print("made-up rows removed; " + ("passed" if ok else "FAILED")); sys.exit(0 if ok else 1)
