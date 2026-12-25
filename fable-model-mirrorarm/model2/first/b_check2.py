# -*- coding: utf-8 -*-
"""Stage B: reads b_B2.json only.  Written 24 December 2026.  For every row the rate from the run from rest (start wave 0.002, sharp change of the source condition), over the carrier periods in which the wave is small (|Z| below 0.01),
large against the rounding (above 1e-9) and past the first four periods, beside the matrix and the followed wave.  The control form of the source end has no change of condition: there all three must agree."""
import json
import os
import sys

import numpy as np

import b_pump as B
from cell3 import HERE, PS, TC

f = sys.argv[1] if len(sys.argv) > 1 else "b_B2.json"
d = json.load(open(os.path.join(HERE, f), encoding="utf-8")); worst = {}
arr = lambda p: np.array([np.nan if x is None else x for x in p[0]], float) + 1j * np.array([np.nan if x is None else x for x in p[1]], float)
for r in d["rows"]:
    z = np.abs(arr(r["run_from_rest"]["Z"])); u = r["run_from_rest"]["umax_per_period"]; k = [i for i in range(4, len(z)) if np.isfinite(z[i]) and 1e-9 < z[i] < 0.01]; k = k[:next((i for i in range(1, len(k)) if k[i] != k[i - 1] + 1), len(k))]; k = k[-12:] if r.get("rate_matrix", -1) < 0 else k
    s = float(np.polyfit(np.array(k) * TC * PS, np.log(z[k]), 1)[0]) if len(k) > 2 else None; m = r.get("rate_matrix"); key = (r["law"], r["source_end"], r["friction_ps"], r["R_ohm_um"])
    if s is not None and m is not None and r["in_step_with_the_pump"]:
        worst[key] = max(worst.get(key, 0), abs(s - m))
    print("%s %.2f R %5.1f %-7s p %.2f | matrix %s (%.3f THz) | run from rest %s over the periods %s, |Z| %s | late |Z| %s, speed late %s" % (r["law"], r["friction_ps"], r["R_ohm_um"], r["source_end"], r["p"], "-" if m is None else "%+.4f" % m, r.get("frequency_THz", -1), "-" if s is None else "%+.4f" % s, "%d-%d" % (k[0], k[-1]) if k else "-",
          "%.0e to %.0e" % (z[k[0]], z[k[-1]]) if k else "-", "%.4f" % z[-1] if np.isfinite(z[-1]) else "lost", "-" if u[-1] is None else "%.4f" % u[-1]))
print("\nlargest difference between the run from rest and the matrix, waves in step with the pump:"); [print("  ", k, "%.4f" % v) for k, v in worst.items()]
