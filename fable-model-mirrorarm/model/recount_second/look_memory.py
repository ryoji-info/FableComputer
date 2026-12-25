# -*- coding: utf-8 -*-
"""Extra to step 2, after step 3: why are the margins of M50 (0.039 / 0.038 / 0.032) smaller than half its wave for unequal bits (0.0555)?  From the noise-free rows alone: the arm's output in slots with the same
bit, split by the bit of the slot before.  Also the smallest density of every batch, as stored.  Prints look_memory.log."""
import collections, os
import numpy as np
import rowsio as IO
import reader as RD
ROWS = IO.load_all(); BITS = dict(A=RD.A, B=RD.B); SET = dict(QB0=(0.12, 42.864), QB150=(0.40, 42.864), QV150=(0.40, 38.864), M50=(0.10, 46.864), M220=(0.14, 38.864), MC1=(0.14, 38.864), MC2=(0.13, 42.864), QB0p=(0.12, 38.864), QB150p=(0.40, 38.864), QV150p=(0.40, 42.864))
print("set      clock  read end   |mean bit 1 - mean bit 0|   |after 1 - after 0| in bit 0, in bit 1   share of the wave")
for s, (c, e) in SET.items():
    for ee in IO.ENDS[:3]:
        q = IO.ENDS.index(ee); g = collections.defaultdict(list)
        for r in ROWS:
            if r["set"] == s and r["scale"] == 0 and r["clock"] == c:
                z = IO.arm_output(r)[:, q]; b = BITS[r["arm"]]
                for k in range(1, 17):
                    g[(b[k], b[k - 1])].append(z[k])
        m = {k: np.mean(v) for k, v in g.items()}; b0 = np.mean(g[(0, 0)] + g[(0, 1)]); b1 = np.mean(g[(1, 0)] + g[(1, 1)]); d0, d1 = abs(m[(0, 1)] - m[(0, 0)]), abs(m[(1, 1)] - m[(1, 0)]); w = abs(b1 - b0)
        print("%-7s %.3f  %.3f %s   %.4f                      %.4f, %.4f                          %.0f %%, %.0f %%" % (s, c, ee, "*" if ee == e else " ", w, d0, d1, 100 * d0 / w, 100 * d1 / w))
print("smallest density as stored in the rows, by set, noise scale and clock (rows that did not fail)")
low = [k for k in ROWS[0] if "low" in k or "dens" in k or "smallest" in k]; print("fields:", low, "| all fields:", sorted(ROWS[0]))
if low:
    m = collections.defaultdict(list)
    for r in ROWS:
        if not r["failed"]:
            m[(r["set"], r["what"], r["scale"], r["clock"])].append(r[low[0]] if not isinstance(r[low[0]], list) else np.nanmin(np.array(r[low[0]], float)))
    for k in sorted(m, key=str):
        print("   %-32s %.3f" % (k, min(m[k])))
