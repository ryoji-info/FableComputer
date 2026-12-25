# -*- coding: utf-8 -*-
"""Test of held_swing.py: its held states at the clock 0.020 (100 cells) against the linear solution of lin_swing.py, for both forms of the clock (reference subagent, second part, 23 December 2026).  Light.
Also: how far the ratio 'one voltage over Part VI's clock' at the strongest clock is from the linear one.  Writes held_swing_test.json."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS
S1, NAMES, JD = 1j * LC.W0, ("uniform", "voltage"), 0.05975
out = []
for d, J, strong in (("N", 0.0, 0.40), ("D", JD, 0.32)):
    c = {s: LS.CellW(s, J, NAMES) for s in (-0.2, 0.4)}
    H = {(r["R"], r["law"], r["clock"], r["swing"]): r["unequal"] for r in json.load(open(os.path.join(HERE, "held_swing_%s.json" % d)))["rows"]}
    a1, a2, a3 = [], [], []
    for R in (57.2, 65.0, 100.0, 150.0, 200.0):
        for a in (0.0, 0.26, 0.5):
            D = [abs(complex(c[0.4].clock(S1, R * 1.4 ** -a / LC.ZU, "dens")[0][0, q]) - complex(c[-0.2].clock(S1, R * 0.8 ** -a / LC.ZU, "dens")[0][0, q])) for q in (0, 1)]
            h = [H[R, a, 0.02, n] / 0.02 for n in NAMES]
            a1.append(h[0] / D[0] - 1); a2.append(h[1] / D[1] - 1)
            a3.append((H[R, a, strong, "voltage"] / H[R, a, strong, "uniform"]) / (D[1] / D[0]) - 1)
            out.append(dict(design=d, R=R, law=a, linear=D, held_0p02=h, ratio_linear=D[1] / D[0], ratio_0p02=h[1] / h[0], ratio_strong=H[R, a, strong, "voltage"] / H[R, a, strong, "uniform"], strong_clock=strong))
    p = lambda v: "%+.1f to %+.1f %%" % (100 * min(v), 100 * max(v))
    print("%s: held states at the clock 0.020 over the linear solution, wave for unequal bits: Part VI's clock %s, one voltage %s; ratio of the two forms at the clock %.2f over the linear ratio: %s" % (d, p(a1), p(a2), strong, p(a3)))
json.dump(out, open(os.path.join(HERE, "held_swing_test.json"), "w"), indent=1)
