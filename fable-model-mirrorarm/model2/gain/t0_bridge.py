# -*- coding: utf-8 -*-
"""E0, first test: gcell.py with law M, sharp step of K, round 1's contact rule against round 1's cell.py itself (read from its frozen folder), same rows, 3 periods.  Must be equal to rounding."""
import importlib.util
import json
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "gain")
sys.path.insert(0, HERE)
torch.set_num_threads(2)
import gcell as G

sp = importlib.util.spec_from_file_location("cell_round1", os.path.join(OLD, "cell.py"))
C = importlib.util.module_from_spec(sp)
sp.loader.exec_module(C)

B = dict(stack=(28.0, 6.0, 50.0), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0, "cw")], seed=1e-3)
cases = {
    "closed cell of run B with its pump": ("mirror", [B, dict(B, form="P")], 3),
    "mirrored 5/5/5 with the contacts c50 and c220, clock on TL and TR 0.10": ("mirror", [dict(stack=(5, 5, 5), len=C.MAIN, lev={"Si": 0.4}, form="V", gc=g, lc=l, dr=[("TR", 1, 0.1, 0.0, "cw"), ("TL", 1, -0.1, 0.0, "cw")]) for g, l in ((0.1650, 50.0), (0.7258, 220.0))], 3),
    "Part V's quarter cell, ends both, density, pressure, R = 20, pump 0.13": ("quarter", [dict(stack=(2, 2, 2), len=C.PART5, form="P", src=s, R=R, dr=[("S1", 2, 0.13, 0.0, "cw"), ("S2", 2, -0.13, 0.0, "cw")], seed=1e-3) for s, R in (("both", 0), ("density", 0), ("pressure", 0), ("both", 20.0))], 3),
    "quarter 5/5/5 with a drift 0.05975": ("quarter", [dict(stack=(5, 5, 5), len=C.MAIN, form="P", src="both", J=0.05975, dr=[("T", 1, 0.06, 0.0, "cw")])], 3),
}
G.CONT, out = "old", {}
for name, (geo, rows, m) in cases.items():
    a = C.Run(geo, rows, m, envs={"cw": C.cw(6.0)})
    b = G.Run(geo, rows, m, envs={"cw": G.cw(6.0)}, npp=a.npp, law="M", kw=0.0)
    ra, rb = a.go(3), b.go(3)
    d = max(float((x - y).abs().max()) for x, y in zip((a.h, a.q, a.P), (b.h, b.q, b.P)))
    z = abs(ra["Z"]["R"][1][-1] - rb["Z"]["R"][1][-1]).max()
    out[name] = dict(largest_difference_of_the_fields=d, of_the_1THz_phasor=float(z), umax_old=ra["umax"].max(0).tolist(), umax_new=rb["umax"].max(0).tolist(), steps_per_period=[a.npp, b.npp])
    print("%-75s fields differ by %.1e, 1-THz phasor by %.1e, speeds %s" % (name, d, z, np.round(rb["umax"].max(0), 4)), flush=True)
json.dump(out, open(os.path.join(HERE, "t0_bridge.json"), "w"), indent=1)
