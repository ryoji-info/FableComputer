# -*- coding: utf-8 -*-
"""u4_ops.py (lane pump, U4): what a pair takes at the operating points of the unit.  In-model, one program (Part IV's circuit, my integrator).
1. steady state on a constant supply: direct power, current at the pump frequency (from the supply source, V p at 2 f), its reactive power, power taken from the pump source (as Part IV's r1_pair counts them; test: 0.94 V, 25 %: 10.49 mA, 6.13 mA, -0.006 mW).
2. energy of one decision in N slots with the edges and pauses of u3_counts.py (a pair used again and again; mean over a run of four decisions, m = 1).
3. noise as a current and the time to 100 mV for the points that the energy account may use (linear method).
written: u4_ops.json, printed: u4_ops.out"""
import json
import math
import os
import time

import numpy as np

import pairfast as pf
import pumplib as pl
import seqlib as sq
import u3_counts as u3

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
out = dict(what=__doc__.split("\n")[0], steady=[], decision=[])


def steady(V, p, GL=0.0, CL=0.0, seed_mA=0.1, **cell):
    P = pf.Pair(1, dt=0.0025, GL=GL, CL=CL, **cell)
    dt = 0.0025
    acc2 = acc0 = 0.0
    e = 0.0
    zo = ev0 = ev2 = 0.0
    n0, n1 = int(40 / dt), int((40 + 20 / pf.FD) / dt)
    for k in range(n1):
        tm = (k + 0.5) * dt
        v = V * pf.edge(tm, 3.0, 3.0) * (1 + p * math.cos(2 * pf.W * tm + 0.25 * math.pi))
        P.step(v, -seed_mA * math.cos(pf.W * tm) if tm < 12 else 0.0)
        if k >= n0:
            t = (k + 1) * dt
            vt = V * (1 + p * math.cos(2 * pf.W * t + 0.25 * math.pi))
            i = P.i_supply(vt)[0]
            acc0 += i
            acc2 += i * np.exp(-1j * (2 * pf.W * t + 0.25 * math.pi))
            e += i * vt
            zo += P.odd()[0] * np.exp(-1j * pf.W * t)
            ev0 += P.even()[0]
            ev2 += P.even()[0] * np.exp(-2j * pf.W * t)
    m = n1 - n0
    I2 = 2 * acc2 / m
    return dict(V=V, pump=p, direct_mA=float(acc0 / m), direct_mW=float(acc0 / m * V), supply_mW=float(e / m), pump_mV=V * p * 1e3, pump_mA=float(abs(I2)), pump_mVA=float(0.5 * V * p * abs(I2)), pump_real_mW=float(0.5 * V * p * I2.real), level_mV=float(abs(zo) * 2 / m * 1e3), pads_common_direct_mV=float(ev0 / m * 1e3), pads_common_at_the_pump_mV=float(abs(ev2) * 2 / m * 1e3))


print("steady state: supply, pump | direct current and power | pump: mV, mA, mVA, real power taken (+) or given back (-) | level")
for V in (0.91, 0.94, 0.97):
    for p in (0.25, 0.30, 0.35, 0.38, 0.40, 0.42, 0.43, 0.44, 0.46):
        r = steady(V, p)
        out["steady"].append(r)
        print("  %.2f V %2.0f %% | %.2f mA %.2f mW | %.0f mV %.2f mA %.3f mVA %+.4f mW | %.0f mV | common to both pads: %.0f mV direct, %.0f mV at the pump" % (V, 100 * p, r["direct_mA"], r["direct_mW"], r["pump_mV"], r["pump_mA"], r["pump_mVA"], r["pump_real_mW"], r["level_mV"], r["pads_common_direct_mV"], r["pads_common_at_the_pump_mV"]), flush=True)
print("energy of one decision, m = 1 (four decisions in a row, seeds of plus and minus one count of 54.2 uA)")
for V, p, E, N in ((0.94, 0.25, 1.5, 1), (0.94, 0.30, 1.5, 1), (0.94, 0.35, 1.5, 1), (0.94, 0.38, 1.5, 1), (0.94, 0.25, 16.0, 2), (0.94, 0.40, 1.5, 2), (0.94, 0.42, 1.5, 2), (0.94, 0.43, 1.5, 2), (0.94, 0.44, 1.5, 2), (0.91, 0.46, 1.5, 4), (0.94, 0.25, 48.0, 4), (0.94, 0.25, 105.0, 8)):
    c = u3.seqc(V, p, E, N, 1.0)
    r0 = u3.tune(V, p, E)
    u = np.exp(1j * math.radians(r0["phi0_deg"]))
    S = 0.0542 * u * np.array([[1.0], [-1.0], [1.0], [-1.0]])
    z, en, ch = sq.run_seq(c, S, noise=0.0, energy=True)
    q = dict(V=V, pump=p, edge=E, slots=N, energy_fJ=float(en[1:3].mean()), charge_fC=float(ch[1:3].mean()), mean_mW=float(en[1:3].mean() / (N * sq.SLOT)), level_mV=float(np.abs(z).mean() * 1e3), sigma_uA=r0["sigma_uA"], t90mV=r0["t90mV"], phi0_deg=r0["phi0_deg"])
    out["decision"].append(q)
    print("  %.2f V %2.0f %% edge %5.1f ps, %d slots: %.1f fJ (%.2f mW on the mean) ; %.0f mV at the read ; noise %.2f uA, 90 mV after %.1f ps" % (V, 100 * p, E, N, q["energy_fJ"], q["mean_mW"], q["level_mV"], q["sigma_uA"], q["t90mV"]), flush=True)
json.dump(out, open(os.path.join(HERE, "u4_ops.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
