# -*- coding: utf-8 -*-
"""d1_quick.py (lane C, round 3): two-slot scan of the clock for A85S (strip arm) and A85 on a coarse grid, both changes of the bit, noise-free.   usage: d1_quick.py <friction ps> <cells> <clock> [<clock> ...]"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, A85, A85S, TAUS, NOM
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
ps, N, cl = float(sys.argv[1]), int(sys.argv[2]), [float(v) for v in sys.argv[3:]]
ds = [dict(A85, A=NOM[ps])] + [dict(A85S, A=c) for c in cl]
rows = [dict(d, **{k: [d[k][1 - b], d[k][b]] for k in ("Si", "SoL", "SoR")}) for d in ds for b in (0, 1)]
o = run3(rows, N=N, nslot=2, read_slots=(1,), reads=(38.864, 42.864, 46.864), tau=TAUS[ps])
for i, d in enumerate(ds):
    s = d.get("strip")
    z = (o["Zs"] if s else o["Z"])[2 * i:2 * i + 2, 0]
    zw = o["Z"][2 * i:2 * i + 2, 0]
    print("%s %.2f ps clock %.3f: wave %s (read ends 38.9, 42.9, 46.9); sizes %.4f %.4f angle %.1f deg; wall read of the same arm %.4f; speed %.4f (%.0f nm) density %.4f (%.0f nm)" % (
        "A85S" if s else "A85 ", ps, d["A"], " ".join("%.4f" % abs(v) for v in z[1] - z[0]), abs(z[0, 1]), abs(z[1, 1]), np.degrees(np.angle(z[1, 1] / z[0, 1])), abs(zw[1, 1] - zw[0, 1]), o["umax"][2 * i:2 * i + 2].max(), o["umax_x_nm"][2 * i:2 * i + 2][o["umax"][2 * i:2 * i + 2].argmax()], o["hmin"][2 * i:2 * i + 2].min(), o["hmin_x_nm"][2 * i:2 * i + 2][o["hmin"][2 * i:2 * i + 2].argmin()]), flush=True)
print("%d rows, %d steps per period, %.0f s, %s" % (len(rows), o["npp"], o["seconds"], time.strftime("%H:%M:%S")))
