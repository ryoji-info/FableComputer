# -*- coding: utf-8 -*-
"""Step 4, first part: the book-keeping of the rows of ..\\second\\rows against the PLAN (sections 5 and C, plan_values.json, mirror\\design_choice.json) and against ROWS.md.
What is taken from the plan's own files here: clocks, number of pairs, widths, lengths, slots.  Writes check_rows.json."""
import collections, hashlib, json, os, sys

import numpy as np

import rowsio as IO

H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, ".."); S2 = os.path.join(M, "second"); T = []
js = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); sha = lambda *p: hashlib.sha256(open(os.path.join(*p), "rb").read()).hexdigest()


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=str(detail))); print(("ok      " if ok else "FAILED  ") + name + ": " + str(detail), flush=True)


ROWS = IO.load_all(); PV = js(M, "common", "plan_values.json"); DC = js(M, "mirror", "design_choice.json")
clocks = {s["name"]: s["clocks"] for s in PV["sets_with_noise"]}
for s in ("QB0", "QB150", "QV150"):
    clocks[s + "p"] = clocks[s]
for d in DC["designs"]:
    clocks[d["name"]] = d["clocks"]
rec = {s["name"]: s for s in js(H, "recount_second.json")["sets"]}
print("rows: %d in %d files" % (len(ROWS), len(IO.FILES)))

# ---- 1. number of rows per set, clock and noise scale
cnt = collections.Counter((r["set"], r["what"], r["scale"], r["clock"]) for r in ROWS); want = {}
for s, cl in clocks.items():
    for c in cl:
        want[(s, "tune", 0, c)] = 2; want[(s, "tune", 1, c)] = 2 * PV["rows"]["tuning_pairs_with_noise"]
    c = rec[s]["chosen_clock"]; want[(s, "test", 1, c)] = 2 * PV["rows"]["test_pairs"]["1"]; want[(s, "test", 2, c)] = 2 * PV["rows"]["test_pairs"]["2"]
    t1 = next(t for t in rec[s]["test"] if t["noise_scale"] == 1)
    if any(t1["wrong"].values()) or t1["rows_failed"]:
        want[(s, "less", 0.5, c)] = 2 * PV["rows"]["step_4b_pairs"]["0.5"]
bad = {k: (cnt.get(k, 0), want.get(k, 0)) for k in set(cnt) | set(want) if cnt.get(k, 0) != want.get(k, 0)}
test("number of rows per set, clock and noise scale", not bad, "%d batches with %d rows as the plan asks%s" % (len(want), sum(want.values()), "" if not bad else "; not as asked: %s" % bad))
g = collections.defaultdict(set); twice = 0
for r in ROWS:
    k = (r["set"], r["what"], r["scale"], r["clock"]); twice += (r["pair"], r["arm"]) in g[k]; g[k].add((r["pair"], r["arm"]))
