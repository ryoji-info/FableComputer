# -*- coding: utf-8 -*-
"""Checks the job files of rows_first.py without running them: number of rows, seeds against the rule of plan_values.json (all different, none used in Part VI's package),
and the rows without a contact against those that control/source_rows.py builds (same bits, levels, clock, noise, seed).  numpy only."""
import glob, importlib.util, json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows_first as F
tmp = tempfile.mkdtemp(prefix="jobs_"); tf = os.path.join(tmp, "table.json")
json.dump(dict(A_n={"0": 0.0038, "20": 0.004, "57.2": 0.005, "100": 0.006, "150": 0.007}), open(tf, "w"))        # sizes for this check only
T = F.Table(tf); tune = F.tuning_rows(T)
choice = [dict(design=d, contact=R, rule=r, clock=T.clocks(d, R)[0]) for d, R, r in T.sets]; test = F.test_rows(T, choice)
print("tuning rows %d, of these noisy %d; test rows %d" % (len(tune), sum(r["noiseA"] > 0 for r in tune), len(test)))
for d, R, rule in T.sets:
    q = [r for r in tune if r["tag"].startswith("%s_R%g_%s_" % (d, R, rule))]; s = [r["seed"] for r in q if r["noiseA"] > 0]
    print("  %s, %g ohm um, rule %s: %d rows, clocks %s, seeds %d ... %d, noise %s, J %s" % (d, R, rule, len(q), sorted({r["A"] for r in q}), min(s), max(s), sorted({r["noiseA"] for r in q}), sorted({r["J"] for r in q})))
new = [r["seed"] for r in tune + test if r["noiseA"] > 0 and r["R"] > 0]
print("new seeds: %d, different %d" % (len(new), len(set(new))))
old = set()
for f in glob.glob(os.path.join(F.PACK, "gain", "**", "*.json"), recursive=True) + glob.glob(os.path.join(F.PACK, "control", "**", "*.json"), recursive=True):
    try:
        d = json.load(open(f, encoding="utf-8"))
        old |= {r["seed"] for r in d.get("job", d).get("rows", []) if isinstance(r, dict) and r.get("noiseA", 0) > 0 and "seed" in r}
    except Exception:
        pass
print("seeds found in the package (first code): %d; used again by the new rows: %d" % (len(old), len(old & set(new))))
# rows without a contact, against source_rows.py
sys.argv = ["source_rows.py", "first"]; sp = importlib.util.spec_from_file_location("source_rows", os.path.join(F.PACK, "control", "source_rows.py")); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
a = {r["tag"]: r for r in S.first_rows()}; S.nxt = True; a.update({r["tag"]: r for r in S.first_rows()}); bad = n = 0
names = {"D_R0_B_c0.060": "D", "N_R0_B_c0.140": "C", "N_R0_B_c0.120": "N"}
test2 = [r for c in (0.120, 0.140) for r in F.test_rows(T, [dict(design="N", contact=0.0, rule="B", clock=c)])] + F.test_rows(T, [dict(design="D", contact=0.0, rule="B", clock=0.060)])
for r in [r for r in tune if r["R"] == 0] + test2:
    g, arm, k = r["tag"].rsplit("_c", 1)[0] + "_c" + r["tag"].rsplit("_c", 1)[1].split("_")[0], *r["tag"].rsplit("_c", 1)[1].split("_", 2)[1:]
    q = a["%s_%s_%s" % (names[g], arm, k)]; n += 1
    bad += any(r[x] != q[x] for x in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed"))
print("rows without a contact compared with source_rows.py: %d, different %d (source_rows.py has %d)" % (n, bad, len(a)))
shutil.rmtree(tmp)
