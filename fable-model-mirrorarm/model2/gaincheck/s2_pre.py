# -*- coding: utf-8 -*-
"""Short scan for a start of the search with load (second sitting): cells like D5 (short outer gate, long gap) with the next gate of their own size attached; gap length, length of the inner gate and voltages varied; rate, speed, density under a steady pump, 60 cells.
Writes the best ones as start cells (s2_start_loaded2.json)."""
import itertools
import json
import os

from s2_halfload import *

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for l2, l3, f1, s in itertools.product((200, 260, 320, 400), (20, 35, 55), (0.75, 0.9), (0.6, 0.9)):
    rows.append([116.6, 5.1, 124.4, 285.1 * f1, l2, l3, -0.073, 0.21 * s, 0.0, 0.72 * s, 216.0, 0, 0])
rng = np.random.default_rng(8)
for _ in range(80):
    rows.append([rng.uniform(70, 118), rng.uniform(5, 8), rng.uniform(70, 130), rng.uniform(130, 300), rng.uniform(150, 420), rng.uniform(20, 70), rng.uniform(-0.2, 0.2), rng.uniform(0.08, 0.25), 0.0, rng.uniform(0.2, 0.7), rng.uniform(200, 320), 0, 0])
tic = time.time()
r = evaluate_load(rows, N=48, ramp=12.0, nset=14, nmes=6, cfl=1.1)
f = np.where(r["dead"] | ~np.isfinite(r["rate"]), -9, r["rate"]) - 25 * np.maximum(r["speed"] - 0.36, 0) - 5 * np.maximum(0.30 - r["hmin"], 0)
k = np.argsort(-f)
for j in k[:12]:
    print("merit %.3f rate %.3f speed %.3f density %.2f | %s" % (f[j], r["rate"][j], r["speed"][j], r["hmin"][j], " ".join("%.3g" % v for v in rows[j][:11])), flush=True)
json.dump(dict(best=[dict(cell=[float(v) for v in rows[j]], merit=float(f[j]), rate=float(r["rate"][j]), speed=float(r["speed"][j])) for j in k[:12]]), open(os.path.join(HERE, "s2_start_loaded2.json"), "w"), indent=1)
print("%d cells, %.0f s" % (len(rows), time.time() - tic))