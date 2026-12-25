# what the strip costs against the wall read: the tuning rows of HS-85 and HS-40 read once more with y_wall (plan 2, 1.5) in place of the strip read; same rows, same rules.  Reported beside the sets, used for nothing.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import drive4 as D, ladder as R, read4 as Q
S = D.stored(); print("| set | clock | smallest margin, strip; wall; strip over wall | spread, strip; wall | F, strip; wall |\n|---|---|---|---|---|")
for name in ("HS-85", "HS-40"):
    for c in D.SETS[name]["clocks"]:
        g0, g1 = D.groups_of(S, name, "tune", 0, c, 8), D.groups_of(S, name, "tune", 1, c, 8)
        if g0 is None or g1 is None:
            continue
        w = lambda g: [[dict(r, y=r["y_wall"]) for r in G] for G in g]; a, b = (Q.tune(Q.Data(x), Q.Data(y), np.arange(8))[R.MAIN] for x, y in ((g0, g1), (w(g0), w(g1))))
        print("| %s | %.3f | %.4f; %.4f; %.4f | %.5f; %.5f | %.2f; %.2f |" % (name, c, min(a["margins"]), min(b["margins"]), min(a["margins"]) / min(b["margins"]), a["spread"], b["spread"], a["F_min"], b["F_min"]))
