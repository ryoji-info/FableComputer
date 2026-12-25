# -*- coding: utf-8 -*-
"""Stored rows of part 2 once more on the processor (sim4.py), built only from what the row file says, without the loop.  Written 24 December 2026.
usage: c2_row_check.py <name of the output> <file without .json>:<tag> ...      writes c2_row_check_<name>.json      (after the pattern of part 1's row_check4.py)"""
import json
import os
import sys
import time

import numpy as np

import cell4 as M
import sim4

HERE = M.HERE; ROWS = os.path.join(HERE, "c2_rows"); out = []; jobs = {}; cache = {}
for a in sys.argv[2:]:
    f, tag = a.split(":"); d = cache.get(f) or cache.setdefault(f, json.load(open(os.path.join(ROWS, f + ".json"), encoding="utf-8"))); k = [r["tag"] for r in d["rows"]].index(tag); h = d["job"]
    jobs.setdefault((h["strip_nm"], h["slots"]), (h, []))[1].append((f, tag, d["rows"][k], np.array(d["y_re"][k], float) + 1j * np.array(d["y_im"][k], float), d["umax"][k], d["hmin"][k]))
for (strip, ns), (h, pick) in jobs.items():
    cell = M.Cell("mirror", h["lengths_nm"], h["stack_nm"], N=h["cells"], edge=h["k_edge_nm"], strip=h["strip_nm"], slit=h["slit_nm"]); rows = [dict({k: r[k] for k in ("form", "fast", "lv0", "lv1", "gc", "lc", "kappa", "tau", "W", "seed")}, lam=r["levels"], noise=r["noise_scale"]) for _, _, r, *_ in pick]
    r = sim4.run(M.Job(cell, rows, h["law"], nslots=ns))
    for n, (f, tag, x, y, u, hm) in enumerate(pick):
        e = dict(file=f, row=tag, slots=ns, W_over_W0=x["W_over_W0"], noise_scale=x["noise_scale"], largest_difference_of_y=float(np.abs(r["S" if strip else "Z"][n, :3] - y).max()), speed=[float(r["umax"][n]), u], density=[float(r["hmin"][n]), hm]); out.append(e); print(json.dumps(e), flush=True)
    print("%d rows of %d slots: %.0f s" % (len(pick), ns, r["seconds"]), flush=True)
json.dump(dict(rows=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "c2_row_check_%s.json" % sys.argv[1]), "w", encoding="utf-8"), indent=1); print("largest difference of an output %.1e; largest speed and lowest density differ by at most %.1e" % (max(e["largest_difference_of_y"] for e in out), max(max(abs(e["speed"][0] - e["speed"][1]), abs(e["density"][0] - e["density"][1])) for e in out)))
