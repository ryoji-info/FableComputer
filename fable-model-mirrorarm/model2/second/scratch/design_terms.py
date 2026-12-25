import json, os, sys, time
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, d)
import drive3 as D
J = json.load(open(D.DESIGN, encoding="utf-8")); assert J["status"] == "READY" and J["law"] == "G" and J["kappa"] == 0.45 and J["A40_is_A85"] is True
A = {a["name"]: a for a in J["arms"]}; X = dict(source=D.DESIGN, sha256=D.sha(D.DESIGN), read=time.strftime("%Y-%m-%d %H:%M:%S"), A40_is_A85=True, arms={n: D.arm_of(a) for n, a in A.items()}, sets={n: dict(nominal=v) for n, v in J["nominal_clocks"].items()})
for a in A.values():
    assert a["stack_nm"] == [5, 5, 5] and a["geometry"] == "mirror"
X["sets"]["A85-G-85"] = dict(clocks=A["A85"]["clocks"], nominal=A["A85"]["nominal_clock"]); X["sets"]["A40-G-40"] = dict(clocks=A["A40"]["clocks"], nominal=A["A40"]["nominal_clock"])
assert A["A85"]["clocks_at_040"] == A["A40"]["clocks"] and A["A85"]["nominal_clock_at_040"] == A["A40"]["nominal_clock"] and X["arms"]["A85"] == X["arms"]["A40"]
json.dump(X, open(os.path.join(d, "design_in_my_terms.json"), "w"), indent=1); S = D.sets()
for n, s in S.items():
    print(n, s["lengths"], s["gc"], s["lc"], s["levels"], s["clock"], s["form"], s["law"], s["tau"], s["clocks"], s["nominal"])
import cell3 as C
g = C.mirror(C.cells_for(S["A85-G-85"]["lengths"]), S["A85-G-85"]["lengths"]); print(g.n, g.dx * C.LU, g.m_need([dict(Si=-0.2, SoL=1.0, SoR=1.0), dict(Si=1.0, SoL=0.2, SoR=0.2)]))
