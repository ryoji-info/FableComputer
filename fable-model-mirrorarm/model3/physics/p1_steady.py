# -*- coding: utf-8 -*-
"""P1, P4 (physics check of round 3, second subagent): the hot arm in steady use, slot after slot.  Kinetic runs (kin3.py), A85S as to be built, strip held.
All other runs start with cold electrons (353 K).  In use the electrons are still warm from the slot before.  Start temperature of the steady state, from the stored runs that start cold:
  X0 = mean over the two bits of T_end - 353 K (cold start) ; f = exp(-2.89 ps/t_c) is left at the start of the next slot, g = exp(-10.6 ps/t_c) of that at the read ; X = X0/(1 - f g) ; T_start = 353 K + f X.
(first estimate: absorbed power as in the cold start.  The run itself shows how well it holds: T at the read against 353 K + X.)
Cooling 2.5, 5 and 10 ps, both friction times, both bits.  Compared with the cold start: step, temperatures, power, shift of the levels in margins of the cold start at the same cooling time.
usage: python p1_steady.py <out stem>"""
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
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
EF, KB = kf.EF, kf.KB
rows, info, cold = [], [], {}
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    r = {(q["tc"], q["lam"]): q for f in ("runs_a85s_076_%s_p1" % t2, "runs_a85s_076_%s_p1_slow" % t2) for q in L(f)["rows"]}
    for tc in (2.5, 5.0, 10.0):
        X0 = (r[tc, 0.0]["T"][-1] + r[tc, 1.0]["T"][-1]) / 2 - 353.0
        f, g = math.exp(-2.89 / tc), math.exp(-10.6 / tc)
        X = X0 / (1 - f * g)
        Ts = 353.0 + f * X
        cold[tau, tc] = dict(y=[complex(*r[tc, b]["S"][-1]) for b in (0.0, 1.0)], T=[r[tc, b]["T"][-1] for b in (0.0, 1.0)], P=[r[tc, b]["P"][-1] * 1e6 for b in (0.0, 1.0)], Tx=353.0 + X)
        for b in (0.0, 1.0):
            rows.append(dict(lam=b, A=NOMS[tau], tau=tau, tc=tc))
            info.append((tau, tc, b, Ts))
a = Arm3(rows, scale=0.76, tau=0.85, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0)
th = np.array([v[3] for v in info])[:, None] * KB / EF * np.ones((1, a.N))
a.f = a.fd(np.zeros_like(th), th, kf.Gas.z_of_n(a.neq, th))
o = a.run3(T_end=10.6)
S = o["S"][:, -1]
print("%d rows, %.0f s, written %s" % (len(rows), o["seconds"], time.strftime("%Y-%m-%d %H:%M:%S")))
out = []
for tau in (0.85, 0.40):
    for tc in (2.5, 5.0, 10.0):
        i = [k for k, v in enumerate(info) if v[0] == tau and v[1] == tc]
        y, c0 = S[i], cold[tau, tc]
        d0 = c0["y"][1] - c0["y"][0]
        ax, M = np.angle(d0), abs(d0) / 2
        sh = [float(((y[b] - c0["y"][b]) * np.exp(-1j * ax)).real / M) for b in (0, 1)]
        lad = [max(abs((n - j) * sh[0] + j * sh[1]) for j in range(n + 1)) for n in (2, 3, 7)]
        e = dict(friction_ps=tau, cooling_ps=tc, T_start=info[i[0]][3], T_at_the_read=[float(o["T"][k, -1]) for k in i], T_expected=c0["Tx"], T_cold_start=c0["T"], step=float(abs(y[1] - y[0])), step_cold_start=float(abs(d0)), power_uW=[float(o["P"][k, -1] * 1e6) for k in i], power_cold_start_uW=c0["P"], shift_of_the_bits_in_margins=sh, shift_of_3_4_8_levels_in_margins=lad)
        out.append(e)
        print("%.2f ps, cooling %4.1f ps: start %.0f K ; at the read %.0f / %.0f K (mean expected %.0f ; cold start %.0f / %.0f) ; step %.4f (cold start %.4f, %.3f of it) ; power %.1f / %.1f uW (%.1f / %.1f) ; levels move by %.2f / %.2f / %.2f margins for 3 / 4 / 8 levels" % (
            tau, tc, e["T_start"], *e["T_at_the_read"], e["T_expected"], *c0["T"], e["step"], e["step_cold_start"], e["step"] / e["step_cold_start"], *e["power_uW"], *c0["P"], *lad))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, stem + ".json"), "w"), indent=1)
