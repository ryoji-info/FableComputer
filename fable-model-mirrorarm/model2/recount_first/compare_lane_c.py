# -*- coding: utf-8 -*-
"""compare_lane_c.py - the first code's noise-free rows (read by my reader) beside the noise-free rows that lane C calculated with another program
(design\\design_choice2.json, "noise_free_rows"), read end 42.864, same definition of the wave: |mean of Z_A - Z_B over the slots with unequal bits|
is taken here as the mean of |Z_A - Z_B| (they differ by less than 0.0001). Law G only: lane C has no rows of law M."""
import json
import os

import numpy as np

import reader2 as R

M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
D = json.load(open(os.path.join(M2, "design", "design_choice2.json"), encoding="utf-8"))
A, B = np.array(R.A_BITS), np.array(R.B_BITS)
EN = list(R.READ_ENDS)
i4 = [k for k, e in enumerate(EN) if abs(e - 42.864) < 1e-6][0]
sets = {"A85-G-85": (D["arms"][0]["noise_free_rows"]), "A40-G-40": (D["arms"][1]["noise_free_rows"])}
sets.update(D["noise_free_rows_of_the_known_arms"])
worst = {}
print("%-10s %6s | %-24s | %-24s | %-24s" % ("set", "clock", "wave: first code, lane C", "speed: first code, lane C", "density: first code, lane C"))
for name, lc in sets.items():
    job, rows = R.load(os.path.join(M2, "first", "rows", "tune_%s.json" % name))
    for e in lc:
        r = {q["desc"]["arm"]: q for q in rows if q["desc"]["noise_scale"] == 0 and abs(q["desc"]["clock"] - e["clock"]) < 1e-9}
        assert len(r) == 2
        d = r["A"]["Z"][i4] - r["B"]["Z"][i4]
        un = np.nonzero(A != B)[0]
        un = un[un > 0]
        w = np.abs(d[un]).mean()
        um, hm = max(r["A"]["umax"], r["B"]["umax"]), min(r["A"]["hmin"], r["B"]["hmin"])
        print("%-10s %6.3f | %.4f  %.4f  (%+.2f %%)  | %.4f  %.4f  (%+.4f) | %.4f  %.4f  (%+.4f)"
              % (name, e["clock"], w, e["wave_unequal"], 100 * (w / e["wave_unequal"] - 1), um, e["umax"], um - e["umax"], hm, e["density_min"], hm - e["density_min"]))
        for k, v in (("wave, relative", w / e["wave_unequal"] - 1), ("speed", um - e["umax"]), ("density", hm - e["density_min"])):
            worst[k] = max(worst.get(k, 0), abs(v), key=abs)
print("largest differences:", {k: round(v, 5) for k, v in worst.items()}, "over", sum(len(v) for v in sets.values()), "clocks")
