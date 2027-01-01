# -*- coding: utf-8 -*-
"""u2_reader_cell.py (lane pump, U2 b): the reader pair cut for the arms that hang on it.
Found in the joined run (u2_joined_ladder_85.out): a pair as Part IV has it, on a tap of 4 cells (m 1.25) or 2 cells (m 2.5), reaches only 31 to 83 mV, because the arms take power from the strips and damp the tank.
Load of an arm on its strip, from lane physics' kinetic runs of strips that are not held (p3_scale8.json, load 0: the free strip follows 0.8335 at -9.37 deg / 0.8476 at -7.07 deg of its unloaded voltage):
   1 + Y / (i w C) = 1 / (0.8335 exp(i 9.37 deg)), C = 0.18642 fF per arm ; so an arm adds a conductance and a small capacitance to its strip (sign: a passive load).
The tank is cut for it: R_L smaller, so that the whole conductance stays that of a quality factor of 4 ; C_p smaller by the added capacitance ; supply 30 mV below the loaded pair's own threshold.
Then the operating points of the reader again: noise as a current, time to 90 mV, level, energy of a decision ; and counts for the taps of the unit with the fixed errors of the trimmed budget.
In-model, one program (Part IV's circuit, my integrator) on a load from one kinetic program.  written: u2_reader_cell.json, printed: u2_reader_cell.out
usage: python u2_reader_cell.py [counts]"""
import cmath
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pumplib as pl
import seqlib as sq
import u2_load as ul
import u2_load2_threshold as th2
import u3_counts as u3

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
C_ARM = 0.18642
FREE = {"0.85": (0.833525313380257, 9.372568338068737), "0.40": (0.8476416835379973, 7.069408351114228)}
FIX = {"0.85": 0.067, "0.40": 0.077}
out = dict(what=__doc__.split("\n")[0], load={}, points=[], counts=[])
CELL = {}
for f, (a, d) in FREE.items():
    r = 1 / (a * cmath.exp(1j * math.radians(d))) - 1                          # Y / (i w C) with the sign that makes the arm a passive load
    r = complex(r.real, -abs(r.imag))                                          # Y = i w C r : real part + w C |Im r|
    Y = 1j * 2 * math.pi * 1.0 * C_ARM * r                                     # mS per arm at 1 THz (rad/ps x fF = mS)
    out["load"][f] = dict(per_arm_mS=Y.real, per_arm_fF=Y.imag / (2 * math.pi))
    GL, CL = 10 * Y.real, 10 * Y.imag / (2 * math.pi)                          # 8 arms x 1.25 or 4 arms x 2.5: the same product
    cell = ul.cell_with(GL, CL)
    v = th2.threshold(GL, CL, cell)
    CELL[f] = dict(GL=GL, CL=CL, V=v - 0.03, **cell)
    out["load"][f].update(GL_mS=GL, CL_fF=CL, RL_ohm=cell["RL"] * 1e3, RL_factor=cell["RL"] / pf.CELL["RL"], threshold_V=v, V=v - 0.03, free_for_wires_fF={"4 cells, m 1.25": (pf.CELL["Cp"] - CL) / 1.25 - 1.7844, "2 cells, m 2.5": (pf.CELL["Cp"] - CL) / 2.5 - 0.8713})
    print("%s ps: an arm loads its strip with %.3f mS and %.3f fF ; 8 arms at m 1.25 (4 at 2.5): %.2f mS, %.2f fF at the tank ; R_L %.2f ohm (x %.2f), own threshold %.3f V, supply %.3f V ; left for wires %.2f fF (4 cells) and %.2f fF (2 cells)" % (f, Y.real, Y.imag / (2 * math.pi), GL, CL, cell["RL"] * 1e3, cell["RL"] / pf.CELL["RL"], v, v - 0.03, *out["load"][f]["free_for_wires_fF"].values()), flush=True)


def tune(f, p, N):
    k = CELL[f]
    kw = {q: k[q] for q in ("GL", "CL", "Cp", "RL")}
    c = pl.case(V=k["V"], p=p, E=1.5, tc=3.75, tr=60.0)
    P = pf.Pair(2, dt=0.005, **kw)
    per, acc, t90 = int(round(1 / pf.FD / 0.005)), np.zeros(2, complex), [None, None]
    s = np.array([u3.IC["0.40"], u3.IC["0.85"]]) * 1.25
    for n in range(int(55 / 0.005)):
        tm = (n + 0.5) * 0.005
        P.step(pl.supply(c, tm), -s * math.cos(pf.W * tm))
        acc += P.odd() * np.exp(-1j * pf.W * (n + 1) * 0.005)
        if (n + 1) % per == 0:
            a = np.abs(acc) * 2 / per
            for i in (0, 1):
                if t90[i] is None and a[i] > 0.09:
                    t90[i] = (n + 1) * 0.005 - 3.0
            acc[:] = 0
    q = dict(c)
    q["tr"] = 3.0 + min(N * 14.49 - 3.8, (t90[0] or 25.0))
    r = pl.linear(q, B=4000, eps=1e-6, seed=19, **kw)
    return dict(sigma_uA=r["sigma_uA"], phi0_deg=r["phi0_deg"], t90_ps=dict(zip(("0.40", "0.85"), t90)), end_mV=[float(x * 1e3) for x in a]), kw


