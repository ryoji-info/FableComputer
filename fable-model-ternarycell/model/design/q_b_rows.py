# -*- coding: utf-8 -*-
"""q_b_rows.py (lane design, PLAN8 Section 4, 3 (b)): rows with thermal noise at shorter slots, resident weights, sign input: does the short slot count right?
6 groups of 32 arm rows (sets8.draw "R-SG", test groups 1000 to 1005), 17 slots, noise scale 1 and 2, for the time line and slot length given.  Read: theta and s from two held arms with the same time line; plain and parity decoding of K = 1, 4, 16, 32;
also with the leftover of the slot before taken off by the reader (one number: tap, fitted on arms without noise; the decoded count of the slot before is used, so a wrong count goes on into the next read).
Usage: python q_b_rows.py <friction time> <burst|on> <slot, ps> <out.json> [threads]"""
import json
import sys
import time

import numpy as np
import torch

ps, mode, p, out = float(sys.argv[1]), sys.argv[2], float(sys.argv[3]), sys.argv[4]
torch.set_num_threads(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
from leap8 import H, L, row, run8
from sets8 import draw

name = "R-SG-85" if ps == 0.85 else "R-SG-40"
slot = 58.58 if p == 14.49 else p / 0.24735
end = slot - 4.0 if mode == "burst" else slot
kw = dict(reads=((end, 1),), slot=slot, wend=slot, cont=mode == "on")
t0 = time.time()
rng = np.random.Generator(np.random.PCG64([20261227, 6101]))
gs = np.r_[1.0, 2.0 * rng.integers(0, 2, 40) - 1]
f = run8([row(ps, H, gs), row(ps, L, gs)], dtype=torch.float64, **kw)["y"][:, 1:, 0]
z = f[0] - f[1]
X = np.c_[gs[1:], gs[:-1]]
c = np.linalg.lstsq(X.astype(complex), z, rcond=None)[0]
s, th, tap = abs(c[0]), np.angle(c[0]), float((c[1] / c[0]).real)
D = [draw(name, 1, 1000 + g) for g in range(6)]
res = dict(friction_ps=ps, mode=mode, slot_ps=p, step=float(s), tap=tap, scales=[])
for sc in (1.0, 2.0):
    rows = []
    for d in D:
        for k in range(16):
            for a in (0, 1):
                rows.append(row(ps, np.where(d["hi"][k, a][:, None] == 1, np.array(H)[None], np.array(L)[None]), d["g"][k], "PN"[a], scale=sc))
    r = run8(rows, seed=810000 + int(100 * ps) * 100 + int(10 * p) + int(sc), **kw)
    y = r["y"][:, :, 0].reshape(6, 16, 2, 17).sum(2) * np.exp(-1j * th) / s                       # [group, cell, slot]
    t, q = np.array([d["t"] for d in D]), np.array([d["q"] for d in D])
    o = dict(noise_scale=sc, lost=int(np.isfinite(r["dead"]).sum()), speed=float(r["umax"].max()), density_min=float(r["hmin"].min()), seconds=r["seconds"], per_K=[])
    for K in (1, 4, 16, 32):
        jn = lambda a: a.reshape(6 * 16 // K, K, 17).sum(1)
        v, C, N = jn(y).real, jn(t * q), jn((t != 0).astype(int))
        dec = lambda x, n: n - 2 * np.floor((n - x) / 2 + 0.5)
        plain = np.floor(v[:, 1:] + 0.5)
        par = dec(v[:, 1:], N[:, 1:])
        vb = np.empty_like(v)                                                                     # one tap, decision by decision
        prev = C[:, 0].astype(float)
        for k in range(1, 17):
            vb[:, k] = v[:, k] - tap * prev
            prev = dec(vb[:, k], N[:, k])
        parb = dec(vb[:, 1:], N[:, 1:])
        c1 = C[:, 1:]
        q_ = dict(K=K, reads=int(c1.size), rms_v_minus_c=float(np.sqrt(((v[:, 1:] - c1) ** 2).mean())), wrong_plain=int((plain != c1).sum()), wrong_parity=int((par != c1).sum()), rms_one_tap=float(np.sqrt(((vb[:, 1:] - c1) ** 2).mean())),
                  wrong_plain_one_tap=int((np.floor(vb[:, 1:] + 0.5) != c1).sum()), wrong_parity_one_tap=int((parb != c1).sum()))
        o["per_K"].append(q_)
        print("%.2f ps %s slot %.2f ps, noise scale %g, K %2d, %d reads: rms of v - c %.4f, wrong plain %d, parity %d; slot before taken off (tap %.4f): rms %.4f, wrong plain %d, parity %d" % (
            ps, mode, p, sc, K, q_["reads"], q_["rms_v_minus_c"], q_["wrong_plain"], q_["wrong_parity"], tap, q_["rms_one_tap"], q_["wrong_plain_one_tap"], q_["wrong_parity_one_tap"]), flush=True)
    res["scales"].append(o)
    json.dump(res, open(out, "w"), indent=1)
print("step %.4f, %.0f s" % (s, time.time() - t0))
