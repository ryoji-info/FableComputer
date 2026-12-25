# -*- coding: utf-8 -*-
"""Check of what I took over (17:50, 24 December 2026): the counts of Q2, Q3, Q3G, Q3S and the stored state from the raw JSON rows, written from PLAN3.md 2.3 and 2.4 (with A1, A2, A5, A6) by the
subagent that took the folder over at 17:46.  numpy arrays, json only; no module of this folder is imported.  Thresholds, axis, v0, v_unit and gains are worked out here from the held rows (c2_table_*, c2_zero_*)
and the tuning rows, not read from c2_cases.json or c2_choice_*.json.  Prints; compares nothing by itself except the level of every slot against the inverse table (linear inverse, only as a coarse test).
    python -B -X utf8 c2_own_check.py [name of a set ...]"""
import glob
import json
import math
import os
import sys

import numpy as np

ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rows")
SLOT, END = 58.581193853837874, 42.864


def rows(pattern):
    return [r for f in sorted(glob.glob(os.path.join(ROWS, pattern))) for r in json.load(open(f, encoding="utf-8"))["rows"]]


def out(r):
    """complex output of every slot at the read end 42.864; NaN where the slot was not read before a loss"""
    y = np.array([[np.nan if v is None else v for v in s[1]] for s in r["y"]], float); z = y[:, 0] + 1j * y[:, 1]
    if r["lost_at"] is not None:
        z[np.arange(len(z)) * SLOT + END > r["lost_at"] - 0.05] = np.nan
    return z


# the arms' tables: P0, P1, M, u of the 41 held levels
TAB = {}
for arm in ("A85", "A85S"):
    R = rows("c2_table_%s_[0-9]*.json" % arm)
    for k in {(r["W_over_W0"], r["friction_ps"]) for r in R}:
        q = sorted((r for r in R if (r["W_over_W0"], r["friction_ps"]) == k), key=lambda r: r["lam"][2]); y = np.array([out(r)[2] for r in q]); P0, P1 = y[0], y[-1]; e = (P1 - P0) / abs(P1 - P0); M = abs(P1 - P0) / 2
        assert len(q) == 41 and q[0]["lam"] == [0.0] * 3 and q[-1]["lam"] == [1.0] * 3
        TAB[(arm,) + k] = dict(P0=P0, P1=P1, e=e, M=M, lam=np.array([r["lam"][2] for r in q]), u=((y - (P0 + P1) / 2) * np.conj(e)).real / M)
ZERO = {(r["arm_type"], r["friction_ps"], r["variant"], r["W_over_W0"]): out(r)[2] for r in rows("c2_zero_*.json")}


def case(arm, f, w, variant):
    a = np.array([math.sqrt(w), math.sqrt(1 - w)]); c = 2 / a.sum(); W = {0.5: [1.0, 1.0], 0.7: [1.2088, 0.7912]}[w]; assert np.abs(c * a - W).max() < 1e-4; t = [TAB[arm, x, f] for x in W]      # the rule gives 1.20871, 0.79129; the plan's numbers are 1.2088, 0.7912
    d = sum(x * (q["P1"] - q["P0"]) for x, q in zip(W, t)); ax = d / abs(d); G = np.array([x * q["M"] * (q["e"] * np.conj(ax)).real / v for x, q, v in zip(W, t, a)]); vu = G.min()
    g = vu / G if variant == "corrected" else np.ones(2); v0 = (sum(x * ZERO[arm, f, variant, x] for x in W) * np.conj(ax)).real
    return dict(a=a, W=W, t=t, ax=ax, vu=vu, g=g, v0=v0, T=a.sum() / 3)


