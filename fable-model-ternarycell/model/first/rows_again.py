# -*- coding: utf-8 -*-
"""Stored rows of the sets once more, in another batch and through the reference engine.  Written 27 December 2026.
usage: rows_again.py fast      a sample of stored rows (every set, every kind of row) run again with fast8.py in one mixed batch: a row must not hang on its neighbours in the batch       -> rows_again.json
       rows_again.py slow [new]    four of them once more with sim8.py (Part VII's step), fed with the same smoothed random numbers                                                            -> rows_again_slow.json
Everything a row needs is taken from its file (levels, factors, seed, noise scale, friction, clock, length error)."""
import json
import os
import sys
import time

import numpy as np

import rows8 as W
from rows8 import A, HERE, M, fast8, now

SETS = ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40"); WHATS = ("tune_nf", "tune_n1", "test_n1", "test_n2", "twin_nf")
engine = lambda r: A.row(r["kind"], r["levels"], r["g"], "%.2f" % r["friction_ps"], eps=r["eps"], noise=r["noise_scale"], seed=r["seed"] or 0, clock=r["clock"])


def sample(per=2, seed=1):
    rng = np.random.default_rng(seed); out = []
    for s in SETS:
        for w in WHATS:
            f = W.files(s, w)
            for k in rng.choice(len(f), min(per, len(f)), replace=False) if f else []:
                rows = W.load(f[k])["rows"]; out.append(dict(rows[int(rng.integers(len(rows)))], _file=os.path.relpath(f[k], W.ROWS)))
    return out


def fast():
    pick = sample(); out, t0 = [], time.time(); todo = {}
    for r in pick:
        todo.setdefault(r["eps"], []).append(r)
    for eps, rows in todo.items():
        for i in range(0, len(rows), 32):
            part = rows[i:i + 32][::-1]; q = fast8.run(A.job([engine(r) for r in part], eps=eps), start="zero", every=True)          # noise-free rows run from time 0 here
            for n, r in enumerate(part):
                out.append(dict(file=r["_file"], set=r["set"], what=r["what"], group=r["group"], cell=r["cell"], kind=r["kind"], largest_difference_of_y=float(np.abs(q["S"][n] - r["y"]).max()), speed=float(abs(q["umax"][n] - r["umax"])), density=float(abs(q["hmin"][n] - r["hmin"]))))
    m = max(e["largest_difference_of_y"] for e in out); u = max(max(e["speed"], e["density"]) for e in out); d = dict(passed=bool(m < 2e-12 and u < 2e-12), detail="%d stored rows (two of every kind of row of %d sets) run again in mixed batches in another order: largest difference of an output %.1e, of the largest speed or lowest density %.1e (stored with 12 digits)" % (len(out), len({e["set"] for e in out}), m, u), rows=out, time=now(), seconds=time.time() - t0); W.dump(d, os.path.join(HERE, "rows_again.json"), indent=1); print(d["detail"], d["passed"], "%.0f s" % d["seconds"])


def slow(new=False):
    """sim8.py takes its noise from cell8.draw and smooths it itself; here its method noise() is given the numbers of fast8.Noise"""
    import sim8
    pick = [next(r for r in sample(1, 2) if r["set"] == s and r["what"] == w) for s, w in (("S-SG-85", "test_n1"), ("S-SG-40", "test_n2"), ("B2-SG-40", "test_n1"), ("A8-85", "test_n1"))] if new else [r for r in sample(1, 2) if r["what"] in ("tune_n1", "test_n2") and r["eps"] == 0][:4]; job = A.job([engine(r) for r in pick]); N = fast8.Noise(job, "numpy", 10)

    class Same(sim8.Sim):
        block = None

        def noise(self, p):
            i = self.n // self.job.hold
            if self.block is None or i // 10 != self.k:
                self.k = i // 10; self.block = N.next().copy()
            s = [self.block[i % 10, f].T for f in range(3)]; j = self.job; r2 = self.h / p["m"]; F = s[0] * j.aF * np.sqrt((self.itau + self.kf / p["m"]) * r2)
            return s[2] * j.aI, F / r2, s[1] * j.aP * np.sqrt(r2), np.zeros(j.B)
    t0 = time.time(); s = Same(job); R = M.Reader(job.reads, shape=(job.B, job.NY)); s.go(None, (R,)); q = M.finish(job, R); out = [dict(file=r["_file"], cell=r["cell"], kind=r["kind"], largest_difference_of_y=float(np.abs(q["S"][n, :3] - r["y"]).max()), speed=float(abs(s.umax[n] - r["umax"])), density=float(abs(s.hmin[n] - r["hmin"]))) for n, r in enumerate(pick)]
    m = max(e["largest_difference_of_y"] for e in out); d = dict(passed=bool(m < 2e-12), detail="%d stored rows with noise through sim8.py with the same random numbers: largest difference %.1e" % (len(out), m), rows=out, time=now(), seconds=time.time() - t0); W.dump(d, os.path.join(HERE, "rows_again_slow_new.json" if new else "rows_again_slow.json"), indent=1); print(d["detail"], d["passed"], "%.0f s" % d["seconds"])


if __name__ == "__main__":
    globals()[sys.argv[1]](*([True] if sys.argv[2:] == ["new"] else []))
