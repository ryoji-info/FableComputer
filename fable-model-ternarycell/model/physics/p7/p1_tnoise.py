# -*- coding: utf-8 -*-
"""P1 / P2 (physics check of round 3, second subagent): noise that comes from the fluctuation of the hot electrons' own temperature.  Estimate, no run.
The electrons of an arm are a small body with the heat capacity C: their temperature fluctuates with <dT^2> = k T^2 / C (equilibrium formula, used at the hot electrons' temperature), with the cooling time as memory (2.5 ps).
The read depends on the temperature (P1).  How much: from the runs with the cooling time changed by a tenth (runs_a85s_076_*_p1_tenth, nominal clock): shift of the output of each bit along the read axis per kelvin of the mean temperature.
Largest effect: the output follows every fluctuation at once (in truth the wave needs 2 to 4 ps, so the true number is smaller).
C: derivative of the energy of the ideal gas in graphene (electrons and holes) at constant density, for the density of the bit over the whole arm (585 x 686 nm).
Compared with the arms' noise of the plan at the hot electrons' temperature.
usage: python p1_tnoise.py     printed: p1_tnoise.out ; written: p1_tnoise.json"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_ft as kf
from a85 import A85

L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
EF, KB = kf.EF, kf.KB
PL = {0.85: (0.2855, 32.4), 0.40: (0.1983, 22.9)}
AREA = 585.2e-9 * 686e-9
out = []


def cap(n, T):
    """heat capacity per area in units of k (per m^2) at net density n (1e12 per cm^2), temperature T (K)"""
    e = lambda t: float(kf.Gas.en(np.array(n), KB * t / EF)) * EF                # energy per (1e12 per cm^2) in eV
    return (e(T * 1.01) - e(T * 0.99)) / (0.02 * T) / KB * 1e16


# test: low temperature, C = (2 pi^2 / 3) n k (kT/E_F) for graphene
t = cap(1.0, 60.0) / (2 * math.pi ** 2 / 3 * 1e16 * KB * 60 / EF)
print("test: heat capacity at 60 K against the formula for low temperatures: %.4f (expected 1 within a few percent)" % t)
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    r = L("runs_a85s_076_%s_p1_tenth" % t2)["rows"]
    A0 = {0.85: 0.260, 0.40: 0.375}[tau]
    q = {(v["tc"], v["lam"]): v for v in r if abs(v["A"] - A0) < 1e-9}
    y = lambda tc, b: complex(*q[tc, b]["S"][-1])
    th, M = np.angle(y(2.5, 1.0) - y(2.5, 0.0)), abs(y(2.5, 1.0) - y(2.5, 0.0)) / 2
    m, f = PL[tau]
    for b in (0.0, 1.0):
        T = q[2.5, b]["T"][-1]
        dT = q[2.75, b]["T"][-1] - q[2.25, b]["T"][-1]
        ds = ((y(2.75, b) - y(2.25, b)) * np.exp(-1j * th)).real / M
        ln = [2 * v * 0.76e-9 for v in A85["len"]]
        den = [1 + A85["si"][int(b)], 1.0, 1 + A85["so"][int(b)]]
        C = sum(cap(n, T) * l * 686e-9 for n, l in zip(den, ln))
        N = sum(n * 1e16 * l * 686e-9 for n, l in zip(den, ln))
        sT = T / math.sqrt(C)
        noise = abs(ds / dT) * sT
        plan = m / f / math.sqrt(2) * math.sqrt(T / 353.0) / M
        out.append(dict(friction_ps=tau, bit=int(b), T=T, electrons=N, heat_capacity_in_k=C, rms_T=sT, shift_per_K_in_margins=ds / dT, noise_from_temperature_in_margins=noise, noise_of_the_arm_in_margins=plan, together_over_alone=math.hypot(noise, plan) / plan))
        print("%.2f ps, bit %d: %.0f net electrons at %.0f K, heat capacity %.0f k, temperature fluctuates by %.1f K rms ; read moves by %+.5f margins per K ; so at most %.4f margins rms per arm, against %.4f of the arm's thermal noise ; together %.3f times the thermal noise alone" % (
            tau, b, N, T, C, sT, ds / dT, noise, plan, math.hypot(noise, plan) / plan))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "p1_tnoise.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
