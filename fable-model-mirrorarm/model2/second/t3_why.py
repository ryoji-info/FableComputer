# -*- coding: utf-8 -*-
"""Where the differences of T3 to drift_law.json come from: linear answers of this code's own step for Part VI's quarter cell (ideal source end, density kept, form P), per unit of the 1-THz clock,
with K as a step (as in the reference) and with the 10-nm edge, and at rest with both conditions for the stress at the source end: free (the reference, "density form") and none (the condition while fluid flows in).
-> logs\\t3_why.md, t3_why.json"""
import json, math, os, sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L

ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "mirror", "drift_law.json"), encoding="utf-8")); db = lambda x: 20 * math.log10(x); out = []; P = []; p = P.append
r0 = {(r["law"], r["level"]): r for r in ref["linear"] if r["friction"] == "p" and r["R_ohm_um"] == 0.0}; print({k: [x for x in v if x not in ("law",)] for k, v in list(r0.items())[:1]}, flush=True); print({k: v.get("still_density_form") for k, v in r0.items()}, flush=True)
p("| law | level | edge of K | cells | answer at rest, stress at x = 0 free | at rest, no stress at x = 0 | answer at J = 0.05975 | gain against free, against none (dB) |\n|---|---|---|---|---|---|---|---|")
for law in "GM":
    for lev in (0.0, -0.20, 0.40):
        q = r0[("dirac" if law == "G" else "gal", lev)]; p("| %s | %+.2f | step | reference | %.4f | %.4f | - | %s |" % (law, lev, q["still_density_form"], q["still_pressure_form"], dict(G={0.0: "2.608", -0.2: "2.592", 0.4: "1.525"}, M={0.0: "6.252", -0.2: "7.012", 0.4: "2.474"})[law][lev]))
        for ke in (0.0, 10.0):
            for n in (240, 480):
                g = C.quarter(n, k_edge=ke); a = {b: abs(L.Lin(g, C.row(dict(Ss=[lev]), [("T", 1, 1.0)], "P", law=law), branch=b, clock=True).answer()[0]) for b in ("in", "out")}; r = C.row(dict(Ss=[lev]), [("T", 1, 1.0)], "P", law=law, J=0.05975); y = abs(L.Lin(g, r, U=L.steady(g, r, full=True)[1], clock=True).answer()[0])
                out.append(dict(law=law, level=lev, k_edge=ke, cells=n, rest_free=a["out"], rest_none=a["in"], drift=y, gain_free=db(y / a["out"]), gain_none=db(y / a["in"]))); p("| %s | %+.2f | %s | %d | %.4f | %.4f | %.4f | %.3f, %.3f |" % (law, lev, "10 nm" if ke else "step", n, a["out"], a["in"], y, db(y / a["out"]), db(y / a["in"]))); print(P[-1], flush=True)
C.save(os.path.join(HERE, "t3_why.json"), out); open(os.path.join(HERE, "logs", "t3_why.md"), "w", encoding="utf-8").write("\n".join(P) + "\n")
