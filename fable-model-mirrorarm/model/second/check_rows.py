# -*- coding: utf-8 -*-
"""Are the row files in rows\\ complete and free of doubles, as ROWS.md says?  Every key (set, what, clock, scale, pair, arm) once; the numbers of rows the plan asks for; seeds by the formula of ROWS.md and
all different; Z = (right - left)/2; and result_second.json against the one before the wrong rows were moved.  No run."""
import collections, glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); rows = []
for f in sorted(glob.glob(os.path.join(HERE, "rows", "*.json"))):
    b = os.path.basename(f)
    if b.startswith(("tune", "test", "less")) and not b.endswith(".job.json"):
        rows += [dict(r, file=b) for r in json.load(open(f))["rows"]]
key = lambda r: (r["set"], r["what"], r["clock"], r["scale"], r["pair"], r["arm"]); n = collections.Counter(map(key, rows)); print("rows %d, keys %d, doubles %d" % (len(rows), len(n), sum(v > 1 for v in n.values())))
S = dict(QB0=0, QB150=1, QV150=2, M50=3, M220=4, MC2=6, QB0p=7, QB150p=8, QV150p=9, MC1=10); K = {("tune", 1): 0, ("test", 1): 1, ("test", 2): 2, ("less", 0.5): 3}
pv = json.load(open(os.path.join(os.path.dirname(HERE), "common", "plan_values.json"), encoding="utf-8")); clocks = {s["name"]: s["clocks"] for s in pv["sets_with_noise"]}; clocks.update({k + "p": clocks[k] for k in ("QB0", "QB150", "QV150")}); clocks.update({d["name"]: d["clocks"] for d in json.load(open(os.path.join(HERE, "designs_C.json")))})
bad = [key(r) for r in rows if r["scale"] and r["seed"] != 700000000 + 10000000 * S[r["set"]] + 1000000 * K[r["what"], r["scale"]] + 10000 * clocks[r["set"]].index(r["clock"]) + 10 * r["pair"] + "AB".index(r["arm"])]; s = [r["seed"] for r in rows if r["seed"] is not None]; print("seeds that do not follow the formula %d; seeds %d, different %d; noise-free rows %d" % (len(bad), len(s), len(set(s)), len(rows) - len(s)))
e = 0.0
for r in rows:
    if "Z_ends" in r and not r["failed"]:
        for a, b, c in zip(r["Z"], r["Z_ends"]["left"], r["Z_ends"]["right"]):
            for x, y, z in zip(a, b, c):
                e = max(e, abs(x[0] - 0.5 * (z[0] - y[0])), abs(x[1] - 0.5 * (z[1] - y[1])))
print("Z against (right - left)/2 of the mirrored arms: largest difference %.1e" % e)
for n_ in S:
    c = collections.Counter((r["what"], r["scale"]) for r in rows if r["set"] == n_); print("%-7s %s; failed rows %d" % (n_, ", ".join("%s x%g: %d" % (*k, v) for k, v in sorted(c.items())), sum(r["failed"] for r in rows if r["set"] == n_)))
a, b = (json.load(open(os.path.join(HERE, *p))) for p in (("logs", "result_before_split.json"), ("result_second.json",)))
for x in (a, b):
    [x.pop(k) for k in ("written", "row_files")]
print("result_second.json is the same as before the wrong rows were moved:", a == b)
