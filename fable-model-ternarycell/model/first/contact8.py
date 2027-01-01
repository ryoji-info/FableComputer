# -*- coding: utf-8 -*-
"""How much the reading of the contact in PLAN8, 1.4 matters: held arms with a length error of -2 % and +2 %, once with the contact's conductance growing with its length (g_c = 0.5279 (1 + eps), as in all rows of set U) and once with g_c = 0.5279.
Written 27 December 2026.  No row of this file belongs to a set.   usage: contact8.py    writes contact8.json"""
import os

import numpy as np

import rows8 as W
import sets8 as T
from rows8 import A, HERE, fast8, now

out = []
for fr, n in (("0.85", "U-85"), ("0.40", "U-40")):
    ax = T.axis_of(T.S[n]); st = lambda z: z * np.exp(-1j * ax["theta"]) / ax["step"]
    for e in (-0.02, 0.02):
        rows = [A.row(k, lv * 4, [1.0] * 4, fr, eps=e, **({} if own else dict(gc=A.GC))) for own in (True, False) for k in "PN" for lv in "HL"]; y = fast8.run(A.job(rows, eps=e, nslots=4), every=True)["S"][:, A.RE, 3].reshape(2, 2, 2)
        d = st(y[0] - y[1])
        out.append(dict(friction_ps=A.FR[fr]["ps"], eps=e, change_of_the_arms_output_in_steps={k + lv: [float(d[i, j].real), float(d[i, j].imag)] for i, k in enumerate("PN") for j, lv in enumerate("HL")})); print(out[-1])
m = max(abs(v[0]) for x in out for v in x["change_of_the_arms_output_in_steps"].values()); W.dump(dict(what=__doc__.split("\n")[0], largest_change_along_in_steps=m, time=now(), rows=out), os.path.join(HERE, "contact8.json"), indent=1); print("largest change along the axis: %.5f steps" % m)