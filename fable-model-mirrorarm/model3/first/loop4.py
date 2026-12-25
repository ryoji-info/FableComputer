# -*- coding: utf-8 -*-
"""A loop from the read of a slot to the level of the next slot (for plan 3, section 2.3; no set of this part uses it).  Written 24 December 2026.
The step programs run in chunks of 800 steps (4.043 units).  After every chunk they call after(n, reader).  Between the read end of a slot (42.864) and the edge of the levels (51.0) lie 8.136 units, so at least two chunks end there.
run_loop reads the slot at the first of them, calls decide(k, y) and writes the levels of slot k + 1 into job.LV before the edge begins.

  r = run_loop(card4.run, job, decide)         decide(k, y): k the slot, y[row] the outputs at 42.864 (complex; Z of an arm A85, S of an arm A85S)
                                                returns None (levels as they stand in the rows) or lam[row] for slot k + 1; NaN = leave this row as it is
  r["read"][k]  the outputs that decide saw;  job.rows[row]["lam"]  the levels that were really set (also job.LV)
test: loop4.py cpu (processor) | loop4.py card (only through with_gpu.py): rows whose levels are known from the start against the same rows whose levels are written slot by slot"""
import json
import os
import sys
import time

import numpy as np

import cell4 as M


class SlotRead:
    """output of one slot at one read end in the middle of a run: the same algebra as cell4.finish"""

    def __init__(self, job, e=1):
        self.job, self.e, self.strip = job, e, job.NY == 7; self.c = None if self.strip else M.clock_phasors(job).reshape(len(M.TR5), job.nslots, 4)

    def __call__(self, R, k):
        j = self.job; i = self.e * j.nslots + k; n = R.n[i]; A = 2j * (R.S1[i] - R.S0[i] / n * R.E1[i]) / n
        if self.strip:
            return (A[:, 5] - A[:, 6]) / 2
        s = 1j * M.W0; nh = M.nuh(s) * s; y = []
        for end, x, col in (("right", -1, 0), ("left", 0, 1)):
            m, K, hs = (v[:, k] for v in j.wall_state(end)); mK = m * K; a = (j.RV[:, :, x] @ self.c[self.e, k]) * np.where(j.formV, 1.0, mK) / mK; y.append((A[:, col] - m / hs * nh * a) / (mK + m / hs * nh))
        return (y[0] - y[1]) / 2


def run_loop(run, job, decide, e=1, **kw):
    read, seen, st = SlotRead(job, e), [], dict(k=0); t0 = lambda k: job.Tset + k * M.SLOT

    def after(n, R):
        k = st["k"]; t = n * job.dt
        if k >= job.nslots or t < t0(k) + M.TR5[e] - 1e-9:
            return False
        assert t < t0(k) + 51.0, "the stop comes after the edge of the levels has begun"
        st["k"] += 1; y = read(R, k); seen.append(y); lam = decide(k, y)
        if lam is None or k + 1 >= job.nslots:
            return False
        for b, x in enumerate(np.asarray(lam, float)):
            if np.isfinite(x):
                r = job.rows[b]; assert 0 <= x <= 1 and r["lam"] is not None; r["lam"] = list(r["lam"]); r["lam"][k + 1] = float(x); job.LV[b, k + 1] = 0.0
                for f, lv in ((1 - x, r["lv0"]), (x, r["lv1"])):
                    for el, a in lv.items():
                        job.LV[b, k + 1, job.cell.gates.index(el)] += f * a
        return True
    r = run(job, after=after, **kw); r["read"] = np.array(seen); return r


def test(run, name):
    from arms4 import ARM
    out = []; lam = [[0.0, 1.0, 1.0, 0.0, 0.35], [1.0, 0.0, 0.7, 1.0, 0.0], [0.0, 0.0, 1.0, 0.15, 1.0]]
    for arm, clk, key in (("A85", 0.185, "Z"), ("A85S", 0.260, "S")):
        a = ARM[arm]; rows = lambda known: [a.row(clk, lam=x if known else [x[0]] + [0.5] * 4, noise=nz, seed=5930000000 + i) for i, (x, nz) in enumerate(zip(lam, (0.0, 1.0, 2.0)))]
        r1 = run(M.Job(a.cell(), rows(True), "G", nslots=5)); job = M.Job(a.cell(), rows(False), "G", nslots=5); r2 = run_loop(run, job, lambda k, y: [x[k + 1] for x in lam] if k < 4 else None)
        d = dict(program=name, arm=arm, levels_set_right=[r["lam"] for r in job.rows] == lam, largest_difference_of_the_outputs=float(np.abs(r1[key] - r2[key]).max()), of_the_state=float(np.abs(r1["state"] - r2["state"]).max()), read_in_the_loop_against_the_read_at_the_end=float(np.abs(r2["read"].T - r2[key][:, 1]).max()), slots_read=len(r2["read"])); out.append(d); print(json.dumps(d), flush=True)
    f = os.path.join(M.HERE, "loop_test_%s.json" % name); json.dump(dict(rows=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(f, "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "cpu":
        import sim4
        test(sim4.run, "cpu")
    else:
        import card4
        test(card4.run, "card")
