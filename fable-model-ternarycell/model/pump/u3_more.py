# -*- coding: utf-8 -*-
"""u3_more.py (lane pump, U3): tests and side runs of the reader.  In-model, one program (Part IV's circuit); engines as in u3_counts.py.
jobs:
  zero    a pair without a seed, noise on: how many runs end on each phase (both engines, two operating points)
  tail    many decisions one count away from the threshold at F near 3.5 and 4: does the normal law hold there
  sens    the reader's points when supply, pump, inductance, damping or the seed's phase are off: noise, time, level (linear method) and counts
  offset  what an unequal pair adds: the seed at which a noise-free pair turns, for diodes that differ by 1, 2 and 5 %, for three edges and for sixteen phases of the carrier at the edge
  size    the larger pair of Part IV's logic seeds: a check of the ladder with bigger margins (none wrong expected)
usage: python u3_more.py <job> ; written: u3_more_<job>.json"""
import json
import math
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

import pairfast as pf
import pumplib as pl
import seqlib as sq
import u3_counts as u3

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
job = sys.argv[1]
out = dict(what=__doc__.split("\n")[0], job=job, rows=[])


def save():
    json.dump(out, open(os.path.join(HERE, "u3_more_%s.json" % job), "w"), indent=1)


if job == "zero":
    for eng, V, p, N, B in (("fast", 0.94, 0.25, 1, 20000), ("fast", 0.94, 0.42, 2, 20000), ("p4", 0.94, 0.25, 1, 4000)):
        c = u3.seqc(V, p, 1.5, N, 1.0)
        r0 = u3.tune(V, p, 1.5)
        ax = sq.run_seq(c, 0.08 * np.exp(1j * math.radians(r0["phi0_deg"])) * np.ones((1, 1)), noise=0.0, engine=eng)[0, 0]
        k, two, n = 0, 0, 0
        for b in range(0, B, 4000):
            z = sq.run_seq(c, np.zeros((1, 4000), complex), noise=1.0, engine=eng, seed=900 + b)[0]
            a = (z * np.conj(ax) / abs(ax)).real
            k += int((a > 0).sum())
            n += len(a)
            two += int((np.abs(a) > 0.05).sum())
        q = dict(engine=eng, V=V, pump=p, slots=N, runs=n, on_plus=k, share=k / n, chance=0.5 / math.sqrt(n), above_50_mV=two)
        out["rows"].append(q)
        print("no seed, %-4s %.2f V %2.0f %% %d slot(s): %d of %d on the plus phase = %.4f (chance error %.4f, %.1f of them away) ; %d of %d above 50 mV ; %.0f s" % (eng, V, 100 * p, N, k, n, k / n, q["chance"], (k / n - 0.5) / q["chance"], two, n, time.time() - T0), flush=True)
        save()

if job == "tail":
    for f, V, p, m, B in (("0.40", 0.94, 0.25, 1.25, 200000), ("0.40", 0.94, 0.35, 1.0, 400000)):
        c = u3.seqc(V, p, 1.5, 1, m)
        r0 = u3.tune(V, p, 1.5)
        u = np.exp(1j * math.radians(r0["phi0_deg"]))
        ax = sq.run_seq(c, u3.IC[f] * u * np.ones((1, 1)), noise=0.0)[0, 0]
        sp = u3.HOT[f] * 2.0
        k = n = 0
        for b in range(0, B, 8000):
            rng = np.random.default_rng([55, b, int(1000 * p)])
            s = np.where(np.arange(8000) % 2 == 0, 1.0, -1.0)
            S = u3.IC[f] * (s + sp * (rng.standard_normal(8000) + 1j * rng.standard_normal(8000))) * u
            z = sq.run_seq(c, S[None], noise=1.0, seed=3000000 + b + int(100 * p))[0]
            k += int(((z * np.conj(ax)).real * s < 0).sum())
            n += 8000
        sig = math.hypot(r0["sigma_uA"] / math.sqrt(m), sp * u3.IC[f] * 1e3)
        F = u3.IC[f] * 1e3 / sig
        sh, lo, hi = pl.wrong_share(k, n)
        q = dict(friction_ps=f, V=V, pump=p, m=m, wrong=k, decisions=n, share=sh, interval=[lo, hi], F_counted=pl.F_of(k, n), F_expected=F, share_expected=0.5 * math.erfc(F / math.sqrt(2)))
        out["rows"].append(q)
        print("tail: %s ps, %.0f %%, m %.2f: %d of %d wrong = %.3g (%.3g to %.3g), F %.2f ; the normal law with the linear method's noise: F %.2f, %.3g ; %.0f s" % (f, 100 * p, m, k, n, sh, lo, hi, q["F_counted"][0], F, q["share_expected"], time.time() - T0), flush=True)
        save()

