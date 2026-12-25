import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import drive4 as D, ladder as R, read4 as Q
S = D.stored()
print("| set | read end | range of the single-arm projections, bit 0; bit 1 | a1_min - a0_max | sizes of the mean outputs |\n|---|---|---|---|---|")
for n in ("G7-85", "G7-40", "HS-85", "HS-40"):
    X = Q.Data(D.groups_of(S, n, "tune", 0, D.SETS[n]["nominal"], 8)); T = D.tuned(S, n, D.SETS[n]["nominal"])[2]
    for e, end in enumerate(R.ENDS):
        a = T[end]["single_arm"]; y, b = X.Y[:, :, e][..., 1:], X.B[..., 1:]
        print("| %s | %.3f | %.4f; %.4f | %.4f | %.4f, %.4f |" % (n, end, a["a0_max"] - a["a0_min"], a["a1_max"] - a["a1_min"], a["a1_min"] - a["a0_max"], abs(y[b == 0].mean()), abs(y[b == 1].mean())))
