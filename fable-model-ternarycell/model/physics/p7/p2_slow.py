# -*- coding: utf-8 -*-
"""P2 (physics check of round 3, second subagent): the slow step that a strip sees when the bit of an arm changes, beside the 1-THz wave.  Field calculation with round 1's p5_strip.capacitance (copied, not changed).
The strip lies over the outer S gate.  Bit 0 -> 1: that gate moves by -298 mV, the density of the sheet over it from 2.0 to 1.2, the sheet's electrochemical potential is held by the side contacts.
(The first form of this calculation, p2_static.py, used only the change of the density with the S gate held, as for the wave.  That is wrong for the slow step, because the S gate itself moves.  It is deleted.)
Two calculations:
 A. density as designed (2.0 -> 1.2): the sheet's electric potential follows its chemical potential, d phi = mu(n1) - mu(n0) (electrochemical potential held by the side contacts);
 C. everything solved together: strip without direct current, no net charge change on strip and load; the density under the strip follows from S gate, strip and mu(n).  It shows how far the density of bit 1 then is from the designed 1.2.
Cross-section along the arm: back gate 10 nm below the sheet, S gates 5 nm below it (outer one over the last 85 nm, gap 60 nm, inner one), strip 5 nm above the last 60 nm, slit, clock gate; as to be built: 65, 46, strip 46, slit 8.
n arms on one strip: the arm's slow charge adds like the wave's; V = (charge without voltage) / (n C + load).
usage: python p2_slow.py     printed: p2_slow.out ; written: p2_slow.json"""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import brentq, fsolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
import p5_strip as p5

E, W = ka.E, 0.686e-6
EF1 = ka.HBAR * 1e6 * math.sqrt(math.pi * 1e16) / E
mu = lambda n, T: ka.mu_of(n, T) * EF1 * math.sqrt(n)                          # V
C0 = p5.C0
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in L("p2_field")}
out = []
r2 = L("round2_outer_components")["S_gates"]["outer_each"]
dVS = r2["step_bit0_to_bit1_mV"] * 1e-3
print("step of the outer S gate %.1f mV (round 2, 353 K)" % (dVS * 1e3))


def section(l1, slit, so, gap, t=10, over=200, air=20.0):
    Lx = l1 + slit + over
    conds = [("bottom", -Lx, 60, -15, -10), ("So", -so, 0, -6, -5), ("Si", -Lx, -so - gap, -6, -5), ("sheet1", -l1, 0, 0, 0), ("sheet2", -so, -l1 - 1, 0, 0), ("rest", -Lx, -so - 1, 0, 0),
             ("strip", -l1, 5, 5, 5 + t), ("clock", -Lx, -l1 - slit, 5, 5 + t)]
    na, A = p5.capacitance(conds, -Lx, 200, -60, 200, eps_air_above=air)
    return {n: i for i, n in enumerate(na)}, A


