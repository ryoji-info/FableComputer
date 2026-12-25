# -*- coding: utf-8 -*-
"""T1, read: Part VI's own conditions with the module loaded, against the stored rows of the package.  numpy only.
Held states: control/source_closure_second.json, form "both".  Switched rows of 17 slots: phase/r3/runs/arm_A.json (G09, D1_test) and control/second/tune.json (C5, C4)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
d = load(HERE, "raw", "t1_held.json"); st = {r["case"]: r for r in load(PKG, "control", "source_closure_second.json") if r["form"] == "both" and r["cells"] == 240}
w = [(r["case"], abs(complex(*r["Z"][2][0]) - complex(*st[r["case"]]["Z"])), abs(r["umax_all"] - st[r["case"]]["umax"]), abs(complex(*st[r["case"]]["Z"]))) for r in d["rows"]]
for c, a, b, z in w:
    print("held, %-24s wave %.4f, difference %.1e; largest fluid speed, difference %.1e" % (c, z, a, b))
if os.path.exists(os.path.join(HERE, "raw", "t1_rows.json")):
    d = load(HERE, "raw", "t1_rows.json"); S = {}; dz = du = 0.0
    for f in sorted({r["src"] for r in d["rows"]}):
        S.update({(f, r["group"], r["kind"], r["row"], r["arm"]): r for r in load(PKG, *f.split("/"))["rows"]})
    print("\n%d rows of 17 slots, m %d (stored m 1751), %s" % (len(d["rows"]), d["m"], d["device"]))
    for r in d["rows"]:
        s = S[r["src"], r["group"], r["kind"], r["row"], r["arm"]]; assert s["l1"] == r["l1"] if "l1" in s else True
        assert (s.get("seed") or 0) == ((r["noise"] or {}).get("seed") or 0) and abs((s["noise"] or 0) - ((r["noise"] or {}).get("amp") or 0)) < 1e-15, (s.get("seed"), r["noise"])
        a = np.abs(np.array(r["Z"]) - np.array(s["Z"])).max(); b = abs(r["umax"] - s["umax"]); dz, du = max(dz, a), max(du, b)
        print("  %-26s %-8s %-4s row %3d arm %s  seed %s  largest difference of a phasor %.1e (of %d), of the largest fluid speed %.1e" % (r["src"].split("/")[-1] + " " + r["src"].split("/")[0], r["group"], r["kind"], r["row"], r["arm"], (r["noise"] or {}).get("seed"), a, np.array(r["Z"]).size // 2, b))
    print("largest difference: phasor %.1e, fluid speed %.1e" % (dz, du))
