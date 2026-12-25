# -*- coding: utf-8 -*-
"""Stage B, part B2: does the onset depend on the size of the wave?  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_size.json   (beyond the plan's list)
Runs from rest (pump switched on with a raised cosine of 6 units) with start waves of 0.002, 0.02, 0.1 and 0.3 sin(pi x / 2 L) on the density, 150 carrier periods, R = 0, 0.85 ps, both laws, both forms of the source end,
pumps around the small-wave onset.  Printed: size of the 1-THz phasor at the drain in the last carrier period, and its rate over the last 20 periods; largest speed in the last 20 periods."""
import json
import os
import time

import numpy as np

import b_card as C
import b_pump as B
from cell3 import HERE, PS, TC

P = {"G": [0.20, 0.21, 0.22, 0.23, 0.24, 0.25, 0.26, 0.27, 0.28], "M": [0.12, 0.13, 0.135, 0.14, 0.145, 0.15, 0.155]}; A = (0.002, 0.02, 0.1, 0.3); out = []; t = time.time(); c = B.part5(None); npp = 400; n = 150
for law in "GM":
    rows = [B.row5(p, 0.0, e) for e in ("density", "both") for p in P[law]]; got = {}
    for a in A:
        job = C.steady(c, rows, law, npp); got[a] = B.from_rest(job, a, n)
    for i, r in enumerate(rows):
        e = dict(law=law, source_end=("density", "both")[i // len(P[law])], p=P[law][i % len(P[law])], start_waves=[])
        for a in A:
            Z, U, H, dead = got[a]; z = np.abs(Z[i]); s = float(np.polyfit(np.arange(n - 20, n) * TC * PS, np.log(z[-20:]), 1)[0]) if np.isfinite(z[-20:]).all() and (z[-20:] > 0).all() else None
            e["start_waves"].append(dict(start=a, size_at_the_end=B.num(z[-1]), rate_of_the_last_20_periods_per_ps=s, speed_of_the_last_20_periods=B.num(np.max(U[i][-20:])), density_min_of_the_last_20_periods=B.num(np.min(H[i][-20:])), lost=bool(dead[i] > 0), Z=B.cx(Z[i])))
        out.append(e); print("law %s %-7s p %.3f | " % (law, e["source_end"], e["p"]) + " | ".join("start %.3f: %s, rate %s, speed %s%s" % (x["start"], "-" if x["size_at_the_end"] is None else "%.4f" % x["size_at_the_end"], "-" if x["rate_of_the_last_20_periods_per_ps"] is None else "%+.3f" % x["rate_of_the_last_20_periods_per_ps"], "-" if x["speed_of_the_last_20_periods"] is None else "%.3f" % x["speed_of_the_last_20_periods"], " LOST" if x["lost"] else "") for x in e["start_waves"]), flush=True)
json.dump(dict(what="B2: runs from rest with start waves of different size", periods=n, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_size.json"), "w", encoding="utf-8"), allow_nan=False); print("%.0f s" % (time.time() - t))
