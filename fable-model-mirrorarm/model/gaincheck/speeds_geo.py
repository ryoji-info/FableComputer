# -*- coding: utf-8 -*-
"""Is the fluid speed below the ceiling everywhere and at every time?  One whole slot (58.58 units) from rest with a weak input at its best phase; every time step and every grid point.  Speeds at x = 0, at the steps of K, at the walls, anywhere; harmonics of the density at the wall in the last pumped period."""
import os; import json
import time
import warnings

from c1_slot import *

warnings.filterwarnings("ignore")
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_c2_W.json")))["best"]["row"]
B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runB.json")))["best"]["row"]
rows, names = [], []
for n, r, kw, s, v, ph in (("run B x 0.9", B, 10, 0.9, 0.01, -67.6), ("run B x 1.0", B, 10, 1.0, 0.01, -67.6), ("run B x 1.0", B, 10, 1.0, 0.03, -67.6), ("run B x 0.9", B, 20, 0.9, 0.01, -67.6), ("run B x 1.0", B, 20, 1.0, 0.01, -67.6), ("run B x 1.0", B, 20, 1.0, 0.03, -67.6), ("W x 0.8", W, 10, 0.8, 0.03, -88.8), ("W x 0.9", W, 10, 0.9, 0.01, -87.6), ("W x 0.9", W, 10, 0.9, 0.03, -87.6)):
    for q in ((ph,) if ph is not None else (0.0, 45.0, 90.0, 135.0)):
        rows.append(dict(r, kw=kw, dr=[(d[0], d[1], d[2] * s, d[3], "win") for d in r["dr"]] + ([("SoR", 1, v, q, "win"), ("SoL", 1, -v, q, "win")] if v else [])))
        names.append("%s, step %g nm, input %.2f%s" % (n, kw, v, " at %g deg" % q if v else ""))
t0 = time.time()
d = DG(rows, ne=(7, 10, 4), p=5, grade=("geo", 2, 16))
b0 = np.array([r["len"][0] / LU for r in rows])
b1 = np.array([(r["len"][0] + r["len"][1]) / LU for r in rows])
near = lambda a: np.abs(np.abs(d.x) - a[None, None]) < 15 / LU
masks = dict(middle=np.abs(d.x) < 5 / LU, inner_step=near(b0), outer_step=near(b1), wall=np.abs(d.x) > (np.abs(d.x).max((0, 1)) - 5 / LU)[None, None], all=np.ones_like(d.x, bool))
um = {k: np.zeros(d.B) for k in masks}
hm, when, where = np.full(d.B, 9.0), np.zeros(d.B), np.zeros(d.B)
acc = np.zeros((8, 2, d.B), complex)
n1, n2 = int(38.864 / d.dt), int(58.58 / d.dt)
for n in range(n2):
    u = np.abs(d.q / d.h)
    for k, m in masks.items():
        v = np.where(m, u, 0).max((0, 1))
        if k == "all":
            for b in np.nonzero(v > um[k])[0]:
                when[b], where[b] = d.t, d.x[:, :, b].ravel()[int(np.argmax(u[:, :, b]))] * LU
        um[k] = np.maximum(um[k], v)
    hm = np.minimum(hm, d.h.min((0, 1)))
    if n1 - d.npp <= n < n1:
        for k in range(8):
            e = np.exp(-1j * (k + 1) * d.w0 * d.t) * 2j / d.npp
            acc[k, 0] += 0.5 * (d.h[-1, -1] - d.h[0, 0]) * e
            acc[k, 1] += 0.5 * (d.h[-1, -1] + d.h[0, 0]) * e
    d.step1()
print("elements 7-10-4 degree 5, geometric, %d steps per period, %.0f s; largest speed over the whole slot, every step" % (d.npp, time.time() - t0))
for b, n in enumerate(names):
    print("  %-44s anywhere %.3f (x %d nm, t %.1f); x = 0 +-5 nm %.3f; inner step +-15 nm %.3f; outer step %.3f; walls (5 nm) %.3f; lowest density %.2f; density at the walls, odd 1, 3, 5, 7 THz: %s; even 2, 4, 6, 8 THz: %s" % (
        n, um["all"][b], where[b], when[b], um["middle"][b], um["inner_step"][b], um["outer_step"][b], um["wall"][b], hm[b], " ".join("%.4f" % abs(acc[k, 0, b]) for k in (0, 2, 4, 6)), " ".join("%.4f" % abs(acc[k, 1, b]) for k in (1, 3, 5, 7))), flush=True)
json.dump(dict(names=names, speeds={k: v.tolist() for k, v in um.items()}, when=when.tolist(), where=where.tolist(), hmin=hm.tolist(), odd=np.abs(acc[:, 0]).tolist(), even=np.abs(acc[:, 1]).tolist()), open("speeds_geo.json", "w"), indent=1)
