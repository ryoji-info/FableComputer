# -*- coding: utf-8 -*-
"""t0_first.py (lane C, round 2): first tests of core.py.
usage: t0_first.py <part>    bridge: MC2 and M220 under round 1's model (law M, sharp edge, no exchange, round 1's contact rule);   small: small clock, both laws;   speed: seconds per step"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *            # noqa
from core import run, held, MC2, M220, OLD
import torch
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))

what = sys.argv[1]
if what == "speed":
    for B in (8, 32, 64, 128):
        for law in ("M", "G"):
            for dt in (torch.float64, torch.float32):
                o = run([held(MC2, i % 2) for i in range(B)], law=law, N=100, reads=(2.0,), dtype=dt, **({} if law == "G" else {}))
                print("rows %d law %s %s: %.3f ms per step (%d steps per period)" % (B, law, str(dt)[-7:], 1e3 * o["seconds"] / (2.0 / o["dt"]), o["npp"]), flush=True)
if what == "bridge":
    for name, d, A, ref in (("MC2", MC2, 0.165, "0.2811 (rows of two slots), speed 0.345, density 0.482"), ("M220", M220, 0.140, "0.1327 (17 slots), speed 0.305, density 0.527")):
        rows = [dict(d, A=A, **{k: [d[k][1 - b], d[k][b]] for k in ("Si", "SoL", "SoR")}) for b in (0, 1)]
        for kw in (OLD, dict(law="M"), dict(law="G")):
            o = run(rows, N=100, nslot=2, read_slots=(1,), reads=(38.864, 42.864), **kw)
            z, zy = o["Z"][:, 0, 1], o["Zy"][:, 0, 1]
            print("%s clock %.3f %s: wave %.4f (from Part VI's y %.4f) sizes %.4f %.4f speed %.4f density %.4f | round 1: %s | %d steps, %.0f s" % (name, A, kw, abs(z[1] - z[0]), abs(zy[1] - zy[0]), abs(z[0]), abs(z[1]), o["umax"].max(), o["hmin"].min(), ref, o["npp"], o["seconds"]), flush=True)
if what == "small":
    rows = [dict(A=0.002, clock=dict(TL=-1.0, TR=1.0), Si=s) for s in (0.0, -0.2, 0.4)] + [held(dict(MC2, A=0.002), b) for b in (0, 1)]
    z = {}
    for law in ("M", "G"):
        for g in ("mirror",):
            o = run(rows, law=law, N=100, nslot=1, reads=(38.864, 42.864))
            z[law] = o["Z"][:, 0, 1] / 0.002
    print("mirror, answer per unit clock, laws M and G:", np.round(z["M"], 5), np.round(z["G"], 5), "largest relative difference %.2e" % np.abs(z["G"] / z["M"] - 1).max())
    q = [dict(A=0.002, form="V", Si=s) for s in (0.0, -0.2, 0.4)]
    y = {law: run(q, law=law, N=100, geom="quarter", reads=(38.864, 42.864))["Z"][:, 0, 1] / 0.002 for law in ("M", "G")}
    print("quarter cell, ideal end:", np.round(y["M"], 5), np.round(y["G"], 5), "largest relative difference %.2e" % np.abs(y["G"] / y["M"] - 1).max(), "| mirror without contact over quarter:", np.round(np.abs(z["M"][:3] / y["M"]), 5))
