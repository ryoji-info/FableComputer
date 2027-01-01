# -*- coding: utf-8 -*-
"""u2_load2.py (lane pump, U2 a): u2_load.py again with the supply tuned to the loaded pair.
u2_load.py kept 0.94 V.  When the load takes the place of the damping resistor R_L, less direct voltage is lost in R_L, the junctions stand higher and the pair rings without the pump.
Here the threshold of the loaded pair (first supply level at which a small wave stays without a pump, steps of 5 mV) is found first; the supply is set 30 mV below it, as Part IV has it (0.97 and 0.94 V).
Everything else as in u2_load.py: ideal step-down, load inside the tank, least resistance of the inductor: quality factor 20 (assumed).
Also: the noise as an input current of the loaded pair, the seed that sets its phase with F = 6.7, the time from the edge's start to 90 % of its level, what a wrong load does (+-20 %), and the spread of the line's voltage over random weights of the column.
written: u2_load2.json, printed: u2_load2.out"""
import json
import math
import os
import time

import numpy as np

import pairfast as pf
import pumplib as pl
import u2_load as ul

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
W, FD = pf.W, pf.FD


def threshold(GL, CL, cell):
    Vs = np.arange(0.84, 1.021, 0.005)
    P = pf.Pair(len(Vs), dt=0.005, GL=GL, CL=CL, **cell)
    a = np.zeros(len(Vs), complex)
    n = int(90 / 0.005)
    per = int(round(4 / FD / 0.005))
    for k in range(n):
        tm = (k + 0.5) * 0.005
        P.step(Vs * pf.edge(tm, 3.0, 3.0), 0.02 * math.cos(W * tm) if tm < 10 else 0.0)
        if k >= n - per:
            a += P.odd() * np.exp(-1j * W * (k + 1) * 0.005)
    lv = np.abs(a) * 2 / per * 1e3
    on = np.where(lv > 5.0)[0]
    return float(Vs[on[0]]) if len(on) else None


