# -*- coding: utf-8 -*-
"""Stage B, part B2: a closer look at two odd values of the checks.  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_odd.json
(1) law G, 20 ohm um, density kept, p 0.32 on 160 cells, 1200 steps, width 0.005: rate -0.187, where every other grid has -0.485 to -0.507 (b_grid2.json);
(2) law G, 57.2 ohm um, density kept, p 0.44: rate +2.09 between -0.23 at 0.40 and -3.07 at 0.48 (b_onset.json, 80 cells).
For each point: residual of the pumped state, the least damped disturbances from the matrix with three sizes of the test steps (1e-7, 1e-6, 1e-5), and the phasors of a small wave over 40 carrier periods."""
import json
import os
import time

import numpy as np

import b_card as C
import b_pump as B
from cell3 import HERE

out = []; t = time.time(); num = lambda x: None if x is None or not np.isfinite(x) else float(x)
for lab, R, N, npp, w, ps in (("20 ohm um, 160 cells, 1200 steps, width 0.005", 20.0, 160, 1200, 0.005, (0.30, 0.31, 0.32, 0.33, 0.34)), ("20 ohm um, 160 cells, 1200 steps, width 0.01", 20.0, 160, 1200, 0.01, (0.30, 0.31, 0.32, 0.33, 0.34)),
                              ("57.2 ohm um, 80 cells, 400 steps, width 0.01", 57.2, 80, 400, 0.01, (0.40, 0.42, 0.43, 0.44, 0.45, 0.46, 0.48)), ("57.2 ohm um, 80 cells, 800 steps, width 0.01", 57.2, 80, 800, 0.01, (0.40, 0.42, 0.43, 0.44, 0.45, 0.46, 0.48))):
    c = B.part5(N); job = C.steady(c, [B.row5(p, R, "density", "85") for p in ps], "G", npp); P = C.pumped(job, w, newton=10); ok = np.nonzero(~P["lost"] & np.isfinite(P["residual"]))[0]; Z, _ = C.follow(job, np.nan_to_num(P["S"], nan=1.0), P["n0"], 40, w); M_ = {}
    for eps in (1e-7, 1e-6, 1e-5):
        A, _ = C.matrix(C.pick(job, ok), P["S"][ok], P["n0"], w, eps=eps)
        for k, a in zip(ok, A):
            M_.setdefault(int(k), {})["%g" % eps] = C.rates(a, 5) if np.isfinite(a).all() else None
    for i, p in enumerate(ps):
        s = C.slope(Z[i], 20, 40) if np.isfinite(Z[i]).all() and np.abs(Z[i]).all() else None; m = M_.get(i, {}); out.append(dict(case=lab, p=p, R_ohm_um=R, cells=N, npp=npp, width=w, residual=num(P["residual"][i]), residuals=[num(x) for x in P["residuals"][:, i]], lost=bool(P["lost"][i]), umax=num(P["umax"][i]), density_min=num(P["hmin"][i]), umax_from_rest=num(P["umax_start"][i]), lost_from_rest=bool(P["lost_from_rest"][i]), rates=m, slope_periods_20_to_39=num(s), Z_sine_start=[[num(x) for x in Z[i].real], [num(x) for x in Z[i].imag]]))
        print("%s | p %.2f | residual %.0e, speed %.4f, density %.3f, lost %s, from rest %s | phasors %s | %s" % (lab, p, P["residual"][i], P["umax"][i], P["hmin"][i], bool(P["lost"][i]), bool(P["lost_from_rest"][i]), "-" if s is None else "%+.4f" % s, "; ".join("eps %s: %s" % (e, "-" if v is None else " ".join("%.3f(%.2f)" % x for x in v[:3])) for e, v in m.items())), flush=True)
json.dump(dict(what="B2: two odd values", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_odd.json"), "w", encoding="utf-8"), allow_nan=False); print("%.0f s" % (time.time() - t))
