# -*- coding: utf-8 -*-
"""rerun3_held.py - held rows of the frozen tables and of the measured zeros run again on the processor with the driver's module and inputs typed from the plan
(rerun3.py: plan_row, cell). Three slots at one level, no noise, output of the third slot at the three read ends."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rerun3 as Q  # noqa: E402

FIRST = Q.FIRST
J = lambda f: json.load(open(os.path.join(FIRST, f), encoding="utf-8"))["rows"]
out = []
for arm, f in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json")):
    want = []
    for r in J(f):                                                              # nine of the 41 levels of every table
        if round(r["lam"] / 0.025) in (0, 1, 7, 13, 20, 22, 29, 34, 40):
            want.append((r["friction_ps"], r["W_over_W0"], r["lam"], [complex(*z) for z in r["y"]], "table"))
    for r in J("c2_held_x.json"):                                               # the zeros: x = 0 of the corrected and of the uncorrected cases
        if r["arm"] == arm and r["x"] in (None, 0.0):
            want.append((r["friction_ps"], r["W_over_W0"], r["lam"], [None, complex(*r["y"]), None], "zero"))
    t0 = time.time()
    rows = [Q.plan_row(arm, fr, Q.CLOCK[arm, fr], W, 0, 0, [lam] * 3) for fr, W, lam, _, _ in want]
    job = Q.M.Job(Q.cell(arm), rows, "G", npp=400, nslots=3, dec=2, sigma=15.0, carry=True)
    n0 = int(149.0 / job.dt) // 16 * 16                                         # at rest before slot 0 (no noise): start shortly before it
    r = Q.sim4.run(job, nsteps=int(np.ceil((150.0 + 2 * 58.58 + 47.5) / job.dt)) - n0, n0=n0)
    Y = r["S"] if arm == "A85S" else r["Z"]
    for kind in ("table", "zero"):
        d = [abs(Y[i, e, 2] - y[e]) for i, (_, _, _, y, k) in enumerate(want) if k == kind for e in range(3) if y[e] is not None]
        out.append(dict(arm=arm, kind=kind, rows=sum(k == kind for *_, k in want), largest=float(max(d))))
        print("%-4s %-5s %3d held rows, widths %s, both friction times: largest difference of an output %.2e; %.0f s; %s" % (arm, kind, out[-1]["rows"], sorted({w[1] for w in want}), max(d), time.time() - t0, time.strftime("%H:%M:%S")), flush=True)
json.dump(out, open(os.path.join(HERE, "rerun3_held.json"), "w"), indent=1)
