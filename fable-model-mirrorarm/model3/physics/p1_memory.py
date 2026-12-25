# -*- coding: utf-8 -*-
"""P1 (physics check of round 3, second subagent): what the heat of one slot leaves for the next.  Kinetic runs (kin3.py), arm A85S as to be built, strip held, both friction times.
The electrons start warm, as the slot before leaves them: T_start = 353 K + (T_end - 353 K) exp(-2.89 ps / t_c), T_end = mean temperature at the end of the slot before (stored runs runs_a85s_076_*_p1, bit 0 or bit 1), 2.89 ps from the end of the clock (11.6 ps) to the start of the next slot (14.49 ps).
Rows: slot before = none (353 K), bit 0, bit 1 ; bit of this slot 0, 1 ; cooling 2.5 and 5 ps.
What is left out: the change of the levels between the slots (the density is that of this slot's bit from the start), the wave that is left of the slot before.
Result: read of this slot (strip, period before 10.6 ps) along the axis, in margins: after bit 1 minus after bit 0 (the bits of the slot before disturb the read; no setting takes this out), and after a slot minus the first slot.
usage: python p1_memory.py <out stem>"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
import kin_ft as kf
from kin3 import NOMS, Arm3

stem = sys.argv[1]
T_end = float(sys.argv[2]) if len(sys.argv) > 2 else 10.6
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
EF, KB = kf.EF, kf.KB
rows, info = [], []
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    r = {(q["tc"], q["lam"]): q for q in L("runs_a85s_076_%s_p1" % t2)["rows"]}
    for tc in (2.5, 5.0):
        for prev in (None, 0.0, 1.0):
            Ts = 353.0 if prev is None else 353.0 + (r[tc, prev]["T"][-1] - 353.0) * math.exp(-2.89 / tc)
            for b in (0.0, 1.0):
                rows.append(dict(lam=b, A=NOMS[tau], tau=tau, tc=tc))
                info.append((tau, tc, prev, b, Ts))
a = Arm3(rows, scale=0.76, tau=0.85, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0)
th = np.array([v[4] for v in info])[:, None] * KB / EF * np.ones((1, a.N))
z = kf.Gas.z_of_n(a.neq, th)
a.f = a.fd(np.zeros_like(z), th, z)
n0, _, e0, _ = a.moments(a.f)
print("start: density as asked for within %.1e, temperatures %s K" % (np.abs(n0 - a.neq).max(), " ".join("%.0f" % v[4] for v in info)))
o = a.run3(T_end=T_end)
S = o["S"][:, -1]
print("24 rows, %.0f s, written %s" % (o["seconds"], time.strftime("%Y-%m-%d %H:%M:%S")))
out = []
for tau in (0.85, 0.40):
    for tc in (2.5, 5.0):
        q = {(p, b): i for i, (t, c_, p, b, _) in enumerate(info) if t == tau and c_ == tc}
        y = {k: S[i] for k, i in q.items()}
        d = y[0.0, 1.0] - y[0.0, 0.0]
        ax, M = np.angle(d), abs(d) / 2
        v = {k: (w * np.exp(-1j * ax)).real / M for k, w in y.items()}
        mem = {b: float(v[1.0, b] - v[0.0, b]) for b in (0.0, 1.0)}
        first = {b: float((v[0.0, b] + v[1.0, b]) / 2 - v[None, b]) for b in (0.0, 1.0)}
        T = {k: float(o["T"][i, -1]) for k, i in q.items()}
        e = dict(friction_ps=tau, cooling_ps=tc, T_start={str(p): info[q[p, 0.0]][4] for p in (None, 0.0, 1.0)}, margin=M, after_bit_1_minus_after_bit_0_in_margins=mem, later_slot_minus_first_slot_in_margins=first, T_at_the_read={"%s_%d" % (p, b): t for (p, b), t in T.items()})
        out.append(e)
        print("%.2f ps, cooling %.1f ps: start at %.0f K after bit 0, %.0f K after bit 1 ; read moves by %+.4f (bit 0) and %+.4f margins (bit 1) between the two ; three arms, all bits before 1 instead of 0: up to %.3f, seven arms %.3f ; a later slot against the first one %+.4f and %+.4f ; temperature at the read %s K" % (
            tau, tc, info[q[0.0, 0.0]][4], info[q[1.0, 0.0]][4], mem[0.0], mem[1.0], 3 * max(abs(m) for m in mem.values()), 7 * max(abs(m) for m in mem.values()), first[0.0], first[1.0], " ".join("%.1f" % T[k] for k in ((None, 0.0), (0.0, 0.0), (1.0, 0.0), (None, 1.0), (0.0, 1.0), (1.0, 1.0)))))
json.dump(dict(T_end=T_end, rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, stem + ".json"), "w"), indent=1)
