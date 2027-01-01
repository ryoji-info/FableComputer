# -*- coding: utf-8 -*-
"""t_noise_form8.py (lane physics): how much the noise of a hot, driven arm depends on the form of the friction's noise (kin8.py, mnoise).  Pairs of runs with the same random numbers:
   p2_noise8_<85|40>_hot_1.json (old form: lower estimate) and p2_noise8_<85|40>_hot_1_events.json (noise of the friction from its scattering events).
   Ratio of the spreads of a cell, with the chance error of the ratio from leaving out one row of each level at a time (jackknife).   -> t_noise_form8.json"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
out = {}
for t, t2 in (("0.85", "85"), ("0.40", "40")):
    fs = [os.path.join(HERE, "p2_noise8_%s_hot_1%s.json" % (t2, e)) for e in ("", "_events")]
    if not all(os.path.exists(f) for f in fs):
        print("%s ps: not both there yet" % t)
        continue
    d = [json.load(open(f)) for f in fs]
    assert d[0]["seed"] == d[1]["seed"] and d[0]["rows_per_level"] == d[1]["rows_per_level"] and d[0]["reads"] == d[1]["reads"]
    z = [{k: (np.array(x["dev"][k]) @ np.array([1, 1j])).real for k in "HL"} for x in d]            # [row, period], steps, along the axis
    st = [abs(np.array(x["step"]) @ np.array([1, 1j])).mean() for x in d]

    def cell(x, m, skip=None):
        s = 0.0
        for k in "HL":
            q = x[k] if skip is None else np.delete(x[k], skip, 0)
            n = q.shape[1] // m
            s += (q[:, :n * m].reshape(q.shape[0], n, m).mean(2) ** 2).mean()
        return math.sqrt(s)
    e = out[t] = dict(step=st, rows=d[0]["rows_per_level"], reads=len(d[0]["reads"]))
    for m in (1, 3):
        a, b = cell(z[0], m), cell(z[1], m)
        R = d[0]["rows_per_level"]
        j = np.array([cell(z[1], m, i) / cell(z[0], m, i) for i in range(R)])
        er = math.sqrt((R - 1) / R * ((j - j.mean()) ** 2).sum())
        e["%d_period" % m if m == 1 else "%d_periods" % m] = dict(old=a, events=b, ratio=b / a, error=er, F_plain_old=0.5 / a, F_plain_events=0.5 / b)
        print("%s ps, read over %d period(s): spread of a cell %.4f (old form), %.4f (events) steps ; ratio %.3f +- %.3f ; F plain %.1f and %.1f" % (t, m, a, b, b / a, er, 0.5 / a, 0.5 / b))
    c = [np.corrcoef(z[0][k].ravel(), z[1][k].ravel())[0, 1] for k in "HL"]
    e["correlation"] = [float(v) for v in c]
    print("   the two forms' deviations are correlated by %.2f (H), %.2f (L) ; steps %.4f, %.4f" % (*c, *st))
json.dump(out, open(os.path.join(HERE, "t_noise_form8.json"), "w"), indent=1)
