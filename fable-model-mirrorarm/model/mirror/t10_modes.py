# -*- coding: utf-8 -*-
"""C2, second sitting: odd and even resonances (linear) of M0, MC1, MC2 per bit, and the linear answer of the odd wave at 1 THz (lane C)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2_modes import peaks
from par import *            # noqa
C = (255.0, 50.0, 110.0)
D = [("M0, c220", MAIN, (-0.2, 0.4), (0.0, 0.0), 0.7258, 220.0), ("M0, none", MAIN, (-0.2, 0.4), (0.0, 0.0), 0.0, 0.0), ("MC1", C, (-0.5, 1.0), (1.0, 0.1), 0.8248, 250.0), ("MC2", C, (-0.3, 0.5), (0.5, 0.05), 0.8248, 250.0),
     ("levels of M0 in MC1's arm", C, (-0.2, 0.4), (0.0, 0.0), 0.8248, 250.0), ("levels of MC1 in M0's arm", MAIN, (-0.5, 1.0), (1.0, 0.1), 0.7258, 220.0)]
out = []
for n, ln, si, so, gc, lc in D:
    a, b = [peaks(si[k], so[k], ln, gc, lc) for k in (0, 1)]
    r = dict(name=n, lengths=ln, Si=si, So=so, g_c=gc, l_c=lc, odd_THz=[float(a["odd"][0]), float(b["odd"][0])], odd_width=[float(a["odd"][1]), float(b["odd"][1])], even_THz=[float(a["even"][0]), float(b["even"][0])], even_width=[float(a["even"][1]), float(b["even"][1])],
             even_answer_at_2THz_over_peak=[float(a["even at 2 THz over its peak"]), float(b["even at 2 THz over its peak"])], linear_answer=[[a["y1"].real, a["y1"].imag], [b["y1"].real, b["y1"].imag]], linear_unequal_per_clock=float(abs(a["y1"] - b["y1"])))
    out.append(r)
    print("%-26s odd %.3f / %.3f THz (width %.2f %.2f), even %.3f / %.3f (%.2f %.2f), even answer at 2 THz over its peak %.2f %.2f | per clock %.2f at %.0f, %.2f at %.0f deg, %.0f deg apart, unequal %.2f" % (
        n, *r["odd_THz"], *r["odd_width"], *r["even_THz"], *r["even_width"], *r["even_answer_at_2THz_over_peak"], abs(a["y1"]), np.degrees(np.angle(a["y1"])), abs(b["y1"]), np.degrees(np.angle(b["y1"])), np.degrees(np.angle(b["y1"] / a["y1"])), r["linear_unequal_per_clock"]))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t10_modes.json"), "w"), indent=1)
