# -*- coding: utf-8 -*-
"""Checks the rows of rows2_first.py without running them (numpy only):
1. number of rows of every set, clocks, noise sizes, seeds;
2. every set for every clock of its list: all seeds that any choice of clocks could use are different, and none is in Part VI's package (both codes, package_seeds.json) nor in this
   morning's rows at rest;
3. rows without a contact against those that control/source_rows.py builds (bits, levels, clock, noise, seed);
4. sets that this morning's driver knew (first/rows_first.py, with the new noise sizes in its table): its rows and mine are the same;
5. the seeds against the formulas written out again from plan_values.json;
6. the levels: the rest density of node 1 is 0.80 and 1.40 and the resistance of the two bits that of plan_values.json."""
import importlib.util, json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
P2 = F.P2; K = json.load(open(os.path.join(HERE, "package_seeds.json"), encoding="utf-8")); pack, morn = set(K["package"]), set(K["morning"]); bad = 0


def say(ok, text):
    global bad
    bad += not ok; print(("passed  " if ok else "FAILED  ") + text)


tune = F.tuning_rows(); print("tuning rows %d, of these noisy %d" % (len(tune), sum(r["noiseA"] > 0 for r in tune)))
tests, quarter = {}, {}
longest = max(len(s.clocks) for s in F.SETS)
for i in range(longest):
    ch = {s.name: s.clocks[min(i, len(s.clocks) - 1)] for s in F.SETS}
    for r in F.test_rows(ch):
        tests[r["tag"]] = r
    for r in F.quarter_rows(ch, [s.name for s in F.SETS if not s.tuning_only]):
        quarter[r["tag"]] = r
one = F.test_rows({s.name: s.clocks[0] for s in F.SETS}); print("test rows for one choice of clocks: %d; rows of step 4b if every set needed it: %d" % (len(one), len(F.quarter_rows({s.name: s.clocks[0] for s in F.SETS}, [s.name for s in F.SETS if not s.tuning_only]))))
for s in F.SETS:
    q = [r for r in tune if r["tag"].startswith(s.name + "_c")]; t = [r for r in one if r["tag"].startswith(s.name + "_c")]; sd = lambda x: "%d ... %d" % (min(x), max(x)) if x else "none"
    print("  %-14s R %g / %g, A_n %.6f: tuning %d rows, clocks %s, seeds %s; test %d rows, noise %s, seeds %s" % (s.name, round(s.Rb[0], 2), round(s.Rb[1], 2), s.An, len(q), s.clocks, sd([r["seed"] for r in q if r["noiseA"] > 0]), len(t), sorted({round(r["noiseA"], 6) for r in t}), sd([r["seed"] for r in t])))
# 2: seeds.  A test seed belongs to a set, a noise level and a pair, not to a clock: the same seed under two clocks is the same draw (only one clock is run)
key = lambda r: (r["design"], r["R"], r["law"], r["rule"], r["arm"], r["scale"], r["pair"]) + ((r["clock"],) if r in tune else ())
use = {}
for r in tune + list(tests.values()) + list(quarter.values()):
    if r["noiseA"] > 0:
        use.setdefault(r["seed"], set()).add((r["tag"].split("_c")[0], r["arm"], r["tag"].rsplit("_", 2)[-2:][0], r["pair"]) + ((r["clock"],) if "_t" in r["tag"] else ()))
