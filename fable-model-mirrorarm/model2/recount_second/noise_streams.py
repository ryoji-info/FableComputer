# -*- coding: utf-8 -*-
"""Step 5, are the random numbers of different rows independent?  Residuals of the read (noisy minus noise-free) of the test rows.  The noise also shifts the mean read a little, the same way in every row;
that shift is taken out first (mean over the rows of the same batch, arm and slot).  Then n |r|^2 of a complex correlation r over n products is exponential with mean 1 if the rows are independent.
Tested: neighbouring pairs (seeds 10 apart), the two arms of a pair (seeds 1 apart), neighbouring slots of a row, the same pair and arm at noise x 1 and x 2 (seeds 1e6 apart), and in other sets.
    -> noise_streams.json, printed log"""
import json, math, os, time
import numpy as np
from noise_rows import D, ME, arr, group, READ_ENDS, HERE
B = {}
for S in ME["sets"] + ME["B1"]:
    if S["name"] == "A85-G-40": continue
    for C in S["clocks"]:
        c = C["clock"]
        if C["read_end"] is None: continue
        e = READ_ENDS.index(C["read_end"]); free = group(D, S["name"], "tune", 0, c)[0]
        for what, sc in (("test", 1), ("test", 2), ("r1noise", 1), ("kappa1", 1)):
            if (S["name"], what, float(sc), c, 0, "A") in D and (what == "test" or c == S["nominal_clock"]):
                f = free if what == "test" else group(D, S["name"], what, 0, c)[0]; P = group(D, S["name"], what, sc, c); Z = np.stack([np.stack([arr(p[i], e) - arr(f[i], e) for p in P]) for i in (0, 1)]); B[S["name"], what, sc, c] = Z            # [arm][pair][slot]
def r(x, y): return complex((x * np.conj(y)).sum() / math.sqrt((np.abs(x) ** 2).sum() * (np.abs(y) ** 2).sum())), x.size
out = []; T = {k: [] for k in ("next pair", "arms", "next slot", "x1 and x2", "two sets")}
for k, Z in B.items():
    Y = Z - Z.mean(1, keepdims=True); f = 64 / 63.0; row = {}
    for w, X in (("raw", Z), ("mean out", Y)):
        row[w] = dict(next_pair=r(X[:, 1:], X[:, :-1]), arms=r(X[0], X[1]), next_slot=r(X[:, :, 1:], X[:, :, :-1]))
    for a, b in (("next pair", "next_pair"), ("arms", "arms"), ("next slot", "next_slot")): z, n = row["mean out"][b]; T[a].append((k, z + (1 / 63 if a == "next pair" else 0), n))          # two rows of 64 whose common mean was taken out have the correlation -1/63 by that alone
    print("%-10s %-8s x%d %.3f  next pair raw %.3f, mean out %.3f (chance %.3f) | arms %.3f, %.3f (%.3f) | next slot %.3f, %.3f (%.3f) | the noise shifts the mean read of an arm by %.2f of its rms" % (*k, abs(row["raw"]["next_pair"][0]), abs(row["mean out"]["next_pair"][0]), 1 / math.sqrt(row["raw"]["next_pair"][1]), abs(row["raw"]["arms"][0]), abs(row["mean out"]["arms"][0]), 1 / math.sqrt(row["raw"]["arms"][1]), abs(row["raw"]["next_slot"][0]), abs(row["mean out"]["next_slot"][0]), 1 / math.sqrt(row["raw"]["next_slot"][1]), math.sqrt((np.abs(Z.mean(1)) ** 2).mean() / (np.abs(Z) ** 2).mean() - 1 / 64)if (np.abs(Z.mean(1)) ** 2).mean() / (np.abs(Z) ** 2).mean() > 1 / 64 else 0)); out.append(dict(batch=list(k), **{w: {q: [v[0].real, v[0].imag, v[1]] for q, v in x.items()} for w, x in row.items()}))
K = list(B)
for i, a in enumerate(K):
    for b in K[:i]:
        q = r(B[a] - B[a].mean(1, keepdims=True), B[b] - B[b].mean(1, keepdims=True)); T["x1 and x2" if a[0] == b[0] and a[1] == b[1] and a[3] == b[3] else "two sets"].append(((a, b), *q))
print("\nall batches together: n |r|^2 has the mean 1 for independent rows (chance error of the mean 1/sqrt(number)); largest value and how often chance gives it among so many")
for k, v in T.items():
    s = np.array([n * abs(z) ** 2 for _, z, n in v]); j = int(s.argmax()); p = 1 - (1 - math.exp(-s[j])) ** len(s); m = sum(z.real * n for _, z, n in v) / sum(n for *_, n in v); print("   %-10s %3d correlations: mean %.2f +- %.2f, largest %.1f (%s), chance %.0f %%; mean real part of r %+.4f +- %.4f" % (k, len(s), s.mean(), 1 / math.sqrt(len(s)), s[j], v[j][0], 100 * p, m, 1 / math.sqrt(2 * sum(n for *_, n in v)))); out.append(dict(what=k, number=len(s), mean=float(s.mean()), largest=float(s[j]), chance=p))
json.dump(out, open(os.path.join(HERE, "noise_streams.json"), "w", encoding="utf-8"), indent=1, default=str); print(time.strftime("%Y-%m-%d %H:%M:%S"))
