# -*- coding: utf-8 -*-
"""Step 4, more.  (1) designs_C.json of the driver against lane C's design_choice.json and the plan's part C, by program.  (2) The stiffness K of the time step (Part VI's polynomial) against the closed form at the
rest densities of every set, and the range in which it holds.  K is written here once more from its closed form in Part VI's core only through the package's function Kclosed; the density of a level is 1 + v
(bit levels -0.2, +0.4 of the plan).  Writes check_design.json."""
import json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(H, ".."); sys.path.insert(0, os.path.join(MOD, "second"))
import cell2 as M, kwide as KW                                              # the driver's modules, for K only
T, OUT = [], {}


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=detail)); print(("ok      " if ok else "FAILED  ") + name + ": " + detail)


DC = {d["name"]: d for d in json.load(open(os.path.join(MOD, "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}; DD = {d["name"]: d for d in json.load(open(os.path.join(MOD, "second", "designs_C.json"), encoding="utf-8"))}; bad = []
for n in DC:
    a, b = DC[n], DD[n]; L = a["lengths_nm"]
    pairs = [("lengths", [L["inner_S"], L["gap"], L["outer_S"]], list(b["lengths"])), ("g_c", a["contact"]["g_c"], b["gc"]), ("l_c", a["contact"]["l_c_nm"], b["lc"]), ("form", "V", b["form"])] + [("level %s bit %d" % (g, q), a["levels"]["bit%d" % q][g], v[q]) for g, v in b["bit"].items() for q in (0, 1)] + [("gates that switch", sorted(a["levels"]["bit0"]), sorted(b["bit"]))]
    for w, x, y in pairs:
        if (np.max(np.abs(np.array(x, float) - np.array(y, float))) > 1e-12) if not isinstance(x, str) and not (isinstance(x, list) and isinstance(x[0], str)) else x != y:
            bad.append((n, w, x, y))
    print("   %s: clocks of the rows %s; clocks named in design_choice.json: %s" % (n, b["clocks"], a.get("clocks") or a.get("clock") or {k: v for k, v in a.items() if "clock" in k}))
test("the driver's designs of lane C are those of design_choice.json", not bad and set(DC) >= {"MC1", "MC2"}, "%s: lengths, contact, form, levels of three gates per bit; differences: %s" % (", ".join(sorted(DC)), bad or "none"))

print("K of the time step, relative error of the polynomial")
sets = {"quarter, M0 (0.8, 1, 1.4)": (M.mirror(480), [0.8, 1.0, 1.4], None)}
for n in ("MC1", "MC2"):
    L = DC[n]["lengths_nm"]; v = sorted({1 + x for q in (0, 1) for x in DC[n]["levels"]["bit%d" % q].values()} | {1.0}); sets[n] = (M.mirror(480, (L["inner_S"], L["gap"], L["outer_S"])), v, [DC[n]["levels"]["bit0"], DC[n]["levels"]["bit1"]])
for n, (g, v, lv) in sets.items():
    def err(lo, hi):
        t = np.linspace(lo, hi, 801); return max(float(np.abs(np.polyval(g.PC[list(g.C).index(c)], t - 1) / np.array([M.P.Kclosed(h, c) for h in t]) - 1).max()) for c in sorted(set(g.C)))
    e0 = err(min(v), max(v)); out = dict(densities=v, error_part6=e0); s = "   %-28s rest densities %s: Part VI's polynomial off by %.1e" % (n, ", ".join("%.2f" % x for x in v), e0)
    if lv:
        KW.widen(g, lv); e1 = err(min(v), max(v)); out["error_after_widen"] = e1; s += "; the driver's fit over the range (kwide.py): %.1e" % e1
    OUT[n] = out; print(s)
test("K of the time step is right for the rows that count", OUT["quarter, M0 (0.8, 1, 1.4)"]["error_part6"] < 1e-4 and OUT["MC2"]["error_part6"] < 1e-4 and OUT["MC1"]["error_after_widen"] < 1e-4, "largest relative error: quarter cell and M0 %.1e, MC2 (ran with Part VI's polynomial and again with the driver's fit, same phasors) %.1e, MC1 with the driver's fit %.1e; MC1 with Part VI's polynomial would have been off by %.0f %% (rows_wrong_K, thrown away by the driver)" % (OUT["quarter, M0 (0.8, 1, 1.4)"]["error_part6"], OUT["MC2"]["error_part6"], OUT["MC1"]["error_after_widen"], 100 * OUT["MC1"]["error_part6"]))
json.dump(dict(tests=T, **OUT), open(os.path.join(H, "check_design.json"), "w"), indent=1); print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
