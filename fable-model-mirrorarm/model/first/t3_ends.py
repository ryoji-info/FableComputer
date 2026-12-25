# -*- coding: utf-8 -*-
"""Test 3 again with both forms of the ideal source end of the quarter cell: density kept (h = h_ref) or pressure kept (K h^2/2 - P = K h_ref^2/2) while fluid flows out.  Clock 0.002, TL/TR in antiphase,
no contact, each bit level held; 99/198 and 198/396 cells.      usage (through with_gpu.py): t3_ends.py"""
import json
import os
import time

import numpy as np

import card
import cellmodel as M
from t2345 import B0, B1, mrow, qrow

lin = {(r["form"], r["level"]): complex(*r["quarter"]) for r in json.load(open(os.path.join(M.HERE, "lin_answer.json")))["rows"]}
S = [(f, lv) for f in "PV" for lv in (B0, B1, 0.0)]; out = []
print("read end 42.864, third slot; distance and size ratio of the mirrored arm against the quarter cell\n| cells | form | level | mirror | quarter, density kept | distance | size ratio | quarter, pressure kept | distance | size ratio | linear value |\n|---|---|---|---|---|---|---|---|---|---|---|")
p = lambda z: "%.4f at %.2f deg" % (abs(z), np.degrees(np.angle(z)))
for k in (1, 2):
    kw = dict(nslots=3, npp=400 * k, dec=2 * k); Z = {}
    for e in ("density", "pressure"):
        Z[e] = card.run(M.Job(M.Geo("quarter", N=99 * k), [qrow(0.002, lv, f, end=e) for f, lv in S], **kw), chunk=800 * k)["Z"][:, 1, 2] / 0.002
    m = card.run(M.Job(M.Geo("mirror", N=198 * k), [mrow(0.002, lv, f) for f, lv in S], **kw), chunk=800 * k)["Z"][:, 1, 2] / 0.002
    for i, (f, lv) in enumerate(S):
        r = dict(k=k, form=f, level=lv, mirror=[m[i].real, m[i].imag])
        for e in Z:
            z = Z[e][i]; r[e] = dict(Z=[z.real, z.imag], distance=float(abs(m[i] - z) / abs(z)), size_ratio=float(abs(m[i]) / abs(z)))
        out.append(r)
        print("| %d / %d | %s | %+.2f | %s | %s | %.2f %% | %.4f | %s | %.2f %% | %.4f | %s |" % (99 * k, 198 * k, f, lv, p(m[i]), p(Z["density"][i]), 100 * r["density"]["distance"], r["density"]["size_ratio"], p(Z["pressure"][i]), 100 * r["pressure"]["distance"], r["pressure"]["size_ratio"], p(lin[f, lv])))
    u = {e: [abs(Z[e][3 * j + 1] - Z[e][3 * j]) for j in (0, 1)] for e in Z}; um = [abs(m[3 * j + 1] - m[3 * j]) for j in (0, 1)]
    print("   wave for unequal bits per unit clock, forms P and V: mirror %.4f, %.4f; quarter, density %.4f, %.4f; pressure %.4f, %.4f; ratios %s, %s" % (*um, *u["density"], *u["pressure"], np.round(np.array(um) / u["density"], 4), np.round(np.array(um) / u["pressure"], 4)))
    out.append(dict(k=k, unequal=dict(mirror=um, **u)))
P = [r for r in out if r.get("form") == "P" and r["level"] != 0 and r["k"] == 1]
res = {e: bool(max(r[e]["distance"] for r in P) < 0.01) for e in ("density", "pressure")}
print("test 3 (form P, both bit levels, 99/198 cells, distance below 1 %%): density kept %s, pressure kept %s" % tuple("passed" if res[e] else "FAILED" for e in ("density", "pressure")))
json.dump(dict(test=3, rows=out, passed=res, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(M.HERE, "t3_ends.json"), "w"), indent=1)
