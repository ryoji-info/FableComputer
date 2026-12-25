# -*- coding: utf-8 -*-
"""t_pool200.py (lane C, round 3): check of the grid behind D3: arm rows A85 with noise at scale 1 on 200 cells per half (leapfrog program), both friction times: 8 bit sequences without noise and 3 copies of each with noise.
Two processes with one thread each.  Prints one arm's noise along the axis, the wave, and the ladder read of two and three arms, beside the numbers of the pool on 100 cells.  usage: t_pool200.py <out stem> <seed>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_rows import the_arm, theta_of, runl, torch, RE, HERE
from d3_pool import pick, ladder_of


def work(a):
    what, lam, seed = a
    torch.set_num_threads(1)
    o = runl([the_arm(w["arm"], w["ps"]) for w in what], lam, N=200, theta=np.array([theta_of(w["scale"], 1.0) for w in what]), seed=seed, hold=4, every=4, reads=RE)
    print("   %.2f ps: %d rows, %d steps, %.0f s, %s" % (what[0]["ps"], len(what), o["steps"], o["seconds"], time.strftime("%H:%M:%S")), flush=True)
    return {k: o[k] for k in ("y", "lam", "umax", "hmin", "dead")}


if __name__ == "__main__":
    import multiprocessing as mp
    stem, seed = sys.argv[1], int(sys.argv[2])
    rng = np.random.default_rng(seed)
    jobs, W = [], []
    for ps in (0.85, 0.40):
        bits = rng.integers(0, 2, (8, 17))
        what = [dict(arm="A85", ps=ps, W=1.0, scale=sc, seq=q, copy=c) for sc, cop in ((0, 1), (1, 3)) for c in range(cop) for q in range(8)]
        jobs.append((what, np.array([bits[w["seq"]] for w in what], float), seed + 10 + len(jobs)))
        W += what
    with mp.get_context("spawn").Pool(2) as pool:
        got = pool.map(work, jobs)
    z = {k: np.concatenate([r[k] for r in got]) for k in got[0]}
    z.update({"w_" + k: np.array([w[k] for w in W]) for k in W[0]})
    np.savez_compressed(os.path.join(HERE, stem + ".npz"), **z)
    pr = json.load(open(os.path.join(HERE, "d3_pool_read.json"), encoding="utf-8"))
    r2 = np.random.default_rng(3)
    for ps in (0.85, 0.40):
        p0, p = pick(z, "A85", ps, 0), pick(z, "A85", ps, 1)
        d = (p["y"] - p0["y"][p["seq"]])[..., 1]
        m0, m1 = p0["y"][..., 1][p0["b"] == 0].mean(), p0["y"][..., 1][p0["b"] == 1].mean()
        a = (d * np.exp(-1j * np.angle(m1 - m0))).real
        print("%.2f ps, 200 cells: %d rows with noise; wave %.4f (100 cells %.4f); noise of one arm along the axis: bit 0 %.5f, bit 1 %.5f, all %.5f (chance %.1f percent); largest speed %.3f lowest density %.3f, lost %d" % (
            ps, len(a), abs(m1 - m0), pr["wave_100"]["%.2f" % ps], np.sqrt((a[p["b"] == 0] ** 2).mean()), np.sqrt((a[p["b"] == 1] ** 2).mean()), np.sqrt((a ** 2).mean()), 100 / np.sqrt(2 * a.size), p["umax"].max(), p["hmin"].min(), np.isfinite(p["dead"]).sum()))
        for n in (2, 3):
            b, al = ladder_of(z, "A85", ps, n, r2, scales=(1,))
            q = pr["%.2f" % ps]["n%d" % n]
            print("   %d arms: read end %.3f, smallest margin %.4f (100 cells %.4f), spread %.5f (%.5f), F %.1f (%.1f), wrong levels %.2f of %d" % (n, b["read_end"], min(b["margins"]), min(q["margins"]), b["noise"]["1"]["spread"], q["noise"]["1"]["spread"], b["noise"]["1"]["F_min"], q["noise"]["1"]["F_min"], b["noise"]["1"]["wrong_level_per_deal"], b["noise"]["1"]["slots"]))
    print("done", time.strftime("%H:%M:%S"))
