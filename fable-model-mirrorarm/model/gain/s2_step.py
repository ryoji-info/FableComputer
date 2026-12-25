# -*- coding: utf-8 -*-
"""Second sitting: the same run in both programs, period by period (growth of the odd wave), closed cells."""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
from onset import *

torch.set_num_threads(1)
np.set_printoptions(precision=4, suppress=True, linewidth=200)
rows = [dict(stack=(2, 2, 2), len=PART5, form="P", dr=[("Si", 2, 0.08, 0.0, "cw"), ("So", 2, -0.08, 0.0, "cw")]), dict(stack=(5, 5, 5), len=MAIN, form="P", dr=[("Si", 2, 0.12, 0.0, "cw"), ("So", 2, -0.12, 0.0, "cw")])]
m, NP = 3, 16
c = Run("mirror", [dict(r, seed=1e-6) for r in rows], m, envs={"cw": cw(6.0)})
g = half.Half(rows, m, npp=c.npp)
n = g.n
first = odd_norm(c, split(c)[1])
A, B = [], []


def hook(per, Z, umax):
    e, o = split(c)
    nn = odd_norm(c, o)
    A.append(torch.log(nn / first).numpy().copy())
    f = first / nn
    for full, ev, od in zip((c.h, c.q, c.P), e, o):
        full.copy_(ev + f * od)
    hook.last = [(f * od / first).numpy().copy() for od in o]
    hook.even = [ev.numpy().copy() for ev in e]
    lg, um, hm, out, acc = g.period()
    B.append(lg)
    yy = g.y
    sc = float(np.sqrt(2))
    if per in (0, 1, 3, 8, NP - 1):
        for i in range(len(rows)):
            a, b = hook.last[0][n:, i], yy[3][:, i]
            k = np.dot(a, b) / np.dot(b, b)
            print("period %d row %d: even h differs by %.2e; odd h: shape differs by %.2e of its size (factor %.4f); q odd %.2e" % (per + 1, i, np.abs(hook.even[0][n:, i] - yy[0][:, i]).max(), np.abs(a - k * b).max() / np.abs(a).max(), k,
                  np.abs(hook.last[1][n:, i] - k * yy[4][:, i]).max() / np.abs(hook.last[1][n:, i]).max()))
    return False


c.go(NP, stop=hook)
print("cell.py:\n", np.array(A).T, "\nhalf.py:\n", np.array(B).T)