if job == "sens":
    base = pf.CELL
    for V, p, N in ((0.94, 0.38, 1), (0.94, 0.42, 2)):
        ph = u3.tune(V, p, 1.5)["phi0_deg"]
        for name, dV, dp, cell, dphi in (("as chosen", 0, 0, {}, 0), ("supply -2 %", -0.02, 0, {}, 0), ("supply -1 %", -0.01, 0, {}, 0), ("supply +1 %", 0.01, 0, {}, 0), ("supply +2 %", 0.02, 0, {}, 0), ("pump -10 %", 0, -0.10, {}, 0), ("pump -5 %", 0, -0.05, {}, 0),
                                         ("pump +5 %", 0, 0.05, {}, 0), ("pump +10 %", 0, 0.10, {}, 0), ("inductance -3 %", 0, 0, dict(Lodd=base["Lodd"] * 0.97), 0), ("inductance +3 %", 0, 0, dict(Lodd=base["Lodd"] * 1.03), 0),
                                         ("damping -10 %", 0, 0, dict(RL=base["RL"] * 0.9), 0), ("damping +10 %", 0, 0, dict(RL=base["RL"] * 1.1), 0), ("seed's phase +15 deg", 0, 0, {}, 15), ("seed's phase -15 deg", 0, 0, {}, -15), ("seed's phase +30 deg", 0, 0, {}, 30)):
            m = 1.25
            c = u3.seqc(V * (1 + dV), p * (1 + dp), 1.5, N, m)
            u = np.exp(1j * math.radians(ph + dphi))
            tr = (c["T"] - 2.55) - 1.25                                          # from the start of the edge to the read
            lc = pl.case(V=c["V"], p=c["p"], E=1.5, tc=3.75, tr=min(3.0 + tr, 3.0 + 9.0 * N))
            r = pl.linear(lc, B=2000, eps=1e-6, seed=31, **cell)
            eff = math.cos(math.radians(ph + dphi - r["phi0_deg"]))
            row = dict(point=[V, p, N], change=name, sigma_uA=r["sigma_uA"], share_of_the_seed_on_the_axis=eff)
            ax = sq.run_seq(c, 0.2 * u * np.ones((1, 1)), noise=0.0, **cell)[0, 0]
            for f in ("0.85", "0.40"):
                z1 = sq.run_seq(c, u3.IC[f] * u * np.ones((1, 1)), noise=0.0, **cell)[0, 0]
                sp = u3.HOT[f] * 2.0
                rng = np.random.default_rng([77, int(1000 * p)])
                s = np.where(np.arange(4000) % 2 == 0, 1.0, -1.0)
                S = u3.IC[f] * (s + sp * (rng.standard_normal(4000) + 1j * rng.standard_normal(4000))) * u
                z = sq.run_seq(c, S[None], noise=1.0, seed=515, **cell)[0]
                k = int(((z * np.conj(ax)).real * s < 0).sum())
                sig = math.hypot(r["sigma_uA"] / math.sqrt(m), sp * u3.IC[f] * 1e3)
                row[f] = dict(level_mV=float(abs(z1) * 1e3), wrong=k, decisions=4000, F_expected=u3.IC[f] * 1e3 * eff / sig)
            out["rows"].append(row)
            print("%.2f V %.0f %% %d slot(s), %-22s: noise %.2f uA (m 1), %.3f of the seed on the axis ; one count at the read %.0f / %.0f mV, F %.2f / %.2f, wrong %d / %d of 4000 ; %.0f s" % (V, 100 * p, N, name, r["sigma_uA"], eff, row["0.85"]["level_mV"], row["0.40"]["level_mV"], row["0.85"]["F_expected"], row["0.40"]["F_expected"], row["0.85"]["wrong"], row["0.40"]["wrong"], time.time() - T0), flush=True)
            save()

if job == "offset":
    g = np.logspace(-1, math.log10(400), 150)
    S2 = np.concatenate([-g[::-1], [0.0], g]) * 1e-3
    for V, p, N in ((0.94, 0.25, 1), (0.94, 0.38, 1), (0.94, 0.42, 2)):
        for E in (1.5, 3.0, 6.0):
            if N == 1 and E > 3.5:
                continue
            for jd in (0.01, 0.02, 0.05):
                r0 = u3.tune(V, p, E)
                off = []
                for k in range(16):                                            # phase of the carrier (and of the pump with it) at the edge
                    d = 2 * math.pi * k / 16
                    c = u3.seqc(V, p, E, N, 1.0)
                    c["th"] = 0.25 * math.pi + 2 * d
                    u = np.exp(1j * (math.radians(r0["phi0_deg"]) + d))
                    if k == 0:
                        ax0 = sq.run_seq(c, 0.2 * u * np.ones((1, 1)), noise=0.0)[0, 0]
                    z = sq.run_seq(c, (S2 * u)[None], noise=0.0, jd=jd)[0]
                    a = (z * np.conj(ax0 * np.exp(1j * d))).real
                    q = np.where((a[:-1] < 0) & (a[1:] >= 0))[0]
                    off.append(float(0.5 * (S2[q[0]] + S2[q[0] + 1]) * 1e3) if len(q) == 1 else float("nan"))
                o = np.array(off)
                r = dict(V=V, pump=p, slots=N, edge=E, difference=jd, offsets_uA=off, rms_uA=float(np.sqrt(np.nanmean(o ** 2))), largest_uA=float(np.nanmax(np.abs(o))), not_single=int(np.isnan(o).sum()))
                out["rows"].append(r)
                print("%.2f V %.0f %% %d slot(s), edge %.1f ps, diodes %.0f %% apart: offset rms %.2f uA, largest %.2f uA over 16 phases of the carrier at the edge%s ; %.0f s" % (V, 100 * p, N, E, 100 * jd, r["rms_uA"], r["largest_uA"], " (%d without a single turn)" % r["not_single"] if r["not_single"] else "", time.time() - T0), flush=True)
                save()
save()
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
