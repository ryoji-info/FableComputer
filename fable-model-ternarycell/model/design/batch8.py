# -*- coding: utf-8 -*-
"""batch8.py (lane design, Part VIII round 1): runs groups of arm rows of the sets of PLAN8 Section 2 in the design program (leap8.py), in chunks of a few groups, each chunk one worker process with one thread, and stores every chunk at once.
Usage: python batch8.py <processes> <job> [<job> ...]       job = set:test:scale:first group:number of groups   (test 0 tuning, 1 test rows; scale 0 without noise)
Stored: rows\\<set>_t<test>_s<scale>_g<first>.npz with y [row, slot, read] and what every arm row was.  A chunk whose file exists is not run again.
Noise seed: 1000000 * set number + 100000 * test + 10000 * (10 * scale) ... see seed_of."""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "rows")
CH = 3                                                                             # groups per chunk


def seed_of(no, test, scale, g0):
    return 100000000 * no + 10000000 * test + 100000 * int(round(10 * scale)) + g0


def path_of(name, test, scale, g0):
    return os.path.join(OUT, "%s_t%d_s%g_g%04d.npz" % (name, test, scale, g0))


def table(ps):
    import json
    from scipy.interpolate import PchipInterpolator
    d = json.load(open(os.path.join(HERE, "clock_table8.json")))[str(ps)]
    return dict(g1=d["g_1"], g2=d["g_2"], G=PchipInterpolator(d["u"], d["g"]))


def work(job):
    name, test, scale, g0, ng = job
    f = path_of(name, test, scale, g0)
    if os.path.exists(f):
        return "%s exists" % os.path.basename(f)
    import torch
    torch.set_num_threads(1)
    sys.path.insert(0, HERE)
    from leap8 import H, L, row, run8
    from sets8 import SETS, draw, fr
    ps = fr(name)
    tab = table(ps) if name[:2] in ("B2", "A8") else None
    rows, meta = [], dict(group=[], cell=[], arm=[], eps=[], hi=[], t=[], q=[], g=[])
    for g in range(g0, g0 + ng):
        d = draw(name, test, g, tab)
        for c in range(16):
            for a in (0, 1):
                lv = np.where(d["hi"][c, a][:, None] == 1, np.array(H)[None], np.array(L)[None])
                rows.append(row(ps, lv, d["g"][c], "PN"[a], d["eps"][c, a], scale=scale))
                for k, v in dict(group=g, cell=c + 1, arm=a, eps=d["eps"][c, a], hi=d["hi"][c, a], t=d["t"][c], q=d["q"][c], g=d["g"][c]).items():
                    meta[k].append(v)
    o = np.argsort([r["eps"] for r in rows], kind="stable")                         # rows of one length together (leap8's noise needs it)
    rows = [rows[i] for i in o]
    meta = {k: np.array(v)[o] for k, v in meta.items()}
    r = run8(rows, seed=seed_of(SETS[name], test, scale, g0))
    np.savez(f + ".tmp.npz", y=r["y"], umax=r["umax"], hmin=r["hmin"], dead=r["dead"], scale=scale, seed=seed_of(SETS[name], test, scale, g0), npp=r["npp"], seconds=r["seconds"], **meta)
    os.replace(f + ".tmp.npz", f)
    return "%s: %d rows, %.0f s, lost %d, largest speed %.3f, lowest density %.3f" % (os.path.basename(f), len(rows), r["seconds"], int(np.isfinite(r["dead"]).sum()), r["umax"].max(), r["hmin"].min())


if __name__ == "__main__":
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[v] = "1"
    import multiprocessing as mp
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for a in sys.argv[2:]:
        name, test, scale, g0, n = a.split(":")
        g0, n = int(g0), int(n)
        jobs += [(name, int(test), float(scale), g, min(CH, g0 + n - g)) for g in range(g0, g0 + n, CH)]
    t = time.time()
    with mp.get_context("spawn").Pool(int(sys.argv[1]), maxtasksperchild=8) as p:
        for i, s in enumerate(p.imap(work, jobs)):
            print("%s  %d of %d, %.0f s  %s" % (time.strftime("%H:%M:%S"), i + 1, len(jobs), time.time() - t, s), flush=True)
    print("done", time.strftime("%H:%M:%S"), flush=True)
