# -*- coding: utf-8 -*-
"""t4_run.py (lane C, round 2): test T4 of PLAN2: mirrored arm with Part VI's lengths, no contact, levels 0, clock on TL and TR in antiphase, form V, held, third slot, read period ending 42.864.
R2 = |even 2-THz part of y at the ends| / |odd 1-THz part|^2.     usage: t4_run.py <M|G> <soft|sharp> <out.json> <cells> [cells ...]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *            # noqa
from core import run
import torch
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))

law, ke, out = sys.argv[1], sys.argv[2], sys.argv[3]
CL = (0.002, 0.02, 0.06, 0.10, 0.14)
res = []
for N in map(int, sys.argv[4:]):
    o = run([dict(A=A) for A in CL], law=law, kedge=ke, N=N, nslot=3, read_slots=(2,), har=True)
    for i, A in enumerate(CL):
        z = o["Z"][i, 0, 1]
        h = o["har"][i, 0]                                                   # [middle, left, right][0, 1, 2, 3 THz]
        e2 = 0.5 * (h[1, 2] + h[2, 2])
        o2 = 0.5 * (h[2, 2] - h[1, 2])
        q = dict(law=law, edge=ke, cells_per_half=N, clock=A, y1_odd=[z.real, z.imag], size_1THz_odd=abs(z), size_1THz_odd_by_density=abs(o["Zy"][i, 0, 1]), y2_even=[e2.real, e2.imag], size_2THz_even=abs(e2), size_2THz_odd=abs(o2), R2=abs(e2) / abs(z) ** 2,
                 size_2THz_at_the_middle=abs(h[0, 2]), umax=float(o["umax"][i]), density_min=float(o["hmin"][i]), steps_per_period=o["npp"])
        res.append(q)
        print("law %s edge %s %d cells clock %.3f: odd 1 THz %.6f, even 2 THz %.6f, R2 %.4f, speed %.4f, lowest density %.4f" % (law, ke, N, A, q["size_1THz_odd"], q["size_2THz_even"], q["R2"], q["umax"], q["density_min"]), flush=True)
    print("   %d steps per period, %.0f s" % (o["npp"], o["seconds"]), flush=True)
    json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, rows=res), open(out, "w"), indent=1)
print("done", time.strftime("%H:%M:%S"))
