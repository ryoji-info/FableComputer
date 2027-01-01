# -*- coding: utf-8 -*-
"""An addition (stored rows only, no run): do the counts depend on the read end?  Every row also holds the output 4 units (0.99 ps) before and after the plan's read end.  Step and axis are taken anew at each read end from the
noise-free tuning rows of the set; the reads and the decodings are the plan's.  -> read_ends8.json, logs\\read_ends8.md
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json, math, os, time
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import numpy as np
import arms8 as A, drive8 as D, reader8 as R, sets8b
HERE = os.path.dirname(os.path.abspath(__file__)); L = []; P = ["### The same rows at the two other read ends that are stored (an addition)\n", "Step and axis are taken anew at each read end from the noise-free tuning rows. F of one cell: 0.5 over the root mean square of v - c. Wrong: with parity; with the nearest count (sign input), nearest count (on or off).\n", "| set | read end | step | angle (deg) | F of one cell | wrong of the reads of 16 cells, scale 1; scale 2 | wrong of the reads of 64 cells, scale 1; scale 2 |", "|---|---|---|---|---|---|---|"]
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
    k = D.SETS[n]["tune"]; D0 = R.Set(D.files(n, "tune0", k)); T = {s: R.Set(D.files(n, "test%d" % s)) for s in (1, 2)}; par = D.SETS[n]["input"] == "sign"
    for e, end in enumerate(A.ENDS):
        c = R.choice(D0, e); q = {(K, s): R.count(T[s], K, c, e)[0] for K in (1, 16, 64) for s in (1, 2)}; w = lambda K, s: ("%d; %d of %d" % (q[K, s]["wrong_parity"], q[K, s]["wrong_plain"], q[K, s]["reads"])) if par else "%d of %d" % (q[K, s]["wrong_plain"], q[K, s]["reads"])
        L.append(dict(set=n, read_end=end, step=c["step"], theta_deg=c["theta_deg"], F_one_cell=0.5 / q[1, 1]["rms_v_minus_c"], counts={"K%d_scale%d" % a: dict(reads=b["reads"], wrong_plain=b["wrong_plain"], wrong_parity=b["wrong_parity"] if par else None, rms_v_minus_c=b["rms_v_minus_c"]) for a, b in q.items()})); P.append("| %s | %.3f%s | %.4f | %.2f | %.1f | %s / %s | %s / %s |" % (n, end, " (the plan's)" if e == A.MAIN else "", c["step"], c["theta_deg"], L[-1]["F_one_cell"], w(16, 1), w(16, 2), w(64, 1), w(64, 2)))
json.dump(dict(code="second", made_by="read_ends8.py", written=time.strftime("%Y-%m-%d %H:%M:%S"), rows=L), open(os.path.join(HERE, "read_ends8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "read_ends8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)