new = {r["seed"] for r in tune + list(tests.values()) + list(quarter.values()) if r["noiseA"] > 0 and "src" not in r}; rep = {r["seed"] for r in tune + list(tests.values()) if r["noiseA"] > 0 and "src" in r}
say(all(len(v) == 1 for v in use.values()), "each seed belongs to one row only: %d seeds, %d of them new" % (len(use), len(new)))
say(not new & pack, "new seeds in Part VI's package (%d seeds, both codes): %d" % (len(pack), len(new & pack)))
say(not new & morn, "new seeds among this morning's rows at rest and T6 (%d seeds): %d" % (len(morn), len(new & morn)))
say(rep <= pack, "repeated seeds (no contact), all in the package: %d" % len(rep)); print("        seeds that this morning's trial of the driver had used (2 pairs, noise 0.0038 in place of 0.009305; the plan's own seeds, PLAN.md names it): %s" % sorted(new & set(K["tiny_trial"])))
# 3: against source_rows.py
sys.argv = ["source_rows.py", "first"]; sp = importlib.util.spec_from_file_location("source_rows", os.path.join(F.PACK, "control", "source_rows.py")); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
a = {r["tag"]: r for r in S.first_rows()}; S.nxt = True; a.update({r["tag"]: r for r in S.first_rows()}); names = {("D", 0.060): "D", ("N", 0.140): "C", ("N", 0.120): "N"}; seen, diff = set(), 0
for r in tune + list(tests.values()):
    if "src" in r:
        t = "%s_%s" % (names[r["design"], r["clock"]], r["tag"].split("_c%.3f_" % r["clock"], 1)[1]); q = a[t]; seen.add(t); diff += any(r[x] != q[x] for x in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed")) or r["R"] != 0
say(diff == 0 and seen == set(a), "rows without a contact against source_rows.py: %d rows, different %d, rows of source_rows.py that are missing here %d" % (len(seen), diff, len(set(a) - seen)))
# 4: against this morning's driver
sp = importlib.util.spec_from_file_location("rows_first", os.path.join(HERE, "..", "first", "rows_first.py")); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
tmp = tempfile.mkdtemp(prefix="jobs_"); tf = os.path.join(tmp, "table.json"); json.dump(dict(A_n={k: P2["noise_sizes_rule_B"][k]["first"] for k in ("0", "20", "57.2", "100", "150")}), open(tf, "w")); T = M.Table(tf); shutil.rmtree(tmp)
mine = {r["tag"]: r for r in tune}; mine.update(tests); n = diff = 0
for i in range(5):
    old = (M.tuning_rows(T) if i == 0 else []) + M.test_rows(T, [dict(design=d, contact=R, rule=r, clock=T.clocks(d, R)[min(i, len(T.clocks(d, R)) - 1)]) for d, R, r in T.sets])
    for q in old:
        r = mine[q["tag"]]; n += 1; diff += any(r[x] != q[x] for x in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed", "R")) or r["law"] != 0
say(diff == 0, "rows that this morning's driver builds too (same tags): %d compared, different %d" % (n, diff))
# 5: seeds from the formulas, written again
n = diff = 0
for r in list(tune) + list(tests.values()) + list(quarter.values()):
    if r["noiseA"] == 0 or "src" in r:
        continue
    d, rr, e = dict(N=0, D=1)[r["design"]], P2["contact_index"]["%g" % r["R"]], {0: 0, 0.5: 1, 0.26: 2}[r["law"]]; k = r["pair"] + (500 if r["arm"] == "B" else 0); kind = r["tag"].rsplit("_", 2)[1] if "_t" not in r["tag"] else "t"
    if kind == "t":
        s = 7000000 + 100000 * (2 * d + (r["rule"] == "A")) + 10000 * rr + 1000 * F.DES[r["design"]]["held_clocks"].index(r["clock"]) + 40000000 * e + k
    else:
        w = {1: 0, 2: 0, 3: 0, 4: 0, 0.5: 1, 0.25: 2}[r["scale"]]; s = 8000000 + 100000 * d + 10000 * rr + 1000 * (1 if w else r["scale"]) + 40000000 * e + 6000000 * w + k
    base = P2["noise_size_rule_A"]["first"] if r["rule"] == "A" else P2["noise_sizes_rule_B"]["%g" % r["R"] + ("" if not r["law"] else " law %g" % r["law"])]["first"]
    n += 1; diff += s != r["seed"] or abs(r["noiseA"] - r["scale"] * base) > 1e-15
say(diff == 0, "seeds and noise sizes against the formulas written again: %d noisy new rows, different %d" % (n, diff))
# 6: the levels at node 1
os.environ["HA_DEVICE"] = "cpu"
import contact_first as C
sim = C.CSim(99, 400, ["G1"] * 2, J=[0.0, 0.0], sig0=[[[F.S0, 0.0]], [[F.S1, 0.0]]], C=1, visc=True, R=[65.0, 150.0], law=[0.5, 0.26], **C.L.mat([True, True], 2)); hs = sim.hs_static[:, 0, 1].tolist()
z = [float((sim.contact(sim.K_static[..., 1], sim.m_static[..., 1], sim.hs_static[..., 1]) * sim.K_static[..., 1] * sim.m_static[..., 1])[i, 0] * 169.75) for i in (0, 1)]
say(abs(hs[0] - 0.80) < 1e-15 and abs(hs[1] - 1.40) < 1e-15 and abs(z[0] - 72.67) < 0.005 and abs(z[1] - 137.44) < 0.005, "rest density of node 1 for bit 0 and bit 1: %.16g, %.16g; 65 ohm um with the exponent 0.5 for bit 0: %.4f; 150 with 0.26 for bit 1: %.4f" % (hs[0], hs[1], z[0], z[1]))
print("checks that failed: %d" % bad)
