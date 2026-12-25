# -*- coding: utf-8 -*-
"""Stage B: what happens in the lost test row P6N-G_c0.120_B_n1_14.  Written 24 December 2026.  Processor only (sim3.py), no graphics processor.   writes b_lost.json
The same row, same seed, once with the time step of the set and once with half of it (the random numbers are held for the same time, so both see the same noise); density, speed and flow near the place of the lowest density
in the last steps before the loss."""
import json
import os
import sys
import time

import numpy as np

import b_rows as R
import cell3 as M
import sim3
from cell3 import HERE, LU, VF

row = R.BY["P6N-G"].row("test", "B", 1.0, 14); c = R.BY["P6N-G"].cell(); out = []
for f in (1, 2):
    job = M.Job(c, [row], "G", nslots=17, npp=400 * f, dec=2 * f); n = 31200 * f; t = time.time(); r = sim3.run(job, nsteps=n); s, hist, k = r["state"], [], 0
    print("%d steps per half period, run to t = %.2f in %.0f s; largest speed %.4f, lowest density %.4f" % (job.npp, n * job.dt, time.time() - t, r["umax"][0], r["hmin"][0]), flush=True)
    step = 2 * job.hold
    while k < 1600 * f and np.isfinite(s).all():
        with np.errstate(all="ignore"):
            r = sim3.run(job, nsteps=step, state=s, n0=n + k)
        s2 = r["state"]; h, p = s[0, 0], s[0, 1]; u = sim3.speed_g(p, h)[0] if isinstance(sim3.speed_g(p, h), tuple) else sim3.speed_g(p, h); i = int(h.argmin()); j = int(np.abs(u).argmax()); hist.append(dict(t=float((n + k) * job.dt), lowest_density=float(h[i]), at_nm=float(c.x[i] * LU), largest_speed=float(np.abs(u[j])), speed_at_nm=float(c.x[j] * LU), h=h[:12].tolist(), u=u[:12].tolist(), lost=bool(r["dead"][0]), lost_at=None if not r["dead"][0] else float(r["dead_t"][0]))); k += step
        if r["dead"][0]:
            break
        s = s2
    out.append(dict(npp=job.npp, history=hist)); e = hist[-1]; print("   ended at t = %.3f: lost %s (%s)" % (e["t"], e["lost"], e["lost_at"]), flush=True)
    for e in hist[-14:]:
        print("   t %.3f  lowest density %.4f at %.1f nm; largest speed %.5f (%.5f of the ceiling) at %.1f nm; h at the source %s; u %s" % (e["t"], e["lowest_density"], e["at_nm"], e["largest_speed"], e["largest_speed"] / VF, e["speed_at_nm"], " ".join("%.3f" % x for x in e["h"][:6]), " ".join("%.3f" % x for x in e["u"][:6])), flush=True)
json.dump(out, open(os.path.join(HERE, "b_lost.json"), "w"), indent=1)