for l1, slit, so, gap, lf, nm in ((46, 8, 65, 46, 0.76, "as to be built"), (60, 10, 85, 60, 1.0, "as modelled")):
    ix, A = section(l1, slit, so, gap)
    s, h, h2, S = ix["strip"], ix["sheet1"], ix["sheet2"], ix["So"]
    Css = A[s, s]
    print("%s: strip %.3f fF per um of width, of it to the sheet under it %.3f, to the rest of the sheet over the outer gate %.3f, to the outer S gate %.4f, to the clock gate %.3f" % (nm, Css * 1e9, -A[s, h] * 1e9, -A[s, h2] * 1e9, -A[s, S] * 1e9, -A[s, ix["clock"]] * 1e9))
    # test: the wave's number (S gate held, charge given, the rest of the sheet held) against p2_field
    beta = A[s, h] / A[h, h]
    Cw = W * (Css - A[s, h] ** 2 / A[h, h])
    q1 = -E * 1e16 * l1 * 1e-9
    gam = abs(W * beta * q1 / Cw) * 1e3
    print("   test: wave, no load: %.1f mV per unit of density, p2_field %.1f" % (gam, F[(l1, 1, 0.0, 0.0)]["mV_per_unit_of_the_sum"]))
    for tau, t2 in ((0.85, "85"), (0.40, "40")):
        run = L("runs_a85s_%03d_%s_p1" % (round(100 * lf), t2))
        q = {b: [r for r in run["rows"] if abs(r["tc"] - 2.5) < 1e-9 and r["lam"] == b][0] for b in (0.0, 1.0)}
        D = abs(complex(*q[1.0]["S"][-1]) - complex(*q[0.0]["S"][-1]))
        for T, tn in ((353.0, "353 K"), (None, "hot")):
            T0, T1 = (T, T) if T else (q[0.0]["T"][-1], q[1.0]["T"][-1])
            dphi = mu(1.2, T1) - mu(2.0, T0)                                  # A: densities asked for by the gates at 353 K (2.0, 1.2); hot: same densities, hot chemical potential
            QA = -W * ((A[s, h] + A[s, h2]) * dphi + A[s, S] * dVS)          # charge that the strip would take up if it were held (sign: to be balanced)
            CA = W * Css
            e = dict(lengths=nm, friction_ps=tau, electrons=tn, sheet_potential_step_mV=dphi * 1e3, wave_step_density=D, arms={})
            txt = []
            for n in (1, 2, 3, 7):
                for CL in (0.0, 0.2, 0.5, 1.0):
                    tot = n * CA + CL * 1e-15
                    vA = QA / tot                                              # one arm changes, the others stay
                    wv = D * F[(l1, n, 0.0, CL)]["mV_per_unit_of_the_sum"]
                    e["arms"]["n%d_%.1f_fF" % (n, CL)] = dict(slow_step_of_one_arm_mV=vA * 1e3, all_arms_change_mV=n * vA * 1e3, wave_step_of_one_arm_peak_mV=wv)
                    if n in (1, 3):
                        txt.append("n%d %.1f fF: %+.0f (all %+.0f), wave %.0f" % (n, CL, vA * 1e3, n * vA * 1e3, wv))
            # C: k of n arms change; the others stay at bit 0; unknown: strip, density under the strip of the two kinds of arms
            if T:
                e["solved_together"] = {}
                for n, k in ((1, 1), (3, 1), (3, 3)):
                    for CL in (0.0, 0.2, 0.5):
                        def eq(v):
                            Vs, n1, n0 = v
                            p1, p0 = mu(n1, T) - mu(2.0, T), mu(n0, T) - mu(2.0, T)
                            ch = lambda ph, VS: A[h, h] * ph + A[h, h2] * ph + A[h, s] * Vs + A[h, S] * VS     # change of the charge of sheet1 per m of width
                            qs = lambda ph, VS: (A[s, h] + A[s, h2]) * ph + A[s, S] * VS
                            return [((k * qs(p1, dVS) + (n - k) * qs(p0, 0.0) + n * Css * Vs) * W + CL * 1e-15 * Vs) * 1e16, (ch(p1, dVS) + E * 1e16 * (n1 - 2.0) * l1 * 1e-9) * 1e10, (ch(p0, 0.0) + E * 1e16 * (n0 - 2.0) * l1 * 1e-9) * 1e10]
                        v, _, ok, msg = fsolve(eq, [-0.05, 1.1, 2.0], full_output=True)
                        assert ok == 1, msg
                        e["solved_together"]["n%d_k%d_%.1f_fF" % (n, k, CL)] = dict(strip_mV=v[0] * 1e3, density_of_the_arm_at_bit_1=v[1], density_of_an_arm_at_bit_0=v[2])
                        txt.append("solved together, n%d k%d %.1f fF: strip %+.0f mV, density for bit 1 %.2f, others %.2f" % (n, k, CL, v[0] * 1e3, v[1], v[2]))
                # test: the strip held gives the designed density back
                g = lambda n1: A[h, h] * (mu(n1, T) - mu(2.0, T)) + A[h, h2] * (mu(n1, T) - mu(2.0, T)) + A[h, S] * dVS + E * 1e16 * (n1 - 2.0) * l1 * 1e-9
                n1h = brentq(g, 0.3, 2.0)
                e["density_for_bit_1_with_the_strip_held"] = n1h
                txt.append("test: strip held, density for bit 1 %.3f (plates: 1.2)" % n1h)
            out.append(e)
            print("   %.2f ps, %-5s: sheet's electric potential moves by %+.0f mV ; strip in mV: " % (tau, tn, dphi * 1e3) + " | ".join(txt))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "p2_slow.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
