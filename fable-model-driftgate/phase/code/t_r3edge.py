# Round 3, R1: direct test of the S-gate level function (round 2's R2Engine.prof_t against BRIEF5 Section 2, and the
# repaired R3Engine.levels_t for E6, E3, EH). Levels -0.20 / +0.40, edges from slot 0 to 1 (t_c = 54.0) and slot 4 to 5.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
import p6core as P, r2core as R2, r3core as R3
cell = P.G1(); J = 0.5 * 0.119222
l1 = [-0.20] + [0.40] * 4 + [-0.20] * 12
row = dict(cell=cell, J=J, l1=l1, l2=[0.0] * 17, clk=dict(amp=0.06, mode="tg", win=True), noise=None)
e2 = R2.R2Engine([row], dev="cpu")
rows3 = [dict(row, edge=e) for e in ("E6", "E3", "EH")]
e3 = R3.R3Engine(rows3, dev="cpu")
offs = [-3.5, -3.0, -2.0, -1.0, -0.001, 0.0, 1.0, 2.0, 3.0, 3.5]
out = []
for j, (Lo, Ln) in ((1, (-0.20, 0.40)), (5, (0.40, -0.20))):
    tc = (j - 1) * P.SLOT + 54.0
    for o in offs:
        t = tc + o
        tt = torch.tensor([t], dtype=torch.float64)
        Hs, K, hs0, K0 = e2.prof_t(tt)
        old = float((hs0[0] - 1.0) / e2.W10[0])
        s1, _ = e3.levels_t(torch.tensor([t] * 3, dtype=torch.float64))
        f6 = R3.level_formula(t, Lo, Ln, tc, 6.0); f3 = R3.level_formula(t, Lo, Ln, tc, 3.0)
        fH = Lo if t < tc else f6
        rec = dict(edge_j=j, t_minus_tc=o, round2=old, formula_E6=f6, new_E6=float(s1[0]), formula_E3=f3, new_E3=float(s1[1]),
                   formula_EH=fH, new_EH=float(s1[2]))
        out.append(rec)
        print("j %d  t-tc %+7.3f  round2 %+.5f | E6 formula %+.5f new %+.5f | E3 %+.5f %+.5f | EH %+.5f %+.5f" % (
            j, o, old, f6, rec["new_E6"], f3, rec["new_E3"], fH, rec["new_EH"]))
mx = max(max(abs(r["formula_E6"] - r["new_E6"]), abs(r["formula_E3"] - r["new_E3"]), abs(r["formula_EH"] - r["new_EH"])) for r in out)
mo = max(abs(r["formula_EH"] - r["round2"]) for r in out)
print("max |new - formula| over E6/E3/EH: %.2e ; max |round2 - EH formula|: %.2e" % (mx, mo))
json.dump(dict(rows=out, max_new_err=mx, max_round2_vs_EH=mo), open(os.path.join(HERE, "..", "r3", "runs", "t_r3edge.json"), "w"), indent=1)
