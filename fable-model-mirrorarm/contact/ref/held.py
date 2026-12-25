# -*- coding: utf-8 -*-
"""R2: the held bit states of the plan's step 1 in the third program (reference subagent, 23 December 2026).
usage: held.py <N|D|ND> <grid cells> [published] [cuda] [fast] [main]
   fast: third_fast.py instead of third.py (same scheme, same results to 2e-15).  main: the pressure form only at 0 and 57.2 ohm um (all other rows as before)
   N: no drift; D: drift J = 0.05975.  All clocks and contacts of plan_values.json, both levels, forms 'density' and 'pressure', and at 57.2 ohm um the contact that follows the density
   under it ('R_rest', 'R_now').  published: only the clocks 0.060 (D), 0.120 and 0.140 (N) at 0 and 57.2 ohm um (for the finest grid).
Three slots, the third one read, no noise.  Time step 0.75 of the grid time; with drift the run starts 60 units before the first slot (third_steps.py and the comparison with the stored rows say what that changes).
Writes held_<design>_<cells>[_published].json."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

plan = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
des, N, pub = sys.argv[1], int(sys.argv[2]), "published" in sys.argv[3:]
dev = "cuda" if "cuda" in sys.argv[3:] else "cpu"
fast, main = "fast" in sys.argv[3:], "main" in sys.argv[3:]
rows = []
for d in des:
    J = 0.0 if d == "N" else plan["designs"]["D"]["J_first"]
    clocks, contacts = plan["designs"][d]["held_clocks"], plan["contact_ohm_um"]
    if pub:
        clocks, contacts = ([0.120, 0.140] if d == "N" else [0.060]), [0, 57.2]
    rows += [dict(design=d, J=J, A=a, R=r, sig=s, form=f) for f in ("density", "pressure") for r in contacts if not (main and f == "pressure" and r not in (0, 57.2)) for a in clocks for s in (-0.20, 0.40)]
    rows += [dict(design=d, J=J, A=a, R=57.2, sig=s, form=f) for f in ("R_rest", "R_now") for a in clocks for s in (-0.20, 0.40)]
print("%s, %d cells, %d rows" % (des, N, len(rows)), flush=True)
if fast:
    import third_fast
    r = third_fast.run(rows, N, dt_factor=0.75, t_start=None if des == "N" else 90.0, log=10000)
else:
    r = T3.run(rows, N, dt_factor=0.75, t_start=None if des == "N" else 90.0, log=10000, dev=dev)
for d in des:
    out = dict(design=d, cells=N, steps_per_period=r["npp"], seconds=r["seconds"], device=dev, program="third_fast.py" if fast else "third.py", read_ends=list(T3.READS), rows=[])
    for i, w in enumerate(rows):
        if w["design"] == d:
            out["rows"].append(dict(w, Z=[[float(z.real), float(z.imag)] for z in r["Z"][i, 0]], umax=float(r["umax"][i]), umax_x_nm=float(r["umax_x_nm"][i]), umax_t=float(r["umax_t"][i]),
                                    umax_source=float(r["umax_source"][i]), hmin=float(r["hmin"][i]), outflow=float(r["outflow"][i]), stopped_at=None if np.isnan(r["dead_t"][i]) else float(r["dead_t"][i])))
    json.dump(out, open(os.path.join(HERE, "held_%s_%d%s.json" % (d, N, "_published" if pub else "")), "w"), indent=1)
    for f in ("density", "pressure", "R_rest", "R_now"):
        for c in sorted(set(x["R"] for x in out["rows"])):
            for a in sorted(set(x["A"] for x in out["rows"])):
                p = [x for x in out["rows"] if x["form"] == f and x["R"] == c and x["A"] == a]
                if len(p) == 2:
                    z = [complex(*x["Z"][1]) for x in p]
                    print("%s %-8s R %5.1f clock %.3f: %.4f %.4f, angle %6.2f, unequal %.4f, speed %.4f" % (d, f, c, a, abs(z[0]), abs(z[1]), np.degrees(np.angle(z[1] / z[0])), abs(z[1] - z[0]), max(x["umax"] for x in p))
                          + ("" if all(x["stopped_at"] is None for x in p) else "   NO SOLUTION: density reaches zero"))
print("%d steps per period, %.0f s" % (r["npp"], r["seconds"]))
