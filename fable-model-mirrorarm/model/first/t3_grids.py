# -*- coding: utf-8 -*-
"""Test 3 on finer grids: quarter cell with the ideal source end and mirrored arm at the clock 0.002, against each other and against the linear solution (lin_answer.json).
usage (through with_gpu.py): t3_grids.py"""
import json
import os

import numpy as np

import card
import cellmodel as M
from t2345 import B0, B1, mrow, qrow

lin = {(r["form"], r["level"]): (complex(*r["quarter"]), complex(*r["mirror"]["10"])) for r in json.load(open(os.path.join(M.HERE, "lin_answer.json")))["rows"]}
S = [(f, lv) for f in "PV" for lv in (B0, B1, 0.0)]; Z = {}
for k in (1, 2, 3, 4):
    Z["q", k] = card.run(M.Job(M.Geo("quarter", N=99 * k), [qrow(0.002, lv, f) for f, lv in S], nslots=3, npp=400 * k, dec=2 * k), chunk=800 * k)["Z"][:, 1, 2] / 0.002
for k in (1, 2, 3):
    Z["m", k] = card.run(M.Job(M.Geo("mirror", N=198 * k), [mrow(0.002, lv, f) for f, lv in S], nslots=3, npp=400 * k, dec=2 * k), chunk=800 * k)["Z"][:, 1, 2] / 0.002
out = []
print("read end 42.864, third slot, clock 0.002; 'distance' in percent of the size of the quarter cell's answer\n| form | level | cells (quarter / mirror) | quarter | mirror | mirror against quarter | quarter against its linear value | mirror against its linear value |\n|---|---|---|---|---|---|---|---|")
for i, (f, lv) in enumerate(S):
    for k in (1, 2, 3, 4):
        q, m = Z["q", k][i], Z["m", k][i] if ("m", k) in Z else None; lq, lm = lin[f, lv]; p = lambda z: "%.4f at %.2f deg" % (abs(z), np.degrees(np.angle(z)))
        r = dict(form=f, level=lv, k=k, quarter=[q.real, q.imag], mirror=None if m is None else [m.real, m.imag], distance=None if m is None else abs(m - q) / abs(q), size_ratio=None if m is None else abs(m) / abs(q), quarter_to_linear=abs(q - lq) / abs(lq), mirror_to_linear=None if m is None else abs(m - lm) / abs(lm)); out.append(r)
        print("| %s | %+.2f | %d / %s | %s | %s | %s | %.2f %% | %s |" % (f, lv, 99 * k, 198 * k if m is not None else "-", p(q), p(m) if m is not None else "-", "%.2f %%" % (100 * r["distance"]) if m is not None else "-", 100 * r["quarter_to_linear"], "%.2f %%" % (100 * r["mirror_to_linear"]) if m is not None else "-"))
json.dump(dict(rows=out), open(os.path.join(M.HERE, "t3_grids.json"), "w"), indent=1)
