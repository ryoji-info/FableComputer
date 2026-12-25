# -*- coding: utf-8 -*-
"""T6, read: rows of 17 slots with thermal noise at 200 and 1000 ohm um.  numpy only.  A row passes if it is finite to the end and its wave does not grow from slot to slot:
the slots that carry the same bit after the same bit must not drift away (first half of the row against the second)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(os.path.join(HERE, "raw", "t6.json"), encoding="utf-8"))
BITS = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
print("%d rows, %d steps each, m %d (needed %d), %s, %.3f ms per step" % (len(d["rows"]), d["nsteps"], d["m"], d["m_need"], d["engine"], d["ms_per_step"]))
print("| design | contact (ohm um) | clock | arm | blown up | largest fluid speed (at x = 0) | mean size bit 0, slots 1-8 / 9-16 | mean size bit 1, slots 1-8 / 9-16 | scatter of the slots of one bit |\n|---|---|---|---|---|---|---|---|---|")
bad = 0
for r in d["rows"]:
    z = np.array(r["Z"])[:, 1]; z = z[:, 0] + 1j * z[:, 1]; b = np.array(BITS[r["arm"]]); k = np.arange(17); m = lambda x, h: abs(z[(b == x) & (k >= 1) & ((k <= 8) if h == 0 else (k > 8))].mean())
    sc = max(np.sqrt(np.mean(np.abs(z[(b == x) & (k >= 1)] - z[(b == x) & (k >= 1)].mean()) ** 2)) for x in (0, 1)); bad += r["bad"] or not np.isfinite(z).all()
    print("| %s | %g | %.3f | %s | %s | %.4f (%.4f) | %.4f / %.4f | %.4f / %.4f | %.4f |" % (r["design"], r["contact"], r["clock"], r["arm"], "yes" if r["bad"] else "no", r["umax"], r["umax_x0"], m(0, 0), m(0, 1), m(1, 0), m(1, 1), sc))
print("blown up: %d of %d" % (bad, len(d["rows"])))
