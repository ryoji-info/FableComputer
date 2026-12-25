# -*- coding: utf-8 -*-
"""Example for HANDOVER3.md: arm rows with any levels, widths, noise and seeds, run and read together.  Written 24 December 2026.  No row of this file belongs to a set.
usage: example4.py cpu | example4.py card (only through with_gpu.py)
Two arms with the widths of w = 0.7 (W_A = 1.2088 W0, W_B = 0.7912 W0), 4 slots, levels between the bits, two groups: group 0 without noise, group 1 the same levels at noise scale 1."""
import sys

import numpy as np

import cell4 as M
import ladder4 as L
from arms4 import ARM, READS

arm = ARM["A85"]                                                      # or ARM["A85S"] (strip read)
width = [1.2088, 0.7912]; lam = [[0.0, 0.8, 0.25, 1.0], [0.5, 0.1, 1.0, 0.3]]          # lam[arm][slot], each between 0 and 1
rows = [arm.row(0.185, lam=lam[a], fr="0.85", width=width[a], noise=nz, seed=5980000000 + 100 * g + a) for g, nz in enumerate((0.0, 1.0)) for a in range(2)]          # group by group, arm by arm

if __name__ == "__main__":
    if sys.argv[1] == "cpu":
        from sim4 import run
    else:
        from card4 import run
    job = M.Job(arm.cell(), rows, "G", nslots=4)                      # all rows of a job share the arm's geometry, the law, the number of slots; friction, clock, width, levels, noise, seed belong to the row
    r = run(job); assert not r["dead"].any()
    y = r[arm.out][:, :3]                                             # [row][read end 38.864, 42.864, 46.864][slot]; arm.out is "Z" for A85, "S" for A85S
    e = READS.index(42.864); Y = y[:, e].reshape(2, 2, 4)             # [group][arm][slot]
    Z = L.total(Y, width)                                             # Z = sum of w_i y_i, w_i = W_i / W0
    print("y at 42.864, group 0:", np.round(Y[0], 5).tolist()); print("Z without noise:", np.round(Z[0], 5).tolist()); print("Z with noise less Z without:", np.round(Z[1] - Z[0], 5).tolist()); print("largest speed %s, lowest density %s, %.1f s" % (np.round(r["umax"], 4), np.round(r["hmin"], 4), r["seconds"]))
