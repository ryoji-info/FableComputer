# -*- coding: utf-8 -*-
"""u3_final3.py (lane pump, U3): the reader pairs that the energy table uses (u4_energy3.py), counted; and the same decision in Part IV's own integrator.  In-model, one program (Part IV's circuit).
The strips and the arms hang at the far end of the pair's stub (pairstub.py), the tank is cut for them, supply 30 mV below the pair's own threshold ; m 1 on a tap of 4 cells, m 2 on a tap of 2.
direct    random ternary taps, thresholds one after another, every decision of a vote really run; hot arms' noise new in every decision; one fixed error per tap (lane design's middle budget, trimmed or not)
engines   a decision one count from the threshold at raised noise in my integrator and in Part IV's: Part IV's cell with its own damping and 0.94 V (its program knows no conductance at the pads), the strip and the arms' capacitance at the stub's end
usage: python u3_final3.py direct <friction> | engines ; written: u3_final3_<job>.json, printed: u3_final3_<job>.out"""
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pumplib as pl
import seqlib as sq
import u3_counts as u3
import u4_points3 as up

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
job = sys.argv[1]
tag = job + ("_" + sys.argv[2][2:] if len(sys.argv) > 2 else "")
out = dict(what=__doc__.split("\n")[0], rows=[])


def save():
    json.dump(out, open(os.path.join(HERE, "u3_final3_%s.json" % tag), "w"), indent=1)


if job == "direct":
    import u4_energy3 as E
    f = sys.argv[2]
    done = set()
    for i, (K, trim, B) in enumerate(((2, True, 40000), (4, True, 40000), (2, False, 40000), (4, False, 20000))):
        o = E.choose(f, K, trim)
        p, N, votes, m = o["pump"], o["slots_per_decision"], o["votes"], E.MK[K]
        kw = up.reader_cell(f, K)[0]
        q = E.pt(f, K, p, N)
        c = u3.seqc(q["V"], p, 1.5, N, m)
        u = np.exp(1j * math.radians(q["phi0_deg"]))
        ax = sq.run_seq(c, u3.IC[f] * u * np.ones((min(3, K * votes), 1)), noise=0.0, **kw)[-1, 0]
        sp, fx = u3.HOT[f] * math.sqrt(K), E.FIX[trim][f] * math.sqrt(K / 16)
        B = B if votes == 1 else B // 2
        w1 = n1 = wr = vr = 0
        low = 9.9
        for b in range(0, B, 4000):
            rng = np.random.default_rng([14, i, b, int(f[2:])])
            cnt, nz = u3.taps(K, 4000, rng)
            th, use = u3.ladder(nz, K)
            mg = cnt[None, :] - th
            S = np.repeat((mg + fx * rng.standard_normal(4000)[None, :]) * u3.IC[f], votes, 0).astype(complex)
            S += sp * u3.IC[f] * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
            z = sq.run_seq(c, S * u, noise=1.0, seed=(i + 1) * 1000003 + b, **kw)
            d = (z * np.conj(ax)).real > 0
            low = min(low, float(np.abs(z).min()))
            t, o1 = mg > 0, use & (np.abs(mg) == 1)
            x = (d[::votes] != t) & use
            w1 += int((x & o1).sum()); n1 += int(o1.sum()); wr += int(x.any(0).sum())
            y = ((d.reshape(K, votes, 4000).sum(1) * 2 > votes) != t) & use
            vr += int(y.any(0).sum())
        e = dict(friction_ps=f, K=K, m=m, pump=p, slots=N, votes=votes, trimmed=trim, reads=B, wrong_reads=vr, wrong_reads_first_decision_alone=wr, one_count_first_decision=[w1, n1], F_expected=o["F_of_a_decision"], F_random=o["F_random"], level_of_one_count_mV=float(abs(ax) * 1e3), lowest_level_mV=low * 1e3)
        out["rows"].append(e)
        print("%s ps, taps of %d, m %.0f, %2.0f %%, %d slot(s), vote of %d, %-8s: %d of %d taps read wrongly ; first decision alone %d (one count away %d of %d) ; F in the table %.2f ; level %.0f mV, lowest %.0f ; %.0f s" % (f, K, m, 100 * p, N, votes, "trimmed" if trim else "no trim", vr, B, wr, w1, n1, o["F_of_a_decision"], abs(ax) * 1e3, low * 1e3, time.time() - T0), flush=True)
        save()

if job == "engines":
    f, K, C4 = "0.40", 4, 1.7844 + 0.2547
    for p, x, n in ((0.22, 2.0, (24000, 8000)), (0.25, 1.5, (24000, 8000))):
        res = []
        for eng, B in zip(("fast", "p4"), n):
            kw = dict(CB=C4, Cp=pf.CELL["Cp"] - C4) if eng == "fast" else dict(CpadB=C4, Cp=pf.CELL["Cp"] - C4)
            c = u3.seqc(0.94, p, 1.5, 1, 1.0)
            r = pl.linear(pl.case(V=0.94, p=p, E=1.5, tc=3.75, tr=9.5), B=2000, eps=1e-6, seed=41, CB=C4, Cp=pf.CELL["Cp"] - C4)
            u = np.exp(1j * math.radians(r["phi0_deg"]))
            ax = sq.run_seq(c, u3.IC[f] * u * np.ones((1, 1)), noise=0.0, engine=eng, **kw)[0, 0]
            sp, k = u3.HOT[f] * 2.0, 0
            for b in range(0, B, 4000):
                rng = np.random.default_rng([15, b, 0 if eng == "fast" else 1])
                s = np.where(np.arange(4000) % 2 == 0, 1.0, -1.0)
                S = u3.IC[f] * (s + x * sp * (rng.standard_normal(4000) + 1j * rng.standard_normal(4000))) * u
                z = sq.run_seq(c, S[None], noise=x * x, engine=eng, seed=777000 + b + (0 if eng == "fast" else 7), **kw)[0]
                k += int(((z * np.conj(ax)).real * s < 0).sum())
            F, lo, hi = pl.F_of(k, B)
            res.append((k, B))
            e = dict(engine=eng, friction_ps=f, K=K, pump=p, noise_size=x, wrong=k, decisions=B, F_at_the_true_noise=x * F, interval=[x * lo, x * hi], level_mV=float(abs(ax) * 1e3))
            out["rows"].append(e)
            print("%-4s %.0f %% pump, %.1f times the noise, taps of 4, 0.40 ps: %d of %d wrong = %.3f %% ; F at the true noise %.2f (%.2f to %.2f) ; level %.0f mV ; %.0f s" % (eng, 100 * p, x, k, B, 100 * k / B, x * F, x * lo, x * hi, e["level_mV"], time.time() - T0), flush=True)
            save()
        (a, na), (b, nb) = res
        pp = (a + b) / (na + nb)
        z = (a / na - b / nb) / math.sqrt(pp * (1 - pp) * (1 / na + 1 / nb))
        out.setdefault("difference", []).append(dict(pump=p, chance_errors=z))
        print("   mine against Part IV's: %.1f chance errors apart" % z, flush=True)
    save()
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
