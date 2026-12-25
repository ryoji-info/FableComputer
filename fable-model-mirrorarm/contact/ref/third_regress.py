# -*- coding: utf-8 -*-
"""Check: third.py without a contact against Part VI's stored source_third.json (same grids, same rows, read end 38.864).  usage: third_regress.py [N ...]"""
import json
import math
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

STORED = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control", "source_third.json")
STATES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
old = {(r["form"], r["cells"], r["case"]): r for r in json.load(open(STORED))}
fn = os.path.join(HERE, "third_regress.json")
out = json.load(open(fn)) if os.path.exists(fn) else []
for N in [int(a) for a in sys.argv[1:]] or [100]:
    rows = [dict(form=f, name=s[0], J=s[1] * T3.JTH, A=s[2], sig=s[3], R=0.0) for f in ("both", "density", "pressure") for s in STATES]
    r = T3.run(rows, N, every=10, t_start=0.0)
    out = [x for x in out if x["cells"] != N]
    worst = {}
    for i, w in enumerate(rows):
        o = old[(w["form"], N, w["name"])]
        zo, z = complex(*o["Z"]), complex(r["Z"][i, 0, 0])
        d, du = abs(z - zo) / abs(zo), r["umax"][i] / o["umax"] - 1
        out.append(dict(cells=N, form=w["form"], case=w["name"], Z=[z.real, z.imag], stored=o["Z"], off=d, umax=float(r["umax"][i]), stored_umax=o["umax"]))
        worst.setdefault(w["form"], []).append((d, abs(du)))
        print("%3d cells %-8s %-24s wave %.6f at %8.3f deg, stored %.6f at %8.3f deg, distance %.1e; speed %.5f, stored %.5f" % (
            N, w["form"], w["name"], abs(z), math.degrees(np.angle(z)), abs(zo), math.degrees(np.angle(zo)), d, r["umax"][i], o["umax"]))
    print("   largest distance: " + ", ".join("%s wave %.1e speed %.1e" % (f, max(a for a, _ in v), max(b for _, b in v)) for f, v in worst.items()), "  %d steps per period, %.0f s" % (r["npp"], r["seconds"]), flush=True)
    json.dump(out, open(fn, "w"), indent=1)
