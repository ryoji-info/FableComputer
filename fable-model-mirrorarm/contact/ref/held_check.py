# -*- coding: utf-8 -*-
"""Check: the held runs without a contact against Part VI's stored source_third.json (read end 38.864), for every grid that has been run.  The stored rows used a time step of 0.5 of the grid time and
started 150 units before the first slot; the held runs use up to 0.75 and, with drift, 60 units.  Writes held_check.json."""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STORED = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control", "source_third.json")
old = {(r["form"], r["cells"], r["case"]): r for r in json.load(open(STORED))}
CASES = [("no drift, 0.140, bit 0", "N", 0.140, -0.20), ("no drift, 0.140, bit 1", "N", 0.140, 0.40), ("final design, bit 0", "D", 0.060, -0.20), ("final design, bit 1", "D", 0.060, 0.40)]
out = []
for N, tail in ((100, ""), (200, ""), (100, "_published"), (200, "_published"), (400, "_published")):
    for name, d, A, s in CASES:
        fn = os.path.join(HERE, "held_%s_%d%s.json" % (d, N, tail))
        if not os.path.exists(fn):
            continue
        h = json.load(open(fn))
        for f in ("density", "pressure"):
            o = old.get((f, N, name))
            r = [x for x in h["rows"] if x["form"] == f and x["A"] == A and x["sig"] == s and x["R"] == 0]
            if o is None or not r:
                continue
            r = r[0]
            zo, z = complex(*o["Z"]), complex(*r["Z"][0])
            out.append(dict(cells=N, form=f, case=name, off=abs(z / zo - 1), speed_off=r["umax"] / o["umax"] - 1, steps=[h["steps_per_period"], o.get("steps_per_period")]))
            print("%3d cells %-8s %-24s this %.5f at %8.3f, stored %.5f at %8.3f, distance %.1e; speed %.5f, stored %.5f (%+.1e)" % (
                N, f, name, abs(z), math.degrees(np.angle(z)), abs(zo), math.degrees(np.angle(zo)), out[-1]["off"], r["umax"], o["umax"], out[-1]["speed_off"]))
if out:
    print("largest distance of a phasor %.1e, of a speed %.1e, over %d rows" % (max(x["off"] for x in out), max(abs(x["speed_off"]) for x in out), len(out)))
json.dump(out, open(os.path.join(HERE, "held_check.json"), "w"), indent=1)
