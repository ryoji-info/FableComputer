# how well do the bit of a slot and the bits before it fix the noise-free output?  (round 2's stored noise-free pairs of A85)
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import ladder as R
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "model2", "second", "rows")
bits = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
for f, clk in (("tune_A85-G-85_01.json", 0.185), ("tune_A40-G-40_01.json", 0.255)):
    rows = [r for r in json.load(open(os.path.join(OLD, f)))["rows"] if r["clock"] == clk and r["scale"] == 0]; Y = np.array([[[complex(*r["Z"][k][e]) for k in range(17)] for e in range(3)] for r in rows]); B = np.array([bits[r["arm"]] for r in rows])
    for d in (0, 1, 2):
        x = R.Reference(Y[:, 1], B, np.arange(1, 17), d); print(f, clk, "depth", d, "classes", len(x.table), "largest distance from the mean of the class", x.scatter, "classes with one slot", x.single_class)
    b = B[:, 1:]; y = Y[:, 1, 1:]; print("  mean y0, y1", y[b == 0].mean(), y[b == 1].mean(), "scatter of bit 0, bit 1", np.abs(y[b == 0] - y[b == 0].mean()).max(), np.abs(y[b == 1] - y[b == 1].mean()).max())
