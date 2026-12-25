# -*- coding: utf-8 -*-
"""What a loop sees when a row is lost (for the hand-over; processor, no noise).  Written 24 December 2026.
Two arms A85, three slots: a normal one (clock 0.185) and one with a clock far too large (1.2), which must be lost.  The loop writes lambda = 1 into the slots 1 and 2 of both rows."""
import json
import os
import time

import numpy as np

import cell4 as M
import loop4
import sim4
from arms4 import ARM

a = ARM["A85"]; seen = []


def decide(k, y):
    seen.append([[float(x.real), float(x.imag)] if np.isfinite(x) else str(x) for x in y]); return [1.0, 1.0] if k < 2 else None


rows = lambda: [a.row(0.185, lam=[0.0, 0.5, 0.5]), a.row(1.2, lam=[0.0, 0.5, 0.5])]
with np.errstate(all="ignore"):
    r = loop4.run_loop(sim4.run, M.Job(a.cell(), rows(), "G", nslots=3), decide)
    one = sim4.run(M.Job(a.cell(), [a.row(0.185, lam=[0.0, 1.0, 1.0])], "G", nslots=3))
d = dict(dead=[bool(x) for x in r["dead"]], dead_t=[None if np.isnan(x) else float(x) for x in r["dead_t"]], read_ends_at_42_864=[150 + 58.58 * k + 42.864 for k in range(3)], what_decide_saw=seen,
         the_normal_row_against_the_same_row_run_alone=float(np.abs(r["Z"][0, :3] - one["Z"][0, :3]).max()), time=time.strftime("%Y-%m-%d %H:%M:%S"))
json.dump(d, open(os.path.join(M.HERE, "lost_row4.json"), "w", encoding="utf-8"), indent=1); print(json.dumps(d, indent=1))
