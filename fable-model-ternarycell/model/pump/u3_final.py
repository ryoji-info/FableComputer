# -*- coding: utf-8 -*-
"""u3_final.py (lane pump, U3): the reader pairs that the energy table uses (u4_energy2.py), counted.  In-model, one program (Part IV's circuit, my integrator).
The pair is cut for the arms that hang on it (conductance and capacitance from lane physics' kinetic runs; supply 30 mV below its own threshold): m 1 on a tap of 4 cells, m 2 on a tap of 2.
direct   random ternary taps, thresholds one after another, every decision of a vote really run; hot arms' noise new in every decision; one fixed error per tap (lane design's middle budget, trimmed or not)
raised   the same single decision one count from the threshold with every noise doubled in size (four times in power, the pair's and the arms'), no fixed error: twice the F of that count is the F at the true noise, if the decision is a normal one
usage: python u3_final.py ; written: u3_final.json, printed: u3_final.out"""
import json
import math
import os
import time

import numpy as np
from scipy.stats import norm

import pumplib as pl
import seqlib as sq
import u3_counts as u3
import u4_energy2 as E
import u4_points as up

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
out = dict(what=__doc__.split("\n")[0], direct=[], raised=[])
CELL = {f: up.reader_cell(f)[0] for f in ("0.85", "0.40")}


def setup(f, K, p, N):
    q = E.pt(f, K, p, N)
    c = u3.seqc(q["V"], p, 1.5, N, E.MK[K])
    return q, c, np.exp(1j * math.radians(q["phi0_deg"])), CELL[f]


def direct(f, K, p, N, votes, trim, B, seed):
    q, c, u, kw = setup(f, K, p, N)
    ax = sq.run_seq(c, u3.IC[f] * u * np.ones((min(3, K * votes), 1)), noise=0.0, **kw)[-1, 0]
    sp, fx = u3.HOT[f] * math.sqrt(K), E.FIX[trim][f] * math.sqrt(K / 16)
    w1 = n1 = wr = vr = v1 = 0
    low = 9.9
    for b in range(0, B, 4000):
        rng = np.random.default_rng([10, seed, b])
        cnt, nz = u3.taps(K, 4000, rng)
        th, use = u3.ladder(nz, K)
        mg = cnt[None, :] - th
        S = np.repeat((mg + fx * rng.standard_normal(4000)[None, :]) * u3.IC[f], votes, 0).astype(complex)
        S += sp * u3.IC[f] * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
        z = sq.run_seq(c, S * u, noise=1.0, seed=seed * 1000003 + b, **kw)
        d = (z * np.conj(ax)).real > 0
        low = min(low, float(np.abs(z).min()))
        t, o = mg > 0, use & (np.abs(mg) == 1)
        x = (d[::votes] != t) & use
        w1 += int((x & o).sum()); n1 += int(o.sum()); wr += int(x.any(0).sum())
        y = ((d.reshape(K, votes, 4000).sum(1) * 2 > votes) != t) & use
        vr += int(y.any(0).sum()); v1 += int(y.sum())
    o = E.unit(f, K, p, N, votes, trim)
    e = dict(friction_ps=f, K=K, m=E.MK[K], pump=p, slots=N, votes=votes, trimmed=trim, reads=B, wrong_reads=vr, wrong_reads_first_decision_alone=wr, one_count_first_decision=[w1, n1], share_expected=o["wrong_per_one_count_decision"], F_expected=o["F_of_a_decision"], level_of_one_count_mV=float(abs(ax) * 1e3), lowest_level_mV=low * 1e3)
    out["direct"].append(e)
    print("direct: %s ps, taps of %d, m %.0f, %2.0f %%, %d slot(s), vote of %d, %-8s: %d of %d taps read wrongly ; first decision alone %d (one count away %d of %d) ; expected F %.2f ; level %.0f mV, lowest %.0f ; %.0f s" % (f, K, E.MK[K], 100 * p, N, votes, "trimmed" if trim else "no trim", vr, B, wr, w1, n1, o["F_of_a_decision"], abs(ax) * 1e3, low * 1e3, time.time() - T0), flush=True)
    json.dump(out, open(os.path.join(HERE, "u3_final.json"), "w"), indent=1)


def raised(f, K, p, N, B, seed, x=2.0):
    q, c, u, kw = setup(f, K, p, N)
    ax = sq.run_seq(c, u3.IC[f] * u * np.ones((1, 1)), noise=0.0, **kw)[0, 0]
    sp = u3.HOT[f] * math.sqrt(K)
    k = 0
    for b in range(0, B, 8000):
        rng = np.random.default_rng([11, seed, b])
        s = np.where(np.arange(8000) % 2 == 0, 1.0, -1.0)
        S = u3.IC[f] * (s + x * sp * (rng.standard_normal(8000) + 1j * rng.standard_normal(8000))) * u
        z = sq.run_seq(c, S[None], noise=x * x, seed=seed * 1000033 + b, **kw)[0]
        k += int(((z * np.conj(ax)).real * s < 0).sum())
    F, F0, F1 = pl.F_of(k, B)
    Fx = 1 / math.hypot(q["sigma_uA"] / math.sqrt(E.MK[K]) / (u3.IC[f] * 1e3), sp)
    e = dict(friction_ps=f, K=K, m=E.MK[K], pump=p, slots=N, noise_size=x, wrong=k, decisions=B, F_measured=x * F, F_interval=[x * F0, x * F1], F_linear_method=Fx)
    out["raised"].append(e)
    print("raised noise: %s ps, taps of %d, %2.0f %%, %d slot(s): %d of %d wrong at twice the noise, so F %.2f (%.2f to %.2f) at the true noise ; the linear method has %.2f ; %.0f s" % (f, K, 100 * p, N, k, B, x * F, x * F0, x * F1, Fx, time.time() - T0), flush=True)
    json.dump(out, open(os.path.join(HERE, "u3_final.json"), "w"), indent=1)


def best(f, K, trim):
    o = E.choose(f, K, trim)
    return o["pump"], o["slots_per_decision"], o["votes"]


for i, (f, K, n) in enumerate((("0.85", 4, 40000), ("0.40", 4, 40000), ("0.85", 2, 240000), ("0.40", 2, 40000))):
    p, N, v = best(f, K, True)
    raised(f, K, p, N, n, i + 1)
for i, (f, K, trim, n) in enumerate((("0.85", 2, True, 40000), ("0.40", 2, True, 20000), ("0.85", 4, True, 20000), ("0.40", 4, True, 20000), ("0.85", 2, False, 40000), ("0.40", 2, False, 20000))):
    p, N, v = best(f, K, trim)
    direct(f, K, p, N, v, trim, n, i + 1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))