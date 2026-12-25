# -*- coding: utf-8 -*-
"""Extra to test T9: the held states of every set at its nominal clock on the usual grid and on twice and three times the cells (time step in proportion).  No noise.  Written 24 December 2026.  Only through with_gpu.py.  writes grid3.json"""
import json
import os
import time

import numpy as np

import card3
import cell3 as M
import rows3 as R

out = []
for n in ("M220-M-85", "MC2-M-85", "M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40", "MC2-G-40"):
    s = R.BY[n]; clk = s.nominal; e = dict(set=n, clock=clk, grids=[])
    for f in (1, 2, 3):
        c = s.arm.cell(f)
        if c.NN > 740:
            continue
        r = card3.run(M.Job(c, [dict(s.arm.row(clk, None, kappa=0.45, tau=s.tau), lv0=s.arm.lv[b], lv1={}, bits=[0] * 3) for b in (0, 1)], s.law, nslots=3, npp=400 * f, dec=2 * f)); z = r["Z"][:, 1, 2]
        e["grids"].append(dict(cells=c.N, wave=float(abs(z[1] - z[0])), sizes=[float(abs(x)) for x in z], angle_deg=float(np.degrees(np.angle(z[1] / z[0]))), umax=float(r["umax"].max()), hmin=float(r["hmin"].min()), seconds=r["seconds"]))
    out.append(e); print("%s at %.3f: " % (n, clk) + "; ".join("%d cells: wave %.5f, speed %.4f, density %.4f" % (g["cells"], g["wave"], g["umax"], g["hmin"]) for g in e["grids"]), flush=True)
json.dump(dict(what="held states, third slot, read end 42.864", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=out), open(os.path.join(M.HERE, "grid3.json"), "w"), indent=1)
