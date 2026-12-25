# -*- coding: utf-8 -*-
"""Four stored rows with noise of the final arm (A85-G-85, test pair 0 at noise scales 1 and 2, 17 slots) once more on the processor with sim3.py, against rows\\test_A85-G-85_c0.185.json.  Written 24 December 2026.  writes row_check.json"""
import json
import os

import numpy as np

import cell3 as M
import rows3 as R
import sim3

f = "test_A85-G-85_c0.185.json"; d = R.load(R.ROWS, f); s = R.BY["A85-G-85"]; tags = ["A85-G-85_c0.185_%s_n%d_0" % (a, n) for n in (1, 2) for a in "AB"]; k = [[r["tag"] for r in d["job"]["rows"]].index(t) for t in tags]
r = sim3.run(M.Job(s.arm.cell(), [d["job"]["rows"][i] for i in k], s.law)); out = []
for n, i in enumerate(k):
    e = dict(tag=tags[n], seed=d["job"]["rows"][i]["seed"], speed=[float(r["umax"][n]), d["umax"][i]], density=[float(r["hmin"][n]), d["hmin"][i]])
    for a in ("Z", "Y", "Z1"):
        z = np.array(d[a + "_re"][i]) + 1j * np.array(d[a + "_im"][i]); e["largest_difference_" + a] = float(np.abs(r[a][n] - z).max())
    out.append(e); print(json.dumps(e), flush=True)
json.dump(dict(rows=out, seconds=r["seconds"]), open(os.path.join(M.HERE, "row_check.json"), "w"), indent=1); print("%.0f s" % r["seconds"])
