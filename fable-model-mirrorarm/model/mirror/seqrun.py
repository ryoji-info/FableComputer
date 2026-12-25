# -*- coding: utf-8 -*-
"""Noise-free pairs of rows (17 slots, switching bits) for a list of designs (lane C).
usage: seqrun.py <file with a list of {"name":..,"design":..}> <out.json> [grid cells per half]"""
import json
import os
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa
import rules

L = json.load(open(sys.argv[1]))
N = int(sys.argv[3]) if len(sys.argv) > 3 else 50
rows = [rules.rows_of(row_of(x["design"]), arm) for x in L for arm in (0, 1)]
o = run(rows, N=N, nslot=17)
out = []
for i, x in enumerate(L):
    ZA, ZB = o["Z"][2 * i], o["Z"][2 * i + 1]
    q = rules.quiet(ZA, ZB)
    # memory: largest distance of a slot's phasor from the mean of its bit, over D (held-like value)
    j = 1
    z = np.concatenate([ZA[1:, j], ZB[1:, j]])
    bit = np.concatenate([rules.AB[:, 0], rules.AB[:, 1]])
    m0, m1 = z[bit == 0].mean(), z[bit == 1].mean()
    D = abs(m1 - m0)
    mem = max(np.abs(z[bit == 0] - m0).max(), np.abs(z[bit == 1] - m1).max()) / D
    u = float(max(o["umax"][2 * i], o["umax"][2 * i + 1]))
    best = max(range(5), key=lambda k: min(q[k]["SUM"], q[k]["CARRY"]))
    out.append(dict(name=x["name"], design=x["design"], margins=q, best_read=READS[best], D=float(D), size0=float(abs(m0)), size1=float(abs(m1)), angle=float(np.degrees(np.angle(m1 / m0))), memory=float(mem), umax=u, hmin=float(min(o["hmin"][2 * i:2 * i + 2])),
                    dead=[None if np.isnan(v) else float(v) for v in o["dead"][2 * i:2 * i + 2]], ZA=[[[v.real, v.imag] for v in s] for s in ZA], ZB=[[[v.real, v.imag] for v in s] for s in ZB]))
    print("%-24s D %.4f (sizes %.3f %.3f, %.1f deg) memory %.3f umax %.3f hmin %.2f | margins at 42.864: SUM %.4f CARRY %.4f OR %.4f; best read %.3f: %.4f %.4f %.4f" % (
        x["name"], D, abs(m0), abs(m1), np.degrees(np.angle(m1 / m0)), mem, u, out[-1]["hmin"], q[1]["SUM"], q[1]["CARRY"], q[1]["OR"], READS[best], q[best]["SUM"], q[best]["CARRY"], q[best]["OR"]), flush=True)
print("%d cells per half, %d steps per period, %.0f s" % (N, o["npp"], o["seconds"]))
json.dump(dict(cells=N, seconds=o["seconds"], rows=out), open(sys.argv[2], "w"), indent=1)
