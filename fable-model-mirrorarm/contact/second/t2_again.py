# -*- coding: utf-8 -*-
"""T2 ran before the last change of contact_second.py (09:28, an option for the faster step).  Here its batch on 240 grid cells runs again with the final module: is every number the same?
usage, through common/with_gpu.py: python t2_again.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import runs
runs.t2("t2_240_again", "cuda")
a, b = (json.load(open(os.path.join(HERE, "raw", n + ".json"), encoding="utf-8")) for n in ("t2_240", "t2_240_again"))
Z = lambda x: np.array([r["Z"] for r in x["rows"]]); u = lambda x, k: np.array([r[k] for r in x["rows"]])
print("T2 on 240 grid cells again: %d rows, m %d and %d, %d and %d steps; largest difference of a phasor %.1e, of the largest fluid speed %.1e, at x = 0 %.1e" % (
    len(a["rows"]), a["m"], b["m"], a["nsteps"], b["nsteps"], np.abs(Z(a) - Z(b)).max(), np.abs(u(a, "umax") - u(b, "umax")).max(), np.nanmax(np.abs(u(a, "umax_x0") - u(b, "umax_x0")))))
