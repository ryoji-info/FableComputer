# -*- coding: utf-8 -*-
"""u2_load.py (lane pump, U2 a): a pumped pair as the source of a clock line.  In-model, one program (Part IV's circuit, my integrator, extended by a load at the pads).
One end of the pair drives the line of the left gate halves, the other end the line of the right ones: the two lines need opposite signs, and the ends of a pair have them.
Load of n cells of weight +-1 on one line (physics lane, p4_lines8.json): Y = 3.808 + 9.294i mS per cell at 104.4 mV (0.85 ps), 3.034 + 8.327i mS at 150.6 mV (0.40 ps), 1 THz.
The pair swings more than the line needs, so an IDEAL step-down (ratio r) stands between them: the pair sees n r^2 Y.  The capacitance of the load replaces metal of the tank capacitor (C_p falls by it),
and its conductance replaces a part of the deliberate damping (R_L falls), so that the tank keeps its frequency and as far as possible its quality factor of 4.  Least resistance left in the inductor: quality factor 20 (assumed).
Per friction time and n: r is solved so that the line gets its voltage; reported: level of the pair, r, power into the cells, direct power, efficiency, own oscillation, two phases, noise of size and phase, noise as an input current.
written: u2_load.json, printed: u2_load.out"""
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
W, FD = pf.W, pf.FD
CELL1 = {"0.85": dict(Y=3.8081148781574163 + 9.294026807382613j, V=0.10442479140224182, P_uW=16.727984790482907 + 24.865792986871885),
         "0.40": dict(Y=3.033561178059653 + 8.326532580158311j, V=0.15061267990707955, P_uW=23.93935188689598 + 44.81921043294731)}
C1T = {t: v["Y"].imag / (2 * math.pi) for t, v in CELL1.items()}               # fF per cell (mS / (rad per ps) = fF), at 1 THz
L, R4 = pf.CELL["Lodd"], pf.CELL["RL"]
CTOT = pf.CELL["Cp"] + pf.CELL["Cs"] + pf.CELL["Cd"]
G4 = R4 / (R4 ** 2 + (W * L) ** 2) * 1e0                                       # conductance per half that the series damping stands for, 1/kohm = mS
R20 = W * L / 20.0


def cell_with(GL, CL):
    """cell values with the load inside the tank: C_p falls by CL, R_L falls so that the whole conductance stays G4 (not below Q = 20)"""
    want = G4 - GL
    lo = R20 / (R20 ** 2 + (W * L) ** 2)
    if want <= lo:
        R = R20
    else:                                                                      # solve R / (R^2 + X^2) = want, small root
        X = W * L
        R = (1 - math.sqrt(max(0.0, 1 - 4 * want ** 2 * X ** 2))) / (2 * want)
    return dict(Cp=pf.CELL["Cp"] - CL, RL=R)


def settle(GL, CL, V=0.94, p=0.25, noise=0.0, B=2, T=45.0, seed=3, **kw):
    c = pl.case(V=V, p=p, tc=3.0, tr=T)
    S = 0.1 * np.where(np.arange(B) % 2 == 0, -1.0, 1.0)
    return c, S, cell_with(GL, CL)


def level(GL, CL, V=0.94, p=0.25):
    c, S, cell = settle(GL, CL, V, p)
    m = [45.0 + k / FD for k in range(4)]
    a = pl.run(c, S, noise=0.0, marks=m, power=True, GL=GL, CL=CL, **cell)
    b = pl.run(c, S, noise=0.0, marks=[45.0 - 6 / FD], power=True, GL=GL, CL=CL, **cell)
    pw = (a["energy_fJ"][0] - b["energy_fJ"][0]) / (9 / FD)
    return float(np.abs(a["z"]).mean()), float(pw), a["z"][0]


