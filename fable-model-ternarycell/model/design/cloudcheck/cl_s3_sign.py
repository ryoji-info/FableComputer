# Copy of part8\cloud\part8-cloud-model\model\s3_sign.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line, and the module name (cl_tern3 in place of tern3)
# -*- coding: utf-8 -*-
"""s3_sign.py: the input as the SIGN of the clock's burst (burst present in every slot, +1 or -1), in the design program with a gated clock (tern3.py), without noise.
Rows: H and L levels with the gate sequences below (7 slots).  Printed: a cell's read in every slot in steps of the always-plus cell, and how far a slot is from +1 or -1.
Usage: python3 s3_sign.py <path to model3/design> <out.json> [threads]"""
import json
import sys

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import cl_tern3 as tern3
from cl_tern3 import HI, LO

torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 2)
ns = tern3.load(sys.argv[1])
S = 7
SEQ = {"plus": [1, 1, 1, 1, 1, 1, 1], "alternating": [1, -1, 1, -1, 1, -1, 1], "mixed": [1, 1, -1, -1, 1, -1, -1], "with gaps": [1, 0, -1, 0, -1, 1, 0]}
res = {}
for ps in (0.85, 0.40):
    rows, gates, meta = [], [], []
    for name, g in SEQ.items():
        for k, lv in (("H", HI), ("L", LO)):
            rows.append(tern3.row(ns, ps, lv[0], lv[1], S))
            gates.append(np.asarray(g, float))
            meta.append((name, k))
    r = ns["run3"](rows, N=100, nslot=S, gate=np.array(gates))
    assert not np.isfinite(r["dead"]).any(), "a row was lost"
    Z = tern3.out(r)
    ix = {m: i for i, m in enumerate(meta)}
    step = Z[ix[("plus", "H")]] - Z[ix[("plus", "L")]]
    print("friction time %.2f ps: step of the always-plus cell per slot %s" % (ps, " ".join("%.4f" % abs(v) for v in step)))
    res[ps] = {}
    for name, g in SEQ.items():
        c = (Z[ix[(name, "H")]] - Z[ix[(name, "L")]]) / step
        off = np.abs(c - np.asarray(g, float))
        print("  %-12s gate %s: read %s ; largest distance from the ideal %.4f steps" % (name, " ".join("%+d" % v for v in g), " ".join("%+.4f" % v.real for v in c), off.max()))
        res[ps][name] = dict(gate=g, read=[[float(v.real), float(v.imag)] for v in c], off=float(off.max()))
json.dump({str(k): v for k, v in res.items()}, open(sys.argv[2], "w"), indent=1)
