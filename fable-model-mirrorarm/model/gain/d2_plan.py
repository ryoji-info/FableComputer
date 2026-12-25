# -*- coding: utf-8 -*-
"""D2, the cells of the plan: growth of the odd wave under Part V's pump pattern, mirrored.  Pump at 2 THz on Si (+p) and So (-p).  Stacks 2/2/2 (Part V's lengths) and 5/5/5 (main lengths);
contacts none, c50, c220; forms V and P; friction time 0.85 and 0.40 ps; pump up to the ceiling.  usage: d2_plan.py <m>
(Replaces d2_onset.py, whose fit fell below rounding.)"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
m = int(sys.argv[1])
rows = []
for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)):
    for tau in (0.85, 0.40):
        for con in CON:
            for form in ("V", "P") if tau == 0.85 else ("V",):
                for p in (0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.24, 0.28):
                    rows.append(dict(stack=st, len=ln, tau=TAU * tau / 0.85, form=form, dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")], name="%d/%d/%d" % st, con=con, tau_ps=tau, p=float(p), **CON[con]))
print(len(rows), "rows", flush=True)
res = [dict(stack=w["name"], tau_ps=w["tau_ps"], contact=w["con"], form=w["form"], p=w["p"], **r) for w, r in zip(rows, grow(rows, m))]
json.dump(res, open(os.path.join(HERE, "d2_plan_cells_m%d.json" % m), "w"), indent=0)
keys = []
for r in res:
    k = (r["stack"], r["tau_ps"], r["contact"], r["form"])
    if k not in keys:
        keys.append(k)
for k in keys:
    s = [r for r in res if (r["stack"], r["tau_ps"], r["contact"], r["form"]) == k]
    inside = [r for r in s if r["urun"] <= CEIL and not r["dead"]]
    b = max(inside, key=lambda r: r["rate"])
    print("%s %.2f ps %-4s form %s: no pump %+.3f; best inside the ceiling %+.3f at p %.2f (speed %.3f, hmin %.2f); last p inside %.2f, rate %+.3f; largest spread %.4f; any growth: %s" % (
        k + (s[0]["rate"], b["rate"], b["p"], b["urun"], b["hmin"], inside[-1]["p"], inside[-1]["rate"], max(r["spread"] for r in inside), any(r["rate"] > 0 for r in s if not r["dead"]))), flush=True)
