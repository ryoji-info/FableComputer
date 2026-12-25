# -*- coding: utf-8 -*-
"""cmp_laws.py (lane C, round 2): what the law of motion, the edge of the stiffness and the contact's exchange change: for M220, MC2, MC3 (round 1's lengths of MC2 with levels up to +1) and the chosen arm A85,
the largest admissible clock (speed 0.36, density 0.45, bits 0 to 1 and 1 to 0 in the second slot, no noise), the wave for unequal bits there, the linear noise of the read (smoothed, 1 um) and the wave over it, under four models:
round 1's (law M, sharp edge, kappa 0, round 1's contact rule); law M with the edge and the contact of PLAN2; law G with the edge, kappa 0; the model of Part VII (law G, edge, kappa 0.45).
The clock is found by three steps of two clocks 3 percent below and above the last guess (100 cells per half, 32 bit).   usage: cmp_laws.py <out.json> [cells]"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import switch, arm, held
from lin2 import Lin
from opt2_eval import tau_of
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 100
ARMS = {"M220": dict(M220), "MC2": dict(MC2), "MC3": arm(len_=(255.0, 50.0, 110.0), lc=250.0, gc=0.8248, Si=(-0.30, 1.0), So=(1.0, 0.10)), "A85": arm(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, Si=(-0.20, 1.0), So=(1.0, 0.20))}
MODELS = {"round 1's model": dict(law="M", kedge="sharp", kappa=0.0, mom=False), "law M, new edge and contact": dict(law="M", kedge="soft", kappa=0.45, mom=True), "law G, new edge, kappa 0": dict(law="G", kedge="soft", kappa=0.0, mom=True), "Part VII's model": dict(law="G", kedge="soft", kappa=0.45, mom=True)}
W, UL, HL, out, t0 = 0.03, 0.36, 0.45, [], time.time()
for ps in (0.85, 0.40):
    for mn, kw in MODELS.items():
        A = {n: (dict(M220=0.15, MC2=0.17, MC3=0.17, A85=0.18) if ps > 0.6 else dict(M220=0.22, MC2=0.25, MC3=0.25, A85=0.25))[n] for n in ARMS}
        for it in range(3):
            rows = [dict(ARMS[n], A=A[n] * f) for n in ARMS for f in (1 - W, 1 + W)]
            q = switch(rows, N=N, start=0.0, tau=tau_of(ps), dtype=torch.float32, **kw)
            rec = {}
            for i, n in enumerate(ARMS):
                a = np.array([1 - W, 1 + W]) * A[n]
                D, u, h = [q[k][2 * i:2 * i + 2] for k in ("D", "u", "h")]
                D = D[:, 1]
                sl = lambda v: (v[1] - v[0]) / (a[1] - a[0])
                Au, Ah = a[1] + (UL - u[1]) / max(sl(u), 1e-3), a[1] + (HL - h[1]) / min(sl(h), -1e-3)
                Ac = float(min(Au, Ah))
                rec[n] = dict(arm=n, friction_ps=ps, model=mn, clock=Ac, limit="speed" if Au < Ah else "density", wave=float(D[1] + sl(D) * (Ac - a[1])), last_step=float(abs(Ac / A[n] - 1)))
                A[n] = float(np.clip(Ac, 0.7 * A[n], 1.4 * A[n]))
        for n in ARMS:
            v = [Lin(held(ARMS[n], b), 200, tau=tau_of(ps), kappa=kw["kappa"], kedge=kw["kedge"]).noise((15.0,), 20.0)[0] for b in (0, 1)]
            r = rec[n]
            r["noise_1um"] = math.sqrt((v[0] ** 2 + v[1] ** 2) / 2)
            r["wave_over_noise"] = r["wave"] / r["noise_1um"]
            out.append(r)
            print("%.2f ps %-28s %-5s clock %.3f (%s) wave %.4f noise %.5f wave over noise %.1f | last change of the clock %.4f" % (ps, mn, n, r["clock"], r["limit"], r["wave"], r["noise_1um"], r["wave_over_noise"], r["last_step"]), flush=True)
json.dump(dict(made=time.strftime("%Y-%m-%d %H:%M:%S"), what=__doc__, cells=N, rows=out), open(sys.argv[1], "w"), indent=1)
print("%.0f s, done %s" % (time.time() - t0, time.strftime("%H:%M:%S")))
