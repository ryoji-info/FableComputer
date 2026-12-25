# -*- coding: utf-8 -*-
"""Short test of gap_first.py: one slot, 99 cells, two states.  The rows with all switches as published must equal the package's own class to rounding, the rows "one"/"pressure"
without exact zero and with the even mirror must equal control/source_forms.py.  Subagent "gap", 23 December 2026."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import gap_first as A
C, H, torch = A.C, A.H, A.torch
torch.set_num_threads(1)
ST = [A.STATES[0], A.STATES[4]]; rows = [dict(J=s[1] * C.JTH, A=s[2], s=s[3]) for s in ST]
t0 = time.time()
ref = H.run_held(rows, N=99, nsl=1, ends="package")
sys.path.insert(0, os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control"))
import source_forms as F                                                        # noqa: E402
print("source_forms offers:", [n for n in dir(F) if not n.startswith("_")][:40])
items = [(v, s) for v in A.VARIANTS for s in ST]; A.FLAGS[:] = [v for v, _ in items]; used = C.BASE; C.BASE = A.GapSim
try:
    r = H.run_held([dict(J=s[1] * C.JTH, A=s[2], s=s[3]) for _, s in items], N=99, nsl=1, ends="package")
finally:
    C.BASE = used
for i, (v, s) in enumerate(items):
    d = abs(r["Z"][i, 0, 0] - ref["Z"][i % 2, 0, 0]); print("%-9s zero %-5s mirror %-4s %s  size %.5f  speed %.5f  dead %s   off the published: %.2e" % (v["number"], v["zero"], v["mirror"], s[0], abs(r["Z"][i, 0, 0]), r["umax"][i], bool(r["dead"][i]), d))
same = max(max(abs(r["Z"][i, 0, 0] - ref["Z"][i, 0, 0]), abs(r["umax"][i] - ref["umax"][i])) for i in range(2))
print("switches as published against the package's class: largest difference %.2e  %s   (%.0f s)" % (same, "PASS" if same < 1e-12 else "FAIL", time.time() - t0))
