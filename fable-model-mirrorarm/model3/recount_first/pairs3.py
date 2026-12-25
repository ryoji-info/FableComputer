# -*- coding: utf-8 -*-
"""pairs3.py - are the noises of the 11,428 rows independent of each other? Correlation of the deviations (output less reference without noise) of every pair
of rows over their first 16 counted slots (32 real numbers), of the arms of one group, and of neighbouring slots. No new run."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
files = [("rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "rows")))] + [("c2_rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "c2_rows")))]
from scipy.interpolate import PchipInterpolator  # noqa: E402

held = {a: json.load(open(os.path.join(FIRST, g), encoding="utf-8"))["rows"] for a, g in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}
tab = {}
for a in held:
    for fr in (0.85, 0.40):
        for W in {r["W_over_W0"] for r in held[a]}:
            q = sorted((r for r in held[a] if (r["friction_ps"], r["W_over_W0"]) == (fr, W)), key=lambda r: r["lam"])
            y = np.array([complex(*r["y"][1]) for r in q])
            tab[a, fr, W] = (PchipInterpolator([r["lam"] for r in q], y.real), PchipInterpolator([r["lam"] for r in q], y.imag))
D = {f: R.Rows(os.path.join(FIRST, a, f)) for a, f in files}
arm_of = lambda f: "A85S" if ("HS" in f or "Q3S" in f) else "A85"
free = {}
for f, d in D.items():
    for k in d.find(noise_scale=0):
        r = d.desc[k]
        free[arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"], tuple(r["levels"])] = d.y[k][1]
X, tag, grp, late = [], [], [], []
for f, d in D.items():
    n = max(r["arm_number"] for r in d.desc) + 1
    for k, r in enumerate(d.desc):
        if r["noise_scale"]:
            key = (arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"], tuple(r["levels"]))
            if key in free:
                ref = free[key]
            else:
                a, b = tab[key[0], key[1], key[3]]
                l = np.array(r["levels"])
                ref = a(l) + 1j * b(l)
            dv = (d.y[k][1] - ref)[1:]
            X.append(np.concatenate([dv[:16].real, dv[:16].imag]))
            late.append((dv[1:].real * dv[:-1].real).sum() / math.sqrt((dv[1:].real ** 2).sum() * (dv[:-1].real ** 2).sum()))
            tag.append(r["tag"])
            grp.append((f, r["clock"], r["noise_scale"], r["group"]) if n > 1 else None)
X = np.array(X, dtype=np.float32)
X -= X.mean(axis=1, keepdims=True)
X /= np.sqrt((X ** 2).sum(axis=1, keepdims=True))
N = len(X)
top = []
hist = 0.0
for a in range(0, N, 1000):
    C = X[a:a + 1000] @ X.T
    for i in range(C.shape[0]):
        C[i, :a + i + 1] = 0
    m = np.abs(C)
    hist += float((C ** 2).sum())
    for i, j in np.argwhere(m > 0.80):
        top.append((float(C[i, j]), tag[a + i], tag[j]))
pairs = N * (N - 1) / 2
top.sort(key=lambda z: -abs(z[0]))
# chance: for v = 31 free numbers |r| > x has the probability of a Student test
from scipy.stats import t as student  # noqa: E402

p = lambda x: 2 * student.sf(x * math.sqrt(30 / (1 - x * x)), 30)
print("%d rows, %.0f million pairs; rms correlation %.4f (independent: %.4f)" % (N, pairs / 1e6, math.sqrt(hist / pairs), 1 / math.sqrt(31)))
print("pairs with |r| above 0.80: %d (chance %.0f); the largest: %s; chance gives a largest one of about %.2f" % (len(top), pairs * p(0.80), top[:3], min(x for x in np.arange(0.5, 0.99, 0.01) if pairs * p(x) < 1)))
g = {}
for i, k in enumerate(grp):
    if k is not None:
        g.setdefault(k, []).append(i)
rr = [float(X[a] @ X[b]) for v in g.values() for i, a in enumerate(v) for b in v[:i]]
print("arms of one group: %d pairs, mean correlation %+.4f (chance %.4f), rms %.4f, largest %.2f" % (len(rr), np.mean(rr), 1 / math.sqrt(31 * len(rr)), math.sqrt(np.mean(np.square(rr))), max(map(abs, rr))))
print("neighbouring slots of a row: mean correlation %+.4f (chance %.4f; -1/16 to 0 expected without a tie)" % (np.mean(late), np.std(late) / math.sqrt(len(late))))
