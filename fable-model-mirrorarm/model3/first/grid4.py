# -*- coding: utf-8 -*-
"""Addition to TC5: the strip arm A85S at its working clocks on 214, 428 and 642 cells.  Held bits, no noise, third slot, read end 42.864; time step in step with the cells.  No set uses it, nothing is chosen from it.  Written 24 December 2026.
usage: grid4.py   (only through common\\with_gpu.py)     writes grid4.json"""
import json
import time

import numpy as np

import cell4 as M
from arms4 import ARM, FR, STRIP
from tests4 import cx, held, save

if __name__ == "__main__":
    S = ARM["A85S"]; out = []; t0 = time.time(); case = [(fr, c) for fr in FR for c in STRIP[fr]["clocks"]]
    for k in (1, 2, 3):
        r = held(S, [S.row(c, lam=float(b), fr=fr) for fr, c in case for b in (0, 1)], k)
        for i, (fr, c) in enumerate(case):
            s, w = r["S"][2 * i:2 * i + 2, 1, 2], r["Z"][2 * i:2 * i + 2, 1, 2]; out.append(dict(friction_ps=FR[fr]["ps"], clock=c, cells=214 * k, P0=cx(s[0]), P1=cx(s[1]), wave_strip=float(abs(s[1] - s[0])), wave_wall=float(abs(w[1] - w[0])), umax=float(r["umax"][2 * i:2 * i + 2].max()), hmin=float(r["hmin"][2 * i:2 * i + 2].min())))
        print("%d cells: %.1f s on the card" % (214 * k, r["seconds"]), flush=True)
    for fr, c in case:
        a = [x for x in out if x["friction_ps"] == FR[fr]["ps"] and x["clock"] == c]; p = [np.array([complex(*x["P0"]), complex(*x["P1"])]) for x in a]; f = p[2] + (p[2] - p[1]) * (1 / 9) / (1 / 4 - 1 / 9); fine = float(abs(f[1] - f[0]))          # the last two grids carried on with the square of the cell
        for x in a:
            x["wave_carried_on_to_fine_cells"] = fine; x["over_fine_cells"] = x["wave_strip"] / fine
        print("%s ps clock %.3f: wave between the bits %s; carried on to fine cells %.4f; 214 cells %+.2f %%; largest speed %s; lowest density %s" % (fr, c, ", ".join("%.4f" % x["wave_strip"] for x in a), fine, 100 * (a[0]["wave_strip"] / fine - 1), ", ".join("%.4f" % x["umax"] for x in a), ", ".join("%.4f" % x["hmin"] for x in a)), flush=True)
    save("grid4", dict(rows=out)); print("%.0f s" % (time.time() - t0))
