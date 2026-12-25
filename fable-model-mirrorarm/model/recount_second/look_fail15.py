# -*- coding: utf-8 -*-
"""One row that failed 7 records earlier in my run on the processor than on the card: QB0, test, twice the noise, pair 15, arm A.  What happens there?  Smallest density and largest speed of every record around it.
A second row beside it differs only by a change of 1e-13 in one level (a rounding of another size), to see if the time of the failure is stable against rounding."""
import json, os, sys
import numpy as np
import torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "second")); sys.path.insert(0, H)
import cell2b as B, rowsio as IO
M = B.M; R = [r for r in IO.load_all() if (r["set"], r["what"], r["scale"], r["pair"], r["arm"]) == ("QB0", "test", 2, 15, "A")][0]; print("stored: failed at %.4f, seed %d, smallest density %s, largest speed %s" % (R["failed_at"], R["seed"], R["density_min"], R["umax"]))
rows = [M.row({"Ss": [-0.2 + e, -0.2, -0.2]}, [("T", 1, 0.12)], "P", R=0.0, W=0.1715, seed=R["seed"], end="density") for e in (0.0, 1e-13, -1e-13, 1e-12)]
k = B.Cell2B(M.quarter(240), rows, "cpu", m=1751, nslot=3); o = k.run(160.6, M.log); t = o["t"]
for i in range(len(rows)):
    b = ~(o["low"][:, i] > 0) | ~np.isfinite(o["ar"][:, i]); print("row %d (level changed by %s): first record with a density at or below zero: %s" % (i, (0.0, 1e-13, -1e-13, 1e-12)[i], "%.4f" % t[np.argmax(b)] if b.any() else "none"))
print("   time       smallest density in the record (4 rows)                       largest speed (4 rows)")
for j in np.where((t > 159.0) & (t < 160.2))[0]:
    print("   %.4f  %s   %s" % (t[j], " ".join("%+.6f" % v for v in o["low"][j]), " ".join("%8.3f" % v for v in o["umax"][j])))
