# -*- coding: utf-8 -*-
"""u3_counts.py (lane pump, U3): counted decisions of a pumped pair that reads a tap of 1, 2 or 4 ternary cells.  In-model, one program (Part IV's circuit; engine 'fast' = my integrator, 'p4' = Part IV's released integrator).
What a run is: one tap with K random trits (-1, 0, +1; at least one not zero) and random signs of the bursts.  Its count c has the parity of n, the number of its non-zero cells.
A ladder in time: one pair on the tap takes the thresholds one after another, decision k with the seed  (c - threshold_k) x (one count) + the arms' noise (new in every decision, along and across the axis).
Thresholds: n even -3 -1 +1 +3 (K = 4), -1 +1 (K = 2); n odd -2 0 +2 (+4 idle), 0 (+2 idle); K = 1: 0.  Counted are the n thresholds that lie between valid counts.  Valid counts are two apart, so the nearest one is one count from a threshold.
One count = the current of a held strip (physics lane, field calculation): 80.38 uA (0.85 ps) and 54.21 uA (0.40 ps), the same for every K.  Arms' noise per decision: 'hot' 0.02776 / 0.04134 steps x root K (physics lane, one-period read),
'codes' the spreads of the two codes for K = 1, 2, 4 (COMPARE8.md, sign input, mean of both codes).  The pair's own noise: Part IV's, 353 K, full shot noise.
m: factor of a smaller pair.  N: slots of 14.49 ps per decision.  Ways to use the time: A Part IV's bias (0.94 V, 25 %) with an edge as long as the time allows; B the pump raised so that the wave grows slowly; C one-slot decisions repeated, majority.
Pause between two decisions: 2.1 ps between the end of the fall and the start of the next rise.
usage: python u3_counts.py <job name> ; written: u3_counts_<job>.json (one entry per case, with counts, reads, seeds)"""
import json
import math
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import pumplib as pl
import seqlib as sq

HERE = os.path.dirname(os.path.abspath(__file__))
IC = {"0.85": 80.38176798418706e-3, "0.40": 54.20995043857972e-3}               # mA peak per count (p3_field8.json: held_current_uA_per_count)
HOT = {"0.85": 0.02775637324973968, "0.40": 0.04134127305265749}                # steps, one cell (p2_noise_summary.json)
CODES = {"0.85": {1: (0.0148, 0.0147), 2: (0.0209, 0.0206), 4: (0.0301, 0.0292)}, "0.40": {1: (0.0207, 0.0201), 2: (0.0291, 0.0287), 4: (0.0413, 0.0408)}}   # COMPARE8.md, R-SG
T0 = time.time()
TUNE = {}


def tune(V, p, E):
    """best phase of the seed for this bias and edge, and the noise by the linear method"""
    key = (V, p, E)
    if key not in TUNE:
        import pairfast as pf
        c = pl.case(V=V, p=p, E=E, tc=3.0 + E / 2, tr=3.0 + E + 30.0)
        P = pf.Pair(1, dt=0.005)
        acc, per, t100 = 0.0, int(round(1 / pf.FD / 0.005)), None
        for k in range(int(c["tr"] / 0.005)):
            tm = (k + 0.5) * 0.005
            P.step(pl.supply(c, tm), -0.0542 * math.cos(pf.W * tm))
            acc = acc + P.odd()[0] * np.exp(-1j * pf.W * (k + 1) * 0.005)
            if (k + 1) % per == 0:
                if abs(acc) * 2 / per > 0.09:
                    t100 = (k + 1) * 0.005
                    break
                acc = 0.0
        c["tr"] = t100 or c["tr"]
        r = pl.linear(c, B=2000, eps=1e-6, seed=17)
        r["t90mV"] = (t100 or float("nan")) - 3.0
        TUNE[key] = r
    return TUNE[key]


def seqc(V, p, E, N, m):
    return sq.seq_case(V=V, p=p, E=E, Eoff=1.5, tr0=E / 2 + 1.25, off=E / 2 + 0.75 + 2.1, T=N * sq.SLOT, m=m)


