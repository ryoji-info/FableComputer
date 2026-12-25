# -*- coding: utf-8 -*-
"""diagnosis: which rows of p3_contact.py fail, when, and whether a smaller time step helps"""
import os; import sys, warnings, numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_contact as pc
rows = [dict(J=b, end=e, t=t, dmu=0.0 if e == "ideal" else (0.785 * (2 - t) / t) * b - 0.058 * b * b) for e, t in (("ideal", 1.0), ("metal", 1.0), ("metal", 0.55)) for b in (0.0, 0.15, 0.30, 0.45)]
for cfl in (0.45, 0.25):
    a = pc.Cell(rows)
    a.dt *= cfl / 0.45
    bad = {}
    lo = {}
    while a.t < 6.0:
        a.step()
        ok = np.isfinite(a.w).all(axis=(1, 2))
        for i in np.where(~ok)[0]:
            if i not in bad:
                bad[i] = round(a.t, 2)
                a.w[i] = 0.5; a.b[i] = 0.0; a.J[i] = 0.0; a.dmu[i] = 0.0
        m = a.w.min(axis=(1, 2))
        for i in range(len(rows)):
            lo[i] = min(lo.get(i, 9), m[i])
    print("cfl", cfl, "failed rows:", {"%s t%.2f J%.2f" % (rows[i]["end"], rows[i]["t"], rows[i]["J"]): v for i, v in bad.items()})
    print("   smallest contour value per row:", ["%.3f" % lo[i] for i in range(len(rows))], flush=True)
