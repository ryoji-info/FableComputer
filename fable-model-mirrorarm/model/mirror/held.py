# -*- coding: utf-8 -*-
"""Held bit states (three slots, the third read, no noise) of a list of designs on a given grid (lane C).
usage: held.py <in.json: list of {"name","design"}> <out.json> <cells per half> [slots]"""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa

L = json.load(open(sys.argv[1]))
N = int(sys.argv[3])
S = int(sys.argv[4]) if len(sys.argv) > 4 else 3
r, o = evaluate([x["design"] for x in L], N=N, nslot=S)
out = []
for i, (x, q) in enumerate(zip(L, r)):
    z = [[[v.real, v.imag] for v in o[k][i]] for k in ("z0", "z1")]
    out.append(dict(name=x["name"], design=x["design"], cells=N, Z0=z[0], Z1=z[1], result=q))
    print(show(x["name"], x["design"], q), "hmin %.2f at %s" % (q["hmin"], np.round(q["where"])), "D at the five read ends", np.round(o["D"][i], 4), flush=True)
print("%d cells per half, %d steps per period, %.0f s" % (N, o["npp"], o["seconds"]))
json.dump(dict(cells=N, slots=S, npp=o["npp"], rows=out), open(sys.argv[2], "w"), indent=1)
