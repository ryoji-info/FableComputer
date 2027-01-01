# Copy of part8\cloud\part8-cloud-model\model\s2_read.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line only
# -*- coding: utf-8 -*-
"""s2_read.py: reads the rows with noise of s2_noise.py: the noise of one arm with its burst present or absent, F of one cell, and rows of K cells on one read.
A cell = arm P minus arm N on one clock line.  Weight +1: P at H levels, N at L; -1: exchanged; 0: both at H or both at L.  A row of K cells has K clock lines with their own bursts.
Arms do not act on each other in the model, so rows of cells are put together from single-arm slots: every arm of a group takes another noisy arm-slot with its level and burst (no arm-slot twice within a group).
The groups are resampled from one pool, so their number is larger than the number of independent groups; counts are counts, not rates.
Usage: python3 s2_read.py <file.npz> [groups]"""
import sys

import numpy as np
from statistics import NormalDist

z = np.load(sys.argv[1])
G = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
y, gate, lev, seq, noisy = z["y"], z["gate"], z["lev"], z["seq"], z["noisy"]
S = y.shape[1]
free = {(int(q), int(b)): i for i, (q, b, n) in enumerate(zip(seq, lev, noisy)) if not n}
YL, YH = y[free[(0, 0)], -1], y[free[(0, 1)], -1]
D = YH - YL
step, ax = abs(D), (YH - YL) / abs(D)
u = lambda v: v * np.conj(ax) / step
nz = np.nonzero(noisy)[0]
dev = np.array([u(y[i, 1:] - y[free[(int(seq[i]), int(lev[i]))], 1:]) for i in nz])          # [noisy row, slot 1..]: what the noise adds, in steps
gg, ll = gate[nz][:, 1:], np.repeat(lev[nz][:, None], S - 1, 1)
print("friction time %.2f ps, clock %.3f, noise scale %g: %d rows with noise, %d slots each; lost rows %d; largest speed %.3f, lowest density %.3f" % (
    float(z["ps"]), float(z["clock"]), float(z["scale"]), len(nz), S - 1, int(np.isfinite(z["dead"]).sum()), z["umax"].max(), z["hmin"].min()))
print("  step %.4f; without noise the off slots read at most %.4f steps and the on slots differ from the held read by at most %.4f" % (
    step, max(abs(u(y[i, 1:][gate[i, 1:] == 0])).max() for i in free.values() if (gate[i, 1:] == 0).any()), max(abs(u(y[i, 1:][gate[i, 1:] == 1] - (YH if lev[i] else YL))).max() for i in free.values() if (gate[i, 1:] == 1).any())))
sg = {}
for b, bn in ((1, "H"), (0, "L")):
    for g_, gn in ((1, "on"), (0, "off")):
        v = dev[(ll == b) & (gg == g_)]
        sg[(b, g_)] = v.real.std()
        print("  one arm, %s levels, burst %s: noise along the axis %.5f steps, across %.5f, mean shift %+.5f (%d arm-slots)" % (bn, gn, v.real.std(), v.imag.std(), v.real.mean(), len(v)))
s_on = np.sqrt((sg[(1, 1)] ** 2 + sg[(0, 1)] ** 2) / 2)
s_off = np.sqrt((sg[(1, 0)] ** 2 + sg[(0, 0)] ** 2) / 2)
print("  one cell (two arms), burst on: spread %.5f steps, F = %.1f for the three levels -1, 0, +1; burst off: spread %.5f (F %.1f)" % (s_on * np.sqrt(2), 0.5 / (s_on * np.sqrt(2)), s_off * np.sqrt(2), 0.5 / (s_off * np.sqrt(2))))
# rows of K cells
rng = np.random.default_rng(7)
pool = {(b, g_): [(i, s) for i in nz for s in range(1, S) if lev[i] == b and gate[i, s] == g_] for b in (0, 1) for g_ in (0, 1)}
fr = {(b, g_): [(i, s) for i in free.values() for s in range(1, S) if lev[i] == b and gate[i, s] == g_] for b in (0, 1) for g_ in (0, 1)}
print("  rows of K cells on one read, %d groups each, weights -1, 0, +1 with a third each, bursts on in half of the slots:" % G)
for K in (1, 4, 8, 16, 32, 64):
    err, wrong, sys_ = np.empty(G), 0, np.empty(G)
    for t in range(G):
        w, g_ = rng.integers(-1, 2, K), rng.integers(0, 2, K)
        zb = rng.integers(0, 2, K)                                              # a zero is two arms at H or two at L
        lp = np.where(w == 1, 1, np.where(w == -1, 0, zb))
        ln = np.where(w == 1, 0, np.where(w == -1, 1, zb))
        used, tot, tot0 = {k: set() for k in pool}, 0j, 0j
        for a_lev, sign in ((lp, 1), (ln, -1)):
            for b, q in zip(a_lev, g_):
                P = pool[(int(b), int(q))]
                while True:
                    j = int(rng.integers(len(P)))
                    if j not in used[(int(b), int(q))]:
                        used[(int(b), int(q))].add(j)
                        break
                i, s = P[j]
                tot += sign * y[i, s]
                i0, s0 = fr[(int(b), int(q))][int(rng.integers(len(fr[(int(b), int(q))])))]
                tot0 += sign * y[i0, s0]
        c = int((w * g_).sum())
        r = u(tot).real
        err[t], sys_[t] = r - c, u(tot0).real - c
        wrong += int(np.rint(r)) != c
    F = (0.5 - abs(sys_).max()) / err.std()
    print("    K = %2d (%3d arms, %3d levels): spread %.4f steps, largest shift without noise %.4f, F = %.1f; wrong counts %d of %d; a normal spread would give %.1e per read" % (
        K, 2 * K, 2 * K + 1, err.std(), abs(sys_).max(), F, wrong, G, 2 * (1 - NormalDist().cdf(F))))
