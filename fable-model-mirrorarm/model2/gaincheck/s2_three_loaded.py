import os; import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s2_halfload import *
cells = {k: json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2_verify_grids_%s.json") % k))["cell"] for k in ("B80", "D5", "F84")}
ss = (0.0, 0.9, 1.0, 1.1, 1.3)
r = evaluate_load([scaled(c, s) for c in cells.values() for s in ss], N=84, ty=np.float64, ramp=12.0, nset=24)
for i, k in enumerate(cells):
    print("%s with the next gate of its own size attached, 84 cells: " % k + "  ".join("x%g %+.3f (u %.3f%s)" % (s, r["rate"][i * 5 + j], r["speed"][i * 5 + j], ", LOST" if r["dead"][i * 5 + j] else "") for j, s in enumerate(ss)))
json.dump({k: [None if v != v else float(v) for v in np.asarray(r[k], float)] for k in r}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2_three_loaded.json"), "w"))