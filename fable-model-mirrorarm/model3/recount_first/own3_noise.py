# -*- coding: utf-8 -*-
"""own3_noise.py - rows with thermal noise (scale 1) from my own program (own3.py) with my own random numbers: held bits, 17 slots, for
  A85S  standard width, strip read,   both friction times, both bits: 10 rows each and one without noise
  A85   widths 1.2088 and 0.7912 W0,  both friction times, both bits: 6 rows each and one without noise
Gives the rms per quadrature of the read at the three read ends, to be laid beside the stored rows (noise3.py)."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own3 as O  # noqa: E402

TAU = {0.85: 3.4359, 0.40: 1.6169}
CLOCK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
arm = sys.argv[1]
seed = int(sys.argv[2])
n = {"A85S": 10, "A85": 6}[arm]
widths = {"A85S": (1.0,), "A85": (1.2088, 0.7912)}[arm]
rows, who = [], []
for fr in (0.85, 0.40):
    for w in widths:
        for bit in (0, 1):
            for k in range(n + 1):
                rows.append(dict(clock=CLOCK[arm, fr], tau=TAU[fr], gc=0.5279 / w, lam=[float(bit)] * 17, noise=0.0 if k == n else 1.0, W=0.686 * w, kappa=0.45))
                who.append((fr, w, bit, k))
print("own3_noise", arm, len(rows), "rows, start", time.strftime("%H:%M:%S"), flush=True)
r = O.run(rows, N=214, npp=400, seed=seed, **(dict(strip=60.0, slit=10.0) if arm == "A85S" else {}))
out = []
for fr in (0.85, 0.40):
    for w in widths:
        for bit in (0, 1):
            i = [j for j, q in enumerate(who) if q[:3] == (fr, w, bit)]
            ref = r["Z"][i[-1]]
            d = np.array([r["Z"][j] - ref for j in i[:-1]])[:, :, 1:]                         # row, read end, slot
            rms = [float(np.sqrt((np.abs(d[:, e] - d[:, e].mean()) ** 2).mean() / 2)) for e in range(3)]
            shift = [complex(d[:, e].mean()) for e in range(3)]
            out.append(dict(arm=arm, friction=fr, W_over_W0=w, bit=bit, rows=n, slots=int(d[:, 0].size), rms=rms, shift=[[z.real, z.imag] for z in shift],
                            hmin_median=float(np.median(r["hmin"][i[:-1]])), umax_median=float(np.median(r["umax"][i[:-1]]))))
            print("%-4s %.2f ps W/W0 %.4f bit %d: %d slots, rms per quadrature at 38.864 / 42.864 / 46.864: %.6f %.6f %.6f (chance %.1f %%); mean shift at 42.864 %+.5f %+.5fi; lowest density of a row, median %.4f, largest speed, median %.4f"
                  % (arm, fr, w, bit, d[:, 0].size, *rms, 85 / math.sqrt(d[:, 0].size), shift[1].real, shift[1].imag, out[-1]["hmin_median"], out[-1]["umax_median"]), flush=True)
json.dump(out, open(os.path.join(HERE, "own3_noise_%s.json" % arm), "w"), indent=1)
print("done %.0f s" % r["seconds"], time.strftime("%H:%M:%S"))
