# -*- coding: utf-8 -*-
"""D2: pump onset of the mirrored cell.  Pump at 2 THz on Si (+p) and So (-p).  Stacks 2/2/2 (Part V's lengths) and 5/5/5 (main lengths); contacts none, c50, c220; forms V and P;
friction time 0.85 and 0.40 ps.  usage: d2_onset.py <m>"""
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
                for p in (np.arange(0.02, 0.1301, 0.005) if tau == 0.85 else np.arange(0.06, 0.2801, 0.01)):
                    rows.append(dict(stack=st, len=ln, tau=TAU * tau / 0.85, form=form, dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")], name="%d/%d/%d" % st, con=con, tau_ps=tau, p=float(p), **CON[con]))
print(len(rows), "rows", flush=True)
o = growth(rows, m, log=10)
res = []
for w, r in zip(rows, o):
    res.append(dict(stack=w["name"], tau_ps=w["tau_ps"], contact=w["con"], form=w["form"], p=w["p"], **r))
json.dump(res, open(os.path.join(HERE, "d2_onset_m%d.json" % m), "w"), indent=0)
keys = []
for r in res:
    k = (r["stack"], r["tau_ps"], r["contact"], r["form"])
    if k not in keys:
        keys.append(k)
for k in keys:
    s = [r for r in res if (r["stack"], r["tau_ps"], r["contact"], r["form"]) == k]
    p, g, u = [r["p"] for r in s], [r["rate"] for r in s], [r["u"] for r in s]
    x = zero(p, g)
    if x is None:
        print(k, "no onset up to p = %.3f; rates %s" % (p[-1], " ".join("%.3f:%+.3f(u%.2f)" % (a, b, c) for a, b, c in zip(p, g, u))))
    else:
        print(k, "onset p %.4f, fluid speed there %.3f (run %.3f), C2 %.3f, E2 %.3f, hmin %.3f; growth per period at 1.1 x onset %+.3f, 1.25 x %+.3f; p at speed 0.386: %s" % (
            x, at(p, u, x), at(p, [r["urun"] for r in s], x), at(p, [r["C2"] for r in s], x), at(p, [r["E2"] for r in s], x), at(p, [r["hmin"] for r in s], x), at(p, g, 1.1 * x), at(p, g, 1.25 * x),
            ("%.4f" % np.interp(0.386, u, p)) if max(u) > 0.386 else "> %.3f" % p[-1]), flush=True)
