# -*- coding: utf-8 -*-
"""Why some held states with drift end without a number: what the fluid does before that.  Final design's drift, bit 1 (+0.40), strong clocks, no contact or 10 ohm um.
Records after every step the smallest density, the largest fluid speed over the local wave speed, and where they are; with the time step of the runs and with half of it.
usage: python t9_blowup.py [m ...]           (processor)"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C
CASES = [(0.0, 0.140), (0.0, 0.200), (0.0, 0.260), (10.0, 0.200), (10.0, 0.260), (57.2, 0.260)]
for m in [int(a) for a in sys.argv[1:]] or [1751, 3502]:
    e = C.Engine([C.row(0.40, c, 0.5, nslot=1, R=r) for r, c in CASES], dev="cpu", m=m); n = e.n; B = e.B; nm = np.asarray(e.xc if hasattr(e, "xc") else np.arange(n) + 0.5)
    lo = np.full(B, 9.0); lx = np.zeros(B, int); lt = np.zeros(B); mach = np.zeros(B); mx = np.zeros(B, int); mt = np.zeros(B); end = np.full(B, np.nan); first1 = np.full(B, np.nan); t0 = time.time()
    steps = int(C.P.SLOT / e.dt)
    for i in range(steps):
        e.step(i % C.R3.BLK); h, u = e.h, e.q / e.h; K = e._prof[1]; t = float(e.t[0])
        a, j = h.min(1); a, j = a.numpy(), j.numpy(); M, k = (u.abs() / torch.sqrt(K * h.clamp_min(1e-12))).max(1); M, k = M.numpy(), k.numpy()
        ok = np.isfinite(h.sum(1).numpy()) & (a > 0) & np.isnan(end)
        end = np.where(~ok & np.isnan(end), t, end)
        w = ok & (a < lo); lo[w], lx[w], lt[w] = a[w], j[w], t
        w = ok & (M > mach); mach[w], mx[w], mt[w] = M[w], k[w], t
        first1 = np.where(ok & (M > 1) & np.isnan(first1), t, first1)
        if not np.isnan(end).any() and False:
            break
    print("\nm %d, one slot of %d steps, %.0f s; cells count from the source end, %d cells" % (m, steps, time.time() - t0, n))
    for i, (r, c) in enumerate(CASES):
        print("  contact %4.1f ohm um, clock %.3f: smallest density %.4f in cell %d at t %.2f; largest fluid speed over local wave speed %.3f in cell %d at t %.2f%s; %s" % (
            r, c, lo[i], lx[i] + 1, lt[i], mach[i], mx[i] + 1, mt[i], "" if np.isnan(first1[i]) else " (above 1 from t %.2f)" % first1[i], "runs to the end of the slot" if np.isnan(end[i]) else "density not positive or not a number from t %.2f" % end[i]), flush=True)
