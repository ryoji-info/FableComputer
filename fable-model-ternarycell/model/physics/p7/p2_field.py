# -*- coding: utf-8 -*-
"""P2: one metal strip over the crest ends of several arms.  Field calculation with round 1's p5_strip.py (copied, not changed), as in round 2's q5_strip.py, for n arms side by side under one strip.
Cross-section along an arm (per metre of width): sheet, S gate 5 nm and back gate 10 nm below, strip 5 nm above the last l1 nm, slit, clock gate.  In the space between two arms: the same without sheet and S gate
(every arm has its own S gates, so they are cut there); the strip and the clock gate run through.
n arms of width W = 0.686 um, space g between them.  Charges q_i of the sheets under the strip given (density swing d_i, 1e12 per cm^2, uniform over l1).
  V = - W beta sum(q_i) / (n C_src + (n - 1) g c_gap + C_load) ,   beta = A_sh / A_hh ,   C_src = W (A_ss - A_sh^2 / A_hh)
  held strip: charge on the strip Q = W beta sum(q_i) (sign: of the sheet's mirror charge), current = w Q
Test: n = 1, l1 = 60, slit 10 against round 2's q5_strip.json.
Written: p2_field.json, p2_field.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p5_strip as p5

E, W = 1.602176634e-19, 0.686e-6
C0 = p5.C0
w1 = 2 * math.pi * 1e12


def section(l1, slit, air=20.0, over=200):
    """matrix of the cross-section through an arm, reduced to what is needed (F per metre of width)"""
    na, A = p5.cell_a(l1, d1=5, slit=slit, air=air, over=over)
    i = {n: k for k, n in enumerate(na)}
    s, h, c, S, b, r = [i[k] for k in ("strip", "sheet1", "clock", "S", "bottom", "rest")]
    return dict(ss=A[s, s], sh=A[s, h], hh=A[h, h], sc=A[s, c], hc=A[h, c], sS=A[s, S], hS=A[h, S], sb=A[s, b], sr=A[s, r], hr=A[h, r], cc=A[c, c])


def gap_section(l1, slit, air=20.0, over=200):
    """strip and clock gate over the back gate alone (no sheet, no S gate)"""
    L, t = l1 + slit + over, 10
    conds = [("bottom", -L, 60, -15, -10), ("strip", -l1, 5, 5, 5 + t), ("clock", -L, -l1 - slit, 5, 5 + t)]
    na, A = p5.capacitance(conds, -L, 200, -60, 200, eps_air_above=air)
    i = {n: k for k, n in enumerate(na)}
    return dict(ss=A[i["strip"], i["strip"]], sc=A[i["strip"], i["clock"]])


def strips(m, gp, l1, n, load=0.0, g=0.0):
    """n arms, load in fF, space g in m.  Returns mV per unit of density for the SUM of the arms' densities, for the mean, source, clock coupling, held charge"""
    q = -E * 1e16 * l1 * 1e-9
    beta = m["sh"] / m["hh"]
    Cs = W * (m["ss"] - m["sh"] ** 2 / m["hh"])
    Cx = (n - 1) * g * gp["ss"] + load * 1e-15
    tot = n * Cs + Cx
    per_sum = -W * beta * q / tot                                             # V per unit of sum(d_i)   (negative: electrons)
    kc = -(n * W * (m["sc"] - m["sh"] * m["hc"] / m["hh"]) + (n - 1) * g * gp["sc"]) / tot
    Q = W * beta * q                                                          # charge on the held strip per unit of density of one arm
    return dict(n=n, load_fF=load, gap_nm=g * 1e9, mV_per_unit_of_the_sum=abs(per_sum) * 1e3, mV_per_unit_of_the_mean=abs(per_sum) * n * 1e3, source_fF=(n * Cs + (n - 1) * g * gp["ss"]) * 1e15, source_ohm_1THz=1 / (w1 * (n * Cs + (n - 1) * g * gp["ss"])),
                clock_share=kc, held_charge_aC_per_unit_of_one_arm=abs(Q) * 1e18, held_current_mA_per_unit_of_one_arm=abs(Q) * w1 * 1e3, held_clock_current_mA_per_V=w1 * abs(n * W * (m["sc"] - m["sh"] * m["hc"] / m["hh"]) + (n - 1) * g * gp["sc"]) * 1e3, share_of_the_sheets_charge_on_the_strip=abs(beta))


if __name__ == "__main__":
    t0 = time.time()
    out = []
    r2 = {(r["l1"], r["load"]): r for r in json.load(open(os.path.join(HERE, "round2_q5_strip.json")))}
    for l1, slit, name in ((60, 10, "as modelled"), (46, 8, "as to be built, times 0.76")):
        m, gp = section(l1, slit), gap_section(l1, slit)
        print("strip %d nm, slit %d nm (%s): strip against everything %.3f fF per um of width over the arm, %.3f fF per um over the space between two arms ; share of the sheet's charge that stands on the held strip %.3f (plates: 0.5)" % (
            l1, slit, name, m["ss"] * 1e9, gp["ss"] * 1e9, abs(m["sh"] / m["hh"])))
        if l1 == 60:
            for c in (0.0, 0.2, 0.5, 1.0):
                r = strips(m, gp, l1, 1, c)
                print("   test, one arm, %.1f fF: %.2f mV, round 2 %.2f mV ; clock %.4f, round 2 %.4f" % (c, r["mV_per_unit_of_the_sum"], r2[60, c]["V_mV"], abs(r["clock_share"]), r2[60, c]["clock"]))
        print("   arms, space, load: mV per unit of density of ONE arm (the others at rest) | mV per unit of density that all arms have in common | source: fF, ohm at 1 THz | share of the clock's voltage")
        for g in (0.0, 200e-9):
            for n in (1, 2, 3, 7):
                if n == 1 and g:
                    continue
                for c in (0.0, 0.2, 0.5, 1.0):
                    r = strips(m, gp, l1, n, c, g)
                    out.append(dict(r, strip_nm=l1, slit_nm=slit))
                    print("   n %d, %3.0f nm, %.1f fF: %6.2f | %6.2f | %.3f fF, %.0f ohm | %.3f" % (n, g * 1e9, c, r["mV_per_unit_of_the_sum"], r["mV_per_unit_of_the_mean"], r["source_fF"], r["source_ohm_1THz"], abs(r["clock_share"])))
        r = strips(m, gp, l1, 1)
        print("   strip held at a fixed potential: %.2f aC and %.4f mA (1 THz, peak) per unit of density of one arm ; from the clock gate %.3f mA per V" % (r["held_charge_aC_per_unit_of_one_arm"], r["held_current_mA_per_unit_of_one_arm"], r["held_clock_current_mA_per_V"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "p2_field.json"), "w"), indent=1)
    print("time %.0f s, written %s" % (time.time() - t0, time.strftime("%Y-%m-%d %H:%M:%S")))
