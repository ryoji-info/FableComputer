# -*- coding: utf-8 -*-
"""R6, test of the formula: chance of a wrong SUM from the noisy phasors of clock_noise2.py themselves (reference subagent, second part, 23 December 2026).  Light.
The deviations of the 16 copies x 5 slots of each bit from their mean, times the size of rule B over 0.00384, are put on two arms (every pair of two different samples); SUM is decided as in Part VI (axis of the unequal bits, threshold at half
of the wave).  Compared with the formula of predictions.py for the same noise.  It tests the bell shape, the axis and the two arms, not the growth of the answer with the noise."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
S, m = np.load(os.path.join(HERE, "clock_noise2_source.npz")), json.load(open(os.path.join(HERE, "clock_noise2_source.json")))
pv = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "plan_values.json"), encoding="utf-8"))["added_2026_12_23"]["noise_sizes_rule_B"]
Q = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
for i, s in enumerate(m["states"]):
    if s["A"] == 0 or s["contact"] in ("0", "20"):
        continue
    r = pv[s["contact"]]["ratio"]
    e, a = [], []
    for q in range(3, 6):                                                  # the read ends 38.9, 42.9 and 46.9 that this run shares with the codes
        z = S["Z"][i][:, :, :, q]                                          # [bit, copy, slot]
        mu = z.mean((1, 2))
        u = (mu[1] - mu[0]) / abs(mu[1] - mu[0])
        D = abs(mu[1] - mu[0])
        x = [r * ((z[b] - z[b].mean(0)) * np.conj(u)).real.ravel() * math.sqrt(16 / 15) for b in (0, 1)]
        s0, s1 = [v.std() for v in x]
        off = ~np.eye(80, dtype=bool)
        w = []
        for b0, b1, un in ((0, 0, False), (1, 1, False), (0, 1, True), (1, 0, True)):
            d = (b0 - b1) * D + (x[b0][:, None] - x[b1][None, :])
            w.append(float((((np.abs(d) > D / 2) != un) & off).sum() / off.sum()))
        e.append(np.mean(w))
        a.append(0.25 * (2 * Q(D / 2 / (math.sqrt(2) * s0)) + 2 * Q(D / 2 / (math.sqrt(2) * s1)) + 2 * Q(D / 2 / math.hypot(s0, s1))))
    print("%s, %-10s clock %.3f: wrong SUM per slot, counted on the pairs %.2e, formula %.2e (mean over three read ends)" % ("N" if s["J"] == 0 else "D", s["contact"], s["A"], np.mean(e), np.mean(a)))
