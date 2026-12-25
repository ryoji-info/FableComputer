# -*- coding: utf-8 -*-
"""Stage B, part B1: the rows of fine_P6N-G.json (198 cells, the same seeds and the same noise) with half the time step: 1600 steps per half period in place of 800.  Written 24 December 2026.  Only through common\\with_gpu.py.
fine_P6N-G.json lost one row (B_fn1_36, t = 1098.97, in the last slot).   writes b_rows\\finehalf_P6N-G.json and prints the count"""
import json
import os
import sys

import numpy as np

import b_rows as R1
import cell3 as M
import rows3 as R

if __name__ == "__main__":
    s = R1.BY["P6N-G"]; f = os.path.join(R1.ROWS, "finehalf_P6N-G.json")
    if not os.path.exists(f):
        import card3
        rows = [s.row("tune", a, 0.0, 0) for a in "AB"] + s.pairs("finet", 1.0, R1.NT) + s.pairs("fine", 1.0, R1.NTEST); job = M.Job(s.cell(2), rows, s.law, nslots=R1.NS, npp=1600, dec=8); R1.store(f, s, job, card3.run(job))
    out = {}
    for n in ("fine_P6N-G.json", "finehalf_P6N-G.json"):
        D = R1.results(n); b = R.one_clock(s, s.clock, D, ("nf", "ft1")); t = R1.tests(s, D, b, "fn1", n); out[n] = dict(tuning=b, test=t); x = D["P6N-G_c0.120_B_fn1_36"]
        print("%-22s wave %.4f, F tuning %s, F test %s, wrong %s of %d read, rows lost %d %s, speed with noise %.4f, lowest density %.4f; row B_fn1_36: lost %s at %s, speed %.4f, density %.4f" % (n, b["wave_unequal"], {k: round(v, 2) for k, v in b["F"].items()}, {k: round(v, 2) for k, v in t["F"].items()}, t["wrong"], t["slots_read"], t["rows_lost"], t["lost_rows"], t["speed_with_noise"], t["density_min_with_noise"], x["lost"], x["at"], x["u"], x["h"]))
    json.dump(out, open(os.path.join(R1.HERE, "b_finehalf.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)