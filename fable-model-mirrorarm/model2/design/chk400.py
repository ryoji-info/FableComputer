# -*- coding: utf-8 -*-
"""chk400.py (lane C, round 2): how the wave for unequal bits, the largest speed and the lowest density at the nominal clocks depend on the grid: 100, 200 and 400 cells per half (law G), the value for an endless grid by second-order extrapolation from the two finest ones,
and the weak-clock answer of lin2.py on 100 to 1600 cells.   usage: chk400.py <out.json>"""
import cmath, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import switch, arm, held
from lin2 import Lin
from opt2_eval import tau_of
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
P = arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))
L = [("A85", P, 0.85, 0.185), ("A85", P, 0.40, 0.255), ("M220", dict(M220), 0.85, 0.140), ("MC2", dict(MC2), 0.85, 0.190), ("MC2", dict(MC2), 0.40, 0.270)]
V, t0 = {}, time.time()
for N in (100, 200, 400):
    q = switch([dict(d, A=A, tau=tau_of(ps)) for _, d, ps, A in L], N=N, start=0.0)
    for i in range(len(L)):
        V[(i, N)] = (float(q["D"][i, 1]), float(q["u"][i]), float(q["h"][i]))
    print("   %d cells per half: %.0f s" % (N, time.time() - t0), flush=True)
out = []
for i, (n, d, ps, A) in enumerate(L):
    a, b, c = [V[(i, N)] for N in (100, 200, 400)]
    e = c[0] + (c[0] - b[0]) / 3
    y = {N: abs(complex(Lin(dict(held(d, 1), A=1.0), N, tau=tau_of(ps)).answer(1j * W0)[0]) - complex(Lin(dict(held(d, 0), A=1.0), N, tau=tau_of(ps)).answer(1j * W0)[0])) for N in (100, 200, 400, 800, 1600)}
    out.append(dict(arm=n, friction_ps=ps, clock=A, wave={"100": a[0], "200": b[0], "400": c[0], "endless": e}, speed={"100": a[1], "200": b[1], "400": c[1]}, density_min={"100": a[2], "200": b[2], "400": c[2]}, weak_clock_wave_per_clock={str(k): v for k, v in y.items()}))
    print("%-5s %.2f ps clock %.3f: wave %.5f %.5f %.5f, endless grid %.5f (100 cells: %+.1f %%, 200: %+.1f %%) | speed %.4f %.4f %.4f | density %.4f %.4f %.4f | weak clock %s" % (n, ps, A, a[0], b[0], c[0], e, 100 * (a[0] / e - 1), 100 * (b[0] / e - 1), a[1], b[1], c[1], a[2], b[2], c[2], " ".join("%.4f" % v for v in y.values())), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, rows=out), open(sys.argv[1], "w"), indent=1)
print("%.0f s, done %s" % (time.time() - t0, time.strftime("%H:%M:%S")))
