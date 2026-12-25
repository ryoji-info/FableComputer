# -*- coding: utf-8 -*-
"""Reads the stored data once more and prints the numbers that the report quotes for the head table, its check, D1, D2, D3 and the drift (no new run)."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
CEIL, LIM = 0.429, 0.386
ok = lambda r: not r["dead"] and r["rate"] is not None and math.isfinite(r["rate"])
st = lambda s: s if isinstance(s, str) else "/".join("%g" % v for v in s)


def best(q, lim=CEIL):
    q = [r for r in q if ok(r) and r["urun"] <= lim]
    b = max(q, key=lambda r: r["rate"]) if q else None
    return "none" if b is None else "%+.3f at p %.2f (speed %.2f)" % (b["rate"], b["p"], b["urun"])


print("s11_head_m3")
for r in J("s11_head_m3.json"):
    print("  %s R %2.0f head %s onset %s (speed %s) best inside the ceiling %s | %s" % (st(r["stack"]), r["hold"], r["head"], r["onset"] and round(r["onset"], 4), r["speed"] and round(r["speed"], 3), best(r["scan"]), " ".join("%.2f:%s" % (q["p"], "%+.2f(%.2f)" % (q["rate"], q["urun"]) if ok(q) else "fails") for q in r["scan"])))
for fn in ("s30_head_edge_half_m3.json", "s30_head_edge_half_m4.json", "s30_head_edge_half_m5.json", "s30_head_edge_cell_m3.json", "s30_head_edge_cell_m4.json"):
    d = J(fn)
    print(fn)
    for hd in ([1.0, 1.0], [1.0, 0.0]):
        for s in ("2/2/2", "5/5/5"):
            print("  head %s %s: %s" % (hd, s, " | ".join("R %.0f: %s, grows at p %s, last p that runs %s" % (R, best([r for r in d if st(r["stack"]) == s and r["R"] == R and r["head"] == hd]), [r["p"] for r in d if st(r["stack"]) == s and r["R"] == R and r["head"] == hd and ok(r) and r["rate"] > 0],
                  max([r["p"] for r in d if st(r["stack"]) == s and r["R"] == R and r["head"] == hd and ok(r)] or [0])) for R in sorted({r["R"] for r in d}))))
print("limits named in the report: p <= 0.25 (R 20), 0.23 (R 30), 0.20 (R 40), 0.28 (R 0, 10), whole head")
PM = {0.0: 0.28, 10.0: 0.28, 20.0: 0.25, 30.0: 0.23, 40.0: 0.20}
for fn in ("s30_head_edge_half_m3.json", "s30_head_edge_half_m4.json", "s30_head_edge_half_m5.json", "s30_head_edge_cell_m3.json", "s30_head_edge_cell_m4.json"):
    q = [r for r in J(fn) if r["head"] == [1.0, 1.0] and r["p"] <= PM[r["R"]] + 1e-9]
    b = max((r for r in q if ok(r)), key=lambda r: r["rate"])
    print("  %s: highest rate %+.3f (%s R %.0f p %.2f speed %.2f); failed rows in the range %d of %d; highest speed %.2f" % (fn, b["rate"], st(b["stack"]), b["R"], b["p"], b["urun"], sum(not ok(r) for r in q), len(q), max(r["urun"] for r in q if ok(r))))
print("D2 plan cells")
d = J("d2_plan_cells_m3.json")
for s in ("5/5/5", "2/2/2"):
    for tau in (0.85, 0.40):
        for c in ("none", "c50", "c220"):
            print("  %s %.2f %-5s %s" % (s, tau, c, " | ".join("form %s: %s, without pump %+.3f" % (fm, best([r for r in d if (r["stack"], r["tau_ps"], r["contact"], r["form"]) == (s, tau, c, fm) and r["p"] > 0]), next(r["rate"] for r in d if (r["stack"], r["tau_ps"], r["contact"], r["form"]) == (s, tau, c, fm) and r["p"] == 0)) for fm in ("V", "P") if any((r["stack"], r["tau_ps"], r["contact"], r["form"]) == (s, tau, c, fm) for r in d))))
print("s28")
for r in J("s28_closed_p1_085_p2_085_gen25.json"):
    print("  %-28s %s" % (r["file"][:12] + " " + r["island"], " ".join("%s %s" % (k, "%+.3f(%.2f, spread %.2f)" % (v["rate"], v["urun"], v["spread"]) if ok(v) else "fails") for k, v in r.items() if k.startswith(("half_m", "cell_m")))))
print("s7 side contacts, best per kind")
for mom in sorted({r["mom"] if isinstance(r["mom"], str) else str(r["mom"]) for r in J("s7_side_m2.json")}):
    q = [r for r in J("s7_side_m2.json") if str(r["mom"]) == mom]
    b = [(r, max((x for x in r["scan"] if ok(x) and x["urun"] <= CEIL), key=lambda x: x["rate"])) for r in q]
    r, x = max(b, key=lambda z: z[1]["rate"])
    print("  momentum rule %s: %d geometries, best %+.3f (%s, %g nm, g_c %g, p %.2f, speed %.2f); geometries where the pump raises the rate above p = 0: %d" % (mom, len(q), x["rate"], st(r["stack"]), r["lc"], r["gc"], x["p"], x["urun"], sum(z[1]["rate"] > next(k["rate"] for k in z[0]["scan"] if k["p"] == min(j["p"] for j in z[0]["scan"])) + 1e-6 for z in b)))
