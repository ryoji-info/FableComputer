# -*- coding: utf-8 -*-
"""t2_drift.py (lane C, round 2): the quarter cell of core.py with a drift against round 1's numbers (mirror\\c4_pair_100.log, dtime.py: law G, friction on the momentum, sharp edge of K, 100 cells) and against the published design D under law M.
usage: t2_drift.py <out.json> <cells>"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *            # noqa
from core import run
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
N = int(sys.argv[2])
CASES = [("design D, ideal end", 0.05975, 0.0), ("the same without drift", 0.0, 0.0), ("150 ohm um", 0.05975, 150.0), ("150 ohm um without drift", 0.0, 150.0), ("ideal end, drift 0.14423", 0.14423, 0.0)]
OLDV = {"design D, ideal end": (0.3651, 0.3382, 0.3260, 0.2844, 0.2249), "the same without drift": (0.2931, 0.2729, 0.1923, 0.2100, 0.1385), "150 ohm um": (0.0786, 0.0716, 0.0070, 0.1031, 0.0771), "150 ohm um without drift": (0.0788, 0.0725, 0.0064, 0.0285, 0.0172),
        "ideal end, drift 0.14423": (0.3038, 0.4536, 0.4226, 0.4252, 0.3404)}
out = []
for law, ke, cases in (("G", "sharp", CASES), ("G", "soft", CASES), ("M", "sharp", CASES[:2]), ("M", "soft", CASES[:2])):
    rows = [dict(A=0.06, form="P", J=J, R=R, Si=s) for _, J, R in cases for s in (-0.2, 0.4)]
    o = run(rows, law=law, kedge=ke, N=N, geom="quarter", nslot=3, read_slots=(2,), t_pre=60.0, kappa=0.0, dt_factor=1.5)
    for i, (nm, J, R) in enumerate(cases):
        z, zy = o["Z"][2 * i:2 * i + 2, 0, 1], o["Zy"][2 * i:2 * i + 2, 0, 1]
        q = dict(law=law, edge=ke, cells=N, case=nm, J=J, R=R, size0=float(abs(z[0])), size1=float(abs(z[1])), wave_unequal=float(abs(z[1] - z[0])), wave_unequal_by_density=float(abs(zy[1] - zy[0])), umax=o["umax"][2 * i:2 * i + 2].tolist())
        out.append(q)
        print("law %s, %s edge, %d cells, %-26s: sizes %.4f %.4f wave %.4f (density %.4f) speeds %.4f %.4f%s" % (law, ke, N, nm, q["size0"], q["size1"], q["wave_unequal"], q["wave_unequal_by_density"], *q["umax"],
              "   round 1: sizes %.4f %.4f wave %.4f speeds %.4f %.4f" % OLDV[nm] if law == "G" and ke == "sharp" else "   (published: 0.398; round 1's program on 100 cells 0.401)" if nm.startswith("design D") and law == "M" else ""), flush=True)
    print("   %d steps per period, %.0f s" % (o["npp"], o["seconds"]), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(sys.argv[1], "w"), indent=1)
print("done", time.strftime("%H:%M:%S"))
