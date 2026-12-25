# -*- coding: utf-8 -*-
"""t1_core2.py (lane C, round 2): core2.py against core.py (same rows, same numbers), seconds per step, 32 against 64 bit, late start against the whole first slot."""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
import core2
from core2 import *            # noqa
from core2 import switch, MC2, M220, held
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))

if len(sys.argv) > 1 and sys.argv[1] == "speed":
    for B in (8, 64, 128, 256):
        for dt in (torch.float64, torch.float32):
            for th in (0.0, THETA1 / 0.686):
                o = core2.run([held(MC2, i % 2) for i in range(B)], law="G", N=100, reads=(2.0,), dtype=dt, theta=th, seed=1)
                print("rows %d law G %s noise %s: %.3f ms per step" % (B, str(dt)[-7:], th > 0, 1e3 * o["seconds"] / (2.0 / o["dt"])), flush=True)
    sys.exit()
rows = [dict(MC2, A=0.165, **{k: [MC2[k][1 - b], MC2[k][b]] for k in ("Si", "SoL", "SoR")}) for b in (0, 1)]
for law in ("M", "G"):
    a = core.run(rows, law=law, N=60, nslot=2, read_slots=(1,), reads=(38.864, 42.864))
    b = core2.run(rows, law=law, N=60, nslot=2, read_slots=(1,), reads=(38.864, 42.864))
    print("law %s, core2 against core: largest difference of the phasors %.1e, speed %.1e, density %.1e; %.0f s and %.0f s" % (law, np.abs(a["Z"] - b["Z"]).max(), np.abs(a["umax"] - b["umax"]).max(), np.abs(a["hmin"] - b["hmin"]).max(), a["seconds"], b["seconds"]), flush=True)
for d, n in ((dict(MC2, A=0.165), "MC2 0.165"), (dict(M220, A=0.140), "M220 0.140")):
    for kw in (dict(start=0.0), dict(), dict(dtype=torch.float32)):
        q = switch([d], N=100, law="G", **kw)
        print("%s law G %s: D %.5f speed %.5f density %.5f  %.0f s" % (n, kw, q["D"][0, 1], q["u"][0], q["h"][0], q["o"]["seconds"]), flush=True)
