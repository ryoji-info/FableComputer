# -*- coding: utf-8 -*-
"""t3_weights.py (lane design): is the first order in the noise good enough?  The same raw random numbers go into leap8.py (full equations) and into the weights of adj8.py, row by row (one slot, held levels, burst on).
Printed: the slope of (read with noise - read without) against the weighted sum of the random numbers, the size of what is left, and the ratio of the two spreads, at noise scales 0.25, 1 and 2."""
import math
import sys

import numpy as np
import torch

torch.set_num_threads(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
from adj8 import noise8
from leap8 import Arms, H, L, row, run8

B = int(sys.argv[2]) if len(sys.argv) > 2 else 96
for ps in (0.85, 0.40):
    W = {}
    y0 = {}
    for k, lv in (("H", H), ("L", L)):
        w = []
        r = noise8([row(ps, lv, [1.0])], reads=((42.864, 1),), weights=w)
        W[k], y0[k] = w, r["y"][0, 0]
        C = r["C"][0, 0]
        print("%.2f ps %s: spread to first order: real part %.6f, imaginary part %.6f" % (ps, k, math.sqrt(C[0, 0]), math.sqrt(C[1, 1])), flush=True)
    th = np.angle(y0["H"] - y0["L"])
    for sc in (0.25, 1.0, 2.0):
        for k, lv in (("H", H), ("L", L)):
            rows = [row(ps, lv, [1.0], scale=sc) for _ in range(B)]
            seed = 77 + int(10 * sc)
            m = run8(rows, reads=((42.864, 1),), seed=seed)
            s_ = Arms(rows, 100, 1.0, torch.float32, 15.0, 2)
            nr = s_.nr
            gen = torch.Generator()
            gen.manual_seed(seed)
            raw = torch.empty((3 * nr, B))
            lin = np.zeros((2, B))
            for n0, A in sorted(W[k], key=lambda q: q[0]):
                nh = A.shape[1] // (3 * nr)
                a = A[:, :, 0].reshape(2, nh, 3 * nr)
                for j in range(nh):
                    raw.normal_(generator=gen)
                    lin += a[:, j] @ raw.double().numpy()
            e = np.exp(-1j * th)
            d_ = (m["y"][:, 0, 0] - y0[k]) * e
            l_ = (lin[0] + 1j * lin[1]) * e * sc
            x, y = l_.real, d_.real
            slope = (x * y).sum() / (x * x).sum()
            print("   scale %.2f %s, %d rows: slope %.4f, left over %.3f of the spread; spread along the axis: rows %.6f, weighted sum %.6f, ratio %.4f; mean of the rows %+.6f" % (
                sc, k, B, slope, np.sqrt(((y - x) ** 2).mean() / (x ** 2).mean()), np.sqrt((y ** 2).mean()), np.sqrt((x ** 2).mean()), np.sqrt((y ** 2).mean() / (x ** 2).mean()), y.mean()), flush=True)