bad = [k for k, v in g.items() if v != {(p, a) for p in range(want[k] // 2) for a in "AB"}]
test("pairs numbered from 0, both arms of every pair, no row twice", not bad and not twice, "%d batches; wrong ones %s, rows twice %d" % (len(g), bad, twice))
test("test rows at the clock that rule 9 chooses", all(k[3] == rec[k[0]]["chosen_clock"] for k in cnt if k[1] != "tune"), {s: rec[s]["chosen_clock"] for s in clocks})

# ---- 2. seeds
SN = dict(QB0=0, QB150=1, QV150=2, M50=3, M220=4, MC2=6, QB0p=7, QB150p=8, QV150p=9, MC1=10); kind = {("tune", 1): 0, ("test", 1): 1, ("test", 2): 2, ("less", 0.5): 3}
noisy = [r for r in ROWS if r["scale"] != 0]; seeds = [r["seed"] for r in noisy]
test("every seed used once", len(set(seeds)) == len(seeds) and all(isinstance(x, int) for x in seeds), "%d rows with noise, %d different seeds; the %d rows without noise have none: %s" % (len(seeds), len(set(seeds)), len(ROWS) - len(noisy), all(r["seed"] is None for r in ROWS if r["scale"] == 0)))
f = lambda r: 700000000 + 10000000 * SN[r["set"]] + 1000000 * kind[(r["what"], r["scale"])] + 10000 * clocks[r["set"]].index(r["clock"]) + 10 * r["pair"] + (r["arm"] == "B")
bad = [(r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"], r["seed"], f(r)) for r in noisy if r["seed"] != f(r)]
test("seeds follow the formula of ROWS.md", not bad, "%d of %d%s" % (len(noisy) - len(bad), len(noisy), "" if not bad else "; first other one %s" % (bad[0],)))
OLD = {}
for n in ("tune_02.json", "test_04.json"):
    d = js(S2, "rows_wrong_K", n); OLD[n] = d
old1 = {r["seed"] for d in OLD.values() for r in d["rows"] if r["set"] == "MC1" and r["seed"] is not None}
test("MC1 was run again with new seeds", not old1 & set(seeds), "%d seeds of the wrong rows of MC1, %d of them used again" % (len(old1), len(old1 & set(seeds))))

# ---- 3. noise scale and width
w0 = PV["widths_um"]; w = {0: None, 1: w0["thermal"], 2: w0["twice_thermal_noise"], 0.5: w0["half_noise"]}
bad = [r for r in ROWS if (r["W_um"] is None) != (r["scale"] == 0) or (r["scale"] != 0 and abs(r["W_um"] - w[r["scale"]]) > 1e-12)]
test("width of every row belongs to its noise scale", not bad and all(abs(w[s] - 0.686 / s ** 2) < 1e-12 for s in (1, 2, 0.5)), "%d rows, %d wrong; %s" % (len(ROWS), len(bad), collections.Counter((r["scale"], r["W_um"]) for r in ROWS)))

# ---- 4. the job files (what was asked of the graphics card) against the rows
keys = ("set", "what", "clock", "scale", "pair", "arm", "seed", "W_um"); n = 0; bad = []
for b in IO.FILES:
    j = b.replace("_MC2.json", ".job.json").replace(".json", ".job.json") if "_MC2" not in b else b.replace("_MC2.json", ".job.json"); p = os.path.join(S2, "rows_wrong_K" if "_MC2" in b else "rows", j)
    job = [r for r in js(p)["rows"] if "_MC2" not in b or r["set"] == "MC2"]; here = [r for r in ROWS if r["file"] == b]; n += len(job)
    if len(job) != len(here) or any(any(a[k] != c[k] for k in keys) for a, c in zip(job, here)):
        bad.append(b)
test("job files and row files name the same rows in the same order", not bad and n == len(ROWS), "%d rows in %d files; files that differ %s" % (n, len(IO.FILES), bad))

# ---- 5. what the files say of the runs
MM = PV["model"]["lengths_nm"]; main = [MM["S"], MM["gap"], MM["S"]]; dl = {d["name"]: [d["lengths_nm"][k] for k in ("outer_S", "gap", "inner_S")] for d in DC["designs"]}; out = []
for b, x in IO.FILES.items():
    here = [r for r in ROWS if r["file"] == b]; sets = sorted({r["set"] for r in here}); mir = [r for r in here if "Z_ends" in r]; qu = [r for r in here if "Z_ends" not in r]
    for q in x["runs"]:
        L = q["lengths_nm"]
        if q["geometry"] == "quarter":
            ok = L == main and {r["set"] for r in qu} <= {"QB0", "QB150", "QV150", "QB0p", "QB150p", "QV150p"} and q["rows"] == len(qu) and q["cells"] == 240
        else:
            names = {r["set"] for r in mir}; h = dl[sorted(names)[0]] if names <= set(dl) else main
            ok = L == h + h[::-1] and (names <= set(dl) or not names & set(dl)) and (q["rows"] == len(mir) or "_MC2" in b and q["rows"] == 2 * len(mir)) and q["cells"] == 480
        out.append((b, q["geometry"], q["rows"], q["cells"], q["m"], q["m_needed"], q["nsteps"], ok, L))
        ok2 = q["m"] >= q["m_needed"] and abs(q["dt"] * q["m"] * 2 - 1 / PV["model"]["f0"]) < 1e-9; out[-1] += (ok2, q["dt"])
for o in out:
    print("     ", o)
test("lengths, number of cells and geometry of every run", all(o[7] for o in out), "%d runs; quarter cell 240 cells, mirrored arm 480 (both halves); main lengths %s nm; MC1 and MC2 inner S 255, gap 50, outer S 110 nm on each side" % (len(out), main))
steps = {o[6] * o[-1] for o in out}; T0 = 1 / PV["model"]["f0"]
test("time step and length of the runs", all(o[8] for o in out) and all(16 * IO.SLOT + max(IO.ENDS) <= x for x in steps), "step %.10f = T0/%d in all runs (T0 = 1/f0), stable limit needs at least T0/(2 x %d); runs last %s time units, the last read ends at %.3f" % (out[0][-1], round(T0 / out[0][-1]), max(o[5] for o in out), sorted("%.3f" % x for x in steps), 16 * IO.SLOT + max(IO.ENDS)))
bad = [r["file"] for r in ROWS if ("Z_ends" in r) != (r["set"][0] == "M")]
test("mirrored arms, and only they, have phasors of two ends", not bad, "%d rows with two ends, %d without" % (sum("Z_ends" in r for r in ROWS), sum("Z_ends" not in r for r in ROWS)))
mx = max(float(np.nanmax(np.abs(IO.arm_output(r) - IO.cz(r["Z"])))) for r in ROWS if "Z_ends" in r and np.isfinite(IO.cz(r["Z"])).any())
test("stored output of a mirrored arm is (right - left)/2 of its two ends", mx < 2e-12, "largest difference %.1e" % mx)

# ---- 6. rows of MC2 taken over from the run whose MC1 rows were wrong
for n, b in (("tune_02.json", "tune_02_MC2.json"), ("test_04.json", "test_04_MC2.json")):
    a = [r for r in OLD[n]["rows"] if r["set"] == "MC2"]; c = js(S2, "rows", b); s = sha(S2, "rows_wrong_K", n)
    test("rows of MC2 in %s are those of rows_wrong_K\\%s" % (b, n), a == c["rows"] and s in c["note"], "%d rows, equal in every key: %s; the file named in its note is this one: %s" % (len(a), a == c["rows"], s in c["note"]))

# ---- 7. designs of lane C as the driver wrote them down
D2 = js(S2, "designs_C.json"); print("designs_C.json:", json.dumps(D2)[:900])

# ---- 8. failed rows
fail = [r for r in ROWS if r["failed"]]; c = collections.Counter((r["set"], r["scale"]) for r in fail)
test("no failed row at the thermal noise, at half of it or among the tuning rows", all(r["scale"] == 2 for r in fail), "%d failed rows, all at twice the noise: %s" % (len(fail), {k[0]: v for k, v in sorted(c.items())}))
slots = collections.defaultdict(list)
for r in fail:
    slots[r["set"]].append(int(r["failed_at"] // IO.SLOT))
for s in slots:
    print("      %-7s failed in slot: %s" % (s, dict(sorted(collections.Counter(slots[s]).items()))))
bits = {"A": [int(x) for x in "00001010010111110"], "B": [int(x) for x in "00100011101100110"]}
cb = collections.defaultdict(collections.Counter)
for r in fail:
    k = int(r["failed_at"] // IO.SLOT); ph = r["failed_at"] - k * IO.SLOT; cb[r["set"]][(bits[r["arm"]][k], "drive on" if ph < 0.8 * IO.SLOT + 4 else "drive off")] += 1
for s in cb:
    print("      %-7s bit of the slot, clock's window: %s" % (s, dict(cb[s])))
json.dump(dict(tests=T, failed_in_slot={s: sorted(v) for s, v in slots.items()}, files=IO.FILES), open(os.path.join(H, "check_rows.json"), "w"), indent=1)
print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
