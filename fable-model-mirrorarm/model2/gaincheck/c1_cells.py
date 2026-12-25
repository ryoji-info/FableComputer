# -*- coding: utf-8 -*-
"""Claim 1 with the spectral elements: growth rates of the closed pumped cells under law G (and law M beside it) at lane D's settings.
usage: c1_cells.py <group> <p> <n1> <n2> <n3> [nset] [nkry]
groups: best (lane D's best closed cell: voltage, scattering time), runs (run B, cell W), p5r0 / p5r20 / p5r57 (Part V's cell, middle held behind 0, 20, 57.2 ohm um), p5side (Part V's cell with the contact beside the sheet)"""
import json
import os
import sys

from tdg2 import *

HERE = os.path.dirname(os.path.abspath(__file__))
grp, p = sys.argv[1], int(sys.argv[2])
ne = tuple(int(v) for v in sys.argv[3:6])
nset = int(sys.argv[6]) if len(sys.argv) > 6 else 24
nkry = int(sys.argv[7]) if len(sys.argv) > 7 else 6
PV = dict(stack=(2, 2, 2), len=PART5, form="P")
pump5 = lambda a: [("Si", 2, a, 0.0, "cw"), ("So", 2, -a, 0.0, "cw")]
envs = {"cw": lambda t: 1.0 if t >= 6 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 6)), "cw4": lambda t: 1.0 if t >= 4 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 4))}
rows = []
if grp == "best":
    for s, tau, law in ((0.0, TAU, "G"), (0.95, TAU, "G"), (1.0, TAU, "G"), (1.0, TAU * 0.86 / 0.85, "G"), (1.0, TAU * 1.0 / 0.85, "G"), (1.0, TAU * 0.60 / 0.85, "G"), (1.0, 1.6169, "G")):
        rows.append(("best cell x %.2f, %.2f ps" % (s, tau * T0 ** -1 * 0 + tau / TAU * 0.85), driven(BEST, DR_BEST, s, tau=tau, law=law)))
elif grp == "runs":
    for s in (0.0, 0.7, 1.0, 1.2):
        rows.append(("run B x %.2f" % s, driven(RUN_B, (("So", 2, A_B, 0.0),), s)))
    for s in (1.0, 1.2, 1.4):
        rows.append(("cell W x %.2f" % s, driven(CELL_W, DR_W, s)))
elif grp in ("p5r0", "p5r20", "p5r57"):
    R = {"p5r0": 0.0, "p5r20": 20.0, "p5r57": 57.2}[grp]
    for a in {"p5r0": (0.18, 0.22, 0.26, 0.27, 0.28), "p5r20": (0.22, 0.24, 0.25, 0.26), "p5r57": (0.20, 0.24, 0.26, 0.28, 0.285, 0.29, 0.30)}[grp]:
        rows.append(("Part V, held behind %g, p %.3f" % (R, a), dict(PV, dr=pump5(a), mid=dict(R=R, stress="both"))))
elif grp == "p5side":
    for a in (0.0, 0.27):
        for k in (0.0, 0.45):
            rows.append(("Part V, side contact 57.2, 50 nm, kappa %.2f, p %.2f" % (k, a), dict(PV, dr=pump5(a), gc=2.968, lc=50.0, kappa=k)))
tic = time.time()
print(time.strftime("%Y-%m-%d %H:%M:%S"), grp, "degree %d elements %s, settling %d periods, Arnoldi %d" % (p, ne, nset, nkry), flush=True)
r, d = floquet([x for _, x in rows], nset=nset, nkry=nkry, ne=ne, p=p, envs=envs)
for (n, _), v in zip(rows, r):
    print("   %-52s rate %8.4f per ps, turn %7.1f, speed %.4f (run %.4f), density %.3f, drift %.0e, residual %.0e %s" % (n, v["rate"], v["turn"], v["speed"], v.get("speed_run", 0), v["hmin"], v["drift"], v["resid"], "DEAD" if v["dead"] else ""), flush=True)
print("   steps per period %d, points %d, %.0f s" % (d.npp, d.h.shape[0] * d.h.shape[1], time.time() - tic))
json.dump(dict(group=grp, p=p, ne=ne, npp=d.npp, rows=[n for n, _ in rows], out=r, seconds=time.time() - tic), open(os.path.join(HERE, "c1_%s_p%d_%d-%d-%d.json" % ((grp, p) + ne)), "w"), indent=1, default=float)
