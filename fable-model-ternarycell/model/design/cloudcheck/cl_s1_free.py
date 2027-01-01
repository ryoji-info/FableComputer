# Copy of part8\cloud\part8-cloud-model\model\s1_free.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line, and the module name (cl_tern3 in place of tern3)
# -*- coding: utf-8 -*-
"""s1_free.py: the ternary cell without noise, in the design program with a gated clock (tern3.py).  Strip-read arm of Part VII (the arm of the drawings), 100 cells per half, both friction times.
A cell = two arms on the same clock line, read against each other.  Arms do not act on each other in this model (as in Part VII), so every row is one arm and cells are put together afterwards.
Usage: python3 s1_free.py <path to model3/design> <out.json> [threads]
Groups of rows:
  ref    clock on in every slot (Part VII's case): bit 1 levels (H), bit 0 levels (L), levels halfway
  hist   held levels, the clock's burst present or absent from slot to slot (every history of three slots)
  swap   levels and bursts both change from slot to slot (weights swapped in), at random and every 4 slots
  size   smaller clocks, held (0.25 to 0.75 of the full clock) and changing from slot to slot (0, 1/3, 2/3, 1)
  inner  the weight on the inner S gate alone, outer S gates held at one level
  len    arms cut 1 and 2 % too long or too short
  trim   such arms with their outer or inner S gates shifted a little"""
import json
import sys
import time

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import cl_tern3 as tern3
from cl_tern3 import HI, LO

torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 4)
ns = tern3.load(sys.argv[1])
S = 11
G0 = [1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 0]
LV = {"H": HI, "L": LO}
res = {}
for ps in (0.85, 0.40):
    rng = np.random.default_rng(20261227)
    rows, gates, meta = [], [], []

    def add(group, si, so, gate=None, f=1.0, **kw):
        rows.append(tern3.row(ns, ps, si, so, S, f=f))
        gates.append(np.ones(S) if gate is None else np.asarray(gate, float))
        meta.append(dict(group=group, si=np.broadcast_to(si, (S,)).tolist(), so=np.broadcast_to(so, (S,)).tolist(), gate=gates[-1].tolist(), f=f, **kw))

    for k in "HL":
        add("ref", *LV[k], lev=k)
    add("ref", 0.40, 0.60, lev="M")
    for k in "HL":
        add("hist", *LV[k], gate=G0, lev=k)
    for i in range(4):                                         # levels and bursts at random
        b, g = rng.integers(0, 2, S), rng.integers(0, 2, S)
        add("swap", np.where(b, HI[0], LO[0]), np.where(b, HI[1], LO[1]), gate=g, bits=b.tolist())
    for i in range(2):                                         # a weight stays four slots
        b, g = np.repeat(rng.integers(0, 2, 3), 4)[:S], rng.integers(0, 2, S)
        b[:4], b[4:8], b[8:] = i, 1 - i, i
        add("swap", np.where(b, HI[0], LO[0]), np.where(b, HI[1], LO[1]), gate=g, bits=b.tolist())
    for c in (0.25, 1 / 3, 0.5, 2 / 3, 0.75):
        for k in "HL":
            add("size", *LV[k], gate=np.full(S, c), lev=k, c=c)
    gq = rng.integers(0, 4, S) / 3.0
    for k in "HL":
        add("size", *LV[k], gate=gq, lev=k, c=-1.0)
    for o in (0.20, 0.60, 1.00):
        for si in (1.00, -0.20):
            add("inner", si, o, o=o)
    for f in (0.98, 0.99, 1.01, 1.02):
        for k in "HL":
            add("len", *LV[k], f=f, lev=k)
    for f in (0.99, 1.01):
        for k in "HL":
            for d in (-0.10, -0.05, 0.05, 0.10):
                add("trim", LV[k][0], LV[k][1] + d, f=f, lev=k, d_out=d, d_in=0.0)
            for d in (-0.04, -0.02, 0.02, 0.04):
                add("trim", LV[k][0] + d, LV[k][1], f=f, lev=k, d_out=0.0, d_in=d)
    t = time.time()
    r = ns["run3"](rows, N=100, nslot=S, gate=np.array(gates), log=20000)
    y, yw = tern3.out(r), tern3.out(r, strip=False)
    res[str(ps)] = dict(meta=meta, re=y.real.tolist(), im=y.imag.tolist(), wre=yw.real.tolist(), wim=yw.imag.tolist(), umax=r["umax"].tolist(), hmin=r["hmin"].tolist(), dead=[None if np.isnan(v) else float(v) for v in r["dead"]],
                        seconds=time.time() - t, clock=tern3.CLOCK[True][ps], N=100, slots=S, read_end=42.864)
    print("%.2f ps: %d rows, %d slots, %.0f s; lost rows %d" % (ps, len(rows), S, time.time() - t, int(np.isfinite(r["dead"]).sum())), flush=True)
    json.dump(res, open(sys.argv[2], "w"))
print("done")
