# -*- coding: utf-8 -*-
"""u3_points.py (lane pump, U3): the reader of the pumped unit at its own operating points, counted tap by tap.  In-model, one program (Part IV's circuit, my integrator; one line with Part IV's own).
As u3_counts.py (random ternary taps, thresholds one after another, hot arms, the pair's own noise), and:
  fixed error   one value per tap, the same in all its decisions: normal, lane design's middle budget, 0.177 / 0.205 (no trim) or 0.067 / 0.077 steps (trimmed) for 16 cells x root(K / 16)
  vote of three three decisions at every threshold, really run, each with new noise of the arms and of the pair
Reads are wrong if any of their n thresholds is.
usage: python u3_points.py <job>   jobs: main, more, unit ; written: u3_points_<job>.json"""
import json
import math
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import pumplib as pl
import seqlib as sq
import u3_counts as u3

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = {"trimmed": {"0.85": 0.067, "0.40": 0.077}, "no trim": {"0.85": 0.177, "0.40": 0.205}, "none": {"0.85": 0.0, "0.40": 0.0}}
T0 = time.time()
ROWS = []


def point(job, f, K, m, V, p, N, votes, budget, B, seed, engine="fast", block=4000):
    r0 = u3.tune(V, p, 1.5)
    u = np.exp(1j * math.radians(r0["phi0_deg"]))
    c = u3.seqc(V, p, 1.5, N, m)
    sp, fx = u3.HOT[f] * math.sqrt(K), FIX[budget][f] * math.sqrt(K / 16)
    ref = sq.run_seq(c, u3.IC[f] * u * np.ones((min(3, K * votes), 1)), noise=0.0, engine=engine)[:, 0]
    ax = ref[-1]
    w1 = n1 = w = n = rd = wr = 0
    vw = vn = vr = 0
    low = 9.9
    for b in range(0, B, block):
        rng = np.random.default_rng([8, seed, b])
        cnt, nz = u3.taps(K, block, rng)
        th, use = u3.ladder(nz, K)
        mg = cnt[None, :] - th
        S = np.repeat((mg + fx * rng.standard_normal(block)[None, :]) * u3.IC[f], votes, 0).astype(complex)
        S += sp * u3.IC[f] * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
        z = sq.run_seq(c, S * u, noise=1.0, engine=engine, seed=seed * 1000003 + b)
        d = (z * np.conj(ax)).real > 0
        low = min(low, float(np.abs(z).min()))
        t = mg > 0
        e = (d[::votes] != t) & use
        o = use & (np.abs(mg) == 1)
        w += int(e.sum()); n += int(use.sum()); w1 += int((e & o).sum()); n1 += int(o.sum()); rd += block; wr += int(e.any(0).sum())
        if votes > 1:
            y = d.reshape(K, votes, block).sum(1) * 2 > votes
            e = (y != t) & use
            vw += int(e.sum()); vn += int(use.sum()); vr += int(e.any(0).sum())
    s, lo, hi = pl.wrong_share(w1, n1)
    pr = math.hypot(r0["sigma_uA"] / math.sqrt(m) / (u3.IC[f] * 1e3), sp)
    Fx = 1 / math.hypot(pr, fx)
    q = dict(job=job, friction_ps=f, K=K, m=m, V=V, pump=p, slots=N, votes=votes, budget=budget, fixed_steps=fx, engine=engine, seed=seed, reads=rd, wrong_reads_single=wr, decisions=n, wrong_single=w, one_count=[w1, n1], share=s, interval=[lo, hi], F_counted=pl.F_of(w1, n1), F_expected=Fx, share_expected=0.5 * math.erfc(Fx / math.sqrt(2)),
             vote=dict(wrong=vw, decisions=vn, wrong_reads=vr) if votes > 1 else None, lowest_level_mV=low * 1e3, level_of_one_count_mV=float(abs(ax) * 1e3), sigma_uA=r0["sigma_uA"], bound_reads=3.0 / rd)
    ROWS.append(q)
    print("%s ps, taps of %d, m %.2f, %.2f V %2.0f %%, %d slot(s), %-8s %-4s: %d of %d reads wrong, %d of %d decisions (one count away: %d of %d = %.2g ; expected %.2g, F %.2f)%s ; %.0f mV, lowest %.0f ; %.0f s" % (
        f, K, m, V, 100 * p, N, budget, engine, wr, rd, w, n, w1, n1, s, q["share_expected"], Fx, " ; vote of three: %d of %d decisions, %d of %d reads" % (vw, vn, vr, rd) if votes > 1 else "", abs(ax) * 1e3, low * 1e3, time.time() - T0), flush=True)
    json.dump(dict(what=__doc__.split("\n")[0], rows=ROWS), open(os.path.join(HERE, "u3_points_%s.json" % job), "w"), indent=1)


if __name__ == "__main__":
    job = sys.argv[1]
    if job == "main":
        point(job, "0.85", 4, 1.25, 0.94, 0.38, 1, 1, "trimmed", 40000, 1)
        point(job, "0.40", 4, 1.25, 0.94, 0.42, 2, 1, "trimmed", 40000, 2)
        point(job, "0.85", 4, 1.25, 0.94, 0.42, 2, 1, "no trim", 20000, 3)
        point(job, "0.40", 4, 1.25, 0.94, 0.42, 2, 3, "no trim", 12000, 4)
        point(job, "0.40", 4, 1.25, 0.94, 0.38, 1, 3, "trimmed", 20000, 5)
    if job == "more":
        point(job, "0.85", 2, 2.5, 0.94, 0.38, 1, 1, "trimmed", 40000, 11)
        point(job, "0.40", 2, 2.5, 0.94, 0.38, 1, 1, "trimmed", 40000, 12)
        point(job, "0.40", 4, 1.25, 0.94, 0.25, 1, 3, "trimmed", 20000, 13)
        point(job, "0.40", 4, 1.25, 0.94, 0.38, 1, 1, "trimmed", 4000, 14, engine="p4", block=1000)
    if job == "unit":                                                          # the points that u4_table.py uses
        point(job, "0.85", 2, 2.5, 0.94, 0.25, 1, 1, "trimmed", 40000, 21)
        point(job, "0.40", 2, 2.5, 0.94, 0.40, 2, 1, "trimmed", 40000, 22)
        point(job, "0.40", 4, 1.25, 0.94, 0.44, 2, 1, "trimmed", 24000, 23)
        point(job, "0.85", 2, 2.5, 0.94, 0.30, 1, 1, "no trim", 20000, 24)
        point(job, "0.40", 2, 2.5, 0.94, 0.42, 2, 1, "no trim", 20000, 25)
        point(job, "0.40", 2, 2.5, 0.94, 0.40, 2, 1, "trimmed", 2000, 26, engine="p4", block=1000)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
