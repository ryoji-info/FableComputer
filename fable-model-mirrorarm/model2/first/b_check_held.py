# -*- coding: utf-8 -*-
"""Stage B, part B1: the held states of b_held.json at every read end, and against Part VI's Table B12 (every end put right, density kept, first code).  Written 24 December 2026 by the third subagent.  Reads files only.   writes b_check_held.json"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); H = json.load(open(os.path.join(HERE, "b_held.json"), encoding="utf-8")); print(H["what"], H["time"]); TR = [38.864, 42.864, 46.864, 50.864, 54.864]
g = {}
for x in H["rows"]:
    g[(x["design"], x["law"], x["R_ohm_um"], x["cells"], x["k_edge_nm"], x["bit"])] = x
out = []
for k in sorted({k[:5] for k in g}, key=str):
    a, b = g[k + (0,)], g[k + (1,)]; za, zb = (np.array([complex(*v) for v in y["Z"]]) for y in (a, b)); L = []
    for j in range(3):
        L.append("%s: %.4f, %.4f, %.1f, %.4f" % (TR[j], abs(za[j]), abs(zb[j]), np.degrees(np.angle(zb[j] / za[j])), abs(zb[j] - za[j]))); out.append(dict(design=k[0], law=k[1], R_ohm_um=k[2], cells=k[3], k_edge_nm=k[4], read_end=TR[j], sizes=[abs(za[j]), abs(zb[j])], angle_deg=float(np.degrees(np.angle(zb[j] / za[j]))), wave_unequal=abs(zb[j] - za[j]), umax=[a["umax"], b["umax"]], density_min=[a["density_min"], b["density_min"]]))
    print(k, " | ".join(L), "| speeds %.4f %.4f | densities %.4f %.4f" % (a["umax"], b["umax"], a["density_min"], b["density_min"]))
# Part VI, Table B12, "density kept", first code (99 cells, sharp edge, held states, third slot, read end 38.864): wave, speed
B12 = {("D", 0): (0.429, 0.358), ("D", 1): (0.357, 0.253), ("N", 0): (0.471, 0.346), ("N", 1): (0.501, 0.268)}; W12 = {"D": 0.398}
print("\nagainst Table B12 (law M, sharp edge, R = 0, read end 38.864):"); cmp_ = []
for (d, bit), (w, u) in B12.items():
    x = g[(d, "M", 0.0, 99, 0.0, bit)]; z = abs(complex(*x["Z"][0])); y = g[(d, "M", 0.0, 99, 10.0, bit)]; zy = abs(complex(*y["Z"][0])); cmp_.append(dict(design=d, bit=bit, table_B12=[w, u], this_code_sharp_edge=[z, x["umax"]], this_code_10_nm_edge=[zy, y["umax"]])); print("  %s bit %d: Table B12 wave %.3f speed %.3f | sharp edge %.4f %.4f | 10-nm edge %.4f %.4f" % (d, bit, w, u, z, x["umax"], zy, y["umax"]))
json.dump(dict(states=out, against_table_B12=cmp_), open(os.path.join(HERE, "b_check_held.json"), "w", encoding="utf-8"), indent=1)
