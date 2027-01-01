# -*- coding: utf-8 -*-
"""q_b_noise.py (lane design, PLAN8 Section 4, 3 (b)): F of one cell (+1, sign input) from the noise to first order (adj8.py), 100 cells per half.
part "slot": for the slot lengths and the two time lines of q_b_slot.py (steady train of + bursts, the read of the second slot).
part "read": one long burst, reads over 1, 2, 3, 4, 8 and 16 carrier periods that all end at the same time, 4 units before the end of the burst; the first period of the longest read starts 30 units (7.4 ps) after the start.
part "p7": reads over 1, 2 and 3 periods in Part VII's own slot, ending at 42.864.
Usage: python q_b_noise.py <friction time> <out.json> <part> [threads]"""
import json
import math
import sys
import time

import numpy as np
import torch

ps, out, part = float(sys.argv[1]), sys.argv[2], sys.argv[3]
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
from adj8 import along, noise8
from leap8 import H, L, T0, row

t0 = time.time()
res = dict(friction_ps=ps, part=part, rows=[])


def cell(r, j):
    S = r["y"][0, j] - r["y"][1, j]
    s, th = abs(S), float(np.angle(S))
    a, b = along(r["C"][0, j], th)[0], along(r["C"][1, j], th)[0]
    return dict(step=float(s), theta_deg=math.degrees(th), noise_H=a, noise_L=b, spread_steps=math.hypot(a, b) / s, F_plain=0.5 * s / math.hypot(a, b), F_parity=s / math.hypot(a, b))


if part == "slot":
    for mode in ("burst", "on"):
        for p in (4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.49):
            slot = 58.58 if p == 14.49 else p / 0.24735
            end = slot - 4.0 if mode == "burst" else slot
            r = noise8([row(ps, H, [1.0, 1.0]), row(ps, L, [1.0, 1.0])], reads=((end, 1),), slot=slot, wend=slot, cont=mode == "on", back=30.0)
            q = dict(mode=mode, slot_ps=p, **cell(r, 0))
            res["rows"].append(q)
            print("%.2f ps %-5s slot %5.2f ps: step %.4f, spread %.5f steps, F_plain(1) %.2f; %.0f s" % (ps, mode, p, q["step"], q["spread_steps"], q["F_plain"], time.time() - t0), flush=True)
            json.dump(res, open(out, "w"), indent=1)
else:
    if part == "read":
        ns = (1, 2, 3, 4, 8, 16)
        end = 30.0 + 16 * T0
        wend = end + 4.0
        kw = dict(slot=wend + 4.0, wend=wend)
    else:
        ns, end, kw = (1, 2, 3), 42.864, {}
    r = noise8([row(ps, H, [1.0]), row(ps, L, [1.0])], reads=tuple((end, n) for n in ns), back=max(ns) * T0 + 25.0, **kw)
    f1 = cell(r, 0)["F_plain"]
    for j, n in enumerate(ns):
        q = dict(periods=n, read_ps=n * T0 * 0.24735, read_end=end, **cell(r, j))
        res["rows"].append(q)
        print("%.2f ps, read over %2d periods (%.2f ps) ending at %.2f: step %.4f, spread %.5f steps, F_plain(1) %.2f, %.3f times that of one period (root of n: %.3f)" % (ps, n, q["read_ps"], end, q["step"], q["spread_steps"], q["F_plain"], q["F_plain"] / f1, math.sqrt(n)), flush=True)
    print("%.0f s" % (time.time() - t0))
    json.dump(res, open(out, "w"), indent=1)
