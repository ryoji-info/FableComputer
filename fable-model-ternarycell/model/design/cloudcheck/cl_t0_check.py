# Copy of part8\cloud\part8-cloud-model\model\t0_check.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line, and the module name (cl_tern3 in place of tern3)
# -*- coding: utf-8 -*-
"""t0_check.py: does the changed program give the package's own numbers, and how long does a step take here?
Usage: python3 t0_check.py <path to fable-model-mirrorarm/model3/design>
Targets (model3/design/REPORT.md, D0 and D1): A85, 0.85 ps, clock 0.185, two slots, 100 cells per half: wave 0.6247, largest speed 0.3492, lowest density 0.4669;  0.40 ps, clock 0.255: 0.4261, 0.3498, 0.4866."""
import sys
import time

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import cl_tern3 as tern3

torch.set_num_threads(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
ns = tern3.load(sys.argv[1])
run = ns["run3"]
for ps, want in ((0.85, (0.6247, 0.3492, 0.4669)), (0.40, (0.4261, 0.3498, 0.4866))):
    rows = [tern3.row(ns, ps, *lv, nslot=2, strip=False) for lv in (tern3.LO, tern3.HI)]
    t = time.time()
    a = run(rows, N=100, nslot=2)
    b = run(rows, N=100, nslot=2, gate=np.ones((2, 2)))
    za, zb = a["Z"], b["Z"]
    w = np.abs(za[1, 1] - za[0, 1])
    print("%.2f ps: wave for unequal bits at the five read ends %s; speed %.4f, lowest density %.4f; package: %.4f / %.4f / %.4f" % (ps, " ".join("%.4f" % v for v in w), a["umax"].max(), a["hmin"].min(), *want))
    print("        with gate = 1 everywhere the largest difference is %.1e; %d steps per period, %.1f s for two runs of 2 rows and 2 slots" % (np.abs(za - zb).max(), a["npp"], time.time() - t))
# speed with many rows, strip-read arm, with and without noise
for B, th in ((64, 0.0), (64, 1.0), (256, 1.0)):
    rows = [tern3.row(ns, 0.85, *(tern3.HI if i % 2 else tern3.LO), nslot=1) for i in range(B)]
    t = time.time()
    r = run(rows, N=100, nslot=1, theta=ns["theta_of"](1.0) * th, reads=(8.0,), hold=2)
    n = int(round(8.0 / r["dt"]))
    print("%d rows, noise %g: %.2f ms per step (%d steps)" % (B, th, 1e3 * (time.time() - t) / n, n))
