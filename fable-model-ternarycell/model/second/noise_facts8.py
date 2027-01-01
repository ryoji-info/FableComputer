# -*- coding: utf-8 -*-
"""Additions to the plan, from the stored test rows alone (no run): is the noise of a read normal, are the reads of following slots independent, and how does the spread of a row go with the number of cells?
Needed because the report bounds rates by 3 / N (which takes the N reads as independent) and quotes Gaussian estimates from F (which take the noise as normal).

    noise_facts8.py        noise_facts8.json, logs\\noise_facts8.md

For every set with g = -1, 0 or +1 (R-SG, R-OO, S-SG) the deviation of a read is v less the v that the four mean outputs of the noise-free tuning rows give (reader8.about_model); for U the noise-free read comes from the table of (a);
for B2 and A8 from the clock-size table (u) and, for A8, from the noise-free twins.
  excess    fourth moment over the square of the second, less 3 (0 for a normal law); chance error sqrt(24 / n)
  largest   largest size over the spread; expected for a normal law: the size that one of n reads passes on average (erfc(x / sqrt 2) = 1 / n)
  lag 1     correlation of the deviations of one cell in slots k and k + 1; chance error 1 / sqrt(n)
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import time

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np
from scipy.special import erfcinv

import arms8 as A
import drive8 as D
import reader8 as R
import sets8b as S
import u8 as U

ONE = {}                                                                         # friction time -> [(deviation of one cell in steps, size of the burst, trit, zero-high)] at noise scale 1, sets with equal arms
HERE = os.path.dirname(os.path.abspath(__file__)); KS = (1, 2, 4, 8, 16, 32, 64); L = []; P = []; p = P.append


def copy_with(X, z):
    F = R.Set.__new__(R.Set); F.__dict__.update(X.__dict__); F.z = np.repeat(z[..., None], len(A.ENDS), -1); return F


def model_z(name, X, c):
    """noise-free output of every cell and slot [group][cell][slot]"""
    if name.startswith(("R-", "S-")):
        a = {k: complex(*v) for k, v in c["a"].items()}; y = np.zeros(X.state.shape, complex)
        for i, k in enumerate("PN"):
            for s in "HL":
                y[:, :, i][X.state[:, :, i] == s] = a[k + s]
        return y.sum(2) * X.g
    if name.startswith("U-"):
        T = U.table(); f = float({"85": 0.85, "40": 0.40}[name[-2:]]); y = np.zeros(X.state.shape, complex)
        for i, r in X.rows.items():
            y[i][1:] = [U.Y3(T[f, r["eps"], r["kind"] + r["states"][k], r["g"][k]]) for k in range(1, A.NSLOT)]
        return y.sum(2)
    from scipy.interpolate import PchipInterpolator
    t = S.table(D.SETS[name]["friction"]); u, w = PchipInterpolator(t["g"], t["u"]), PchipInterpolator(t["g"], t["w"]); g = np.abs(X.g); unit = 3 if name.startswith("B2") else 1; return X.trit * np.sign(X.g) * (u(g) + 1j * w(g)) * c["step"] * unit * np.exp(1j * c["theta"])


def row(name, part, X, c, scale):
    F = copy_with(X, model_z(name, X, c))
    if scale == 1 and not name.startswith("U-"):
        x = R.turn(X.z[..., A.MAIN] - F.z[..., A.MAIN], c)[0][:, :, 1:] * (1 / 3 if name.startswith("B2") else 1.0); ok = np.isfinite(x); ONE.setdefault(name[-2:], []).append(np.stack([x[ok], np.abs(X.g[:, :, 1:])[ok], X.trit[:, :, 1:][ok], (X.state[:, :, 0, 1:] == "H")[ok]]))
    unit = 1 / 3 if name.startswith("B2") else 1.0; out = dict(set=name, part=part, noise_scale=scale, groups=len(X.groups), per_K=[]); s1 = None
    for K in KS:
        if K > 16 * len(X.groups) or (K > 16 and len(X.groups) // (K // 16) < 4):
            continue
        d = (X.reads(K, c)["v"] - F.reads(K, c)["v"]) * unit; ok = np.isfinite(d); x = d[ok]; n = x.size; s = float(np.sqrt((x ** 2).mean())); s1 = s1 or s; a, b = d[:, :-1], d[:, 1:]; q = np.isfinite(a) & np.isfinite(b); r1 = float((a[q] * b[q]).sum() / math.sqrt((a[q] ** 2).sum() * (b[q] ** 2).sum()))
        out["per_K"].append(dict(K=K, reads=int(n), spread_steps=s, chance_error=s / math.sqrt(2 * n), mean_steps=float(x.mean()), mean_over_chance_error=float(x.mean() / (s / math.sqrt(n))), excess=float((x ** 4).mean() / s ** 4 - 3), excess_chance_error=math.sqrt(24 / n), largest_over_spread=float(np.abs(x).max() / s), largest_expected_normal=float(math.sqrt(2) * erfcinv(1 / n)), lag_1=r1, lag_1_chance_error=1 / math.sqrt(int(q.sum())), variance_over_K_times_one_cell=s * s / (K * s1 * s1)))
    return out


for name in ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40"]:
    for part, scale in (("test1", 1), ("test2", 2)):
        f = D.files(name, part)
        if f:
            c = D.frozen(name) if name.startswith(("R-", "S-")) else D.frozen(U.SC[0.85 if name.endswith("85") else 0.40]) if name.startswith("U-") else S.scaled(name); L.append(row(name, part, R.Set(f), c, scale))
p("### Noise of the reads (test rows): normal law, following slots, number of cells (an addition; deviations from the noise-free read, in steps)\n\n| set | noise scale | K | reads | spread (chance error) | mean over its chance error | variance over K times that of one cell | excess (chance error) | largest over spread (expected for a normal law) | correlation of following slots (chance error) |\n|---|---|---|---|---|---|---|---|---|---|")
for q in L:
    for k in q["per_K"]:
        if k["K"] in (1, 16, 64):
            p("| %s | %d | %d | %d | %.5f (%.5f) | %+.1f | %.2f | %+.2f (%.2f) | %.2f (%.2f) | %+.3f (%.3f) |" % (q["set"], q["noise_scale"], k["K"], k["reads"], k["spread_steps"], k["chance_error"], k["mean_over_chance_error"], k["variance_over_K_times_one_cell"], k["excess"], k["excess_chance_error"], k["largest_over_spread"], k["largest_expected_normal"], k["lag_1"], k["lag_1_chance_error"]))
one = [(q, k) for q in L for k in q["per_K"] if k["K"] == 1]; pool = {}
for sc in (1, 2):
    x = [(k["lag_1"], k["reads"]) for q, k in one if q["noise_scale"] == sc]; n = sum(b for _, b in x); e = [(k["excess"], k["reads"]) for q, k in one if q["noise_scale"] == sc]; m = sum(b for _, b in e)
    if n:
        pool[sc] = dict(reads=n, lag_1=sum(a * b for a, b in x) / n, lag_1_chance_error=1 / math.sqrt(n * 15 / 16), excess=sum(a * b for a, b in e) / m, excess_chance_error=math.sqrt(24 / m)); p("\nAll sets together, one cell, noise scale %d: %d reads; correlation of following slots %+.4f (%.4f); excess %+.3f (%.3f)." % (sc, n, pool[sc]["lag_1"], pool[sc]["lag_1_chance_error"], pool[sc]["excess"], pool[sc]["excess_chance_error"]))
p("\n### Noise of one cell by the size of its burst and by the kind of cell (all sets with equal arms, noise scale 1; spread along the read axis in steps, chance error)\n\n| slots | 0.85 ps: reads, spread | 0.40 ps: reads, spread |\n|---|---|---|"); BY = []; Q = {k: np.concatenate(v, 1) for k, v in ONE.items()}
for what, pick in [("no burst (g = 0)", lambda q: q[1] == 0), ("size above 0, up to 0.25", lambda q: (q[1] > 0) & (q[1] <= 0.25)), ("0.25 to 0.5", lambda q: (q[1] > 0.25) & (q[1] <= 0.5)), ("0.5 to 0.75", lambda q: (q[1] > 0.5) & (q[1] <= 0.75)), ("0.75 to below 1", lambda q: (q[1] > 0.75) & (q[1] < 1)), ("full burst (size 1)", lambda q: q[1] == 1),
                   ("full burst, cell +1 or -1", lambda q: (q[1] == 1) & (q[2] != 0)), ("full burst, zero-high cell", lambda q: (q[1] == 1) & (q[2] == 0) & (q[3] == 1)), ("full burst, zero-low cell", lambda q: (q[1] == 1) & (q[2] == 0) & (q[3] == 0))]:
    r = {}
    for k, q in Q.items():
        x = q[0][pick(q)]; s = float(np.sqrt((x ** 2).mean())); r[k] = dict(reads=int(x.size), spread_steps=s, chance_error=s / math.sqrt(2 * x.size))
    BY.append(dict(slots=what, **{"0." + k: v for k, v in r.items()})); p("| %s | %s |" % (what, " | ".join("%d, %.5f (%.5f)" % (r[k]["reads"], r[k]["spread_steps"], r[k]["chance_error"]) for k in ("85", "40"))))
json.dump(dict(code="second", made_by="noise_facts8.py", written=time.strftime("%Y-%m-%d %H:%M:%S"), sets=L, all_sets_one_cell=pool, one_cell_by_size_and_kind=BY), open(os.path.join(HERE, "noise_facts8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "noise_facts8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
