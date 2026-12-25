# -*- coding: utf-8 -*-
"""Not in the plan: the stored reads of Q3 (w = 0.7, corrected) read again with other thresholds +-T2, T2 = the middle between the two neighbouring values of |y| of the grid on both sides of Part II's T = (a_A + a_B)/3.
5 x 5 grid at w = 0.7: 0.4183 and 0.5477, middle 0.4830 (T = 0.4615).  No symbol of a grid point changes, because no point lies between T and T2.   -> logs\\c2_other_threshold.md"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import c2_analogue as Q, c2_count as K

D = Q.stored(); C = Q.cases(); out = ["| set | friction (ps) | w | variant | noise scale | reads | T of the plan: wrong | T in the middle between the neighbouring points: value, wrong |", "|---|---|---|---|---|---|---|---|"]
for name in ("Q3-85", "Q3S-85", "Q3-40", "Q3S-40"):
    q = Q.kind_of(name)
    for ci, (w, sB) in enumerate(Q.CASE[q]):
        for v in Q.VARIANTS[q]:
            for sc in (0, 1, 2):
                d = K.analogue_rows(D, name, ci, v, sc)
                if d is None:
                    continue
                c = C[Q.arm_of(name), Q.friction_of(name), w, sB, v]; s, y = K.read_pair(d, c); k = d["counted"] & d["ok"]; T = c["T"]; a = np.unique(np.round(np.abs(y[k]), 9)); T2 = (a[a < T].max() + a[a > T].min()) / 2; n = lambda t: int((k & (((y > -T).astype(int) + (y > T)) != ((s > -t).astype(int) + (s > t)))).sum())
                out.append("| %s | %.2f | %.1f | %s | %d | %d | %d (T = %.4f) | %.4f: %d |" % (name, c["friction_ps"], w, v, sc, k.sum(), n(T), T, T2, n(T2)))
open(os.path.join(Q.HERE, "logs", "c2_other_threshold.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out))
