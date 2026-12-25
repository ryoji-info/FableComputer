# -*- coding: utf-8 -*-
"""Where does the difference between Part VI's y (one sample every 32 steps, last cell) and the read of part A come from?  Noise-free pairs of the tuning rows, slots 1 to 16, read end of the frozen
choice.  For each read: scatter of the phasors of slots with the same bit about their mean (no noise: a perfect read has none, apart from memory), and the distance of the means from plan_y."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
S = D.stored(); P = ["| set, clock | largest scatter among slots with the same bit: part A | Part VI's y, one sample every 32 steps | mean over 4 samples in 32 steps, last cell | distance of the mean phasors from part A without the swing (bit 0, bit 1): Part VI's y | last cell, 4 samples | first sitting's read |", "|---|---|---|---|---|---|---|"]
for n, st in D.SETS.items():
    for c in st["clocks"]:
        A, B = [S.get(D.key(r)) for r in D.rows_of(st, "tune", 0, c)]
        if A is None or B is None or (st["geometry"] == "quarter" and n.endswith("p")):
            continue
        j = D.point(S, st, c)["j"]; b = np.concatenate([D.BITS["A"][1:], D.BITS["B"][1:]]); z = {k: np.concatenate([A[k][j][1:], B[k][j][1:]]) for k in ("Z", "Z_part6", "Z_cell", "Z_plan_y", "Z_wave")}
        sc = {k: max(np.abs(v[b == q] - v[b == q].mean()).max() for q in (0, 1)) for k, v in z.items()}; di = {k: [abs(z[k][b == q].mean() - z["Z_plan_y"][b == q].mean()) for q in (0, 1)] for k in ("Z_part6", "Z_cell", "Z_wave")}
        P.append("| %s, %.3f | %.4f | %.4f | %.4f | %.4f, %.4f | %.4f, %.4f | %.4f, %.4f |" % (n, c, sc["Z"], sc["Z_part6"], sc["Z_cell"], *di["Z_part6"], *di["Z_cell"], *di["Z_wave"]))
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "t_part6read.md"), "w", encoding="utf-8").write(t + "\n")
