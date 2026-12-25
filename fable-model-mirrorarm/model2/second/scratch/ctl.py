# -*- coding: utf-8 -*-
"""Part V's pumped cell, law M, K as a step, with both conditions of the source end (density kept, no stress) at ALL times (Cell3's branch "in", array program on the processor): the control of Part V's package, onset 0.1465 there (second code, 240 cells).
Beside it the same rows with this code's normal end (condition for the stress only while fluid flows in).   -> scratch\ctl.json"""
import sys, os, json, math, time; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, torch
import rate3 as Q, cell3 as C
out = {}; P = (0.14, 0.144, 0.1465, 0.15)
for br in ("in", None):
    g, R = Q.part5("M", P=P, k_edge=0); tb = C.Tables(g, R); s = tb.first(); s[:, 0, :g.n] += np.array([Q.EPSQ, -Q.EPSQ] * len(P))[:, None] * np.sin(0.5 * math.pi * g.x / (g.n * g.dx))[None]
    t0 = time.time(); o = C.Cell3(g, R, tables=tb, state=s, branch=br).run(Q.TEND, C.log); q = []
    for i, p in enumerate(P):
        r, sc, n = Q.rate(o["t"], 0.5 * (o["yr"][:, 2 * i] - o["yr"][:, 2 * i + 1]), "quarter"); q.append((p, r, sc, n))
    on = [a[0] - a[1] * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(q, q[1:]) if a[1] < 0 <= b[1]]; out[str(br)] = dict(rows=q, onset=on, cells=g.n); print("branch", br, "rates per ps", [(p, round(r, 4), round(sc, 3), n) for p, r, sc, n in q], "rate 0 at", on, "%.0f s" % (time.time() - t0), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ctl.json"), "w"), indent=1)
