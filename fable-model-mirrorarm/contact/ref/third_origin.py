# -*- coding: utf-8 -*-
"""Check: how much the carrier's phase at the start of the first slot matters for the held states (reference subagent, 23 December 2026).
First code and this program: the carrier sin(w0 t) runs from the start of the settling, 150 units before slot 0, so it stands at 37 degrees when slot 0 starts.  Second code: t = 0 at the start of
slot 0.  Rows of held_N_100.json and held_D_100.json (density form) again with the second origin; phasors against the carrier of each run."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3
import third_fast

rows = [dict(J=J, A=A, R=R, sig=s, form="density") for J, A, R in ((0.0, 0.140, 0), (0.0, 0.200, 0), (0.05975, 0.060, 0), (0.05975, 0.100, 0), (0.0, 0.140, 57.2), (0.0, 0.320, 57.2), (0.05975, 0.060, 57.2), (0.05975, 0.260, 57.2)) for s in (-0.20, 0.40)]
old = {(r["J"], r["A"], r["R"], r["sig"]): r for d in "ND" for r in json.load(open(os.path.join(HERE, "held_%s_100.json" % d)))["rows"] if r["form"] == "density"}
b = third_fast.run(rows, 100, dt_factor=0.75, t_start=90.0, phase_origin=T3.SETTLE)
out = []
for i in range(0, len(rows), 2):
    r = rows[i]
    o = [old[r["J"], r["A"], r["R"], s] for s in (-0.20, 0.40)]
    za, zb = np.array([[complex(*z) for z in x["Z"]] for x in o]), b["Z"][i:i + 2, 0]
    ua, ub = abs(za[1] - za[0]), abs(zb[1] - zb[0])
    sa, sb = max(x["umax"] for x in o), float(max(b["umax"][i:i + 2]))
    out.append(dict(J=r["J"], A=r["A"], R=r["R"], change_of_phasors=np.abs(zb / za - 1)[:, :3].tolist(), unequal_first_origin=ua.tolist(), unequal_second_origin=ub.tolist(), speed_first=sa, speed_second=sb))
    print("J %.5f clock %.3f R %5.1f: phasors change by at most %.1e (38.864), %.1e (42.864), %.1e (46.864); unequal bits at 42.864: %.5f -> %.5f; largest speed %.4f -> %.4f" % (
        r["J"], r["A"], r["R"], *np.abs(zb / za - 1).max(0)[:3], ua[1], ub[1], sa, sb), flush=True)
json.dump(out, open(os.path.join(HERE, "third_origin.json"), "w"), indent=1)
print("%.0f s" % b["seconds"])
