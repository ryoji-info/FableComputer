# -*- coding: utf-8 -*-
"""T8, extra: does the driver find its way through the WHOLE plan (two designs, five contacts, two noise rules, all clocks, noise once to four times)?
Nothing is run on the graphics processor.  The batches are replaced by MADE-UP rows: the held states of step 1 plus random numbers of the size of the noise at rest.
They only feed the book-keeping of drive_rows.py.  No value that comes out of them is printed or kept: it would be an estimate, not a result.
usage: python t8_whole_plan.py"""
import contextlib, io, json, os, shutil, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import drive_rows as DR

OUT = os.path.join(HERE, "rows_made_up"); H = {}
for r in json.load(open(os.path.join(HERE, "held_second.json"), encoding="utf-8"))["rows"]:
    if r["cells"] == 240 and r["variant"] == "main" and not r["blown_up"]:
        H[r["design"], float(r["contact"]), r["clock"], r["bit"]] = (np.array([complex(*z) for z in r["Z"]]), r["umax"])
K = {(float(r["contact"]), r["bit"]): r["k_all_read_ends"] for r in json.load(open(os.path.join(HERE, "rest_second.json"), encoding="utf-8"))["rows"] if r["noise_multiple"] == 1}


def held(k, R, c, b):
    if (k, R, c, b) in H:
        return H[k, R, c, b]
    lo, hi = (0.100, 0.140); w = (c - lo) / (hi - lo); assert k == "N" and lo < c < hi            # 0.120 without a contact is not among the held clocks: halfway between its neighbours
    return tuple((1 - w) * x + w * y for x, y in zip(H[k, R, lo, b], H[k, R, hi, b]))


CALLS = []; DEAD = set()          # rows (contact, clock, kind, pair, arm) that shall look as if they had blown up


def made_up(cmd, **kw):
    """stands in for the job on the graphics processor: reads the job file, writes the result file in the driver's own format"""
    fn = cmd[-1]; job = json.load(open(fn, encoding="utf-8")); rows = []; CALLS.append(len(job["rows"]))
    for i, r in enumerate(job["rows"]):
        bits = DR.BITS[r["arm"]]; g = np.random.default_rng([7, r["seed"] or i]); Z = []
        for b in bits:
            z, u = held(r["design"], float(r["contact"]), r["clock"], b); Z.append(z + r["noise"] * K[float(r["contact"]), b] * (g.standard_normal() + 1j * g.standard_normal()))
        u = max(held(r["design"], float(r["contact"]), r["clock"], b)[1] for b in (0, 1)) + 2 * r["noise"]
        dead = (r["contact"], r["clock"], r["kind"], r["pair"], r["arm"]) in DEAD
        if dead:
            u = float("nan"); Z = [z if s < 9 else z * float("nan") for s, z in enumerate(Z)]
        rows.append(dict(r, umax=u, umax_x0=u, bad=dead, Z=[[[x.real, x.imag] for x in z] for z in Z]))
    json.dump(dict(rows=rows), open(fn.replace(".job.json", ".json"), "w")); return types.SimpleNamespace(returncode=0)


ok = True


def check(text, x):
    global ok
    ok &= bool(x); print("%-118s %s" % (text, "yes" if x else "NO"), flush=True)


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
DR.subprocess = types.SimpleNamespace(run=made_up, STDOUT=-2)
t = DR.table(os.path.join(HERE, "table_example.json")); t["out"] = OUT; mute = lambda: contextlib.redirect_stdout(io.StringIO())
try:
    tr = DR.tuning_rows(t)
    with mute():
        DR.run(t, "tune", tr); D = DR.results(t); tc = DR.test_clocks(t, D)
    check("tuning rows of the plan built, stored and read back: %d rows in %d batch(es)" % (len(tr), len(CALLS)), len(tr) == len(D) == 664)
    ch = DR.choices(t, D); want = {(k, r, a) for a, x in t["designs"].items() for k, y in x.items() for r in y}
    check("a table of clocks and a choice for every design, contact and noise rule: %d" % len(ch), set(ch) == want and len(want) == 9)
    check("every clock of the plan is in its table", all([x["clock"] for x in res] == t["clocks"][k][DR.ck(r)] for (k, r, a), (res, c) in ch.items()))
    check("128 slots counted per tuning clock", all(x["n"] == 128 and x["pairs"] == 8 for res, c in ch.values() for x in res))
    good = True
    for res, c in ch.values():                                                  # rule 9 written out once more, without the driver's function
        adm = [x for x in res if x["umax_tune"] <= 0.386 and min(x["slowest"]) >= 0.429 and min(x["margins"]) > 0 and not x["dead"]]
        best = sorted(adm or res, key=lambda x: -min(x["F"][0], x["F"][1]))[0]; good &= best["clock"] == c["clock"] and bool(c["marked"]) == (not adm)
    check("rule 9 written out a second time chooses the same clocks", good)
    te = DR.test_rows(t, tc); n0 = len(CALLS)
    with mute():
        DR.run(t, "test", te)
    D = DR.results(t); check("test rows at the chosen clocks built, stored and read back: %d rows in %d batches" % (len(te), len(CALLS) - n0), len(te) == 2048 and len(D) == 664 + 2048)
    with mute():
        rec = DR.read(t)
    n = {(x["design"], float(x["contact"])): [(y["noise"], y["n"]) for y in x["rows"]] for x in rec["test"]}
    check("slots counted in the test rows: 1,024 and 1,024 with a contact, 1,024, 1,024, 512, 512 without", all(v == ([(1, 1024), (2, 1024), (3, 512), (4, 512)] if k[1] == 0 else [(1, 1024), (2, 1024)]) for k, v in n.items()) and len(n) == 7)
    check("the test rows are read at the read end chosen on the tuning rows", all(x["t_r"] == [c for c in rec["choice"] if (c["design"], c["contact"], c["rule"]) == (x["design"], x["contact"], "B")][0]["t_r"] for x in rec["test"]))
    n1 = len(CALLS)
    with mute():
        DR.run(t, "tune", tr); DR.run(t, "test", te)
    check("a second call runs nothing again", len(CALLS) == n1)
    t["noise_size"]["B"]["57.2"] = 0.005
    try:
        with mute():
            DR.run(t, "tune", DR.tuning_rows(t))
        check("a changed noise size is refused in the same folder", False)
    except SystemExit as e:
        check("a changed noise size is refused in the same folder", "another folder" in str(e))
    for name, dead in (("a noisy tuning row", (20, 0.400, "x1", 3, "B")), ("a noise-free row", (20, 0.400, "nf", 0, "A"))):          # a row that blows up at the strongest clock
        shutil.rmtree(OUT); DEAD.clear(); DEAD.add(dead); t = DR.table(os.path.join(HERE, "table_example.json")); t["out"] = OUT; t["designs"] = dict(B=dict(N=[20]), A={})
        try:
            with mute():
                DR.run(t, "tune", DR.tuning_rows(t)); D = DR.results(t); res, c = DR.choices(t, D)["N", 20, "B"]; DR.run(t, "test", DR.test_rows(t, DR.test_clocks(t, D))); rec = DR.read(t)
            check("%s that blew up at the clock 0.400: this clock is not admissible, another one is chosen, the read goes through" % name, len(res) == 5 and [x["admissible"] for x in res if x["clock"] == 0.400] == [False] and c["clock"] != 0.400 and len(rec["test"]) == 1)
        except Exception as e:
            check("%s that blew up at the clock 0.400: %s: %s" % (name, type(e).__name__, e), False)
finally:
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
print("made-up rows removed; " + ("passed" if ok else "FAILED")); sys.exit(0 if ok else 1)
