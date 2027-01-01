# -*- coding: utf-8 -*-
"""u4_points3.py (lane pump, U3 and U4): operating points of the reader pair, THIRD FORM, the one that counts: the strips and the arms hang at the far end of the pair's short stub (pairstub.py), the tank is cut for them.
Reader on 4 cells: a pair of Part IV's size (m 1).  Reader on 2 cells: a pair of half its current (m 2).
Cell: strip's own capacitance m x 1.7844 or m x 0.8713 fF and the arms' part at the far end ; the tank's metal gives way for both, what is left of it is there for the latch and for wires ;
      damping resistor cut so that the whole conductance at the tank stays that of a quality factor of 4 (the arms' conductance seen through the stub) ; supply 30 mV below the pair's own threshold.
For each pump: noise as a current by the linear method (read when a seed of one count has brought the pair to 90 mV: an upper bound, see the counts at raised noise), time to 90 mV, level of one count at the read (at the strip and at the tank),
      energy of a decision with one and with two slots, reactive and real power of the pump (steps of 1 fs).
In-model, one program (Part IV's circuit, my integrator with the stub) on a load from one kinetic program.  written: u4_points3.json, printed: u4_points3.out"""
import cmath
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pairstub as ps
import pumplib as pl
import seqlib as sq
import u2_load as ul
import u2_load2_threshold as th2
import u3_counts as u3

pf.Pair = ps.make
HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
C_ARM = 0.18642
FREE = {"0.85": (0.833525313380257, 9.372568338068737), "0.40": (0.8476416835379973, 7.069408351114228)}
MCAP = {1: 0.4147, 2: 0.8713, 4: 1.7844}
MK = {4: 1.0, 2: 2.0}
PUMPS = (0.10, 0.13, 0.16, 0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30)


def reader_cell(f, K, m=None):
    m = MK[K] if m is None else m
    a, d = FREE[f]
    r = 1 / (a * cmath.exp(1j * math.radians(d))) - 1
    Y = 1j * 2 * math.pi * C_ARM * complex(r.real, -abs(r.imag))                  # mS per arm at 1 THz, on its strip
    GL, CL, CB = 2 * K * m * Y.real, 2 * K * m * Y.imag / (2 * math.pi), m * MCAP[K]
    Ce = CB + CL + 0.5 * pf.CELL["Cs"]
    Yi = 1 / (ps.RK + 1j * pf.W * ps.LS + 1 / (GL + 1j * pf.W * Ce))              # what the tank sees of it through the stub
    cell = dict(GL=GL, CL=CL, CB=CB, Cp=pf.CELL["Cp"] - CB - CL, RL=ul.cell_with(Yi.real, 0.0)["RL"])
    v = th2.threshold(GL, CL, {k: cell[k] for k in ("CB", "Cp", "RL")})
    return cell, v, dict(G_seen_mS=Yi.real, C_seen_fF=Yi.imag / pf.W, C_there_fF=Ce)


def pump_of(V, p, s, dt=0.001, **kw):
    P = pf.Pair(1, dt=dt, **kw)
    n0, n1 = int(40 / dt), int(round((40 + 10 / pf.FD) / dt))
    a0, a2, z, e2, vj2 = 0.0, 0.0, 0.0, 0.0, 0.0
    for k in range(n1):
        tm = (k + 0.5) * dt
        v = V * pf.edge(tm, 3.0, 3.0) * (1 + p * math.cos(2 * pf.W * tm + 0.25 * math.pi))
        b0 = P.U[0, 0]
        P.step(v, -s * math.cos(pf.W * tm))
        if k >= n0:
            i = (v - 0.5 * (b0 + P.U[0, 0])) / P.c["Rb"]
            a0 += i
            a2 += i * np.exp(-1j * (2 * pf.W * tm + 0.25 * math.pi))
            z += P.odd()[0] * np.exp(-1j * pf.W * (tm + dt / 2))
            e2 += P.even()[0] * np.exp(-2j * pf.W * (tm + dt / 2))
            vj2 += 0.5 * (P.U[0, 1] + P.U[0, 7 if "CB" in kw else 5]) * np.exp(-2j * pf.W * (tm + dt / 2))
    n = n1 - n0
    I2 = 2 * a2 / n
    return dict(direct_mA=float(a0 / n), pump_mA=float(abs(I2)), pump_mVA=float(0.5 * V * p * abs(I2)), pump_real_mW=float(0.5 * V * p * I2.real), level_mV=float(abs(z) * 2 / n * 1e3), strips_common_at_the_pump_mV=float(abs(e2) * 2 / n * 1e3), junction_at_the_pump_mV=float(abs(vj2) * 2 / n * 1e3))


