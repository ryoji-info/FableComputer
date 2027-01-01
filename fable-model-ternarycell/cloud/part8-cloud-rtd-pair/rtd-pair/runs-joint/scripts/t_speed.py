import os; import sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, math
import joint as J
for B in (2, 16, 64):
    P = [dict(m=2.0, V=0.94, pump=0.25, theta=0.0, ton=5.0, edge=3.0)]
    tr = J.run(B, 0.85, [dict(lam=np.arange(B) % 2, clock=0.26, strip=(0, 1.0))], P, 0.5, noise=np.ones(B))
    print(B, "rows: %.2f ms per row and step" % (tr["seconds"] / B / 100 * 1e3), flush=True)
