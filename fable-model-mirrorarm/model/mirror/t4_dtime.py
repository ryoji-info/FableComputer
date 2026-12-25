# -*- coding: utf-8 -*-
"""C4: test of the time program for graphene's drift law (dtime.py) against its linear program (dlaw.py) at a small clock, then the held pair of Part VI's published design D (drift 0.05975, clock 0.06 the same
swing everywhere, levels -0.20/+0.40 on the source-side S gate, ideal source end), under both friction forms (lane C)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw
import dtime
from par import *            # noqa

out = dict(small=[], pair=[])
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
for fric in ("p", "v"):
    A = 0.0005
    rows = [dict(A=A, form="P", J=0.05975, R=R, Si=s) for R in (0.0, 150.0) for s in (0.0, -0.2, 0.4)]
    rows += [dict(x, A=0.0) for x in rows]
    o = dtime.held(rows, N=N, nslot=2, fric=fric, t_pre=60.0)
    n = len(rows) // 2
    z = (o["Z"][:n, 1] - o["Z"][n:, 1]) / A
    for i in range(n):
        ref = complex(dlaw.Drift("dirac", 0.05975, rows[i]["Si"], fric, dx=0.002).answer(1j * W0, rows[i]["R"] / ZU)[0])
        rec = dict(friction=fric, R=rows[i]["R"], level=rows[i]["Si"], time=abs(z[i]), linear=abs(ref), ratio=abs(z[i]) / abs(ref), phase_deg=float(np.degrees(np.angle(z[i] / ref))), cells=N)
        out["small"].append(rec)
        print("friction %s, R %5.1f, level %+.2f: size per unit clock in time %.4f, linear %.4f, ratio %.4f, phase between them %.2f deg" % (fric, rec["R"], rec["level"], rec["time"], rec["linear"], rec["ratio"], rec["phase_deg"]), flush=True)
    print("   %d cells, %.0f s" % (N, o["seconds"]))
for fric in ("p", "v"):
    for cells in (N, 2 * N) if N <= 100 else (N,):
        o = dtime.held([dict(A=0.06, form="P", J=0.05975, Si=s) for s in (-0.2, 0.4)], N=cells, nslot=3, fric=fric, t_pre=60.0)
        z = o["Z"]
        D = np.abs(z[1] - z[0])
        rec = dict(friction=fric, cells=cells, size0=float(abs(z[0, 1])), size1=float(abs(z[1, 1])), angle=float(np.degrees(np.angle(z[1, 1] / z[0, 1]))), unequal=[float(v) for v in D], umax=o["umax"].tolist(), hmin=o["hmin"].tolist())
        out["pair"].append(rec)
        print("design D, graphene's law, friction %s, %d cells: sizes %.4f %.4f, %.1f deg apart, wave for unequal bits %s, largest speeds %.4f %.4f   %.0f s" % (fric, cells, rec["size0"], rec["size1"], rec["angle"], np.round(D, 4), *o["umax"], o["seconds"]), flush=True)
json.dump(out, open(__file__.replace(".py", ".json"), "w"), indent=1)