def point(f, K, m, p, N, votes, B, seed, count=True):
    r, kw = tune(f, p, N)
    V = CELL[f]["V"]
    u = np.exp(1j * math.radians(r["phi0_deg"]))
    c = u3.seqc(V, p, 1.5, N, m)
    ref, en, ch = sq.run_seq(c, u3.IC[f] * u * np.array([[1.0], [-1.0], [1.0]]), noise=0.0, energy=True, **kw)
    ax = ref[2, 0]
    sp, fx = u3.HOT[f] * math.sqrt(K), FIX[f] * math.sqrt(K / 16)
    F = 1 / math.sqrt((r["sigma_uA"] / math.sqrt(m) / (u3.IC[f] * 1e3)) ** 2 + sp ** 2 + fx ** 2)
    e = dict(friction_ps=f, K=K, m=m, V=V, pump=p, slots=N, votes=votes, sigma_uA=r["sigma_uA"], phi0_deg=r["phi0_deg"], t90_ps=r["t90_ps"][f], level_of_one_count_mV=float(abs(ax) * 1e3), energy_fJ_m1=float(en[1] * m), F_expected=F)
    if count:
        w1 = n1 = wr = vr = 0
        low = 9.9
        for b in range(0, B, 4000):
            rng = np.random.default_rng([9, seed, b])
            cnt, nz = u3.taps(K, 4000, rng)
            th, use = u3.ladder(nz, K)
            mg = cnt[None, :] - th
            S = np.repeat((mg + fx * rng.standard_normal(4000)[None, :]) * u3.IC[f], votes, 0).astype(complex)
            S += sp * u3.IC[f] * (rng.standard_normal(S.shape) + 1j * rng.standard_normal(S.shape))
            z = sq.run_seq(c, S * u, noise=1.0, seed=seed * 1000003 + b, **kw)
            d = (z * np.conj(ax)).real > 0
            low = min(low, float(np.abs(z).min()))
            t = mg > 0
            x = (d[::votes] != t) & use
            o = use & (np.abs(mg) == 1)
            w1 += int((x & o).sum()); n1 += int(o.sum()); wr += int(x.any(0).sum())
            if votes > 1:
                vr += int((((d.reshape(K, votes, 4000).sum(1) * 2 > votes) != t) & use).any(0).sum())
        e.update(reads=B, wrong_reads_single=wr, one_count=[w1, n1], wrong_reads_vote=vr if votes > 1 else None, lowest_level_mV=low * 1e3)
    print("%s ps, taps of %d, m %.2f, %.3f V, %2.0f %%, %d slot(s): noise %.2f uA, 90 mV after %s ps, one count %.0f mV at the read, %.1f fJ per decision at m 1, F %.2f%s ; %.0f s" % (
        f, K, m, V, 100 * p, N, r["sigma_uA"], "%.1f" % r["t90_ps"][f] if r["t90_ps"][f] else "-", abs(ax) * 1e3, e["energy_fJ_m1"], F, " ; %d of %d reads wrong, one count away %d of %d%s ; lowest %.0f mV" % (wr, B, w1, n1, ", vote %d" % vr if votes > 1 else "", low * 1e3) if count else "", time.time() - T0), flush=True)
    out["counts" if count else "points"].append(e)
    json.dump(out, open(os.path.join(HERE, "u2_reader_cell%s.json" % ("_counts" if "counts" in sys.argv else "")), "w"), indent=1)


if __name__ == "__main__":
    if "counts" in sys.argv:
        point("0.85", 4, 1.25, 0.38, 1, 1, 40000, 31)
        point("0.40", 4, 1.25, 0.42, 2, 1, 40000, 32)
        point("0.85", 2, 2.5, 0.25, 1, 1, 40000, 33)
        point("0.40", 2, 2.5, 0.40, 2, 1, 40000, 34)
    else:
        for f in ("0.85", "0.40"):
            for p, N in ((0.25, 1), (0.30, 1), (0.35, 1), (0.38, 1), (0.40, 2), (0.42, 2), (0.44, 2)):
                point(f, 4, 1.25, p, N, 1, 0, 0, count=False)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
