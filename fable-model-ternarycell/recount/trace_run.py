# From the second fact checker of the paper's text (27 December 2026), its program trace_run.py.  Changed for the package: the modules are the codes' own in model/first and model/second (the checker had copies), and the output goes to a folder that the call names.
# -*- coding: utf-8 -*-
"""trace_run.py -- the strip signals of a held arm in time, in both codes (arm P, high and low set, clock factor +1, 4 slots, no noise): why does the read of a held arm differ from slot to slot in the second code and not in the first (the
paper's Section 6.7 and Appendix B.1)?  trace_read.py reads the result.

    python recount/trace_run.py first|second 85|40 [<folder for the result, default: the current one>]          under 20 s each

Writes trace_<code>_<friction time>.npz: t, sr, sl [time, row] (right and left strip), the code's own phasors y [row, slot] and the stored ones.
Beside this package: Part VII's package as a folder part7 (first code), Part VI's package or DRIFTGATE (second code).
"""
import json
import os
import sys
import time

import numpy as np

M8 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model"))
sys.dont_write_bytecode = True
if len(sys.argv) < 3:
    sys.exit(__doc__)
code, fr = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else "."
FR = {"85": 0.85, "40": 0.40}[fr]
t0 = time.time()
sys.path.insert(0, os.path.join(M8, code))

if code == "first":
    import arms8 as A
    import cell8 as M                                                  # noqa: F401
    import sim8 as S
    f = {"85": "0.85", "40": "0.40"}[fr]
    rows = [A.row("P", s * 4, [1.0] * 4, f) for s in "HL"]
    job = A.job(rows, nslots=4)
    out = S.run(job, keep=True)
    t = np.concatenate([a for a, b in out["rec"]])
    rec = np.concatenate([b for a, b in out["rec"]])
    y = out["S"][:, A.RE, :]                                           # row, slot: odd part of the two strips at the read end 42.864
    st = json.load(open(os.path.join(M8, "first", "rows", "T0-" + fr, "a_1.json"), encoding="utf-8"))["rows"]
    stored = []
    for s in "HL":
        r = [r for r in st if r["tag"] == "held P%s g+1" % s][0]
        stored.append(np.array(r["y_re"][1]) + 1j * np.array(r["y_im"][1]))
    np.savez(os.path.join(OUT, "trace_first_%s.npz" % fr), t=t - job.Tset, sr=rec[:, :, 5], sl=rec[:, :, 6], y=y, stored=np.array(stored), dt=job.dt)
else:
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import torch
    torch.set_num_threads(1)
    torch.set_grad_enabled(False)
    import cell4 as C
    import cell8 as E
    import arms8 as A
    rows = [A.spec("P", s * 4, [1.0] * 4, FR) for s in "HL"]
    geo = E.geometry(0.0, 1)
    k = E.Tile(geo, [E.model_row(A.levels(r), r["clock"], r["kind"], A.TAU[FR], None, None, 0.0) for r in rows], [r["g"] for r in rows], 4, "f8", None, 8)
    o = k.run(3 * C.SLOT + A.ENDS[-1] + 0.1)
    z = E.strip_reads(o, 4, A.ENDS)
    y = 0.5 * (z[..., 0] - z[..., 1])[:, :, A.MAIN]
    st = json.load(open(os.path.join(M8, "second", "raw", "t0_held_%s_1.json" % fr), encoding="utf-8"))["rows"]
    stored = []
    for s in "HL":
        r = [r for r in st if r["state"] == "P" + s and r["g"][0] == 1.0][0]
        v = np.array(r["y"], float)
        stored.append(v[:, 1, 0] + 1j * v[:, 1, 1])
    np.savez(os.path.join(OUT, "trace_second_%s.npz" % fr), t=o["t"], sr=o["sr"], sl=o["sl"], y=y, stored=np.array(stored), dt=o["dt"])
print("%s code, %s ps: %.0f s; largest difference between the new and the stored outputs %.1e" % (code, FR, time.time() - t0, float(np.abs(y - np.array(stored)).max())))
