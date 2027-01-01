# -*- coding: utf-8 -*-
"""Q5: what a metal strip over the crest end of the final arm picks up.  Field calculation (two-dimensional electrostatics, x along the arm, z through the stack) with round 1's program p5_strip.py (copied, not changed).
Geometry: closed end of the sheet at x = 0; strip 5 nm above the sheet over the last l1 nm (reaching 5 nm past the end), slit, then the clock gate; S gate 5 nm and back gate about 10 nm below, both held.
The density under the strip swings by y (given; the same everywhere under the strip).  The strip floats and is loaded with C_load (input of a transistor plus wire).
Result: voltage of the strip per unit of the density swing (1e12 per cm^2), its own capacitance to the held electrodes, what the clock gate couples in, and the source impedance at 1 THz.
Written: q5_strip.json, q5_strip.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p5_strip as p5

E, W = 1.602176634e-19, 0.686
C0, CQ = p5.C0, p5.CQ
w1 = 2 * math.pi * 1e12


def pick(l1, slit=10, load=0.0, air=20.0, d1=5):
    """load in fF for the whole width of 0.686 um.  Charges per metre of width."""
    na, A = p5.cell_a(l1, d1=d1, slit=slit, air=air, over=200)
    i = {n: k for k, n in enumerate(na)}
    s, h, c = i["strip"], i["sheet1"], i["clock"]
    CL = load * 1e-15 / (W * 1e-6)
    q1 = -E * 1e16 * l1 * 1e-9                                              # charge of the sheet under the strip for a density swing +1 (electrons)
    # unknown potentials: strip Vs, sheet phi1:  C_hh phi1 + C_hs Vs = q1 ;  C_sh phi1 + (C_ss + CL) Vs = 0
    M = np.array([[A[h, h], A[h, s]], [A[s, h], A[s, s] + CL]])
    ph, Vs = np.linalg.solve(M, [q1, 0.0])
    # held strip: electric potential of the sheet per unit density
    held = q1 / A[h, h]
    # the clock gate's voltage on the strip with the sheet's charge kept: C_sc
    Mc = np.linalg.solve(M, [-A[h, c], -A[s, c]])
    own = (A[s, s]) * W * 1e-6 * 1e15                                          # fF, everything else held
    # Thevenin source: open voltage, and capacitance seen at the strip with the sheet's charge fixed
    cs = (A[s, s] - A[s, h] ** 2 / A[h, h]) * W * 1e-6 * 1e15
    return dict(l1=l1, slit=slit, load=load, V_mV=-Vs * 1e3, sheet_mV=-ph * 1e3, sheet_held_mV=-held * 1e3, own_fF=own, source_fF=cs, Z1THz=1 / (w1 * cs * 1e-15), clock=Mc[1])


if __name__ == "__main__":
    t0 = time.time()
    out = []
    print("e n0/C0 = %.1f mV ; both gates held, plates, no edges: %.1f mV of electric potential per unit of density" % (E * 1e16 / C0 * 1e3, E * 1e16 / 2 / C0 * 1e3))
    print("strip over the last l1 nm; voltage of the strip per unit of density swing under it, for three loads; share of the clock gate's voltage that appears on the strip (sheet's charge kept)")
    for l1 in (20, 40, 60, 73, 85):
        r = [pick(l1, load=c) for c in (0.0, 0.2, 0.5, 1.0)]
        out += r
        print("   l1 %3d nm: %.1f mV open, %.1f mV with 0.2 fF, %.1f mV with 0.5 fF, %.1f mV with 1 fF ; sheet itself %.1f mV (strip held: %.1f) ; strip's capacitance %.3f fF, as a source %.3f fF = %.0f ohm at 1 THz ; clock gate %.3f" % (
            l1, *[q["V_mV"] for q in r], r[0]["sheet_mV"], r[0]["sheet_held_mV"], r[0]["own_fF"], r[0]["source_fF"], r[0]["Z1THz"], r[0]["clock"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "q5_strip.json"), "w"), indent=1)
    print("time %.0f s" % (time.time() - t0))
