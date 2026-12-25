# -*- coding: utf-8 -*-
"""Check: does a longer time step (0.75 instead of 0.5 of the grid time) and a shorter settling with drift (from t = 90 instead of 0) change the held states?  100 cells."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

base = [dict(J=0.0, A=a, sig=s, R=r, form=f) for a, f in ((0.14, "density"), (0.40, "density"), (0.40, "pressure")) for r in (0.0, 57.2, 200.0) for s in (-0.2, 0.4)]
drift = [dict(J=0.05975, A=a, sig=s, R=r, form="density") for a in (0.06, 0.32) for r in (0.0, 57.2, 200.0) for s in (-0.2, 0.4)]
out = {}
for name, rows, st in (("N", base, None), ("D", drift, 0.0)):
    a = T3.run(rows, 100, dt_factor=0.5, t_start=st)
    b = T3.run(rows, 100, dt_factor=0.75, t_start=None if name == "N" else 90.0)
    d = np.abs(b["Z"] - a["Z"])[:, 0, :2] / np.abs(a["Z"])[:, 0, :2]
    du = b["umax"] / a["umax"] - 1
    for i, r in enumerate(rows):
        print("%s clock %.3f level %+.1f R %5.1f %-8s |Z| %.5f, change of Z at 38.864 / 42.864: %.1e %.1e, of the largest speed %.4f: %+.1e" % (
            name, r["A"], r["sig"], r["R"], r["form"], abs(a["Z"][i, 0, 1]), d[i, 0], d[i, 1], a["umax"][i], du[i]))
    print("%s: largest change %.1e, speed %.1e; %.0f s and %.0f s" % (name, np.nanmax(d), np.nanmax(np.where(np.isnan(d[:, 0]), np.nan, np.abs(du))), a["seconds"], b["seconds"]), flush=True)
    out[name] = dict(rows=rows, change=d.tolist(), change_speed=du.tolist())
json.dump(out, open(os.path.join(HERE, "third_steps.json"), "w"), indent=1)
