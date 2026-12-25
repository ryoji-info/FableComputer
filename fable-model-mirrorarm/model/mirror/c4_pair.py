# -*- coding: utf-8 -*-
"""C4, second sitting: held states in time under graphene's own drift law (dtime.py): test at a small clock against the linear program, then the pair of Part VI's published design D and its relatives (lane C).
usage: c4_pair.py <out.json> <cells> <small|pair> [J07]
small: clock 0.0005, drift 0.05975, R = 0 and 150, three levels, ratio time over linear (read end 42.864; corrected copy of the first part of t4_dtime.py)
pair:  design D (drift 0.05975, clock 0.06, the same swing everywhere, levels -0.20 / +0.40), ideal end and 150 ohm um, with and without the drift; if J07 is given, also with that drift"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlaw, dtime
from par import *            # noqa

N, what = int(sys.argv[2]), sys.argv[3]
out = []
for fric in ("p", "v"):
    if what == "small":
        A = 0.0005
        rows = [dict(A=A, form="P", J=0.05975, R=R, Si=s) for R in (0.0, 150.0) for s in (0.0, -0.2, 0.4)]
        rows += [dict(x, A=0.0) for x in rows]
        o = dtime.held(rows, N=N, nslot=2, fric=fric, t_pre=60.0)
        n = len(rows) // 2
        z = (o["Z"][:n, 1] - o["Z"][n:, 1]) / A
        for i in range(n):
            ref = complex(dlaw.Drift("dirac", 0.05975, rows[i]["Si"], fric, dx=0.0008).answer(1j * W0, rows[i]["R"] / ZU)[0])
            out.append(dict(friction=fric, R=rows[i]["R"], level=rows[i]["Si"], cells=N, time=float(abs(z[i])), linear=abs(ref), ratio=float(abs(z[i]) / abs(ref)), phase_deg=float(np.degrees(np.angle(z[i] / ref)))))
            q = out[-1]
            print("friction %s R %5.1f level %+.2f: answer per unit clock in time %.4f, linear %.4f, ratio %.4f, phase %.2f deg" % (fric, q["R"], q["level"], q["time"], q["linear"], q["ratio"], q["phase_deg"]), flush=True)
    else:
        cases = [("design D, ideal end", 0.05975, 0.0), ("the same without drift", 0.0, 0.0), ("150 ohm um", 0.05975, 150.0), ("150 ohm um without drift", 0.0, 150.0)]
        if len(sys.argv) > 4:
            j = dict(zip(("p", "v"), [float(v) for v in sys.argv[4].split(",")]))[fric]
            cases.append(("ideal end, drift 0.7 of its threshold", j, 0.0))
        rows = [dict(A=0.06, form="P", J=J, R=R, Si=s) for _, J, R in cases for s in (-0.2, 0.4)]
        o = dtime.held(rows, N=N, nslot=3, fric=fric, t_pre=60.0)
        for i, (name, J, R) in enumerate(cases):
            z = o["Z"][2 * i:2 * i + 2]
            D = np.abs(z[1] - z[0])
            out.append(dict(name=name, friction=fric, J=J, R=R, cells=N, size0=float(abs(z[0, 1])), size1=float(abs(z[1, 1])), angle=float(np.degrees(np.angle(z[1, 1] / z[0, 1]))), unequal=[float(v) for v in D], umax=o["umax"][2 * i:2 * i + 2].tolist(), hmin=o["hmin"][2 * i:2 * i + 2].tolist()))
            q = out[-1]
            print("graphene's law, friction %s, %3d cells, %-38s J %.5f: sizes %.4f %.4f, %.1f deg apart, D at the read ends %s, largest speeds %.4f %.4f" % (fric, N, name, J, q["size0"], q["size1"], q["angle"], np.round(D, 4), *q["umax"]), flush=True)
    print("   %d steps per period, %.0f s" % (o["npp"], o["seconds"]), flush=True)
    json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=what, rows=out), open(sys.argv[1], "w"), indent=1)
