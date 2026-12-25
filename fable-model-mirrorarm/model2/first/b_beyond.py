# -*- coding: utf-8 -*-
"""Stage B, part B2: pumps above the plan's 0.36.  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_beyond.json   (beyond the plan's list; needed to say "none below the ceiling")
The pumped state is followed upward from 0.32 in steps of 0.01 (0.02 on 160 cells): the state found at one pump is the start of the Newton steps at the next (b_card.pumped with start; no mean over half periods before).  A row ends where no state
is found any more (residual above 1e-6 after eight Newton steps) or the state is lost.  Rows: law G with R = 0 (0.40 ps), 20, 57.2, 150; law M with 57.2, 150; both forms of the source end; 80 cells (400 steps) and 160 (800)."""
import json
import os
import sys
import time

import numpy as np

import b_card as C
import b_pump as B
from cell3 import HERE

W = B.WIDTH; t = time.time(); OUT = os.path.join(HERE, "b_beyond.json"); FEW = "few" in sys.argv; GRIDS = [int(a) for a in sys.argv[1:] if a != "few"] or [80, 160]                                                             # usage: b_beyond.py [80] [160] [few]; few: law G, R = 0 at 0.40 ps and 20 ohm um only, from 0.36 in steps of 0.01; rows of the other grid that are in the file already stay
out = [r for r in json.load(open(OUT, encoding="utf-8"))["rows"] if r["cells"] not in GRIDS] if os.path.exists(OUT) else []
ROWS = {"G": [(R, e, tau) for e in ("density", "both") for R, tau in ((0.0, "40"), (0.0, "85"), (20.0, "85"), (57.2, "85"), (150.0, "85"))], "M": [(R, e, "85") for e in ("density", "both") for R in (20.0, 57.2, 150.0)]}
if FEW:
    ROWS = {"G": [(0.0, "density", "40"), (0.0, "both", "40"), (20.0, "density", "85"), (20.0, "both", "85")]}
for N, npp in [g for g in ((80, 400), (160, 800)) if g[0] in GRIDS]:
    c = B.part5(N)
    for law in ROWS:
        R = ROWS[law]; live = list(range(len(R))); state = {}; P = np.round(np.arange(0.36, 0.5001, 0.01) if FEW else np.arange(0.32, 0.6001, 0.01 if N == 80 else 0.02), 3); res = {i: [] for i in live}
        for p in P:
            job = C.steady(c, [B.row5(float(p), R[i][0], R[i][1], R[i][2]) for i in live], law, npp)
            if p == P[0]:
                q = C.pumped(job, W)
            else:
                q = C.pumped(job, W, start=np.stack([state[i] for i in live]), mean_steps=0, newton=8)
            ok = ~q["lost"] & (q["residual"] < 1e-6); g = np.nonzero(ok)[0]; rate = {}
            if len(g):
                A, _ = C.matrix(C.pick(job, g), q["S"][g], q["n0"], W)
                for k, a in zip(g, A):
                    r = C.rates(a, 12); w = C.wave_rate(r); rate[k] = (w[0], w[1], r[0])
            new = []
            for k, i in enumerate(live):
                if ok[k]:
                    state[i] = q["S"][k]; new.append(i); res[i].append([float(p), rate[k][0], rate[k][1], float(q["umax"][k]), float(q["hmin"][k]), rate[k][2][0], rate[k][2][1]])
            live = new
            if not live:
                break
        for i, (r_, e, tau) in enumerate(R):
            x = res[i]; on = [a[0] - a[1] * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(x, x[1:]) if a[1] is not None and b[1] is not None and a[1] < 0 <= b[1]]; best = max([a for a in x if a[1] is not None], key=lambda a: a[1]) if x else None
            out.append(dict(law=law, friction_ps=0.85 if tau == "85" else 0.40, R_ohm_um=r_, source_end=e, cells=N, npp=npp, columns=["p", "rate of the 1-THz wave per ps", "its frequency THz", "largest speed", "lowest density", "least damped of all: rate", "frequency"], rows=x, onsets=on))
            print("%3d cells | %s %.2f ps %-7s R %5.1f | followed to p = %s (speed %s, density %s) | onsets %s | best %s | %s" % (N, law, out[-1]["friction_ps"], e, r_, "%.2f" % x[-1][0] if x else "-", "%.4f" % x[-1][3] if x else "-", "%.3f" % x[-1][4] if x else "-", " ".join("%.4f" % v for v in on) or "none", "%+.3f at %.2f (speed %.4f)" % (best[1], best[0], best[3]) if best else "-", " ".join("%.2f:%+.2f" % (a[0], a[1]) for a in x if a[1] is not None)), flush=True)
        json.dump(dict(what="B2 above the pump 0.36: the pumped state followed upward", width=W, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(OUT, "w", encoding="utf-8"), allow_nan=False)
print("%.0f s" % (time.time() - t))
