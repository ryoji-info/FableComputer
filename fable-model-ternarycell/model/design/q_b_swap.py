# -*- coding: utf-8 -*-
"""q_b_swap.py (lane design, addition to PLAN8 Section 4, 3 (b)): the same slot lengths when the weight of a cell changes in every slot (swapped weights), sign input.
The three S gates move from one level set to the other with Part VII's switching edge (6 units = 1.48 ps), centred 1 unit after the end of the burst's closing edge, so the slot = burst + 7.7 units for the switch as in Part VII's slot (burst closed at 46.864, switch from 51 to 57 of 58.58).
Rows of 17 slots with random trits and signs (4 cells = 8 arms), without noise, 64 bit, 100 cells per half; error of a slot = read less trit times sign, in steps of the steady cell with the same time line.
Usage: python q_b_swap.py <friction time> <out.json> [threads]"""
import json
import sys
import time

import numpy as np
import torch

ps, out = float(sys.argv[1]), sys.argv[2]
torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
from leap8 import H, L, row, run8

rng = np.random.Generator(np.random.PCG64([20261227, 6001]))
NS = 17
t = rng.integers(-1, 2, (8, NS))
q = 2 * rng.integers(0, 2, (8, NS)) - 1
zh = (np.arange(8)[:, None] + np.arange(NS)[None]) % 2 == 0
hP, hN = np.where(t == 1, 1, np.where(t == -1, 0, zh)), np.where(t == 1, 0, np.where(t == -1, 1, zh))
res = dict(friction_ps=ps, rows=[])
t0 = time.time()
for p in (6.0, 7.0, 8.0, 10.0, 12.0, 14.49):
    slot = 58.58 if p == 14.49 else p / 0.24735
    gap = 58.58 - 46.864                                                                # 11.716 units: closed part of Part VII's slot
    wend = slot - gap                                                                   # the burst closes here
    tc = wend + (54.0 - 46.864)
    end = wend - 4.0
    if end < 8.0:
        print("slot %.2f ps: too short for a burst of two edges and one period with Part VII's switch" % p)
        continue
    rows = [row(ps, H, np.ones(NS)), row(ps, L, np.ones(NS))]
    for c in range(8):
        for h, k in ((hP, "P"), (hN, "N")):
            rows.append(row(ps, np.where(h[c][:, None] == 1, np.array(H)[None], np.array(L)[None]), q[c].astype(float), k))
    r = run8(rows, reads=((end, 1),), slot=slot, wend=wend, tc=tc, tw=6.0, dtype=torch.float64)
    y = r["y"][:, :, 0]
    S = y[0, -1] - y[1, -1]
    e = ((y[2::2] + y[3::2]) / S - t * q)[:, 1:]
    w = dict(slot_ps=p, burst_ps=wend * 0.24735, step=float(abs(S)), largest_along=float(np.abs(e.real).max()), rms_along=float(np.sqrt((e.real ** 2).mean())), largest_across=float(np.abs(e.imag).max()), speed=float(r["umax"].max()), density_min=float(r["hmin"].min()))
    res["rows"].append(w)
    print("%.2f ps slot %5.2f ps (burst %.2f ps): step %.4f; error along largest %.4f, rms %.4f; across largest %.4f; speed %.3f, density %.3f; %.0f s" % (ps, p, w["burst_ps"], w["step"], w["largest_along"], w["rms_along"], w["largest_across"], w["speed"], w["density_min"], time.time() - t0), flush=True)
    json.dump(res, open(out, "w"), indent=1)
