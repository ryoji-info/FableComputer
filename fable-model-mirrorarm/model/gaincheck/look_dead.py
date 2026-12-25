# -*- coding: utf-8 -*-
"""When and where does the row 'final design, bit 0' die?"""
import sys
import warnings
warnings.filterwarnings("ignore")
from tdg import *
SET = 20.0
off = -(150.0 - SET)
env = {"slots": lambda t: window((t - SET) % SLOT) if t >= SET else 0.0}
ph = math.degrees(W0 * (150.0 - SET)) % 360
for src in ("density", "both"):
    rows = [dict(geom="quarter", stack=(5, 5, 5), len=MAIN, lev={"S1": -0.20}, form="P", dr=[("T", 1, 0.060, ph, "slots")], src=src, J=0.05975)]
    for ne, p, cfl in (((4, 3, 4), 4, 1.0), ((4, 3, 4), 4, 0.4)):
        d = DG(rows, ne=ne, p=p, cfl=cfl, envs=env)
        last = []
        while d.t < SET + 3 * SLOT:
            u = np.abs(d.q / d.h)
            i = np.unravel_index(np.nanargmax(u), u.shape)
            last.append((d.t - SET, u[i], d.x[i] * LU, d.h.min(), d.x[np.unravel_index(d.h.argmin(), u.shape)] * LU, d.q[0, 0, 0]))
            if not np.isfinite(d.h).all() or d.h.min() < 0.02:
                break
            d.step1()
        print(src, ne, p, cfl, "npp", d.npp, "ended at", round(d.t - SET, 3), "of", 3 * SLOT)
        for k in (-400, -200, -100, -50, -20, -10, -5, -3, -2, -1):
            if len(last) > -k:
                print("   t %.3f max|u| %.3f at %.1f nm, lowest h %.3f at %.1f nm, q(0) %.3f" % last[k])
        print("   largest |u| until 1 time unit before the end: %.4f" % max(v[1] for v in last if v[0] < last[-1][0] - 1), flush=True)
