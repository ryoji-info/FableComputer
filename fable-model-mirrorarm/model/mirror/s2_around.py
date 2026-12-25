# -*- coding: utf-8 -*-
"""C2: around a good design, one change at a time: even drives, contacts, single levels and lengths (lane C)."""
import json
import os
import sys
import time

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa

B = dict(A=0.165, clock=dict(T=1.0, So=-0.43), Si=(-0.47, 1.0), So=(0.83, 0.34), len=(230.0, 95.0, 86.0), contact="c220")
ds, nm = [B], ["base"]


def add(name, **k):
    d = json.loads(json.dumps(B))
    ck = k.pop("ck", None)
    d.update(k)
    if ck is not None:
        d["clock"] = ck
    ds.append(d)
    nm.append(name)


for e in ("Si", "Te", "Soe"):
    for v in (-0.6, -0.3, 0.3, 0.6):
        add("even %s %+.1f" % (e, v), ck=dict(T=1.0, So=-0.43, **{e: v}))
for v in (-0.8, 0.0, 0.4):
    add("So clock %+.1f" % v, ck=dict(T=1.0, So=v))
for lc in (50.0, 100.0, 160.0, 300.0, 400.0):
    d = json.loads(json.dumps(B)); d.pop("contact"); d["lc"] = lc; d["gc"] = g_contact(lc); ds.append(d); nm.append("contact %g nm" % lc)
d = json.loads(json.dumps(B)); d["contact"] = "none"; ds.append(d); nm.append("no contact (held)")
for A in (0.08, 0.12, 0.20, 0.25):
    add("clock", A=A)
for s in ((-0.3, 1.0), (-0.47, 0.7), (-0.3, 0.5)):
    add("Si %+.2f/%+.2f" % s, Si=s)
for s in ((0.83, 0.83), (0.34, 0.34), (0.34, 0.83), (0.0, 0.0), (0.5, 0.0)):
    add("So %+.2f/%+.2f" % s, So=s)
for l in ((210, 95, 86), (230, 75, 86), (230, 95, 66), (230, 95, 106), (190, 85, 120), (160, 85, 140)):
    add("len", len=l)
t0 = time.time()
r, _ = evaluate(ds, N=40, reads=(38.864, 42.864))
for n, d, x in zip(nm, ds, r):
    print(show(n, d, x), "hmin %.2f" % x["hmin"])
print("%.0f s" % (time.time() - t0))
json.dump([dict(name=n, design=d, result=x) for n, d, x in zip(nm, ds, r)], open(__file__.replace(".py", ".json"), "w"), indent=1)
