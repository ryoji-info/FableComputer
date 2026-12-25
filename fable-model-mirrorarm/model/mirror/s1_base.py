# -*- coding: utf-8 -*-
"""C2, first look: one change at a time, 50 grid cells per half, one slot from rest (c50: two), form V (lane C)."""
import json
import time

import numpy as np
import torch

torch.set_num_threads(2)
from des import *            # noqa

t0 = time.time()
ds, nm = [], []
ck = (0.06, 0.10, 0.14, 0.18, 0.24)
for c in ("none", "c220"):
    for A in ck:
        ds.append(dict(A=A, contact=c)); nm.append("M0 " + c)
for c in ("none", "c220"):
    for A in ck:
        ds.append(dict(A=A, contact=c, So=(0.20, -0.40))); nm.append("neutral bit " + c)
for c in ("none", "c220"):
    for A in (0.10, 0.16, 0.22, 0.28, 0.36):
        ds.append(dict(A=A, contact=c, clock=dict(So=1.0))); nm.append("clock on So " + c)
for c in ("none", "c220"):
    for A in (0.10, 0.16, 0.22, 0.28, 0.36):
        ds.append(dict(A=A, contact=c, clock=dict(So=1.0), So=(0.20, -0.40))); nm.append("So clock, neutral " + c)
for c in ("none", "c220"):
    for A in (0.06, 0.10, 0.14, 0.18):
        ds.append(dict(A=A, contact=c, clock=dict(T=1.0, So=1.0), So=(0.20, -0.40))); nm.append("T+So, neutral " + c)
for c in ("none", "c220"):
    for A in (0.10, 0.14, 0.18):
        ds.append(dict(A=A, contact=c, Si=(-0.4, 0.6), So=(0.4, -0.6))); nm.append("wide neutral " + c)
r, o = evaluate(ds, N=50)
for n, d, x in zip(nm, ds, r):
    print(show(n, d, x))
print("%.0f s" % (time.time() - t0))
json.dump([dict(name=n, design=d, result=x) for n, d, x in zip(nm, ds, r)], open(__file__.replace(".py", ".json"), "w"), indent=1)
