# -*- coding: utf-8 -*-
"""Check: third_fast.py against third.py on the same rows (all forms, contacts, drift, tones, random forces with the same seed; 100 cells, one slot), and the time per step of each."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3
import third_fast as TF

rows = [dict(J=J, A=A, sig=s, R=R, form=f) for J, A in ((0.0, 0.14), (0.05975, 0.2)) for f in ("density", "pressure", "R_rest", "R_now") for R in (10.0, 57.2, 200.0) for s in (-0.20, 0.40)]
rows += [dict(J=0.0, A=0.4, sig=-0.20, R=0.0, form="density"), dict(J=0.0, A=0.14, sig=0.4, R=57.2, form="density", noise=0.00384, seed=5)]
out = {}
for name, kw in (("held", {}), ("random forces", dict(langevin=dict(theta=8.3e-6, seed=3, terminal=True)))):
    kw = dict(nslot=1, slots_read=(0,), dt_factor=0.75, t_start=140.0, **kw)
    a, b = T3.run(rows, 100, **kw), TF.run(rows, 100, **kw)
    ok = np.isfinite(a["dead_t"]) == np.isfinite(b["dead_t"])
    d = np.nanmax(np.abs(b["Z"] - a["Z"]) / np.nanmax(np.abs(a["Z"]), 2, keepdims=True))
    live = ~np.isfinite(a["dead_t"])
    v = {k: float(np.abs(b[k][live] / np.where(a[k][live] == 0, 1, a[k][live]) - 1).max()) for k in ("umax", "umax_source", "hmin")}
    out[name] = dict(phasor=float(d), **v, same_rows_dropped=bool(ok.all()), seconds=[a["seconds"], b["seconds"]])
    print("%s: largest relative difference of a phasor %.1e, %s; the same rows drop out: %s; %.0f s and %.0f s" % (name, d, ", ".join("%s %.1e" % x for x in v.items()), ok.all(), a["seconds"], b["seconds"]), flush=True)
json.dump(out, open(os.path.join(HERE, "third_fast_check.json"), "w"), indent=1)
