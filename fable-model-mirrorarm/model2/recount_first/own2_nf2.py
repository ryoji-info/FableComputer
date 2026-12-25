# -*- coding: utf-8 -*-
"""own2_nf2.py - noise-free rows of the nominal clocks from my own program (own2.py with the damping) beside the first code's stored rows,
lane C's program and the first code's own grid check. Three slots; the wave is that of the third slot (the only one of the counted slots
1 and 2 with unequal bits), read end 42.864.
usage: own2_nf2.py grid <set> ...     cells x 1 and x 2 (law G), x 1 (law M)
       own2_nf2.py wrong <set> ...    usual grid; the plan's values, then the other law, the other friction time, kappa 0, kappa 1, round 1's rule"""
import sys
import time

import numpy as np

import own2 as O
import own2_nf as N
import reader2 as R

GRID3 = {"M220-M-85": (0.1397, 0.1385, 0.1383), "MC2-M-85": (0.2313, 0.2301, 0.2298), "M220-G-85": (0.2523, 0.2506, 0.2503), "MC2-G-85": (0.3230, 0.3218, 0.3216),
         "A85-G-85": (0.6176, 0.6109, 0.6095), "A40-G-40": (0.4225, 0.4182, 0.4174), "MC2-G-40": (0.2555, 0.2547, 0.2545)}       # driver's REPORT.md, section 6: usual cells, x 2, x 3
LANE = {"M220-G-85": 0.2539, "MC2-G-85": 0.3246, "A85-G-85": 0.6252, "A40-G-40": 0.4266, "MC2-G-40": 0.2566}


def go(name, f=1, **ch):
    v = N.values(name)
    v["N"] *= f
    v.update({k: x for k, x in ch.items() if k != "carry"})
    c = N.NOM[name]
    return O.run(rows=[(0, c, 0), (1, c, 0)], bits=(R.A_BITS, R.B_BITS), npp=400 * f, nslots=3, dec=4 * f, carry=ch.get("carry", True), **v)


wave = lambda Z: abs(Z[0][1, 2] - Z[1][1, 2])
for name in sys.argv[2:]:
    S = np.array([q["Z"] for q in N.stored(name, N.NOM[name])])[:, 1, 1:3]
    if sys.argv[1] == "grid":
        w = []
        for f in ((1, 2) if "-G-" in name else (1,)):
            r = go(name, f)
            w.append(wave(r["Z"]))
            print("%-10s %4d cells: own wave %.4f, first code %.4f (%+.2f %%), lane C %s | speed %.4f density %.4f  %.0f s %s"
                  % (name, N.values(name)["N"] * f, w[-1], GRID3[name][f - 1], 100 * (w[-1] / GRID3[name][f - 1] - 1), LANE.get(name, "-"), r["umax"].max(), r["hmin"].min(), r["seconds"], time.strftime("%H:%M:%S")), flush=True)
        if len(w) == 2:
            lim, l1 = w[1] + (w[1] - w[0]) / 3, GRID3[name][1] + (GRID3[name][1] - GRID3[name][0]) / 3
            print("%-10s carried on to a very fine grid (error with the square of the cell): own %.4f, first code %.4f (%+.2f %%), lane C %.4f (%+.2f %% over own)"
                  % (name, lim, l1, 100 * (lim / l1 - 1), LANE[name], 100 * (LANE[name] / lim - 1)), flush=True)
    else:
        v = N.values(name)
        other = dict(law="G" if v["law"] == "M" else "M")
        tau2 = dict(tau=N.V["friction_times"]["40" if name.endswith("85") else "85"]["tau"])
        for lab, ch in (("as the plan says", {}), ("other law", other), ("other friction time", tau2), ("kappa 0", dict(kappa=0.0)), ("kappa 1", dict(kappa=1.0)), ("round 1's rule of the leaving fluid", dict(carry=False))):
            r = go(name, 1, **ch)
            d = np.abs(r["Z"][:, 1, 1:] - S) / np.abs(S)
            print("%-10s %-36s largest difference from the stored phasors %.4f of their size | wave %.4f (stored %.4f)" % (name, lab, d.max(), wave(r["Z"]), abs(S[0][1] - S[1][1])), flush=True)
