# -*- coding: utf-8 -*-
"""Review, test 5: rows without a contact.  Do both drivers build the stored rows with every setting that the stored jobs had, and nothing dropped?
Also: what the drivers do with inputs that the added sets need (names, places, half noise).  Numpy only, no cell is run."""
import json, os, sys
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review"); PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import rows_first as R1, drive_rows as R2
load = lambda *p: json.load(open(os.path.join(PACK, *p), encoding="utf-8"))
print("1. first code, stored jobs: settings of the job beside the rows, and keys of the rows")
for f in (("gain", "r2", "runs", "grid", "gridC.json"), ("gain", "r3", "runs", "p1", "p1.json"), ("gain", "r3", "runs", "p2", "p2.json"), ("control", "first", "tune.json"), ("control", "first", "test.json"), ("control", "source_rows", "first.json"), ("control", "source_rows", "first_next.json")):
    j = load(*f)["job"]; used = [r for r in j["rows"] if r["tag"].startswith(("G09_", "R2D1_", "C4_", "C5_", "T_", "D_", "C_", "N_"))]
    keys = sorted(set(k for r in used for k in r)); print("   %-44s %s | %d rows used or looked at, keys %s | edge %s, cell %s" % ("/".join(f), {k: v for k, v in j.items() if k != "rows"}, len(used), keys, sorted(set(str(r.get("edge")) for r in used)), sorted(set(str(r.get("cell")) for r in used))))
print("\n2. first driver against control/source_rows: the same rows?")
for d, clk, f, pre in (("D", 0.060, "first.json", "D"), ("N", 0.140, "first.json", "C"), ("N", 0.120, "first_next.json", "N")):
    st = {r["tag"]: r for r in load("control", "source_rows", f)["job"]["rows"]}; tune, test = R1.stored(d, clk); bad = 0; n = 0
    for (a, k), r in tune.items():
        s = st["%s_%s_%s" % (pre, a, k)]; n += 1; bad += any(s.get(q) != r.get(q) for q in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed"))
    for (a, m, k), r in test.items():
        s = st["%s_%s_n%d_%d" % (pre, a, m, k)]; n += 1; bad += any(s.get(q) != r.get(q) for q in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed"))
    cnt = {m: len([1 for (a, mm, k) in test if mm == m and a == "A"]) for m in (1, 2, 3, 4)}
    print("   %s %.3f: %d rows compared, different %d; stored test pairs per noise multiple %s" % (d, clk, n, bad, cnt))
print("\n3. second driver, stored test pairs without a contact")
R2.STORED.update(R2.stored_seeds())
for k, v in R2.STORED.items():
    print("   ", k, {m: len([1 for q in v if q[0] == m]) for m in sorted(set(q[0] for q in v))})
print("\n4. what the added sets do to the names and places of the two frozen drivers")
print("   first: names of N 150 with law 0 and with law 0.26:", R1.name("N", 150.0, "B", 0.26), "|", R1.name("N", 150.0, "B", 0.26))
print("   first: test rows named with %d for the noise multiples 0.5 and 0.25:", "%s_%s_n%d_%d" % ("g", "A", 0.5, 3), "|", "%s_%s_n%d_%d" % ("g", "A", 0.25, 3))
print("   second: kind of a test row for 0.5 and 0.25:", "x%d" % 0.5, "|", "x%d" % 0.25, "; key of a row:", "(design, contact, rule, clock, what, kind, pair, arm)")
for n_, fun in (("first, place of 65", lambda: [float(x) for x in R1.RS].index(65.0)), ("second, place of 65", lambda: R2.CONT.index(65)), ("first, place of 57.2 read as text", lambda: R1.RS.index("57.2"))):
    try:
        print("  ", n_, "->", fun())
    except Exception as ex:
        print("  ", n_, "->", type(ex).__name__, ex)
import inspect
src = inspect.getsource(R1.worker); print("   first: the worker passes to the cell:", [x for x in ("R=", "form=", "law", "graph=") if x in src])
src = inspect.getsource(R2.batch); print("   second: the batch passes to the cell:", [x for x in ("R=", "Rlaw", "form", "seed=") if x in src])
