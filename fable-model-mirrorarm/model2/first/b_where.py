# -*- coding: utf-8 -*-
"""Stage B, part B2: where in the sheet does the second program (b_indep2.py, not changed) have its largest step of the density from cell to cell?  Written 24 December 2026 by the third subagent.  Processor only.   writes b_where.json
Law G, friction 0.40 ps and 0.85 ps, R = 0, both source conditions.  Pumped state as in b_indep2.rate (12 carrier periods, then 40 means over half a carrier period); then one carrier period in 40 pieces: at the end of every piece the
largest step between two neighbouring cells, its place, and the speed at the source face."""
import json
import math
import os
import time

import numpy as np

import b_indep2 as I

HERE = os.path.dirname(os.path.abspath(__file__)); rows = [dict(p=p, R=0.0, end=e, ps=s) for s, p in ((0.85, 0.28), (0.40, 0.40)) for e in ("both", "density")]; out = []; env = lambda t: 1.0 if t >= 6.0 else 0.5 * (1 - math.cos(math.pi * t / 6.0))
for N, per in ((80, 800), (160, 1600)):
    g = I.Prog(rows, "G", N, per, 0.002); s = [np.ones((g.B, N)), np.zeros((g.B, N)), np.zeros((g.B, N))]; n = 12 * per; s = list(g.run(*s, 0, n, env)[:3])
    for _ in range(40):
        x = g.run(*s, n, per // 2, env); s = [0.5 * (a + b) for a, b in zip(s, x)]
    k = per // 40; big = np.zeros(g.B); at = np.zeros(g.B); u_at = np.zeros(g.B); inner = np.zeros(g.B); wall = np.zeros(g.B)
    for i in range(40):
        s = list(g.run(*s, n + i * k, k, env)[:3]); d = np.abs(np.diff(s[0], axis=1)); j = d.argmax(1); v = d.max(1); u = I.u_of(s[1][:, 0], np.maximum(s[0][:, 0], 1e-6)); new = v > big; big, at, u_at = np.where(new, v, big), np.where(new, (j + 1) * g.dx * I.LU, at), np.where(new, u, u_at); inner = np.fmax(inner, d[:, max(4, N // 16):].max(1))
    for r, b, a, w, q in zip(rows, big, at, u_at, inner):
        out.append(dict(r, law="G", cells=N, largest_step=float(b), at_nm_from_the_source_end=float(a), speed_at_the_source_face_then=float(w), largest_step_away_from_the_source_end=float(q))); print("law G, %.2f ps, %-7s p %.2f, %3d cells: largest step %.3f at %.1f nm from the source end, speed at the source face then %+.3f; beyond the first %d cells %.3f" % (r["ps"], r["end"], r["p"], N, b, a, w, max(4, N // 16), q), flush=True)
json.dump(dict(what="place of the largest step of the density in the second program for B2", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_where.json"), "w", encoding="utf-8"), indent=1)