if __name__ == "__main__":
    res = dict(what=__doc__.split("\n")[0], tank=dict(C_fF_per_half=CTOT, L_pH=L * 1e3, X_ohm=W * L * 1e3, G_mS_of_the_damping=G4), cells=dict(C_fF_per_cell_at_1_THz=C1T), rows=[])
    print("tank per half %.3f fF, %.3f pH, reactance %.1f ohm, its damping stands for %.2f mS ; a cell on one line: %.3f fF | %.3f fF and %.2f | %.2f mS" % (CTOT, L * 1e3, W * L * 1e3, G4, C1T["0.85"], C1T["0.40"], CELL1["0.85"]["Y"].real, CELL1["0.40"]["Y"].real))
    lv0, pw0, _ = level(0.0, 0.0)
    print("no load: %.1f mV, %.2f mW from the supply ; power that the damping takes: %.0f uW" % (lv0 * 1e3, pw0, lv0 ** 2 * G4 * 1e3))
    res["no_load"] = dict(level_mV=lv0 * 1e3, supply_mW=pw0, damping_uW=lv0 ** 2 * G4 * 1e3)
    for V, p in ((0.94, 0.25), (0.97, 0.30), (1.00, 0.30)):
        for t in ("0.85", "0.40"):
            q = CELL1[t]
            for n in (1, 2, 3, 4, 5, 6, 8, 10):
                r = q["V"] / 0.19
                ok = True
                for it in range(12):                                               # the ratio that gives the line its voltage
                    GL, CL = n * r * r * q["Y"].real, n * r * r * C1T[t]
                    if CL > pf.CELL["Cp"]:
                        ok = False
                        break
                    lv, pw, z = level(GL, CL, V, p)
                    if lv < 0.02:
                        ok = False
                        break
                    rn = q["V"] / lv
                    if abs(rn - r) < 1e-3 * r:
                        r = rn
                        break
                    r = math.sqrt(r * rn) if it > 5 else rn
                    if r > 3:
                        ok = False
                        break
                if not ok:
                    res["rows"].append(dict(V=V, p=p, friction_ps=t, cells=n, works=False, reason="the load is more than the tank's metal capacitor" if CL > pf.CELL["Cp"] else "no level"))
                    print("%.2f V %2.0f %% %s ps, %2d cells: %s (r^2 C = %.2f fF of %.2f, r^2 G = %.2f of %.2f mS)" % (V, 100 * p, t, n, res["rows"][-1]["reason"], n * r * r * C1T[t], pf.CELL["Cp"], n * r * r * q["Y"].real, G4), flush=True)
                    if CL > pf.CELL["Cp"]:
                        break
                    continue
                cell = cell_with(GL, CL)
                # silent without the pump?  small start, no pump
                c0 = pl.case(V=V, p=0.0, tc=3.0, tr=60.0, env=lambda x: 1.0 if x < 6 else 0.0)
                z0 = pl.run(c0, [0.05], noise=0.0, GL=GL, CL=CL, **cell)["z"][-1]
                # two phases from twelve starts
                c1 = pl.case(V=V, p=p, tc=3.0, tr=70.0, env=lambda x: 1.0 if x < 6 else 0.0)
                z1 = pl.run(c1, 0.05 * np.exp(2j * math.pi * np.arange(12) / 12), noise=0.0, GL=GL, CL=CL, **cell)["z"][-1]
                a = np.angle(z1)
                k = np.round(((a - a[0]) % (2 * math.pi)) / math.pi) % 2
                sp = np.degrees(np.abs(np.angle(np.exp(2j * (a - a[0]))))).max() / 2
                two = bool(np.abs(z1).min() > 0.005 and sp < 10)
                # noise of size and phase in the steady state (one carrier period), 400 runs, three periods apart
                c2 = pl.case(V=V, p=p, tc=3.0, tr=40.0)
                zn = pl.run(c2, 0.2 * np.ones(400), noise=1.0, marks=[25.0, 30.0, 35.0, 40.0], seed=7, GL=GL, CL=CL, **cell)["z"]
                m0 = zn.mean()
                amp, ph = (zn * np.conj(m0) / abs(m0)).real / abs(m0), np.degrees(np.angle(zn * np.conj(m0)))
                out = n * q["P_uW"]
                e = dict(V=V, p=p, friction_ps=t, cells=n, works=True, ratio=r, pair_mV=lv * 1e3, line_mV=r * lv * 1e3, load_mS=GL, load_fF=CL, RL_ohm=cell["RL"] * 1e3, whole_conductance_mS=GL + cell["RL"] / (cell["RL"] ** 2 + (W * L) ** 2), to_the_cells_uW=out, check_uW=lv ** 2 * GL * 1e3, supply_mW=pw, efficiency=out * 1e-3 / pw, without_pump_mV=float(abs(z0[0]) * 1e3), two_phases=two, on_each=[int((k == 0).sum()), int((k == 1).sum())], size_noise_percent=float(amp.std() * 100), phase_noise_deg=float(ph.std()), wrong_sign=int((np.abs(ph) > 90).sum()))
                res["rows"].append(e)
                print("%.2f V %2.0f %% %s ps, %2d cells: pair %.0f mV, step-down %.3f, load %.2f mS and %.2f fF, R_L %.1f ohm (whole %.2f mS) ; %.0f uW to the cells (%.0f) from %.2f mW = %.2f %% ; without pump %.1f mV, two phases %s %s ; noise: size %.2f %%, phase %.2f deg ; %.0f s" % (
                    V, 100 * p, t, n, lv * 1e3, r, GL, CL, cell["RL"] * 1e3, e["whole_conductance_mS"], out, e["check_uW"], pw, 100 * e["efficiency"], e["without_pump_mV"], two, e["on_each"], e["size_noise_percent"], e["phase_noise_deg"], time.time() - T0), flush=True)
                json.dump(res, open(os.path.join(HERE, "u2_load.json"), "w"), indent=1)
    json.dump(res, open(os.path.join(HERE, "u2_load.json"), "w"), indent=1)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
