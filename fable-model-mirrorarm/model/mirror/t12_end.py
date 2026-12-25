# -*- coding: utf-8 -*-
"""the changed end of the quarter cell (mir6.py) against the program as it was (mir3.py): held states without noise, 60 cells, three slots (lane C)"""
import os, sys, json
import numpy as np
import torch
torch.set_num_threads(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mir3, mir6
from par import *
S = [("QB0", 0.0, "P", 0.12), ("control", 0.0, "P", 0.14), ("QB150", 150.0, "P", 0.40), ("QV150", 150.0, "V", 0.40), ("57.2", 57.2, "P", 0.32)]
rows = [dict(A=A, form=f, R=R, Si=b) for _, R, f, A in S for b in (-0.2, 0.4)]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
out = {}
for n, m, kw in (("as it was", mir3, {}), ("edge density of the first cell", mir6, dict(upwind=False)), ("both changes", mir6, {})):
    o = m.run(rows, N=N, geom="quarter", nslot=3, read_slots=(2,), every=1, **kw)
    z = o["Z"][:, 0, 1]
    out[n] = z
    print("%-32s" % n, " | ".join("%s D %.5f sizes %.4f %.4f speed %.4f" % (S[i][0], abs(z[2 * i + 1] - z[2 * i]), abs(z[2 * i]), abs(z[2 * i + 1]), max(o["umax"][2 * i:2 * i + 2])) for i in range(len(S))), "%.0f s" % o["seconds"], flush=True)