def taps(K, B, rng):
    t = rng.integers(-1, 2, (B, K))
    bad = (t != 0).sum(1) == 0
    while bad.any():
        t[bad] = rng.integers(-1, 2, (int(bad.sum()), K))
        bad = (t != 0).sum(1) == 0
    q = rng.integers(0, 2, (B, K)) * 2 - 1
    return (t * q).sum(1), (t != 0).sum(1)


def ladder(n, K):
    """thresholds [K, runs] and which of them count"""
    k = np.arange(K)[:, None]
    even = {4: -3, 2: -1, 1: 0}[K]
    odd = {4: -2, 2: 0, 1: 0}[K]
    th = np.where(n % 2 == 0, even, odd)[None, :] + 2 * k
    return th, np.abs(th) <= n - 1


def one(job, f, K, m, N, way, V, p, E, B, arms="hot", engine="fast", repeat=1, seed=1, block=4000, dphi=0.0, scale=1.0, note=""):
    """scale: factor on the seed (e.g. the arms load the strip)"""
    r0 = tune(V, p, E)
    u = np.exp(1j * math.radians(r0["phi0_deg"]))
    c = seqc(V, p, E, N, m)
    sp = HOT[f] * math.sqrt(K) if arms == "hot" else (float(np.mean(CODES[f][K])) if arms == "codes" else 0.0)
    ref = sq.run_seq(c, IC[f] * u * np.ones((min(K * repeat, 3), 1)), noise=0.0, engine=engine)[:, 0]     # plus one count, noise-free
    ax = ref[-1]
    tot = dict(reads=0, wrong_reads=0, decisions=0, wrong=0, by_margin={})
    votes = {}
    lows = []
    for b in range(0, B, block):
        n_ = min(block, B - b)
        rng = np.random.default_rng([20261227, seed, b])
        cnt, nz = taps(K, n_, rng)
        th, use = ladder(nz, K)
        margin = cnt[None, :] - th                                              # in counts, odd numbers where the threshold counts
        S = np.repeat(margin * IC[f] * scale, repeat, 0).astype(complex)
        S += sp * IC[f] * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
        z = sq.run_seq(c, S * u * np.exp(1j * math.radians(dphi)), noise=1.0, engine=engine, seed=seed * 100003 + b)
        d = (z * np.conj(ax)).real > 0
        lows.append(np.abs(z).min())
        truth = margin > 0
        first = d[::repeat]
        w = (first != truth) & use
        tot["reads"] += n_
        tot["wrong_reads"] += int(w.any(0).sum())
        tot["decisions"] += int(use.sum())
        tot["wrong"] += int(w.sum())
        for g in np.unique(np.abs(margin[use])):
            q = use & (np.abs(margin) == g)
            a = tot["by_margin"].setdefault(str(int(g)), [0, 0])
            a[0] += int((w & q).sum())
            a[1] += int(q.sum())
        if repeat > 1:
            dd = d.reshape(K, repeat, n_)
            for v in range(1, repeat + 1, 2):
                y = dd[:, :v].sum(1) * 2 > v
                w = (y != truth) & use
                a = votes.setdefault(str(v), [0, 0, 0, 0])
                a[0] += int(w.sum())
                a[1] += int(use.sum())
                a[2] += int(w.any(0).sum())
                a[3] += n_
    k1, n1 = tot["by_margin"].get("1", [0, 0])
    s, lo, hi = pl.wrong_share(k1, n1)
    F, F0, F1 = pl.F_of(k1, n1)
    sig = math.hypot(r0["sigma_uA"] / math.sqrt(m), sp * IC[f] * 1e3)
    e = dict(job=job, way=way, friction_ps=f, K=K, m=m, slots=N, V=V, pump=p, edge_ps=E, arms_noise=arms, arms_spread_steps=sp, engine=engine, seed=seed, dphi_deg=dphi, scale=scale, note=note, **tot, margin1=dict(wrong=k1, decisions=n1, share=s, interval=[lo, hi], F=F, F_interval=[F0, F1]),
             votes=votes, level_of_one_count_mV=float(abs(ax) * 1e3), lowest_level_mV=float(min(lows) * 1e3), sigma_linear_uA=r0["sigma_uA"], phi0_deg=r0["phi0_deg"],
             F_expected=IC[f] * 1e3 * scale / sig, share_expected=0.5 * math.erfc(IC[f] * 1e3 * scale / sig / math.sqrt(2)), seconds=time.time() - T0)
    print("%-3s %s K %d m %.2f N %d  %.2f V %2.0f %% edge %5.1f  %-5s %-4s | wrong %4d of %6d decisions, %4d of %5d reads | one count away: %4d of %6d = %.3g (%.2g to %.2g), F %.2f ; expected F %.2f, %.2g | %s| %.0f mV (lowest %.0f) %4.0f s" % (
        way, f, K, m, N, V, 100 * p, E, arms, engine, tot["wrong"], tot["decisions"], tot["wrong_reads"], tot["reads"], k1, n1, s, lo, hi, F, e["F_expected"], e["share_expected"],
        "".join("vote of %s: %d of %d, reads %d ; " % (v, a[0], a[1], a[2]) for v, a in votes.items() if v != "1"), abs(ax) * 1e3, e["lowest_level_mV"], time.time() - T0), flush=True)
    ROWS.append(e)
    json.dump(dict(what=__doc__.split("\n")[0], rows=ROWS), open(os.path.join(HERE, "u3_counts_%s.json" % job), "w"), indent=1)
    return e


