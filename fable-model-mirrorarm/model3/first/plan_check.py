# -*- coding: utf-8 -*-
"""Looks at the rows of every set before anything is run: numbers of rows, seeds, bits.  No run.  Written 24 December 2026."""
import numpy as np

import rows4 as R

allrows = []
for s in R.SETS:
    for w in ("tune", "random1", "random2") + (("mode1_1", "mode1_2", "mode2_1", "mode2_2") if s.n == 3 else ()):
        r = R.plan(w, s); allrows += r; b = np.array([x["bits_of_slot"] for x in r]); print(s.name, w, "rows", len(r), "with noise", sum(x["noise_scale"] > 0 for x in r), "share of ones in the counted slots %.3f" % b[:, 1:].mean(), r[0]["tag"], r[-1]["tag"])
sd = [x["seed"] for x in allrows if x["noise_scale"]]; tg = [x["tag"] for x in allrows]
print("rows in all", len(allrows), "; rows with noise", len(sd), "different seeds", len(set(sd)), "from", min(sd), "to", max(sd), "; tags different:", len(set(tg)) == len(tg))
assert len(set(sd)) == len(sd) and len(set(tg)) == len(tg)
s = R.BY["G3-85"]
for k in ("mode1", "mode2"):
    for g in (0, 1):
        print(k, "group", g, "(rows a, b, p; slot 0 first)"); print(R.bits_of(s, k, 1, g))
for s in R.SETS:
    b = np.array([R.bits_of(s, "tune", 1, g) for g in range(8)])[:, :, 1:]; print(s.name, "tuning: slots per level", np.bincount(b.sum(1).ravel(), minlength=s.n + 1).tolist())
    for sc in (1, 2):
        b = np.array([R.bits_of(s, "random", sc, g) for g in range(64)])[:, :, 1:]; print("   test rows, scale %d: slots per level" % sc, np.bincount(b.sum(1).ravel(), minlength=s.n + 1).tolist())
