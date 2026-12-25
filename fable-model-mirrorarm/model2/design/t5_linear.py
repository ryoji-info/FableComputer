# -*- coding: utf-8 -*-
"""t5_linear.py (lane C, round 2): the program in time (core2.py, law G and law M, contact of PLAN2 1.2 with kappa 0, 0.45, 1, 10-nm edge) at a clock of 0.002 against the linear answer of lin2.py (frequency domain, no numerical smoothing).
Held bits, second slot, read end 42.864.   usage: t5_linear.py <out.json> <cells>"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run, arm, held
from lin2 import Lin
torch.set_num_threads(1)
N, A = int(sys.argv[2]), 0.002
arms = {"M220": dict(M220), "A85": arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))}
rows, names = [], []
for n, d in arms.items():
    for b in (0, 1):
        for k in (0.0, 0.45, 1.0):
            rows.append(dict(held(d, b), A=A, kappa=k))
            names.append((n, b, k))
out = []
for law in ("G", "M"):
    o = run(rows, law=law, N=N, nslot=2, read_slots=(1,), reads=(42.864,))
    for r, nm, z in zip(rows, names, o["Z"][:, 0, 0] / A):
        l = [complex(Lin(dict(r, A=1.0), n, kappa=nm[2]).answer(1j * W0)[0]) for n in (N, 4 * N)]
        out.append(dict(law=law, arm=nm[0], bit=nm[1], kappa=nm[2], in_time=[z.real, z.imag], linear_same_grid=[l[0].real, l[0].imag], linear_4x=[l[1].real, l[1].imag], apart=abs(z / l[0] - 1), apart_4x=abs(z / l[1] - 1)))
        print("law %s %-5s bit %d kappa %.2f: in time %+.5f %+.5fi, linear %+.5f %+.5fi (same grid, apart %.2e), on 4 x the grid %.2e" % (law, *nm, z.real, z.imag, l[0].real, l[0].imag, out[-1]["apart"], out[-1]["apart_4x"]), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, cells=N, rows=out), open(sys.argv[1], "w"), indent=1)
print("largest difference: same grid %.2e, 4 x the grid %.2e" % (max(q["apart"] for q in out), max(q["apart_4x"] for q in out)))
