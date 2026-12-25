# -*- coding: utf-8 -*-
"""Stored rows of the sets once more on the processor (sim4.py), all 17 slots, built again from what the row file says.  Written 24 December 2026.
usage: row_check4.py <file of rows\\>:<tag> ...    default: one row with noise of every set that is there, and one twin.   writes row_check4.json"""
import json
import os
import sys

import numpy as np

import cell4 as M
import sim4

HERE = M.HERE; ROWS = os.path.join(HERE, "rows")
todo = [x.split(":") for x in sys.argv[1:]] or [("random1_G3-85.json", "G3-85_c0.185_random_n1_g17_b"), ("mode1_2_G3-40.json", "G3-40_c0.255_mode1_n2_g5_p"), ("random2_G7-85.json", "G7-85_c0.185_random_n2_g40_a6"), ("random1_G7-40.json", "G7-40_c0.255_random_n1_g63_a7"),
                                                ("random1_HS-85.json", "HS-85_c0.260_random_n1_g9_a"), ("random2_HS-40.json", "HS-40_c0.375_random_n2_g33_b"), ("random1_HS-85.json", "HS-85_c0.260_random_twin1_g9_a")]
todo = [t for t in todo if os.path.exists(os.path.join(ROWS, t[0]))]; out = []
for strip in (0.0, 60.0):                                             # rows of one kind of cell share a job
    pick = []
    for f, tag in todo:
        d = json.load(open(os.path.join(ROWS, f), encoding="utf-8"))
        if d["job"]["strip_nm"] == strip:
            k = [r["tag"] for r in d["rows"]].index(tag); pick.append((f, tag, d["rows"][k], np.array(d["y_re"][k]) + 1j * np.array(d["y_im"][k]), d["umax"][k], d["hmin"][k], d["job"]))
    if not pick:
        continue
    h = pick[0][6]; cell = M.Cell("mirror", h["lengths_nm"], h["stack_nm"], N=h["cells"], edge=h["k_edge_nm"], strip=h["strip_nm"], slit=h["slit_nm"])
    rows = [dict({k: r[k] for k in ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W", "seed")}, lam=r["levels"], noise=r["noise_scale"]) for _, _, r, *_ in pick]; r = sim4.run(M.Job(cell, rows, "G", nslots=17))
    for n, (f, tag, _, y, u, hm, _) in enumerate(pick):
        e = dict(file=f, row=tag, largest_difference_of_y=float(np.abs(r["S" if strip else "Z"][n, :3] - y).max()), speed=[float(r["umax"][n]), u], density=[float(r["hmin"][n]), hm]); out.append(e); print(json.dumps(e), flush=True)
    print("%.0f s" % r["seconds"], flush=True)
json.dump(out, open(os.path.join(HERE, "row_check4.json"), "w"), indent=1); print("largest difference %.1e" % max(e["largest_difference_of_y"] for e in out))
