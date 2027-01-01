# -*- coding: utf-8 -*-
"""pool_meaning.py (lane design): what the 4,000 drawn rows of the cloud task's noise test can say.  Its rows of K cells were put together from ONE pool of 240 noisy arm histories (6 counted slots each).
Reads the record's stored pools (part8\\cloud\\...\\out\\s2_*.npz, numbers only) and, beside them, the pools made on this computer with the same program and seeds.
For every K: how many rows without a repeated arm-slot the pool holds; F from the pool and its chance error (the 240 histories drawn again with replacement, 2,000 times); how many wrong rows of 4,000 a normal spread of that size gives.
Usage: python pool_meaning.py <record out folder> <my out folder> <out.json>"""
import json
import math
import os
import sys

import numpy as np
from scipy.special import ndtr

rng = np.random.default_rng(20261227)
res = {}


def spread(y, gate, lev, seq, noisy, pick=None):
    S = y.shape[1]
    free = {(int(q), int(b)): i for i, (q, b, n) in enumerate(zip(seq, lev, noisy)) if not n}
    D = y[free[(0, 1)], -1] - y[free[(0, 0)], -1]
    u = lambda v: v * np.conj(D / abs(D)) / abs(D)
    nz = np.nonzero(noisy)[0]
    dev = np.array([u(y[i, 1:] - y[free[(int(seq[i]), int(lev[i]))], 1:]) for i in nz]).real
    g, l = gate[nz][:, 1:], np.repeat(lev[nz][:, None], S - 1, 1)
    if pick is not None:
        dev, g, l = dev[pick], g[pick], l[pick]
    v = {(b, o): (dev[(l == b) & (g == o)] ** 2).mean() for b in (0, 1) for o in (0, 1)}
    n = {(b, o): int(((l == b) & (g == o)).sum()) for b in (0, 1) for o in (0, 1)}
    return math.sqrt(sum(v.values()) / 2), math.sqrt(v[(0, 1)] + v[(1, 1)]), n


for k in ("85", "40", "85_x2", "40_x2"):
    for who, d in (("record", sys.argv[1]), ("here", sys.argv[2])):
        f = os.path.join(d, "s2_%s.npz" % k)
        if not os.path.exists(f):
            continue
        z = np.load(f)
        a = [z[q] for q in ("y", "gate", "lev", "seq", "noisy")]
        c, on, n = spread(*a)
        m = int(a[4].sum())
        bs = np.array([spread(*a, pick=rng.integers(0, m, m))[0] for _ in range(1000)])
        r = dict(noisy_histories=m, counted_arm_slots=sum(n.values()), arm_slots_by_state={"%s %s" % ("LH"[b], "on" if o else "off"): v for (b, o), v in n.items()}, cell_spread_on_or_off=c, cell_spread_burst_on=on, F_cell_burst_on=0.5 / on, chance_error_of_F=float(bs.std() / c), per_K=[])
        for K in (1, 4, 8, 16, 32, 64):
            F = 0.5 / (c * math.sqrt(K))
            r["per_K"].append(dict(K=K, F=F, F_chance=F * float(bs.std() / c), rows_without_a_repeated_arm_slot=sum(n.values()) // (2 * K), expected_wrong_of_4000=8000 * float(ndtr(-F))))
        res["%s %s" % (k, who)] = r
        print("%-6s %-6s: %d noisy histories, %d arm-slots; F of a cell with the burst on %.1f; chance error of F %.1f %%" % (k, who, m, sum(n.values()), r["F_cell_burst_on"], 100 * r["chance_error_of_F"]))
        for q in r["per_K"]:
            print("      K %2d: F %.2f +- %.2f; the pool holds %d rows without a repeated arm-slot; a normal spread gives %.3g wrong of 4,000" % (q["K"], q["F"], q["F_chance"], q["rows_without_a_repeated_arm_slot"], q["expected_wrong_of_4000"]))
    fa, fb = os.path.join(sys.argv[1], "s2_%s.npz" % k), os.path.join(sys.argv[2], "s2_%s.npz" % k)
    if os.path.exists(fb):
        a, b = np.load(fa), np.load(fb)
        d = np.abs(a["y"] - b["y"])
        same = bool(np.array_equal(a["gate"], b["gate"]) and np.array_equal(a["lev"], b["lev"]))
        res["%s difference" % k] = dict(same_rows=same, largest_difference_of_y_noise_free=float(d[~a["noisy"]].max()), largest_difference_of_y_with_noise=float(d[a["noisy"]].max()), rms_difference_with_noise=float(np.sqrt((d[a["noisy"]] ** 2).mean())))
        print("      record against here, row by row: same rows %s, largest |difference of y| without noise %.2e, with noise %.2e (rms %.2e)" % (same, d[~a["noisy"]].max(), d[a["noisy"]].max(), np.sqrt((d[a["noisy"]] ** 2).mean())))
json.dump(res, open(sys.argv[3], "w"), indent=1)
