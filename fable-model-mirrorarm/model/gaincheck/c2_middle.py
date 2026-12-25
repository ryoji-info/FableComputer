# -*- coding: utf-8 -*-
"""Claims 2 and 3: growth of the odd wave with a node in the middle that keeps the density or the head (lane D's runs A and C), and closed cells of the plan.
usage: c2_middle.py <A | A5 | C | closed> <p> <n1> <n2> <n3>
A: stack 2/2/2, Part V's lengths, form P, Si +p, both So -p, sin(2 w0 t).   A5: 5/5/5, main lengths, the same voltages.   C: lengths of A x 1.9, sin(w0 t), map over 1 ps (a 0.5-THz wave turns by 180 degrees)."""
import json
import sys
import time
import warnings

from tdg import *

warnings.filterwarnings("ignore")
which, p, ne = sys.argv[1], int(sys.argv[2]), tuple(int(v) for v in sys.argv[3:6])
rows, names = [], []
if which in ("A", "A5"):
    st, ln = ((2, 2, 2), PART5) if which == "A" else ((5, 5, 5), MAIN)
    amps = (0.0, 0.10, 0.13, 0.16, 0.22) if which == "A" else (0.0, 0.08, 0.10, 0.12, 0.16)
    for mid in (dict(R=0.0, head=(0, 0)), dict(R=20.0, head=(0, 0)), dict(R=0.0, head=(1, 1)), dict(R=20.0, head=(1, 1))):
        for a in amps:
            rows.append(dict(stack=st, len=ln, form="P", dr=[("Si", 2, a, 0.0, "cw"), ("So", 2, -a, 0.0, "cw")], mid=mid))
            names.append("%s R %g p %.2f" % ("head" if mid["head"][0] else "density", mid["R"], a))
elif which == "C":
    ln = tuple(1.9 * v for v in PART5)
    for mid in (dict(R=10.0, head=(0, 0)), dict(R=0.0, head=(1, 1))):
        for a in (0.0, 0.10, 0.20, 0.25, 0.30):
            rows.append(dict(stack=(2, 2, 2), len=ln, form="P", dr=[("Si", 1, a, 0.0, "cw"), ("So", 1, -a, 0.0, "cw")], mid=mid))
            names.append("%s R %g p %.2f" % ("head" if mid["head"][0] else "density", mid["R"], a))
elif which == "closed":
    for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
        for a in (0.0, 0.10, 0.16, 0.22, 0.30):
            rows.append(dict(stack=st, len=ln, form="P", dr=[("Si", 2, a, 0.0, "cw"), ("So", 2, -a, 0.0, "cw")]))
            names.append("closed %s p %.2f" % (st, a))
t = time.time()
r, d = floquet(rows, nset=20, nkry=6, ne=ne, p=p)
print("elements %s degree %d, steps per period %d, %.0f s" % (ne, p, d.npp, time.time() - t))
for n, v in zip(names, r):
    print("  %-22s rate %.4f turn %.1f (next %s) speed %.4f lowest density %.3f drift %.1e residual %.0e%s" % (n, v["rate"], v["turn"], [(round(a, 3), round(b)) for a, b in v["all"][1:3]], v["speed"], v["hmin"], v["drift"], v["resid"], " DEAD at %.1f" % v["dead_t"] if v["dead"] else ""), flush=True)
json.dump(dict(which=which, ne=ne, p=p, npp=d.npp, rows=[dict(name=n, **v) for n, v in zip(names, r)]), open("c2_%s_p%d_%d-%d-%d.json" % ((which, p) + ne), "w"), indent=1)
