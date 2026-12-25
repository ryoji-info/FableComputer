# -*- coding: utf-8 -*-
"""rerun_nf_rest.py - the rest of 'rerun_nf.py wrong' (I stopped that job at 10:10:30 to stay within two jobs).
The same functions and the same cases (imported from rerun_nf.py, which is unchanged); only the sets and cases that
rerun_nf_wrong_part1.log does not hold.   usage: rerun_nf_rest.py            -> stdout, kept as rerun_nf_wrong_part2.log"""
import time

import numpy as np

import rerun_nf as N

SKIP = {"M220-M-85": 99, "MC2-M-85": 99, "M220-G-85": 99, "MC2-G-85": 7}                       # cases already in part 1
n = 3
for name, s in N.SETS.items():
    st = N.stored(name, [s["nominal"]])
    other = "G" if s["law"] == "M" else "M"
    tau2 = N.TAU["40"] if s["row"]["tau"] == N.TAU["85"] else N.TAU["85"]
    cases = [("as the plan says", {}), ("law " + other, dict(law=other)), ("friction time %.4f" % tau2, dict(tau=tau2))]
    if s["kind"] == "mirror":
        cases += [("kappa 0", dict(kappa=0.0)), ("kappa 1", dict(kappa=1.0)), ("no contact", dict(gc=0.0, lc=0.0)), ("contact 50 nm (g_c 0.1650)", dict(gc=0.1650, lc=50.0)),
                  ("clock in form P", dict(form="P")), ("sharp edge of K", dict(edge=0.0)), ("leaving fluid leaves its momentum (round 1)", dict(carry=False))]
    else:
        cases += [("clock in form V", dict(form="V")), ("sharp edge of K", dict(edge=0.0)), ("no drift" if s["row"]["J"] else "drift 0.05975", dict(J=0.0 if s["row"]["J"] else 0.05975)),
                  ("20 ohm um in the path", dict(R=20.0))]
    for label, kw in cases[SKIP.get(name, 0):]:
        t0 = time.time()
        job = N.make(s, [s["nominal"]], nslots=n, **kw)
        n0 = 0 if (s["row"].get("J") or kw.get("J")) else int(149.0 / job.dt) // 16 * 16       # with a drift the state at rest is not h = h_s, so from t = 0
        r = N.sim3.run(job, nsteps=job.nsteps - n0, n0=n0)
        a = r["Z"][:, 1, 1:]
        b = np.array([q["Z"][1, 1:n] for q in st])
        with np.errstate(all="ignore"):
            d = float((np.abs(a - b) / np.abs(b)).max())
        print("%-10s %-46s largest difference of a phasor %.2e of its size | speed %.4f, stored %.4f (all 17 slots)  %.0f s, %s"
              % (name, label, d, r["umax"].max(), max(q["umax"] for q in st), time.time() - t0, time.strftime("%H:%M:%S")), flush=True)
