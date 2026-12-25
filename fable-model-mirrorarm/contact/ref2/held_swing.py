# -*- coding: utf-8 -*-
"""R4/R3(b), beyond the brief: held states with a strong clock when the clock is ONE VOLTAGE on the top gate instead of one swing of the density (reference subagent, second part, 23 December 2026).
Third program (third_swing.py), density form, 100 grid cells, three slots, the third read.  N and D, contacts 57.2, 65, 100, 150, 200 ohm um, contact law a = 0, 0.26, 0.5, some clocks.
Each state twice: clock as Part VI has it, and as one voltage (swing 1 over an S gate at density 1; 4/3 of the force in the gap; no force at the edge of the bit gate).
Writes held_swing.json.  usage: held_swing.py <N|D>"""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third_swing

d = sys.argv[1]
J, clocks = (0.0, (0.02, 0.14, 0.32, 0.40)) if d == "N" else (0.05975, (0.02, 0.06, 0.20, 0.32))
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)
rows = [dict(J=J, A=c, R=R * DEN[b] ** -a, sig=LEV[b], form="density", swing=w, Rnom=R, law=a, bit=b) for R in (57.2, 65.0, 100.0, 150.0, 200.0) for a in (0.0, 0.26, 0.5) for c in clocks for w in ("uniform", "voltage") for b in (0, 1)]
r = third_swing.run(rows, 100, dt_factor=0.75, t_start=None if d == "N" else 90.0, log=10000)
out = []
for i in range(0, len(rows), 2):
    w = rows[i]
    z = [complex(v) for v in r["Z"][i:i + 2, 0, 1]]
    out.append(dict(design=d, R=w["Rnom"], law=w["law"], clock=w["A"], swing=w["swing"], size0=abs(z[0]), size1=abs(z[1]), angle_deg=float(np.degrees(np.angle(z[1] / z[0]))), unequal=abs(z[1] - z[0]), speed=float(max(r["ucell_read"][i:i + 2]))))
json.dump(dict(note="held states, clock as one gate voltage against Part VI's clock; meaning: held_swing.py", rows=out, steps_per_period=r["npp"], seconds=r["seconds"]), open(os.path.join(HERE, "held_swing_%s.json" % d), "w"), indent=1)
idx = {(o["R"], o["law"], o["clock"], o["swing"]): o for o in out}
print("%s: wave for unequal bits, Part VI's clock / one voltage (ratio)" % d)
for R in (57.2, 65.0, 100.0, 150.0, 200.0):
    for a in (0.0, 0.26, 0.5):
        print("R %5.1f a %.2f: " % (R, a) + " | ".join("clock %.2f: %.5f / %.5f (%.3f)" % (c, idx[R, a, c, "uniform"]["unequal"], idx[R, a, c, "voltage"]["unequal"], idx[R, a, c, "voltage"]["unequal"] / idx[R, a, c, "uniform"]["unequal"]) for c in clocks))
print("%d steps per period, %.0f s" % (r["npp"], r["seconds"]))
