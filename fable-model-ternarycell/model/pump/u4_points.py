# -*- coding: utf-8 -*-
"""u4_points.py (lane pump, U3 and U4): the reader pair of the unit, cut for the arms that hang on it, at every operating point that may be used.
Two readers: a pair of Part IV's size (m 1) on a tap of 4 cells, and one half as large in current (m 2) on a tap of 2 cells.  Both carry 8 arms x m, so both are one cell: load from lane physics' kinetic runs as in u2_reader_cell.py, damping resistor
and tank capacitor cut for it, supply 30 mV below its own threshold.  Left for wires on each strip: about 0.8 fF (4 cells) and 0.4 fF (2 cells).
For pumps of 25 to 50 % and 1 to 3 slots per decision: noise as a current (linear method, read when a seed of one count has brought the pair to 90 mV), level of one count at the read, energy of a decision, reactive and real power of the pump.
The pump's current is read with the supply and the node at the same moment (middle of the step); test: 0.94 V, 25 %, no load: Part IV's integrator gives 6.27 mA and +0.021 mW.
In-model, one program (Part IV's circuit, my integrator).  written: u4_points.json, printed: u4_points.out"""
import cmath
import json
import math
import os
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


def reader_cell(f, arms_m=8.0):
    a, d = FREE[f]
    r = 1 / (a * cmath.exp(1j * math.radians(d))) - 1
    Y = 1j * 2 * math.pi * C_ARM * complex(r.real, -abs(r.imag))
    GL, CL = arms_m * Y.real, arms_m * Y.imag / (2 * math.pi)
    cell = ul.cell_with(GL, CL)
    v = th2.threshold(GL, CL, cell)
    return dict(GL=GL, CL=CL, **cell), v


def pump_of(V, p, seed, dt=0.0025, **kw):
    """constant supply, seed that lasts: direct current, pump current and power, read at mid-step over 20 carrier periods from 40 ps on"""
    P = pf.Pair(1, dt=dt, **kw)
    n0, n1 = int(40 / dt), int(round((40 + 20 / pf.FD) / dt))
    a0, a2, z, e0, e2 = 0.0, 0.0, 0.0, 0.0, 0.0
    for k in range(n1):
        tm = (k + 0.5) * dt
        v = V * pf.edge(tm, 3.0, 3.0) * (1 + p * math.cos(2 * pf.W * tm + 0.25 * math.pi))
        b0 = P.U[0, 0]
        P.step(v, -seed * math.cos(pf.W * tm))
        if k >= n0:
            i = (v - 0.5 * (b0 + P.U[0, 0])) / P.c["Rb"]
            a0 += i
            a2 += i * np.exp(-1j * (2 * pf.W * tm + 0.25 * math.pi))
            z += P.odd()[0] * np.exp(-1j * pf.W * (tm + dt / 2))
            ev = P.even()[0]
            e0 += ev
            e2 += ev * np.exp(-2j * pf.W * (tm + dt / 2))
    m = n1 - n0
    I2 = 2 * a2 / m
    return dict(direct_mA=float(a0 / m), pump_mA=float(abs(I2)), pump_mVA=float(0.5 * V * p * abs(I2)), pump_real_mW=float(0.5 * V * p * I2.real), level_mV=float(abs(z) * 2 / m * 1e3), pads_common_direct_mV=float(e0 / m * 1e3), pads_common_at_the_pump_mV=float(abs(e2) * 2 / m * 1e3))


