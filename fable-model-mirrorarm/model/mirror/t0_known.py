# -*- coding: utf-8 -*-
"""C0: does the program repeat known numbers?  usage: t0_known.py <grid cells per half>   (lane C)"""
import os; import json
import sys
import time

import numpy as np
import torch

torch.set_num_threads(2)
from mir import *            # noqa

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact")
B01 = (-0.20, 0.40)
out = {}
# 1. Part VI, Table B9, "density", and the held states of the contact test, form P, and form V against held_swing_N.json: all without drift
rows, tag = [], []
for R, A in ((0, 0.14), (57.2, 0.14), (150, 0.14), (150, 0.40), (57.2, 0.32), (0, 0.10)):
    rows.append(dict(A=A, R=R, form="P", Si=B01)); tag.append(("P", R, A))
for R, A in ((57.2, 0.14), (57.2, 0.40), (150, 0.14), (150, 0.40), (100, 0.32)):
    rows.append(dict(A=A, R=R, form="V", Si=B01)); tag.append(("V", R, A))
r = pair(rows, N=N, geom="quarter", nslot=3, read_slots=(2,))
held = json.load(open(C + r"\ref\held_ref.json"))["states"]
sw = json.load(open(C + r"\ref2\held_swing_N.json"))["rows"]
print("quarter cell, no drift, %d cells, %d steps per period, %.0f s" % (N, r["npp"], r["seconds"]))
for i, (f, R, A) in enumerate(tag):
    z0, z1, D, u = r["z0"][i, 1], r["z1"][i, 1], r["D"][i, 1], r["u"][i]
    if f == "P":
        x = [s for s in held if s["design"] == "N" and s["form"] == "density" and s["R"] == R and s["clock"] == A and s["cells"] == 200][0]
        ref = (x["size0"][1], x["size1"][1], x["unequal"][1], x["speed"], x["phase0_deg"][1])
    else:
        x = [s for s in sw if s["R"] == R and s["clock"] == A and s["swing"] == "voltage" and s["law"] == 0][0]
        ref = (x["size0"], x["size1"], x["unequal"], x["speed"], float("nan"))
    print("form %s R %5.1f clock %.2f: sizes %.4f %.4f (ref %.4f %.4f), unequal %.5f (ref %.5f, ratio %.4f), speed %.4f (ref %.4f), phase0 %.2f (%.2f)" % (f, R, A, abs(z0), abs(z1), ref[0], ref[1], D, ref[2], D / ref[2], u, ref[3], np.degrees(np.angle(z0)), ref[4]))
    out["%s %g %g" % (f, R, A)] = dict(size0=abs(z0), size1=abs(z1), unequal=D, speed=float(u), ref=ref)
# 2. Table B9, final design (drift), third program: 0.423, 0.352; speeds 0.356, 0.252
r = pair([dict(A=0.06, R=0, form="P", J=0.05975, Si=B01)], N=N, geom="quarter", nslot=3, read_slots=(2,), t_pre=60.0)
print("final design with drift: sizes %.4f %.4f (Table B9, density, third program 0.423, 0.352), speeds %.4f %.4f (0.356, 0.252), unequal %.4f (held_ref 0.3965 on 200 cells)   %.0f s" % (abs(r["z0"][0, 1]), abs(r["z1"][0, 1]), *r["umax"], r["D"][0, 1], r["seconds"]))
out["final design"] = dict(size0=abs(r["z0"][0, 1]), size1=abs(r["z1"][0, 1]), speeds=r["umax"].tolist(), unequal=r["D"][0, 1])
# 3. mirrored arm at a small clock against the quarter cell with the ideal end, both forms
a = pair([dict(A=0.002, R=0, form=f, Si=B01) for f in "PV"], N=N, geom="quarter", nslot=3, read_slots=(2,))
b = pair([dict(A=0.002, form=f, Si=B01) for f in "PV"], N=N, geom="mirror", nslot=3, read_slots=(2,))
for i, f in enumerate("PV"):
    print("clock 0.002 form %s: per unit clock quarter %.4f %.4f unequal %.4f | mirror %.4f %.4f unequal %.4f | ratio of unequal %.5f, of the phasors %s" % (f, *(abs(v) / 0.002 for v in (a["z0"][i, 1], a["z1"][i, 1])), a["D"][i, 1] / 0.002, *(abs(v) / 0.002 for v in (b["z0"][i, 1], b["z1"][i, 1])), b["D"][i, 1] / 0.002, b["D"][i, 1] / a["D"][i, 1], np.round([b["z0"][i, 1] / a["z0"][i, 1], b["z1"][i, 1] / a["z1"][i, 1]], 5)))
    out["small clock " + f] = dict(quarter=a["D"][i, 1] / 0.002, mirror=b["D"][i, 1] / 0.002)
json.dump(out, open(__file__.replace(".py", "_%d.json" % N), "w"), indent=1, default=lambda v: None if v != v else float(v))
