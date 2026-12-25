# -*- coding: utf-8 -*-
"""Second sitting, tests (1) to (3) of the brief.
(1) Part V's quarter cell, power iteration with the same settings as the mirrored cells (d1_contact.grow_q).
(2) two of Part V's cells back to back: Pair with Rm = 0.
(3) the hold let go: Rm upward, against the mirrored cell without contact of the first sitting (onset.grow, geometry 'mirror').
usage: s1_hold.py <m> <stack 222|555> <friction time ps>"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mid import *
from d1_contact import grow_q
from onset import grow

torch.set_num_threads(1)
m, stn, tps = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
st, ln = ((2, 2, 2), PART5) if stn == "222" else ((5, 5, 5), MAIN)
tau = TAU * tps / 0.85
P = [0.0, 0.04, 0.08, 0.12, 0.14, 0.15, 0.16, 0.18, 0.20, 0.24, 0.28] if tps == 0.85 else [0.0, 0.08, 0.16, 0.20, 0.24, 0.26, 0.28, 0.32]
fn = os.path.join(HERE, "s1_hold_%s_%.2f_m%d.json" % (stn, tps, m))
out = dict(stack=stn, tau_ps=tps, cells_per_half=21 * m, P=P, quarter={}, pair=[], mirror=[])


def save():
    json.dump(out, open(fn, "w"), indent=0)


drq = lambda p: [("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")]
tic = time.time()
line = lambda s: " ".join("%.2f:%+.3f(%.2f)%s" % (p, r["rate"], r["urun"], "D" if r["dead"] else "") for p, r in zip(P, s))
for src in ("both", "density", "pressure"):
    s = grow_q([dict(stack=st, len=ln, form="P", src=src, tau=tau, dr=drq(p)) for p in P], m, nper=18, last=5)
    ok = [i for i, r in enumerate(s) if not r["dead"]]
    x = zero([P[i] for i in ok], [s[i]["rate"] for i in ok])
    out["quarter"][src] = dict(onset=x, rows=s)
    print("(1) quarter cell, %-8s onset %s | %s" % (src, x, line(s)), flush=True)
    save()
for src in ("both", "density"):
    for Rm in ((0.0, 5.0, 10.0, 20.0, 35.0, 57.2, 100.0, 200.0, 400.0) if src == "both" else (0.0, 20.0, 57.2, 100.0)):
        s = grow_pair([dict(stack=st, len=ln, form="P", src=src, Rm=Rm, tau=tau, dr=drq(p)) for p in P], m)
        ok = [i for i, r in enumerate(s) if not r["dead"]]
        x = zero([P[i] for i in ok], [s[i]["rate"] for i in ok])
        u = float(np.interp(x, [P[i] for i in ok], [s[i]["urun"] for i in ok])) if x else None
        out["pair"].append(dict(src=src, Rm=Rm, onset=x, speed_at_onset=u, rows=s))
        print("(2,3) two halves, node held by %6.1f ohm um, %-8s onset %s (speed %s) | %s | %.0f s" % (Rm, src, x and round(x, 4), u and round(u, 3), line(s), time.time() - tic), flush=True)
        save()
for con, kw in (("none", {}), ("c220", dict(gc=0.7258, lc=220.0)), ("c50", dict(gc=0.1650, lc=50.0))):
    s = grow([dict(stack=st, len=ln, form="P", tau=tau, dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")], **kw) for p in P], m)
    ok = [i for i, r in enumerate(s) if not r["dead"]]
    out["mirror"].append(dict(contact=con, onset=zero([P[i] for i in ok], [s[i]["rate"] for i in ok]), rows=s))
    print("(3) one sheet, side contact %-5s onset %s | %s | %.0f s" % (con, out["mirror"][-1]["onset"], line(s), time.time() - tic), flush=True)
    save()
