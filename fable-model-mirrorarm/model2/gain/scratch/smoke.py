import os; import sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gwired2 import *
t0 = time.time()
c = json.load(open(os.path.join(HERE, "cells_final.json"), encoding="utf-8"))["loaded"]
r = dict(row_of(c, 1.0, "cw", 0.85), X=X_of(c["stack"][1], c["len"][2]), Rc=57.2)
a = N.Half([r, r], n=24, law="G", ramp=4.0)
b = Row2([r], n=24, coupled=False, ramp=4.0, npp=a.npp)
a.y = [v.copy() for v in b.y]
a.par0 = b.par0
a.period(rec=False, scale_back=False), b.period(rec=False, scale_back=False)
print([float(np.abs(x - y).max()) for x, y in zip(a.y, b.y)], a.npp, "%.1f s" % (time.time() - t0))
k = Row2([rows_of(c, s, z, th) for s in (0.0, 1.0) for z in (1.0, 0.5) for th in (0.0, 90.0)], n=24, ramp=4.0, prec="f4", dt_factor=1.5)
print(k.npp, k.covered[::2], k.X[::2])
for r in krylov(k, 5, 5):
    print({q: (round(v, 4) if isinstance(v, float) else v) for q, v in r.items()})
print("%.1f s" % (time.time() - t0))
