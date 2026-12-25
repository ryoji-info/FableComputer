# -*- coding: utf-8 -*-
"""R2: added held states of the third program (reference subagent, second part, 23 December 2026).
   one R for both bits at 65 ohm um;   R(bit) = R x (rest density of the bit level at x = 0)^(-a), a = 0.26 and 0.5, R = 57.2, 65, 100, 150, 200.
Density form, no noise, three slots, the third one read, clock 0.75 of the grid time; with drift the run starts 60 units before the first slot.  All as in ref/held.py.
usage: held2.py <N|D|ND> <grid cells> [published]      published: only the clocks 0.120, 0.140 (N) and 0.060 (D) and the sets "65, a = 0.5" and "150, a = 0.26" (finest grid)
Writes held2_<design>_<cells>[_published].json.  umax: largest |q/h| in the grid cells over the read slot (as Part VI takes it); umax_run_faces: on the cell faces over the whole run
(as ref/held_ref.json has it)."""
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

plan = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
add = plan["added_2026_12_23"]["held_states_added"]
des, N, pub = sys.argv[1], int(sys.argv[2]), "published" in sys.argv[3:]
DENS, LEV = (0.80, 1.40), (-0.20, 0.40)
sets = [(float(R), 0.0) for R in add["one_R"]] + [(float(R), float(a)) for a in add["law_exponents"] for R in add["law_contacts"]]
if pub:
    sets = [(65.0, 0.5), (150.0, 0.26)]
rows = []
for d in des:
    J = 0.0 if d == "N" else plan["designs"]["D"]["J_first"]
    clocks = plan["designs"][d]["held_clocks"] if not pub else ([0.120, 0.140] if d == "N" else [0.060])
    for R, a in sets:
        for c in clocks:
            for b in (0, 1):
                rows.append(dict(design=d, Rnom=R, law=a, bit=b, J=J, A=c, sig=LEV[b], R=R * DENS[b] ** -a, form="density"))
print("%s, %d cells, %d rows" % (des, N, len(rows)), flush=True)
r = third_fast.run(rows, N, dt_factor=0.75, t_start=None if des == "N" else 90.0, log=10000)
for d in des:
    out = dict(code="ref", design=d, cells=N, steps_per_period=r["npp"], seconds=r["seconds"], program="third_fast.py (copy in ref2)", read_ends=list(T3.READS), rows=[])
    for i, w in enumerate(rows):
        if w["design"] != d:
            continue
        dead = np.isfinite(r["dead_t"][i])
        out["rows"].append(dict(design=d, R=w["Rnom"], law=w["law"], R_bit=w["R"], clock=w["A"], bit=w["bit"], cells=N, J=w["J"], Z=[[None, None] if dead else [float(z.real), float(z.imag)] for z in r["Z"][i, 0]],
                                umax=None if dead else float(r["ucell_read"][i]), umax_run_faces=float(r["umax"][i]), lowest_density=float(r["hmin"][i]), outflow_share=float(r["outflow"][i]), failed=bool(dead),
                                density_reaches_zero_at=float(r["dead_t"][i]) if dead else None))
    json.dump(out, open(os.path.join(HERE, "held2_%s_%d%s.json" % (d, N, "_published" if pub else "")), "w"), indent=1)
    idx = {(x["R"], x["law"], x["clock"], x["bit"]): x for x in out["rows"]}
    for R, a in sets:
        for c in sorted({x["clock"] for x in out["rows"]}):
            p = [idx[R, a, c, b] for b in (0, 1)]
            if any(x["failed"] for x in p):
                print("%s R %5.1f a %.2f clock %.3f: NO SOLUTION, density reaches zero at %s" % (d, R, a, c, [x["density_reaches_zero_at"] for x in p]))
                continue
            z = [complex(*x["Z"][1]) for x in p]
            print("%s R %5.1f a %.2f (%.1f / %.1f) clock %.3f: %.4f %.4f, angle %+6.2f, unequal %.4f, speed %.4f" % (d, R, a, p[0]["R_bit"], p[1]["R_bit"], c, abs(z[0]), abs(z[1]), np.degrees(np.angle(z[1] / z[0])), abs(z[1] - z[0]), max(x["umax"] for x in p)))
print("%d steps per period, %.0f s" % (r["npp"], r["seconds"]))
