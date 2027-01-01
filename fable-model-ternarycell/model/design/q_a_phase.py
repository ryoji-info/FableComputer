# -*- coding: utf-8 -*-
"""q_a_phase.py (lane design): does F depend on the slot?  A slot is 14.49 carrier periods, so the read of every slot starts at another phase of the carrier.  The noise tables behind predictions8.json were made for slot 0.
Here: noise to first order (adj8.py) for a slot that starts at the phase of slot k, k = 0, 2, ... 16, burst on and off, levels H and L, 100 cells per half.
Usage: python q_a_phase.py <friction time> <out.json> [threads]"""
import json
import math
import sys
import time

import numpy as np
import torch

ps, out = float(sys.argv[1]), sys.argv[2]
torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
import adj8
from leap8 import H, L, SLOT, row

base = adj8.PHASE0
res = dict(friction_ps=ps, slots=[])
t0 = time.time()
for k in range(0, 17, 2):
    adj8.PHASE0 = base + k * SLOT
    r = adj8.noise8([row(ps, H, [1.0]), row(ps, L, [1.0]), row(ps, H, [0.0]), row(ps, L, [0.0])], back=25.0)
    S = r["y"][0, 0] - r["y"][1, 0]
    s, th = float(abs(S)), float(np.angle(S))
    a = [adj8.along(r["C"][i, 0], th)[0] for i in range(4)]
    q = dict(slot=k, step=s, theta_deg=math.degrees(th), noise_H_on=a[0], noise_L_on=a[1], noise_H_off=a[2], noise_L_off=a[3], F_plain_sign=0.5 * s / math.hypot(a[0], a[1]), F_plain_on_off=0.5 * s / math.sqrt(sum(x * x for x in a) / 2))
    res["slots"].append(q)
    print("%.2f ps, phase of slot %2d: step %.5f at %.2f deg, F_plain of a cell: sign %.2f, on or off %.2f; %.0f s" % (ps, k, s, q["theta_deg"], q["F_plain_sign"], q["F_plain_on_off"], time.time() - t0), flush=True)
    json.dump(res, open(out, "w"), indent=1)
v = np.array([[1 / q["F_plain_sign"] ** 2, 1 / q["F_plain_on_off"] ** 2] for q in res["slots"]]).mean(0)
res["F_plain_mean_over_slots"] = dict(sign=float(v[0] ** -0.5), on_off=float(v[1] ** -0.5))
print("mean over the slots (of the variance): sign %.2f, on or off %.2f" % tuple(v ** -0.5))
json.dump(res, open(out, "w"), indent=1)