def decide(V, p, N, s, kw):
    """s: seed of one count in the circuit (m times the strip's), mA"""
    c = pl.case(V=V, p=p, E=1.5, tc=3.75, tr=60.0)
    P = pf.Pair(1, dt=0.005, **kw)
    per, acc, t90 = int(round(1 / pf.FD / 0.005)), 0.0, None
    for n in range(int((3.0 + N * 14.49 - 3.8) / 0.005)):
        tm = (n + 0.5) * 0.005
        P.step(pl.supply(c, tm), -s * math.cos(pf.W * tm))
        acc += P.odd()[0] * np.exp(-1j * pf.W * (n + 1) * 0.005)
        if (n + 1) % per == 0:
            if t90 is None and abs(acc) * 2 / per > 0.09:
                t90 = (n + 1) * 0.005 - 3.0
            acc = 0.0
    c["tr"] = 3.0 + (t90 or N * 14.49 - 3.8)
    r = pl.linear(c, B=4000, eps=1e-6, seed=23, **kw)
    u = np.exp(1j * math.radians(r["phi0_deg"]))
    q = u3.seqc(V, p, 1.5, N, 1.0)
    z, en, ch = sq.run_seq(q, s * u * np.array([[1.0], [-1.0], [1.0]]), noise=0.0, energy=True, **kw)
    return dict(sigma_uA=r["sigma_uA"], phi0_deg=r["phi0_deg"], t90_ps=t90, level_mV=float(abs(z[2, 0]) * 1e3), energy_fJ=float(en[1]))


if __name__ == "__main__":
    out = dict(what=__doc__.split("\n")[0], cells={}, points=[])
    t = pump_of(0.94, 0.25, 0.0542)
    out["test_of_the_pump_reading"] = t
    print("test, no load, 0.94 V, 25 %%: %.2f mA direct, %.2f mA at the pump, %+.4f mW (Part IV's integrator: 10.47, 6.27, +0.0208)" % (t["direct_mA"], t["pump_mA"], t["pump_real_mW"]))
    for f in ("0.85", "0.40"):
        kw, v = reader_cell(f)
        V = v - 0.03
        out["cells"][f] = dict(threshold_V=v, V=V, GL_mS=kw["GL"], CL_fF=kw["CL"], RL_ohm=kw["RL"] * 1e3, Cp_fF=kw["Cp"], wires_fF={"4": kw["Cp"] - 1.7844, "2": kw["Cp"] / 2 - 0.8713})
        print("%s ps: load %.2f mS, %.2f fF ; R_L %.2f ohm, tank metal %.2f fF ; threshold %.3f V, supply %.3f V ; for wires %.2f fF (4 cells, m 1), %.2f fF (2 cells, m 2)" % (f, kw["GL"], kw["CL"], kw["RL"] * 1e3, kw["Cp"], v, V, kw["Cp"] - 1.7844, kw["Cp"] / 2 - 0.8713), flush=True)
        for p in (0.25, 0.30, 0.35, 0.38, 0.40, 0.42, 0.44, 0.46, 0.48, 0.50):
            pu = pump_of(V, p, u3.IC[f], **kw)
            for K, m in ((4, 1.0), (2, 2.0)):
                for N in (1, 2, 3):
                    d = decide(V, p, N, u3.IC[f] * m, kw)
                    e = dict(friction_ps=f, K=K, m=m, V=V, pump=p, slots=N, **d, **{k: pu[k] for k in ("direct_mA", "pump_mA", "pump_mVA", "pump_real_mW", "pads_common_at_the_pump_mV", "pads_common_direct_mV")})
                    out["points"].append(e)
            r = [q for q in out["points"] if q["friction_ps"] == f and q["pump"] == p]
            print("  %2.0f %%: pump %.2f mA, %.2f mVA, %+.3f mW ; pads' common voltage %.0f mV at the pump | " % (100 * p, pu["pump_mA"], pu["pump_mVA"], pu["pump_real_mW"], pu["pads_common_at_the_pump_mV"]) + " | ".join("K %d, %d slot: %.2f uA, %s ps, %.0f mV, %.0f fJ" % (q["K"], q["slots"], q["sigma_uA"], "%.1f" % q["t90_ps"] if q["t90_ps"] else "-", q["level_mV"], q["energy_fJ"]) for q in r), " %.0f s" % (time.time() - T0), flush=True)
        json.dump(out, open(os.path.join(HERE, "u4_points.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
