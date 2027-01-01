# -*- coding: utf-8 -*-
"""Recount of the first code: two additions for the remarks of the report (not blind; from the stored rows).
  trim     0.85 ps, arm P 1 % too short, zero-low cell: v against the shift d (the case with two zeros), and the slope of v at every zero that is taken
  bounds   95 % bounds (Clopper and Pearson) of the shares of wrong reads that the text quotes; they take the reads as independent
Output: more8.json"""
import json
import os
import time

import numpy as np
from scipy.stats import beta

from recount8 import frame_of
from rows_in import Block, read_set, yy

HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "blind", "recount8_first.json"), encoding="utf-8"))
out = {}
F = frame_of(Block(read_set("R-SG-85"), "tune_nf"))
rows = read_set("U-85")
yN = [yy(r)[3] for r in rows if r["what"] == "table" and r["kind"] == "N" and r["levels"][0] == "L" and r["eps"] == 0 and r["g"][0] == 1][0]
c = {}
for r in rows:
    if r["what"] == "trim" and r["levels"][0] == "L" and abs(r["eps"] + 0.01) < 1e-9:
        d = round(r["gate_levels"]["L"]["Si"] + 0.2, 10) if r.get("gate_levels") else 0.0
        c[d] = (((yy(r)[3] + yN) * F["rot"]).real, ((yy(r)[3] + yN) * F["rot"]).imag, r["hmin"])
d = sorted(c)
between = [x for x in d if -0.2443 < x < -0.1372]
low = min(between, key=lambda x: c[x][0])
out["trim_0.85_minus_1_percent_zero_low"] = dict(curve=[[x, float(c[x][0]), float(c[x][1])] for x in d], smallest_v_between_the_two_zeros=float(c[low][0]), at_d=low)
out["slope_of_v_at_the_zero_taken"] = [dict(friction_ps=t["friction_ps"], eps_P=t["eps_P"], zero=t["zero"], slope=min(t["roots_in_the_range"], key=lambda q: abs(q["d_from_the_scan_alone"]))["slope_v_per_unit_of_level"]) for t in M["U"]["trim"] if t["d"] is not None]


def cp(k, n):
    return [0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)), float(beta.ppf(0.95 if k == 0 else 0.975, k + 1, n - k))]


out["bounds_95_percent"] = {"%d of %d" % (k, n): cp(k, n) for k, n in ((0, 256), (0, 512), (0, 1024), (0, 16384), (1, 128), (1, 256), (1, 512), (2, 512), (4, 512), (6, 256), (8, 512), (24, 512))}
out["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(out, open(os.path.join(HERE, "more8.json"), "w", encoding="utf-8"), indent=1)
print("v against d:", " ".join("%+.3f:%+.4f" % (x, c[x][0]) for x in d if x <= 0))
print("smallest v between the two zeros %.5f at d = %+.3f" % (c[low][0], low))
for t in out["slope_of_v_at_the_zero_taken"]:
    print("  slope", t)
for k, v in out["bounds_95_percent"].items():
    print("  %-12s %.3f %% to %.3f %%" % (k, 100 * v[0], 100 * v[1]))