MK = {1: 5.0, 2: 2.5, 4: 1.25}                                                 # smaller pairs that leave room for wires beside the strip's own capacitance (0.415, 0.871, 1.784 fF of 2.826 / m fF)
EDGE_A = {1: 1.5, 2: 16.0, 4: 48.0, 8: 105.0}
WAY_B = {1: (0.94, 0.35, 1.5), 2: (0.94, 0.42, 1.5), 4: (0.91, 0.46, 1.5)}
ROWS = []
if __name__ == "__main__":
    job = sys.argv[1]
    B = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
    if job == "A":                                                             # Part IV's bias, one decision, longer edges
        for N in (1, 2, 4, 8):
            for f in ("0.40", "0.85"):
                for K in (1, 2, 4):
                    for m in (1.0, MK[K]):
                        one(job, f, K, m, N, "A", 0.94, 0.25, EDGE_A[N], B if N < 8 else max(2000, B // 2), seed=1000 * N + 10 * K + (1 if f == "0.85" else 2) + (5 if m > 1 else 0))
    if job == "B":                                                             # slow growth
        for N in (1, 2, 4):
            V, p, E = WAY_B[N]
            for f in ("0.40", "0.85"):
                for K in (1, 2, 4):
                    for m in (1.0, MK[K]):
                        one(job, f, K, m, N, "B", V, p, E, B, seed=20000 + 1000 * N + 10 * K + (1 if f == "0.85" else 2) + (5 if m > 1 else 0))
    if job == "C":                                                             # one-slot decisions repeated, vote
        for f in ("0.40", "0.85"):
            for K in (1, 2, 4):
                for m in (1.0, MK[K]):
                    one(job, f, K, m, 1, "C", 0.94, 0.25, 1.5, B, repeat=7, seed=40000 + 10 * K + (1 if f == "0.85" else 2) + (5 if m > 1 else 0))
    if job == "P4":                                                            # the released integrator on the same cases, other random numbers
        for f, K, m, N, V, p, E, B_ in (("0.40", 4, 1.0, 1, 0.94, 0.25, 1.5, 3000), ("0.40", 1, 1.0, 1, 0.94, 0.25, 1.5, 6000), ("0.85", 4, 1.0, 1, 0.94, 0.25, 1.5, 2000), ("0.40", 4, 1.25, 1, 0.94, 0.35, 1.5, 2000), ("0.40", 4, 1.0, 2, 0.94, 0.42, 1.5, 1000)):
            one(job, f, K, m, N, "A" if p == 0.25 else "B", V, p, E, B_, engine="p4", seed=60000 + 10 * K + N + int(100 * p), block=1000)
    if job == "codes":                                                         # the spreads of the two codes (cold arms) in place of the hot ones
        for f in ("0.40", "0.85"):
            for K in (1, 2, 4):
                one(job, f, K, 1.0, 1, "A", 0.94, 0.25, 1.5, B, arms="codes", seed=70000 + 10 * K + (1 if f == "0.85" else 2))
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
