# -*- coding: utf-8 -*-
"""rerun_nf_extra2.py - rerun_nf_extra.py repaired: that one ran three slots and compared all five read ends of slot 2, whose bit change at the end
is missing in a run of three slots (read end 54.864 only). Here four slots are run and slots 1 and 2 are compared, every read end apart.
The noise-free pairs of the extra batches (kappa 1; twice the cells; half the time step; both) run again with the driver's
module on the processor, set up from the plan (four slots, all five read ends), beside the stored pairs."""
import os
import time

import numpy as np

import reader2 as R
import rerun_nf as D

n = 4
for name, folder, fn, fN, npp, ch in (
        ("A85-G-85", "rows", "kap1_A85-G-85.json", 1, 400, dict(kappa=1.0)), ("A40-G-40", "rows", "kap1_A40-G-40.json", 1, 400, dict(kappa=1.0)),
        ("P6N-G", "b_rows", "half_P6N-G.json", 1, 800, {}), ("P6N-M", "b_rows", "fine_P6N-M.json", 2, 800, {}), ("P6N-G", "b_rows", "fine_P6N-G.json", 2, 800, {}),
        ("A85-G-85", "rows", "fine_A85-G-85.json", 2, 800, {}), ("P6D-M", "b_rows", "fine_P6D-M.json", 2, 800, {}), ("P6D-G", "b_rows", "fine_P6D-G.json", 2, 800, {}),
        ("P6N-G", "b_rows", "finehalf_P6N-G.json", 2, 1600, {})):
    t0 = time.time()
    s = D.SETS[name]
    base = D.M.Cell(s["kind"], s["lengths"], (5.0, 5.0, 5.0), None, 10.0)
    cell = base if fN == 1 else D.M.Cell(s["kind"], s["lengths"], (5.0, 5.0, 5.0), base.N * fN, 10.0)
    rows = [dict(s["row"], fast=s["fast"](s["nominal"]), bits=(R.A_BITS if a == "A" else R.B_BITS)[:n], **ch) for a in "AB"]
    job = D.M.Job(cell, rows, s["law"], npp=npp, nslots=n, dec=2 * npp // 400, carry=True)
    n0 = 0 if s["row"].get("J") else int(149.0 / job.dt) // 64 * 64
    r = D.sim3.run(job, nsteps=job.nsteps - n0, n0=n0)
    jb, st = R.load(os.path.join(D.FIRST, folder, fn))
    q = {x["desc"]["arm"]: x for x in st if x["desc"]["noise_scale"] == 0}
    a, b = r["Z"][:, :, 1:n - 1], np.array([q[k]["Z"][:, 1:n - 1] for k in "AB"])
    print("%-10s %-22s %3d cells, %4d steps: largest difference of a phasor at the five read ends, of its size: %s; %.0f s, %s"
          % (name, fn, cell.N, npp, " ".join("%.1e" % x for x in (np.abs(a - b) / np.abs(b)).max((0, 2))), time.time() - t0, time.strftime("%H:%M:%S")), flush=True)
