# -*- coding: utf-8 -*-
"""T3 on finer grids: gain of a small clock (0.0005, form P, held 300 units) at J = 0.05975 against no drift, sharp K as in the reference (drift_law.json), 99, 198, 396 cells; and 0.7 of the threshold for law M.  Only through with_gpu.py.  writes t3_grids.json"""
import json
import math
import os

import numpy as np

import card3
import cell3 as M

out = []; lv = (0.0, -0.2, 0.4); want = {"M": (6.25, 7.01, 2.47), "G": (2.61, 2.59, 1.53)}
for law in "MG":
    for edge in (0.0, 10.0):
        for f in (1, 2, 4):
            c = M.Cell("quarter", edge=edge, N=99 * f); r = card3.run(M.Job(c, [dict(form="P", fast={"T": 0.0005}, lv0={"S1": a}, J=J, bits=[0]) for a in lv for J in (0.0, 0.05975)], law, nslots=1, npp=400 * f, dec=2 * f, env="steady", reads=[299.0], tend=300.0), two=False)
            z = np.abs(r["Y"]).reshape(3, 2); g = [float(20 * math.log10(z[k, 1] / z[k, 0])) for k in range(3)]; e = dict(law=law, k_edge_nm=edge, cells=c.N, gain_dB=dict(zip(("0", "-0.20", "+0.40"), g)), reference=want[law], difference=[float(a - b) for a, b in zip(g, want[law])]); out.append(e); print(json.dumps(e), flush=True)
json.dump(out, open(os.path.join(M.HERE, "t3_grids.json"), "w"), indent=1)
