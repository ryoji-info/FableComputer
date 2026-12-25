# -*- coding: utf-8 -*-
"""d3_rows.py (lane C, round 3): arm rows for the predictions of D3 and D4, with the leapfrog program (leap.py), 100 cells per half (the grid step of 3.85 nm is close to that of Part VI's codes), 32 bit, noise drawn anew every 4th step.
usage: d3_rows.py <job> <out stem> <seed>
jobs   pool   A85 and A85S (nominal clocks), both friction times, random bits, rows of 17 slots: 16 bit sequences without noise, the same with noise at scale 1 and 2 (copies: see COP)
       modes  G3's program modes: 8 (or the number given as 4th argument) groups of three arms per mode, friction time and noise scale (1, 2) and without noise
       table  held answers at 41 levels for the widths 1, 1.2088, 0.7912 and for A85S at 1, 1.2088, 0.7912, both friction times (this grid's own tables for the analogue rows)
Every job stores: y [row, slot, read end], lam [row, slot], and per row arm, friction time, width, noise scale, group and what else the job names."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import width, A85, A85S, TAUS, NOM, theta_of
from leap import runl
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
HERE = os.path.dirname(os.path.abspath(__file__))
RE = (38.864, 42.864, 46.864)
N = 100
LAM = np.round(np.arange(41) * 0.025, 6)
WID = (1.0, 1.2088, 0.7912)


def clocks():
    c = json.load(open(os.path.join(HERE, "strip_choice.json"), encoding="utf-8"))
    return {0.85: c["0.85"]["nominal_clock"], 0.40: c["0.40"]["nominal_clock"]}


def the_arm(name, ps, W=1.0):
    d = dict(A85S, A=clocks()[ps]) if name == "A85S" else dict(A85, A=NOM[ps])
    return dict(width(d, W), tau=TAUS[ps])


def _work(a):
    """one chunk of rows in its own process with one thread"""
    what, lam, seed, kw = a
    torch.set_num_threads(1)
    ds = [the_arm(w["arm"], w["ps"], w["W"]) for w in what]
    th = np.array([theta_of(w["scale"], w["W"]) for w in what])
    o = runl(ds, lam, N=N, theta=th, seed=seed, hold=4, every=4, reads=RE, **kw)
    return {k: o[k] for k in ("y", "lam", "umax", "hmin", "dead", "npp", "steps", "seconds")}


def go(what, lam, seed, stem, chunk=200, workers=2, **kw):
    """what: list of dict(arm, ps, W, scale, ...).  Rows are run in chunks of about 200 (they do not act on each other), two chunks at a time, one thread each: the load of one job with two threads."""
    import multiprocessing as mp
    tic = time.time()
    lam = np.array(lam, float)
    parts = np.array_split(np.arange(len(what)), max(1, int(np.ceil(len(what) / chunk))))
    jobs = [([what[i] for i in p], lam[p], seed + 7919 * j, kw) for j, p in enumerate(parts)]
    got = []
    with mp.get_context("spawn").Pool(workers) as pool:
        for j, r in enumerate(pool.imap(_work, jobs)):
            got.append(r)
            print("   chunk %d of %d: %d rows, %d steps, %.0f s, %s" % (j + 1, len(jobs), len(parts[j]), r["steps"], r["seconds"], time.strftime("%H:%M:%S")), flush=True)
    o = {k: np.concatenate([r[k] for r in got]) for k in ("y", "lam", "umax", "hmin", "dead")}
    keys = sorted(set().union(*[w.keys() for w in what]))
    np.savez_compressed(stem + ".npz", y=o["y"], lam=o["lam"], umax=o["umax"], hmin=o["hmin"], dead=o["dead"], reads=RE, **{"w_" + k: np.array([w.get(k, -1) for w in what]) for k in keys})
    print("%s: %d rows of %d slots, %d steps per period, %.0f s (%.4f s per row and slot), rows lost %d, done %s" % (os.path.basename(stem), len(what), lam.shape[1], got[0]["npp"], time.time() - tic, (time.time() - tic) / lam.size, int(np.isfinite(o["dead"]).sum()), time.strftime("%H:%M:%S")), flush=True)
    return o

if __name__ == "__main__":
    job, stem, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rng = np.random.default_rng(seed)
    what, lam = [], []
    if job == "pool":
        COP = {"A85": 6, "A85S": 4}
        for arm in ("A85", "A85S"):
            for ps in (0.85, 0.40):
                bits = rng.integers(0, 2, (16, 17))
                for sc, cop in ((0, 1), (1, COP[arm]), (2, COP[arm])):
                    for c in range(cop):
                        for q in range(16):
                            what.append(dict(arm=arm, ps=ps, W=1.0, scale=sc, seq=q, copy=c))
                            lam.append(bits[q])
    elif job == "modes":
        for ps in (0.85, 0.40):
            for mode in (1, 2):
                for g in range(int(sys.argv[4]) if len(sys.argv) > 4 else 8):
                    s0 = int(g % 2)
                    if mode == 1:
                        p = (np.arange(17) + s0) % 2
                        ab = np.repeat(rng.integers(0, 2, (2, 9)), 2, 1)[:, (g // 2) % 2:][:, :17]
                    else:
                        p = ((np.arange(17) + g) // 4 + s0) % 2
                        ab = rng.integers(0, 2, (2, 17))
                    for sc in (0, 1, 2):
                        for k, b in zip((0, 1, 2), (ab[0], ab[1], p)):
                            what.append(dict(arm="A85", ps=ps, W=1.0, scale=sc, mode=mode, group=g, member=k))
                            lam.append(b)
    elif job == "table":
        for arm in ("A85", "A85S"):
            for ps in (0.85, 0.40):
                for W in WID:
                    for l in LAM:
                        what.append(dict(arm=arm, ps=ps, W=W, scale=0))
                        lam.append([l] * 3)
    else:
        raise SystemExit("job?")
    go(what, lam, seed + 1000, stem)