def analogue(name):
    R = rows("c2_%s_[0-9]*.json" % name); keys = sorted({(r["case_index"], r["w"], r["sign_B"], r["variant"], r["noise_scale"]) for r in R})
    for k in keys:
        q = {(r["group"], r["arm"]): r for r in R if (r["case_index"], r["w"], r["sign_B"], r["variant"], r["noise_scale"]) == k}; n = max(g for g, _ in q) + 1; ci, w, s, variant, sc = k; r0 = q[0, "A"]; m = case(r0["arm_type"], r0["friction_ps"], w, variant)
        if len(q) != 2 * n:
            print(name, k, "incomplete:", len(q), "arm rows"); continue
        X = np.array([[q[g, a]["x"] for a in "AB"] for g in range(n)]); Y = np.array([[out(q[g, a]) for a in "AB"] for g in range(n)]); C = np.array([q[g, "A"]["counted"] for g in range(n)]); L = np.array([[q[g, a]["lam"] for a in "AB"] for g in range(n)])
        # levels against the plan: corrected Lambda_i(g_i s_i x_i) (here by linear interpolation of the 41 points, so only to about 0.002), uncorrected (s_i x_i + 1)/2
        sx = X * np.array([1, s])[None, :, None]; want = np.stack([np.interp(m["g"][i] * sx[:, i], m["t"][i]["u"], m["t"][i]["lam"]) for i in (0, 1)], 1) if variant == "corrected" else (sx + 1) / 2; dl = np.abs(L - want).max()
        y = m["a"][0] * X[:, 0] + s * m["a"][1] * X[:, 1]; v = ((m["W"][0] * Y[:, 0] + m["W"][1] * Y[:, 1]) * np.conj(m["ax"])).real - m["v0"]; ok = C & np.isfinite(v)
        if name.startswith("Q2"):
            c = ok & (np.abs(y) > 1e-9); bad = c & ((v > 0) != (y > 0)); near = c & (np.abs(y) < 0.02); res = "wrong signs %d of %d; |y| < 0.02: %d of %d; others: %d of %d; largest |y| of a miss %s" % (bad.sum(), c.sum(), (bad & near).sum(), near.sum(), (bad & ~near).sum(), (c & ~near).sum(), "-" if not bad.any() else "%.4f" % np.abs(y[bad]).max())
        else:
            tr = np.digitize(y, [-m["T"], m["T"]]); got = np.digitize(v, [-m["T"] * m["vu"], m["T"] * m["vu"]]); bad = ok & (tr != got)
            # the first eight reads of a point, in the order of the rows
            cnt = {}; first = np.zeros_like(ok)
            for g in range(n):
                for j in range(17):
                    if C[g, j]:
                        p = (X[g, 0, j], X[g, 1, j]); cnt[p] = cnt.get(p, 0) + 1; first[g, j] = cnt[p] <= 8
            res = "wrong symbols %d of %d (first 8 per point: %d of %d); reads per point %d to %d; points with a miss: %s" % (bad.sum(), ok.sum(), (bad & first).sum(), (ok & first).sum(), min(cnt.values()), max(cnt.values()), sorted({(float(a), float(b)) for a, b in zip(X[:, 0][bad], X[:, 1][bad])}))
        print("%-7s w %.1f %+d %-11s scale %d: %s; |lambda - table| < %.4f; lost rows %d" % (name, w, s, variant, sc, res, dl, sum(r["lost"] for r in q.values())))


