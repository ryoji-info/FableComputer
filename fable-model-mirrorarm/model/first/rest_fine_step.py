# -*- coding: utf-8 -*-
"""Noise of the read at rest on twice the cells with 1/8 of the base time step (test 5 has 1/2 there): does the 1 to 3 % that the finer grid misses in test 5 go away?  Through with_gpu.py.
Mirrored arm, level 0, contacts none, c50, c220; quarter cell, R = 0, density kept; 64 copies, 85 reads each, W = 1 um; seeds 795,300,000 ...  Writes rest_fine_step.json."""
import json, os, time
import card2 as X, cellmodel as M, cell2 as M2
import numpy as np
from t_second import A, CON, Q, REF5, mrow, qrow

lm = {(x["contact"], x["level"]): x["model"] for x in json.load(open(os.path.join(M.HERE, "lin_noise.json")))["mirror"]}; out = []; C = 64
for geo, rows, tar, name in ((A, [mrow(0, 0.0, gc=v[0], lc=v[1]) for v in CON.values()], [lm[c, 0.0] for c in CON], list(CON)), (Q, [qrow(0, 0.0)], [REF5[0]], ["quarter, R = 0"])):
    for kt in (2, 8):
        g = M.Geo(geo.kind, N=2 * geo.N); r = X.run(M2.Job(g, [dict(s, noise=1.0, W=1.0, seed=795300000 + 1000 * i + c + (0 if geo is A else 10000)) for i, s in enumerate(rows) for c in range(C)], npp=400 * kt, dec=2 * kt, hold=8 * kt), chunk=800 * kt)
        for i, t in enumerate(tar):
            v = (np.abs(r["Z"][i * C:(i + 1) * C]) ** 2 / 2).mean(axis=(1, 2)); o = dict(cell=name[i], cells=g.N, steps_per_half_period=400 * kt, rms=float(np.sqrt(v.mean())), linear=t, ratio=float(np.sqrt(v.mean()) / t), chance=float(v.std(ddof=1) / np.sqrt(C) / 2 / v.mean())); out.append(o)
            print("%-15s %d cells, time step 1/%d of the base step: %.6f, over the linear value %.4f +- %.4f (same noise in both time steps)" % (name[i], g.N, kt, o["rms"], o["ratio"], o["chance"]), flush=True)
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(M.HERE, "rest_fine_step.json"), "w"), indent=1)
