# -*- coding: utf-8 -*-
"""d3_pool.py (lane C, round 3): the ladder read of n equal arms from the pool of arm rows (d3_pool.npz, job 'pool' of d3_rows.py).  Arms do not act on each other, so the rows of single arms are added.
Noise-free: 16 bit sequences; groups = 400 random choices of n different sequences and the 16 groups in which all arms have the same bits (so that every level from 0 to n occurs).
Noise: the copies of the same sequences.  A group takes n different arm rows; the rows are dealt out without using one twice, and the deal is repeated 40 times to average over the pairing (the number of independent groups is named).
Writes d3_pool_read.json (read end, axis, thresholds, margins, spread, F for each n) and prints a table."""
import json
import os
import sys
import time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from core3 import ladder
RE = (38.864, 42.864, 46.864)


def load(name="d3_pool.npz"):
    z = np.load(os.path.join(H, name))
    return {k: z[k] for k in z.files}


def pick(z, arm, ps, sc):
    q = (z["w_arm"] == arm) & (np.abs(z["w_ps"] - ps) < 1e-9) & (z["w_scale"] == sc)
    return dict(y=z["y"][q][:, 1:], b=z["lam"][q][:, 1:].round().astype(int), seq=z["w_seq"][q], dead=z["dead"][q], umax=z["umax"][q], hmin=z["hmin"][q])


def noise_free(p0, n, rng, G=400):
    """reads [group, slot, read end] and levels of noise-free groups"""
    m = len(p0["y"])
    idx = np.array([rng.permutation(m)[:n] if n <= m else rng.integers(0, m, n) for _ in range(G)] + [[i] * n for i in range(m)])
    return p0["y"][idx].sum(1), p0["b"][idx].sum(1)


def deal(p, n, rng, times=40):
    """[times, groups, n] row numbers, no row twice within one deal"""
    g = len(p["y"]) // n
    return np.array([rng.permutation(len(p["y"]))[:g * n].reshape(g, n) for _ in range(times)])


def ladder_of(z, arm, ps, n, rng, scales=(1, 2)):
    p0 = pick(z, arm, ps, 0)
    of = {int(s): i for i, s in enumerate(p0["seq"])}
    V0, lv = noise_free(p0, n, rng)
    out = {}
    for j, r in enumerate(RE):
        L = ladder(V0[..., j], lv)
        e = np.exp(-1j * L["theta"])
        rec = dict(read_end=r, theta_deg=float(np.degrees(L["theta"])), thresholds=[float(v) for v in L["c"]], margins=[float(v) for v in L["m"]], levels=[[float(a), float(b)] for a, b in zip(L["lo"], L["hi"])], noise={})
        for sc in scales:
            p = pick(z, arm, ps, sc)
            if not len(p["y"]):
                continue
            nf = p0["y"][[of[int(s)] for s in p["seq"]]][..., j]                    # noise-free partner of every row
            D = deal(p, n, rng)
            v = (p["y"][..., j][D].sum(2) * e).real
            v0 = (nf[D].sum(2) * e).real
            lev = p["b"][D].sum(2)
            dec = (v[..., None] > L["c"]).sum(-1)
            sp = float(np.sqrt(((v - v0) ** 2).mean()))
            near = np.abs(v[..., None] - L["c"]) / L["m"]
            rec["noise"][str(sc)] = dict(arm_rows=len(p["y"]), independent_groups=int(D.shape[1]), slots=int(D.shape[1] * 16), rows_lost=int(np.isfinite(p["dead"]).sum()), spread=sp, F=[float(m / sp) for m in L["m"]], F_min=float(L["m"].min() / sp), wrong_level_per_deal=float((dec != lev).sum() / len(D)),
                                         lowest_right=float(near[dec == lev].min()), speed_with_noise=float(p["umax"].max()), density_min_with_noise=float(p["hmin"].min()))
        out[r] = rec
    best = max(out.values(), key=lambda q: q["noise"]["1"]["F_min"])
    return best, out


if __name__ == "__main__":
    z = load()
    rng = np.random.default_rng(77)
    res = dict(made_by="d3_pool.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), what="ladder read of n equal arms A85, 100 cells per half, from arm rows added")
    for arm in ("A85", "A85S"):
        for ps in (0.85, 0.40):
            p0 = pick(z, arm, ps, 0)
            for sc in (1, 2):
                p = pick(z, arm, ps, sc)
                of = {int(s): i for i, s in enumerate(p0["seq"])}
                d = (p["y"] - p0["y"][[of[int(s)] for s in p["seq"]]])[..., 1]
                b = p["b"]
                m0, m1 = p0["y"][..., 1][p0["b"] == 0].mean(), p0["y"][..., 1][p0["b"] == 1].mean()
                e = np.exp(-1j * np.angle(m1 - m0))
                if arm == "A85":
                    res.setdefault("wave_100", {})["%.2f" % ps] = float(abs(m1 - m0))
                a, c = (d * e).real, (d * e).imag
                print("%-4s %.2f ps scale %d: %d arm rows; wave %.4f; one arm's read noise along the axis: bit 0 %.5f bit 1 %.5f all %.5f, across %.5f; mean shift along the axis bit 0 %+.5f bit 1 %+.5f; largest speed %.3f lowest density %.3f; lost %d" % (
                    arm, ps, sc, len(b), abs(m1 - m0), np.sqrt((a[b == 0] ** 2).mean()), np.sqrt((a[b == 1] ** 2).mean()), np.sqrt((a ** 2).mean()), np.sqrt((c ** 2).mean()), a[b == 0].mean(), a[b == 1].mean(), p["umax"].max(), p["hmin"].min(), np.isfinite(p["dead"]).sum()))
            for n in ((2,) if arm == "A85S" else (2, 3, 7)):
                best, al = ladder_of(z, arm, ps, n, rng)
                key = "%.2f" % ps if arm == "A85" else "A85S %.2f" % ps
                res.setdefault(key, {})["n%d" % n] = dict(best, spread=best["noise"]["1"]["spread"], F_at_the_other_read_ends={str(r): al[r]["noise"]["1"]["F_min"] for r in RE})
                print("%-4s %.2f ps n = %d: read end %.3f theta %.1f, margins %.4f to %.4f; scale 1: spread %.5f F_min %.2f (read ends: %s) wrong levels %.2f of %d; scale 2: spread %.5f F_min %.2f wrong %.2f of %d" % (
                    arm, ps, n, best["read_end"], best["theta_deg"], min(best["margins"]), max(best["margins"]), best["noise"]["1"]["spread"], best["noise"]["1"]["F_min"], " ".join("%.2f" % al[r]["noise"]["1"]["F_min"] for r in RE),
                    best["noise"]["1"]["wrong_level_per_deal"], best["noise"]["1"]["slots"], best["noise"]["2"]["spread"], best["noise"]["2"]["F_min"], best["noise"]["2"]["wrong_level_per_deal"], best["noise"]["2"]["slots"]))
    json.dump(res, open(os.path.join(H, "d3_pool_read.json"), "w", encoding="utf-8"), indent=1)
    print("done", time.strftime("%H:%M:%S"))
