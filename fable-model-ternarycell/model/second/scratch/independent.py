# -*- coding: utf-8 -*-
"""Are the noises of the arms of a group independent?  d[arm][slot] = (y with noise - y without noise) exp(-i theta)/s of the tuning groups.  Compares the variance of sums over arms with the sum of the variances, per group and by kind of noise,
and lists the correlations between arms, between slots of an arm and between arms of the same tile.  independent.py <set>"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
import arms8 as A, drive8 as D, reader8 as R
name = sys.argv[1]; c = D.frozen(name); allr = []
for g in range(1, D.SETS[name]["tune"] + 1):
    f0, f1 = D.fname(name, "tune0", g), D.fname(name, "tune1", g)
    if not (os.path.exists(f0) and os.path.exists(f1)):
        continue
    a, b = R.Set([f0]), R.Set([f1]); x = (b.Y - a.Y)[0, :, :, 1:, A.MAIN].reshape(32, 16) * np.exp(-1j * c["theta"]) / c["step"]; noise = json.load(open(f1))["runs"][0].get("noise", "601 lanes (first form)")
    for part, d in (("along", x.real), ("across", x.imag)):
        s2 = (d ** 2).sum(0); t2 = d.sum(0) ** 2; u = d - d.mean(1, keepdims=True); r = np.corrcoef(d); iu = np.triu_indices(32, 1); same = (iu[0] // 16) == (iu[1] // 16); lag = [(d[:, k:] * d[:, :-k]).mean() / (d ** 2).mean() for k in (1, 2, 3)]
        print("%s group %d %-6s: one arm rms %.4f (over slots: %s); variance of the sum of 32 arms over the sum of the variances %.2f (chance 0.35); mean correlation of two arms %+.4f (chance %.4f), same tile %+.4f, other tile %+.4f; slot to slot %s; mean over arms and slots %+.5f; [%s]" % (name, g, part, np.sqrt((d ** 2).mean()), "%.4f to %.4f" % tuple(np.sort(np.sqrt((d ** 2).mean(0)))[[0, -1]]), t2.sum() / s2.sum(), (r[iu]).mean(), 1 / np.sqrt(16 * len(iu[0])), r[iu][same].mean(), r[iu][~same].mean(), ["%+.3f" % v for v in lag], d.mean(), noise))
        if part == "along":
            allr.append((t2, s2))
t2, s2 = np.concatenate([x[0] for x in allr]), np.concatenate([x[1] for x in allr]); print("all groups: variance ratio %.3f, chance %.3f, reads %d" % (t2.sum() / s2.sum(), np.sqrt(2 / len(t2)), len(t2)))