def phase_and_noise(V, p, s, kw, B=4000, eps=1e-6, seed=23):
    """time until a seed s (mA in the circuit) has brought the pair to 90 mV ; there: best phase of the seed, noise as a current of a pair with these values (uA in the circuit)"""
    ph = 5.0
    for turn in (0, 1):                                                          # first with a guessed phase, then with the right one
        c = pl.case(V=V, p=p, E=1.5, tc=3.75, tr=60.0)
        P = pf.Pair(1, dt=0.005, **kw)
        per, acc, t90 = int(round(1 / pf.FD / 0.005)), 0.0, None
        for n in range(int(30.0 / 0.005)):
            tm = (n + 0.5) * 0.005
            P.step(pl.supply(c, tm), s * math.cos(pf.W * tm + math.radians(ph)))
            acc += P.odd()[0] * np.exp(-1j * pf.W * (n + 1) * 0.005)
            if (n + 1) % per == 0:
                if abs(acc) * 2 / per > 0.09:
                    t90 = (n + 1) * 0.005 - 3.0
                    break
                acc = 0.0
        c["tr"] = 3.0 + (t90 or 25.0)
        r = pl.linear(c, B=B if turn else 1000, eps=eps, seed=seed, **kw)
        ph = r["phi0_deg"]
    return t90, r["phi0_deg"], r["sigma_uA"]


def read_level(V, p, N, s, phi, kw):
    q = u3.seqc(V, p, 1.5, N, 1.0)
    u = np.exp(1j * math.radians(phi))
    z, en, ch = sq.run_seq(q, s * u * np.array([[1.0], [-1.0], [1.0]]), noise=0.0, energy=True, **kw)
    return float(abs(z[2, 0]) * 1e3), float(en[1])


if __name__ == "__main__":
    more = "more" in sys.argv                                                   # second pass: 32 and 34 %, and three slots per decision from 26 % on ; goes on in the same file
    out = json.load(open(os.path.join(HERE, "u4_points3.json"))) if more else dict(what=__doc__.split("\n")[0], cells={}, points=[])
    if more:
        for q in [q for q in out["points"] if q["slots"] == 2 and q["pump"] > 0.25]:
            if not any(r["friction_ps"] == q["friction_ps"] and r["K"] == q["K"] and r["pump"] == q["pump"] and r["slots"] == 3 for r in out["points"]):
                kw = reader_cell(q["friction_ps"], q["K"])[0]
                lv, en = read_level(q["V"], q["pump"], 3, u3.IC[q["friction_ps"]] * q["m"], q["phi0_deg"], kw)
                out["points"].append(dict(q, slots=3, level_mV=lv, energy_fJ=en))
    for f in ("0.85", "0.40"):
        for K in (4, 2):
            m = MK[K]
            kw, v, seen = reader_cell(f, K)
            V = v - 0.03
            out["cells"]["%s, %d cells" % (f, K)] = dict(friction_ps=f, K=K, m=m, threshold_V=v, V=V, GL_mS=kw["GL"], CL_fF=kw["CL"], CB_fF=kw["CB"], RL_ohm=kw["RL"] * 1e3, tank_metal_fF=kw["Cp"], for_latch_and_wires_fF=kw["Cp"] / m, **seen)
            print("%s ps, %d cells, m %g: at the stub's end %.2f fF of strip, %.2f fF and %.2f mS of the arms (the tank sees %.2f fF, %.2f mS) ; R_L %.2f ohm, tank metal %.2f fF ; threshold %.3f V, supply %.3f V ; for latch and wires %.2f fF" % (f, K, m, kw["CB"], kw["CL"], kw["GL"], seen["C_seen_fF"], seen["G_seen_mS"], kw["RL"] * 1e3, kw["Cp"], v, V, kw["Cp"] / m), flush=True)
            for p in ((0.32, 0.34) if more else PUMPS):
                pu = pump_of(V, p, u3.IC[f] * m, **kw)
                t90, phi, s1 = phase_and_noise(V, p, u3.IC[f] * m, kw)
                for N in ((1, 2, 3) if more else (1, 2)):
                    lv, en = read_level(V, p, N, u3.IC[f] * m, phi, kw)
                    out["points"].append(dict(friction_ps=f, K=K, m=m, V=V, pump=p, slots=N, t90_ps=t90, phi0_deg=phi, sigma_uA=s1, level_mV=lv, energy_fJ=en, **{k: pu[k] for k in ("direct_mA", "pump_mA", "pump_mVA", "pump_real_mW", "strips_common_at_the_pump_mV", "junction_at_the_pump_mV")}))
                a, b = out["points"][-3:-1] if more else out["points"][-2:]
                print("   %2.0f %%: noise %.2f uA (in a pair of this size; %.3f of a count), best phase %.1f deg, 90 mV after %s ps ; one count at the read %.0f / %.0f mV, %.0f / %.0f fJ (m 1) with 1 / 2 slots ; pump %.2f mA, %.3f mVA, %+.4f mW (m 1), %.0f mV on the strips, %.0f mV at the junctions ; %.0f s" % (
                    100 * p, s1, s1 / m / (u3.IC[f] * 1e3) * math.sqrt(m), phi, "%.1f" % t90 if t90 else "-", a["level_mV"], b["level_mV"], a["energy_fJ"], b["energy_fJ"], pu["pump_mA"], pu["pump_mVA"], pu["pump_real_mW"], pu["strips_common_at_the_pump_mV"], pu["junction_at_the_pump_mV"], time.time() - T0), flush=True)
                json.dump(out, open(os.path.join(HERE, "u4_points3.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
