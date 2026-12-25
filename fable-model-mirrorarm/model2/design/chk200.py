# -*- coding: utf-8 -*-
"""chk200.py (lane C, round 2): (a) wave, largest speed and lowest density at the nominal clocks (and the last clocks of the new lists) on 100 and 200 cells per half, law G, both changes of the bit, two slots;
(b) unequal levels on SoL and SoR of the chosen arm (100 cells): bit 0 or bit 1 with +d on SoL and -d on SoR; the mean stays.   usage: chk200.py <out.json>"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import switch, arm
from opt2_eval import tau_of
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
P = arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))
L = [("A85", P, 0.85, 0.185), ("A85", P, 0.85, 0.200), ("A85", P, 0.40, 0.255), ("A85", P, 0.40, 0.275), ("M220", dict(M220), 0.85, 0.140), ("MC2", dict(MC2), 0.85, 0.190), ("MC2", dict(MC2), 0.40, 0.270)]
out, t0 = [], time.time()
for N in (100, 200):
    q = switch([dict(d, A=A, tau=tau_of(ps)) for _, d, ps, A in L], N=N, start=0.0)
    for i, (n, d, ps, A) in enumerate(L):
        out.append(dict(part="grid", arm=n, friction_ps=ps, clock=A, cells=N, wave=float(q["D"][i, 1]), speed=float(q["u"][i]), density_min=float(q["h"][i])))
        print("%-5s %.2f ps clock %.3f, %d cells: wave %.5f speed %.4f density %.4f" % (n, ps, A, N, q["D"][i, 1], q["u"][i], q["h"][i]), flush=True)
V = [("equal", (1.0, 0.2), (1.0, 0.2))]
for x in (0.05, 0.10, 0.20):
    V.append(("bit 1: SoL %.2f, SoR %.2f" % (0.2 + x, 0.2 - x), (1.0, 0.2 + x), (1.0, 0.2 - x)))
    V.append(("bit 0: SoL 1.00, SoR %.2f (and the same mean kept in the row below)" % (1.0 - 2 * x), (1.0, 0.2), (1.0 - 2 * x, 0.2)))
    V.append(("bit 0: both %.2f" % (1.0 - x), (1.0 - x, 0.2), (1.0 - x, 0.2)))
q = switch([dict(P, A=0.185, SoL=a, SoR=b) for _, a, b in V], N=100, start=0.0)
for i, (n, a, b) in enumerate(V):
    out.append(dict(part="unequal ends", name=n, SoL=a, SoR=b, wave=float(q["D"][i, 1]), speed=float(q["u"][i]), density_min=float(q["h"][i])))
    print("%-75s wave %.4f speed %.4f density %.4f" % (n, q["D"][i, 1], q["u"][i], q["h"][i]), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, rows=out), open(sys.argv[1], "w"), indent=1)
print("%.0f s, done %s" % (time.time() - t0, time.strftime("%H:%M:%S")))
