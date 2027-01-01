# -*- coding: utf-8 -*-
"""An addition for set U (no run, arithmetic on stored numbers): the rate of wrong reads that the noise-free table of cells with unequal arms (u8.json, "cells") and the measured noise give together, for rows of K cells.
It says what the counts of U-85 and U-40 (512 and 256 reads that share 32 rows) should have been, and gives the parity decoding a number where the counts are 0.

    u_rates8.py        u_rates8.json, logs\\u_rates8.md

Two ways:
  exact   the error of a cell takes one of 200 values (25 pairs of lengths, 4 kinds of cell, 2 signs of the burst) with known chances; the K cells of a row are taken as independent (a zero cell is zero-high or zero-low with equal
          chance, while the plan lets them alternate); normal noise with the spread of one cell times sqrt(K).  The chance that the sum lies beyond the threshold follows from the characteristic function (integral over t).
  drawn   400,000 rows drawn as the plan draws them (lengths, weights, alternating zeros, inputs), the noise added as a chance; error from the scatter between rows.  A check of the first way where the rate is above 1e-5; so
          few rows cannot show rarer ones.
Model behind both: the arms add without acting on each other, the noise of a longer arm is that of a nominal one.   Label: arithmetic on this code's table, not a count.
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import time

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np
from scipy.special import erfc

HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")); U = J("u8.json"); N = J("noise_facts8.json"); EPS = (-0.02, -0.01, 0.0, 0.01, 0.02); PR = np.array([1, 4, 6, 4, 1]) / 16; KINDS = ("+1", "-1", "0 zero-high", "0 zero-low"); T_ = {"+1": 1, "-1": -1, "0 zero-high": 0, "0 zero-low": 0}
pick = {(r["friction_ps"], r["eps_P"], r["eps_N"], r["trit"], r["g"]): r["v"] for r in U["cells"]}; one = {(q["set"], k["K"]): k["spread_steps"] for q in N["sets"] if q["noise_scale"] == 1 for k in q["per_K"]}; cnt = {q["name"]: q for q in U["counted"]}
# error of a cell: E[friction][kind][eps P][eps N][g = +1, -1]
E = {f: np.array([[[[pick[f, a, b, k, g] - T_[k] * g for g in (1.0, -1.0)] for b in EPS] for a in EPS] for k in KINDS]) for f in (0.85, 0.40)}; W = np.einsum("k,a,b,g->kabg", np.array([1 / 3, 1 / 3, 1 / 6, 1 / 6]), PR, PR, [0.5, 0.5])


def exact(f, K, sigma, h):
    """chance that the sum of K cell errors and the noise is larger than h in size (both signs), by the characteristic function: P(|X| > h) = 1 - (2/pi) integral_0^inf sin(h t)/t Re phi(t) dt for a symmetric X"""
    e, w = E[f].ravel(), W.ravel(); s = sigma * math.sqrt(K); tmax = 12 / s; n = 200000; t = (np.arange(n) + 0.5) * tmax / n; phi = np.zeros(n, complex); u, inv = np.unique(np.round(e, 12), return_inverse=True); q = np.bincount(inv, w)
    for x, p in zip(u, q):
        phi += p * np.exp(1j * t * x)
    F = (phi ** K) * np.exp(-0.5 * (s * t) ** 2); return float(1 - (2 / math.pi) * (np.sin(h * t) / t * F.real).sum() * tmax / n)


def drawn(f, K, sigma, h, rows=400000, seed=20261227):
    """rows drawn as in set U; the chance of a wrong read of each row, averaged; standard error"""
    g = np.random.default_rng([seed, K, int(100 * f)]); out = []; s = sigma * math.sqrt(K)
    for _ in range(rows // 20000):
        m = 20000; tr = g.integers(-1, 2, (m, K)); nz = np.cumsum(tr == 0, 1); k = np.where(tr == 1, 0, np.where(tr == -1, 1, np.where(nz % 2 == 1, 2, 3))); a, b = (g.choice(5, size=(m, K), p=PR) for _ in range(2)); x = E[f][k, a, b, g.integers(0, 2, (m, K))].sum(1); out.append(0.5 * (erfc((h - x) / (math.sqrt(2) * s)) + erfc((h + x) / (math.sqrt(2) * s))))
    p = np.concatenate(out); return float(p.mean()), float(p.std() / math.sqrt(p.size))


R = []; P = ["### Unequal arms: the rate of wrong reads from the table of (a) and the noise (an addition; arithmetic, not a count)\n", "Lengths with a standard deviation of 1.0 %, no trim, thermal noise. In brackets: counted reads and wrong reads of sets U-85 and U-40.\n", "| friction (ps) | K | fixed error, noise (root mean square, steps) | nearest count: rate; expected in the counted reads (found) | parity: rate; expected (found) |", "|---|---|---|---|---|"]
for f, name in ((0.85, "U-85"), (0.40, "U-40")):
    s1 = one[name, 1]; ms = float((W * E[f] ** 2).sum()); mean = float((W * E[f]).sum())
    for K in (1, 4, 8, 16, 32, 64):
        a, b = exact(f, K, s1, 0.5), exact(f, K, s1, 1.0); da, db = drawn(f, K, s1, 0.5), drawn(f, K, s1, 1.0); t = next((k["tests"][0] for k in cnt[name]["per_K"] if k["K"] == K), None); r = dict(friction_ps=f, K=K, rms_fixed=math.sqrt(K * ms), rms_noise=s1 * math.sqrt(K), rate_plain=max(a, 0.0), rate_parity=max(b, 0.0), rate_plain_drawn=da, rate_parity_drawn=db, reads=t["reads"] if t else None, found_plain=t["wrong_plain"] if t else None, found_parity=t["wrong_parity"] if t else None); R.append(r)
        sh = lambda x: "below 1e-10" if x < 1e-10 else "%.2g" % x; ex = lambda x, key: "" if t is None else "; %s (%d of %d)" % ("0" if x * t["reads"] < 1e-6 else "%.2g" % (x * t["reads"]), t[key], t["reads"]); P.append("| %.2f | %d | %.3f, %.3f | %s%s | %s%s |" % (f, K, r["rms_fixed"], r["rms_noise"], sh(r["rate_plain"]), ex(r["rate_plain"], "wrong_plain"), sh(r["rate_parity"]), ex(r["rate_parity"], "wrong_parity")))
        print("%.2f ps K %d: plain exact %.4g, drawn %.4g (%.2g); parity exact %.4g, drawn %.4g (%.2g); mean error of a cell %.1e" % (f, K, a, *da, b, *db, mean))
P.append("\nThe rates take the cells of a row as independent and the noise as normal; they are worked out from the characteristic function of the sum. 400,000 rows drawn as the plan draws them give the same within their error where the rate is above 1e-5 (`u_rates8.json`, `rate_plain_drawn`, `rate_parity_drawn`). "
         "The lengths end at 2 % in the plan's distribution. With lengths that can be further off, the small rates would be larger.")
json.dump(dict(code="second", made_by="u_rates8.py", label="arithmetic on this code's table of cells with unequal arms and its measured noise; not a count", written=time.strftime("%Y-%m-%d %H:%M:%S"), from_=["u8.json: cells", "noise_facts8.json: spread of one cell of U-85, U-40"], rows=R), open(os.path.join(HERE, "u_rates8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "u_rates8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
