# -*- coding: utf-8 -*-
"""Start of the second sitting: does this sitting get the first sitting's numbers?  Written 27 December 2026.
Three stored rows with noise and one without (drawn with another seed than rows_again.py) are run again in one batch; the hashes of the engine's files are compared with those that every row file holds; the hash of table8.json with the one in the notes.
usage: sitting2_check.py       writes sitting2_check.json"""
import json
import os
import time

import numpy as np

import rows8 as W
from rows8 import A, HERE, fast8, now
from rows_again import engine

t0 = time.time(); rng = np.random.default_rng(20261227); pick = []
for s, w in (("R-SG-85", "test_n1"), ("R-OO-40", "test_n2"), ("R-SG-40", "test_n1"), ("R-OO-85", "tune_nf")):
    f = W.files(s, w); f = f[int(rng.integers(len(f)))]; rows = W.load(f)["rows"]; pick.append(dict(rows[int(rng.integers(len(rows)))], _file=os.path.relpath(f, W.ROWS)))
r = fast8.run(A.job([engine(x) for x in pick]), start="zero", every=True); out = []
for n, x in enumerate(pick):
    out.append(dict(file=x["_file"], group=x["group"], cell=x["cell"], kind=x["kind"], noise_scale=x["noise_scale"], seed=x["seed"], largest_difference_of_y=float(np.abs(r["S"][n] - x["y"]).max()), speed=float(abs(r["umax"][n] - x["umax"])), density=float(abs(r["hmin"][n] - x["hmin"])))); print(json.dumps(out[-1]), flush=True)
mine = {p: W.sha(os.path.join(HERE, p))[:16] for p in ("fast8.py", "cell8.py", "arms8.py")}; other, n = [], 0
for s in sorted(os.listdir(W.ROWS)):
    for f in sorted(os.listdir(os.path.join(W.ROWS, s))):
        n += 1; h = W.jload(W.ROWS, s, f)["engine"]["sha256"]
        if h != mine:
            other.append(s + "\\" + f)
table = W.sha(os.path.join(HERE, "table8.json")); m = max(x["largest_difference_of_y"] for x in out)
d = dict(what=__doc__.split("\n")[0], passed=bool(m < 2e-12 and not other and table.startswith("161a56d34a6dad0d")), largest_difference_of_y=m, rows=out, engine_files=mine, row_files=n, row_files_made_with_other_programs=other, table8_sha256=table, engine=W.ENGINE, time=now(), seconds=time.time() - t0)
W.dump(d, os.path.join(HERE, "sitting2_check.json"), indent=1); print("largest difference of an output %.1e; %d row files, made with other engine files: %s; table8.json %s; passed %s; %.0f s" % (m, n, other[:3], table[:16], d["passed"], d["seconds"]))