def state(name):
    T = rows("c2_tune_%s_*.json" % name); arms = sorted({r["arm"] for r in T}); n = len(arms); Z = [r for r in T if r["noise_scale"] == 0]; y = np.array([out(r)[1:] for r in Z]).ravel(); b = np.array([r["bits"][1:] for r in Z]).ravel(); best = None
    for th in np.arange(0, 360, 0.5):
        p = (y * np.exp(-1j * np.deg2rad(th))).real; a0, a1 = p[b == 0], p[b == 1]; j = np.arange(n + 1); lo, hi = j * a1.min() + (n - j) * a0.min(), j * a1.max() + (n - j) * a0.max(); m = (lo[1:] - hi[:-1]) / 2
        if best is None or m.min() > best[0]:
            best = (m.min(), th, (lo[1:] + hi[:-1]) / 2, m)
    _, th, c, m = best; ax = np.exp(-1j * np.deg2rad(th)); K = {(r["noise_scale"], r["group"], r["arm"]): out(r) for r in T}; d = np.array([sum((K[1, g, a] - K[0, g, a]) for a in arms)[1:] for g in range(8)]); spread = math.sqrt(np.mean((d * ax).real ** 2))
    print("%s: axis %.1f, thresholds %s, margins %s, spread %.5f, smallest F %.2f" % (name, th, np.round(c, 4), np.round(m, 4), spread, m.min() / spread)); R = rows("c2_%s_[0-9]*.json" % name); bseq = [int(x) for x in "001011000101001101000010"]
    for k in sorted({(r["kind"], r["noise_scale"], r["s_stage"]) for r in R}):
        q = {(r["group"], r["arm"]): r for r in R if (r["kind"], r["noise_scale"], r["s_stage"]) == k}; ng = max(g for g, _ in q) + 1; assert len(q) == ng * n; v = np.array([(sum(out(q[g, a]) for a in arms) * ax).real for g in range(ng)]); N = v.shape[1]
        r_ = np.array([np.random.default_rng([q[g, arms[0]]["seed"], 5]).standard_normal(N) if k[2] else np.zeros(N) for g in range(ng)]) * spread * k[2]; B = np.array([[q[g, a]["lam"] for a in arms] for g in range(ng)]).astype(int); lev = ((v + r_)[..., None] > c).sum(-1); lost = ~np.isfinite(v); held = B.sum(1)
        if n == 2:
            w = (lev == 1).astype(int); chain = bool((w[:, :-1] == B[:, 0, 1:])[~lost[:, :-1]].all()); b_ = np.array([0] + (bseq if k[0] == "toggle" else [0] * (N - 1))); assert (B[:, 1] == b_).all(); ideal = (B[:, 0, :1] + np.cumsum(np.r_[0, b_[:-1]])[None]) % 2; use = ~lost; use[:, 0] = False
            print("   %-8s scale %d s_stage %d: wrong updates %d of %d; wrong reads against the ideal sequence %d; levels written = decisions: %s; start a = 1 in %d of %d; lost rows %d" % (*k, ((w != B[:, 0] ^ B[:, 1]) & use).sum(), use.sum(), ((w != ideal ^ b_) & use).sum(), chain, B[:, 0, 0].sum(), ng, sum(r["lost"] for r in q.values())))
        else:
            car = (lev >= 2).astype(int); wr = car.copy(); wr[:, [0, 8]] = 0; chain = bool((wr[:, :-1] == B[:, 2, 1:])[~lost[:, :-1]].all()); es = ec = ew = nw = 0
            for g in range(ng):
                for s0 in (1, 9):
                    if lost[g, s0:s0 + 8].any():
                        continue
                    A_, B_ = (sum(int(B[g, i, s0 + j]) << j for j in range(8)) for i in (0, 1)); S = A_ + B_; sb = [(S >> j) & 1 for j in range(8)]; cb = [((A_ % 2 ** (j + 1)) + (B_ % 2 ** (j + 1))) >> (j + 1) for j in range(8)]; e1 = [int(lev[g, s0 + j]) % 2 != sb[j] for j in range(8)]; e2 = [int(car[g, s0 + j]) != cb[j] for j in range(8)]; es += sum(e1); ec += sum(e2); ew += any(e1) or e2[7]; nw += 1
            print("   %-8s scale %d s_stage %d: wrong sum bits %d of %d, wrong carries %d of %d, wrong words %d of %d; levels written = decisions: %s; lost rows %d" % (*k, es, 8 * nw, ec, 8 * nw, ew, nw, chain, sum(r["lost"] for r in q.values())))


for name in sys.argv[1:] or ("Q3-85", "ACC-85"):
    (state if name[:3] in ("ACC", "SER") else analogue)(name)
