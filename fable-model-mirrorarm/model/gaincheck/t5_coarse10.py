import os; import json, time, warnings
warnings.filterwarnings("ignore")
from tdg import *
U = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_c2_U.json")))["best"]["row"]
rows = [dict(U, kw=kw, dr=[(d[0], d[1], d[2] * f, d[3], "cw") for d in U["dr"]]) for kw in (10, 5) for f in (0.8, 0.9, 1.0)]
print("converged: 10 nm -0.067 +0.022 +0.146; 5 nm -0.138 -0.063 +0.095")
for ne, p, gr in (((4, 3, 1), 3, 0.0), ((4, 4, 1), 3, 0.8), ((5, 4, 1), 4, 0.8), ((5, 4, 2), 4, 0.8), ((5, 5, 2), 4, 0.9)):
    t = time.time()
    r, d = floquet(rows, nset=12, nkry=5, ne=ne, p=p, grade=gr)
    print(ne, p, gr, "npp", d.npp, "%.0f s" % (time.time() - t), " ".join("%+.3f (%.3f)" % (v["rate"], v["speed"]) for v in r), flush=True)
