# -*- coding: utf-8 -*-
"""q_b_slot.py (lane design, PLAN8 Section 4, 3 (b)): how short can the burst and the slot be when the weights stay (no level changes), and what does a clock give that stays on and only turns its sign.
Without noise, 100 cells per half, 64 bit.  Two time lines:
  burst: a burst in every slot with Part VII's edges of 4 units (0.99 ps) at both ends, closed only at the joint of two slots; the read is one carrier period and ends 4 units before the end of the slot, before the closing edge;
  on:    the clock stays on; when the input changes, its factor goes from g[k-1] to g[k] within 4 units at the start of slot k; the read is the last carrier period of the slot.
Histories: all 16 of four slots of the sign input, all 16 of bursts on or off, at the levels H and L.  A cell (+1) is the difference of the two arms.  Given: step of the steady train of + bursts; the largest and the root mean square difference of the
last slot from the steady value of the same input ("history error"), along and across, in steps of that slot length.
Usage: python q_b_slot.py <friction time> <out.json> [threads]"""
import json
import math
import sys
import time

import numpy as np
import torch

ps, out = float(sys.argv[1]), sys.argv[2]
torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
from leap8 import F0, H, L, row, run8

PSL = [4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0, 14.49]
U = lambda p: 58.58 if p == 14.49 else p * 1.0 / 0.24735                                # ps to units of time (1 unit = 0.24735 ps)
res = dict(friction_ps=ps, edge_units=4.0, unit_ps=0.24735, rows=[])
t0 = time.time()
for mode in ("burst", "on"):
    for p in PSL:
        slot = U(p)
        end = slot - 4.0 if mode == "burst" else slot
        seqs = [("sign", [1.0 if (i >> j) & 1 else -1.0 for j in (3, 2, 1, 0)]) for i in range(16)] + [("on_off", [float((i >> j) & 1) for j in (3, 2, 1, 0)]) for i in range(16)] + [("held", [1.0] * 4)]
        rows = [row(ps, lv, [1.0] + g) for _, g in seqs for lv in (H, L)]
        r = run8(rows, reads=((end, 1),), slot=slot, wend=slot, cont=mode == "on", dtype=torch.float64)
        y = r["y"][:, :, 0]
        z = y[0::2] - y[1::2]                                                           # cell +1
        S = z[-1, -1]
        s, th = abs(S), np.angle(S)
        q = dict(mode=mode, slot_ps=p, slot_units=slot, read_end=end, step=float(s), theta_deg=math.degrees(th), speed=float(r["umax"].max()), density_min=float(r["hmin"].min()), held_drift=float(abs(z[-1, -1] - z[-1, -2]) / s))
        q["last_read_over_S"] = [[n_, g, float((z[i, -1] / S).real), float((z[i, -1] / S).imag)] for i, (n_, g) in enumerate(seqs)]
        for nm in ("sign", "on_off"):
            X = np.array([[g[2], g[1], g[0]] for n_, g in seqs if n_ == nm])               # the three slots before the read
            ee = np.array([z[i, -1] / S - g[-1] for i, (n_, g) in enumerate(seqs) if n_ == nm])
            X1 = np.c_[X, np.ones(len(X))]
            co, *_ = np.linalg.lstsq(X1.astype(complex), ee, rcond=None)
            q["isi_" + nm] = dict(coefficients_of_the_slots_before=[[float(c.real), float(c.imag)] for c in co], left_along_after_one_tap=float(abs((ee - X[:, 0] * co[0]).real).max()), left_along_after_all=float(abs((ee - X1 @ co).real).max()))
        for nm in ("sign", "on_off"):
            e = np.array([(z[i, -1] - g[-1] * S) * np.exp(-1j * th) / s for i, (n_, g) in enumerate(seqs) if n_ == nm])
            q[nm] = dict(largest_along=float(abs(e.real).max()), rms_along=float(np.sqrt((e.real ** 2).mean())), largest_across=float(abs(e.imag).max()), rms_across=float(np.sqrt((e.imag ** 2).mean())))
        res["rows"].append(q)
        print("%.2f ps %-5s slot %5.2f ps: step %.4f at %.1f deg; history error along (largest, rms): sign %.4f %.4f, on or off %.4f %.4f; across %.4f %.4f; one tap %.4f leaves %.4f; speed %.3f density %.3f; %.0f s" % (
            ps, mode, p, s, q["theta_deg"], q["sign"]["largest_along"], q["sign"]["rms_along"], q["on_off"]["largest_along"], q["on_off"]["rms_along"], q["sign"]["largest_across"], q["on_off"]["largest_across"], q["isi_sign"]["coefficients_of_the_slots_before"][0][0], q["isi_sign"]["left_along_after_one_tap"], q["speed"], q["density_min"], time.time() - t0), flush=True)
        json.dump(res, open(out, "w"), indent=1)
