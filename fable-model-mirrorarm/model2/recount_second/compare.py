# -*- coding: utf-8 -*-
"""Step 3: recount_second.json against result_second.json (stage A) and against the part B1 of stageB_second.json, every number that both hold.
Whole numbers, truth values and texts must be equal; for other numbers the largest difference is given."""
import json, math, os
import numpy as np
import rowfiles as F
from hread import NAMES, ENDS

J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); ME = J(F.HERE, "recount_second.json"); DA, DB = J(F.SECOND, "result_second.json"), J(F.SECOND, "stageB_second.json")["B1"]
n = dict(whole=0, other=0, text=0, none=0); differ = []; worst = [(0.0, "")]; only = {}
AX = {"axis_deg": ("th_S", "th_C", "th_O"), "threshold": ("c_S", "c_C", "c_O"), "margin2": ("m_S", "m_C", "m_O")}


def one(a, b, where):
    """a: recount, b: driver"""
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        n["text"] += 1
        if a != b: differ.append((where, a, b))
    elif a is None or b is None:
        n["none"] += 1
        if a is not b: differ.append((where, a, b))
    elif isinstance(a, int) and isinstance(b, int):
        n["whole"] += 1
        if a != b: differ.append((where, a, b))
    else:
        n["other"] += 1; d = abs(math.remainder(a - b, 360.0)) if "axis" in where or "th_" in where else abs(a - b); worst.append((d, where))
        if d > 1e-6 * max(1.0, abs(b)): differ.append((where, a, b))


def same(a, b, where, skip=()):
    for k in a:
        if k in skip: continue
        if k not in b:
            only.setdefault("only in the recount", set()).add(k); continue
        if isinstance(a[k], dict) and isinstance(b[k], dict): same(a[k], b[k], where + "." + k)
        elif isinstance(a[k], list): [one(x, y, "%s.%s[%d]" % (where, k, i)) for i, (x, y) in enumerate(zip(a[k], b[k]))]
        else: one(a[k], b[k], where + "." + k)
    for k in b:
        if k not in a: only.setdefault("only in the driver's file", set()).add(k)


def axes(mine, his, where):
    for i, o in enumerate(NAMES):
        one(mine["axis_deg"][o], his[AX["axis_deg"][i]], where + ".axis." + o); one(mine["threshold"][o], his[AX["threshold"][i]], where + ".threshold." + o); one(mine["margin"][o], his[AX["margin2"][i]], where + ".margin in axes." + o)


det = {d["name"]: d for p in ("A", "B1") for d in J(F.HERE, "recount_%s_details.json" % p)}
for title, mine, his in (("stage A", ME["sets"], DA["sets"]), ("part B1", ME["B1"], DB)):
    h = {s["name"]: s for s in his}
    for s in mine:
        if s["name"] not in h:
            print("%s: %s has no entry in the driver's file (%s)" % (title, s["name"], s["note"][:40])); continue
        d = h[s["name"]]; same({k: v for k, v in s.items() if k not in ("clocks", "tests", "arm", "kappa", "note", "bridge", "held_150_ohm_um")}, {k: v for k, v in d.items() if k not in ("clocks", "tests", "arm", "kappa")}, s["name"])
        assert len(s["clocks"]) == len(d["clocks"]) and len(s["tests"]) == len(d["tests"]), (s["name"], "number of clocks or tests")
        for c, e in zip(s["clocks"], d["clocks"]):
            w = "%s tuning %.3f" % (s["name"], c["clock"]); same(c, e, w, skip=("why_not",)); one(c["admissible"], e["admissible"], w + ".admissible"); print("   %s: why not | recount: %s | driver: %s" % (w, c["why_not"] or "-", e["why_not"] or "-"))
            if e.get("axes") and c["read_end"]: axes(c, e["axes"], w)
            one(c["lowest_right_tuning"]["SUM"], (e.get("lowest_right") or {}).get("SUM"), w + ".lowest_right SUM"); one(c["lowest_right_tuning"]["CARRY"], (e.get("lowest_right") or {}).get("CARRY"), w + ".lowest_right CARRY"); one(c["lowest_right_tuning"]["OR"], (e.get("lowest_right") or {}).get("OR"), w + ".lowest_right OR")
            f = next(x for x in det[s["name"]]["clocks"] if x["clock"] == c["clock"])["ends"]; g = e.get("F_at_every_read_end")
            if f and g:
                for x, y in zip(f, g):
                    one(x["read_end"], y[0], w + ".read end in the list"); one(x["smaller_F"], y[1], w + ".smaller F at %s" % x["read_end"])
        for t in s["tests"]:
            q = [x for x in d["tests"] if (x["clock"], x["noise_scale"], x["variant"]) == (t["clock"], t["noise_scale"], t["variant"])]; w = "%s test %.3f x%g %s" % (s["name"], t["clock"], t["noise_scale"], t["variant"])
            if len(q) != 1: print("no single test in the driver's file for", w); continue
            same(t, q[0], w, skip=("where_wrong",)); one(sum(len(v) for v in t["where_wrong"].values()), len(q[0]["wrong_slots"]), w + ".number of wrong slots")
print("\nkeys that stand in one file only (not compared):"); [print("  ", k, sorted(v)) for k, v in only.items()]
print("\ncompared: %d whole numbers, %d other numbers, %d texts and truth values, %d empty entries" % (n["whole"], n["other"], n["text"], n["none"]))
worst.sort(reverse=True); print("largest differences of other numbers:", ["%.2e %s" % x for x in worst[:5]]); print("\n%d entries differ:" % len(differ))
for w, a, b in differ: print("  %-60s recount %s | driver %s" % (w, a, b))
json.dump(dict(compared=n, largest=[dict(d=x[0], where=x[1]) for x in worst[:20]], differ=[dict(where=w, recount=a, driver=b) for w, a, b in differ], only={k: sorted(v) for k, v in only.items()}), open(os.path.join(F.HERE, "compare.json"), "w", encoding="utf-8"), indent=1)
print("\nother keys of the driver's file:"); print("  same_rows_with_other_reads:", json.dumps(DA["same_rows_with_other_reads"])[:3000]); print("  chosen notes:", {s["name"]: s["chosen_note"] for s in DA["sets"] + DB})
