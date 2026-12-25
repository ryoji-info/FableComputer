# -*- coding: utf-8 -*-
"""Stage B, part B2: how the onsets and the rates depend on the grid, on the width of the change of the source condition and on the edge of the stiffness.  Written 24 December 2026.  Only through common\\with_gpu.py.
writes b_grid2.json.  For each case: rate of the 1-THz wave (matrix) at five pumps, 0.004 apart, around the onset of b_onset.json; onset by a straight line between the two pumps beside the zero.
Rates at fixed pumps for the rows without an onset (57.2 and 150 ohm um: 0.24 and 0.36; law G, 20 ohm um: 0.32 and 0.36)."""
import json
import os
import time

import numpy as np

import b_onset as O
import b_pump as B
import pump3
from cell3 import HERE

ON = json.load(open(os.path.join(HERE, "b_onset.json"), encoding="utf-8"))["rows"]; KEY = lambda e: (e["law"], e["friction_ps"], e["source_end"], e["R_ohm_um"]); out = []; t = time.time()
CASES = [("80 cells, 400 steps, width 0.01 (the table)", 80, 400, 0.01, 10.0), ("80 cells, 800 steps, width 0.01", 80, 800, 0.01, 10.0), ("80 cells, 800 steps, width 0.005", 80, 800, 0.005, 10.0), ("80 cells, 400 steps, width 0.02", 80, 400, 0.02, 10.0), ("160 cells, 800 steps, width 0.01", 160, 800, 0.01, 10.0), ("160 cells, 1200 steps, width 0.005", 160, 1200, 0.005, 10.0), ("80 cells, 400 steps, width 0.01, sharp edge of K", 80, 400, 0.01, 0.0), ("160 cells, 1200 steps, width 0.01, sharp edge of K", 160, 1200, 0.01, 0.0)]
for lab, N, npp, w, edge in CASES:
    c = B.part5(N, edge)
    for law in "MG":
        E = [e for e in ON if e["law"] == law]; rows, tag = [], []
        for e in E:
            p = e["onset_p"] + 0.004 * np.arange(-2, 3) if "onset_p" in e else np.array([0.24, 0.36]) if e["R_ohm_um"] > 50 else np.array([0.32, 0.36])
            for q in p:
                rows.append(B.row5(float(q), e["R_ohm_um"], e["source_end"], "85" if e["friction_ps"] == 0.85 else "40")); tag.append((KEY(e), float(q)))
        r = O.rate(c, npp, law, rows, w)
        for e in E:
            i = [k for k, (key, _) in enumerate(tag) if key == KEY(e)]; p, g = [tag[k][1] for k in i], [r[k]["rate"] for k in i]; y = O.crossing(p, g) if "onset_p" in e else None; x = dict(case=lab, cells=N, npp=npp, width=w, k_edge_nm=edge, law=e["law"], friction_ps=e["friction_ps"], source_end=e["source_end"], R_ohm_um=e["R_ohm_um"], p=p, rate_per_ps=g, frequency_THz=[r[k]["f"] for k in i], umax=[r[k]["umax"] for k in i], onset_p=None if y is None else float(y[1])); out.append(x)
            if y is not None:
                j = y[0]; f = (y[1] - p[j]) / (p[j + 1] - p[j]); x["umax_at_onset"] = float(x["umax"][j] + f * (x["umax"][j + 1] - x["umax"][j]))
            print("%-52s | %s %.2f %-7s R %5.1f | %s | %s" % (lab, *KEY(e), "onset %.4f, speed %.4f" % (x["onset_p"], x["umax_at_onset"]) if y is not None else "no onset here", " ".join("%.4f:%s" % (a, "-" if b is None else "%+.3f" % b) for a, b in zip(p, g))), flush=True)
    json.dump(dict(what="B2: grid, width of the change at the source, edge of K", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_grid2.json"), "w", encoding="utf-8"), allow_nan=False)
print("%.0f s" % (time.time() - t))
