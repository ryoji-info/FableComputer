# -*- coding: utf-8 -*-
"""In which direction does the factor between part A's divisor and the exact one act?  Stored noise-free pairs of MC1 and MC2 (tuning rows, chosen clocks), read ends 38.864 and 42.864.  The test is
the column "exact read over the density of the last cell" (Part VI's y there, mean of four samples, Z_cell): it must be 1.  The column before it follows from it by algebra: without the swing the
plan's read is the exact read times (K + nu^ s/h_s)/(K + nu^ s).  No run.
Writes logs\\t_direction.md"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D, cell2 as M, cell2b as B, kwide as KW
R = D.R; S = D.stored(); NU = B.NUS; DES = {d["name"]: d for d in json.load(open(os.path.join(HERE, "designs_C.json")))}
P = ["| set, clock, read end | bit | rest density at the ends | plan's read without the swing (exact read times the last column) over the density of the last cell: size, angle (deg) | exact read over the density of the last cell | (K + nu^ s/h_s)/(K + nu^ s) |", "|---|---|---|---|---|---|"]
for n in ("MC1", "MC2"):
    d = DES[n]; st = D.SETS[n]; c = D.load(D.OUT, "choice_%s.json" % n)["clock"]; A = S[D.key(D.rows_of(st, "tune", 0, c)[1])]
    for j in (0, 1):
        for b in (0, 1):
            lev = {g: v[b] for g, v in d["bit"].items()}; g = M.mirror(480, tuple(d["lengths"])); KW.widen(g, [lev]); hs, K = g.rest(lev); h, k = float(hs[-1]), float(K[-1]); w = R.b == b; q = (k + NU / h) / (k + NU)
            z, y, cell = (A[x][j][1:][w].mean() for x in ("Z", "Z_plan_y", "Z_cell")); f = lambda v: "%.4f, %+.2f" % (abs(v), np.degrees(np.angle(v)))
            # plan's read = [y (K + nu/h) + (nu/h) swing]/(K + nu); the swing is known from the exact read and the read as written
            bare = y * q; P.append("| %s, %.3f, %.3f | %d | %.2f | %s | %s | %s |" % (n, c, M.RT[j], b, h, f(bare / cell), f(y / cell), f(q)))
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "t_direction.md"), "w", encoding="utf-8").write(t + "\n")