out = dict(what=__doc__.split("\n")[0], rows=[])
print("threshold of the pair without a load: %.3f V" % threshold(0.0, 0.0, ul.cell_with(0.0, 0.0)))
for t in ("0.85", "0.40"):
    q = ul.CELL1[t]
    for n in (1, 2, 3, 4, 5, 6):
        r = 0.47 if t == "0.85" else 0.68
        V, fail = 0.94, None
        for it in range(8):
            GL, CL = n * r * r * q["Y"].real, n * r * r * ul.C1T[t]
            if CL > pf.CELL["Cp"]:
                fail = "the load's capacitance is more than the tank's metal"
                break
            cell = ul.cell_with(GL, CL)
            th = threshold(GL, CL, cell)
            if th is None:
                fail = "no threshold"
                break
            V = th - 0.03
            lv, pw, z = ul.level(GL, CL, V, 0.25)
            if lv < 0.05:
                fail = "no level"
                break
            rn = q["V"] / lv
            if abs(rn - r) < 2e-3 * r:
                r = rn
                break
            r = rn
        if fail:
            out["rows"].append(dict(friction_ps=t, cells=n, works=False, reason=fail))
            print("%s ps, %d cells: %s (load %.2f mS, %.2f fF)" % (t, n, fail, GL, CL), flush=True)
            break
        kwc = dict(GL=GL, CL=CL, **cell)
        silent = float(np.abs(pl.run(pl.case(V=V, p=0.0, tc=3.0, tr=60.0, env=lambda x: 1.0 if x < 6 else 0.0), [0.05], noise=0.0, **kwc)["z"][-1][0]) * 1e3)
        lin = pl.linear(pl.case(V=V, p=0.25, tc=5.0, tr=12.0), B=2000, eps=1e-4, **kwc)
        ph = lin["phi0_deg"]
        # time to 90 % of the level with a seed of 0.1 mA, edge 3 ps
        mk = np.arange(5.0, 25.0, 0.5)
        zz = pl.run(pl.case(V=V, p=0.25, tc=4.5, tr=25.0), [0.1 * np.exp(1j * math.radians(ph))], noise=0.0, marks=mk, **kwc)["z"][:, 0]
        a = np.abs(zz)
        t90 = float(mk[np.argmax(a > 0.9 * a[-1])] - 3.0)
        # sign errors with a seed of 0.1 mA, noise on
        zn = pl.run(pl.case(V=V, p=0.25, tc=4.5, tr=16.0), 0.1 * np.exp(1j * math.radians(ph)) * np.where(np.arange(4000) % 2 == 0, 1, -1), noise=1.0, seed=9, **kwc)["z"][-1]
        wrong = int(((zn * np.conj(zz[-1])).real * np.where(np.arange(4000) % 2 == 0, 1, -1) < 0).sum())
        # the load off by 20 % (tank and damping as cut for the right load)
        dev = {}
        zr = z[0] if math.cos(math.radians(ph)) < 0 else z[1]                    # ul.level runs seeds of -0.1 and +0.1 mA: take the one with this phase
        for x in (0.8, 1.2):
            l2 = pl.run(pl.case(V=V, p=0.25, tc=3.0, tr=45.0), [0.1 * np.exp(1j * math.radians(ph))], noise=0.0, GL=GL * x, CL=CL * x, **cell)["z"][-1][0]
            dev["%g" % x] = [float(abs(l2) / lv - 1), float(np.degrees(np.angle(l2 / zr)))]
        # noise of size and phase per carrier period
        zs = pl.run(pl.case(V=V, p=0.25, tc=3.0, tr=40.0), 0.2 * np.exp(1j * math.radians(ph)) * np.ones(400), noise=1.0, marks=[28.0, 34.0, 40.0], seed=7, **kwc)["z"]
        m0 = zs.mean()
        amp, phs = (zs * np.conj(m0)).real / abs(m0) ** 2, np.degrees(np.angle(zs * np.conj(m0)))
        P = n * q["P_uW"]
        e = dict(friction_ps=t, cells=n, works=True, threshold_V=V + 0.03, V=V, ratio=r, pair_mV=lv * 1e3, line_mV=r * lv * 1e3, load_mS=GL, load_fF=CL, RL_ohm=cell["RL"] * 1e3, to_the_cells_uW=P, supply_mW=pw, efficiency=P * 1e-3 / pw, without_pump_mV=silent, sigma_uA=lin["sigma_uA"], seed_for_F67_uA=6.7 * lin["sigma_uA"], phi0_deg=ph, t90_ps=t90, wrong_with_0p1mA=[wrong, 4000], load_off_20_percent=dev, size_noise_percent=float(amp.std() * 100), phase_noise_deg=float(phs.std()))
        out["rows"].append(e)
        print("%s ps, %d cells: threshold %.3f V, supply %.3f V ; pair %.0f mV, step-down %.3f ; load %.2f mS, %.2f fF, R_L %.1f ohm ; %.0f uW to the cells from %.2f mW = %.2f %% ; without pump %.1f mV ; noise %.1f uA (F 6.7 with %.0f uA), %d of 4000 wrong with 0.1 mA ; 90 %% after %.1f ps ; load -20 / +20 %%: size %+.1f / %+.1f %%, phase %+.1f / %+.1f deg ; noise of size %.2f %%, phase %.2f deg ; %.0f s" % (
            t, n, V + 0.03, V, lv * 1e3, r, GL, CL, cell["RL"] * 1e3, P, pw, 100 * e["efficiency"], silent, lin["sigma_uA"], e["seed_for_F67_uA"], wrong, t90, 100 * dev["0.8"][0], 100 * dev["1.2"][0], dev["0.8"][1], dev["1.2"][1], e["size_noise_percent"], e["phase_noise_deg"], time.time() - T0), flush=True)
        json.dump(out, open(os.path.join(HERE, "u2_load2.json"), "w"), indent=1)
json.dump(out, open(os.path.join(HERE, "u2_load2.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
