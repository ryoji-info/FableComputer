# -*- coding: utf-8 -*-
"""u0_engines.py (lane pump, test): are the two integrators the same in noise?  In u0_claims.py the shares of wrong signs at 27.1 uA lay 2.5 and 2.9 chance errors apart (Part IV's integrator 5.25 and 4.75 %, mine 4.49 and 3.93 %).
1. the noise as a current by the linear method with many runs: mine at steps of 5 and 2.5 fs, Part IV's at 2.5 and 1.25 fs ; the case of the counts (0.94 V, 25 %, edge 3 ps centred at 5 ps, read at 14 ps, seed that lasts).
2. counts at 27.1 uA with new random numbers, 16,000 runs with Part IV's integrator, 96,000 with mine.
In-model, one program (Part IV's circuit).  written: u0_engines.json, printed: u0_engines.out"""
import json
import math
import os
import time

import numpy as np
from scipy.stats import norm

import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
_f = os.path.join(HERE, "u0_engines.json")
if os.path.exists(_f) and json.load(open(_f)).get("difference"):                      # queued twice: the second start ends here
    print("already done, see u0_engines_run.out")
    raise SystemExit
T0 = time.time()
out = dict(what=__doc__.split("\n")[0], linear=[], counts=[])
c = pl.case(tr=14.0)
for eng, dt, B in (("fast", 0.005, 40000), ("fast", 0.0025, 24000), ("p4", 0.0025, 8000)):
    s, n = [], 0
    for k in range(B // 8000):
        r = pl.linear(c, engine=eng, B=8000, eps=1e-4, seed=700 + k, dt=dt)
        s.append(r["sigma_uA"])
    v = math.sqrt(np.mean(np.square(s)))
    q = dict(engine=eng, dt_fs=dt * 1e3, runs=B, sigma_uA=v, chance=v / math.sqrt(2 * B), phi0_deg=r["phi0_deg"])
    out["linear"].append(q)
    print("%-4s step %.2f fs: noise %.3f +- %.3f uA (%d runs) ; best phase %.2f deg ; %.0f s" % (eng, dt * 1e3, v, q["chance"], B, r["phi0_deg"], time.time() - T0), flush=True)
json.dump(out, open(os.path.join(HERE, "u0_engines.json"), "w"), indent=1)
ph = {"fast": out["linear"][0]["phi0_deg"], "p4": out["linear"][2]["phi0_deg"]}
sg = {("fast", 0.005): out["linear"][0]["sigma_uA"], ("fast", 0.0025): out["linear"][1]["sigma_uA"], ("p4", 0.0025): out["linear"][2]["sigma_uA"]}
for uA in (27.1,):
    res = {}
    for eng, dt, B in (("p4", 0.0025, 16000), ("fast", 0.005, 96000)):
        ax = pl.axis_of(c, ph[eng], engine=eng, dt=dt)
        k = 0
        for b in range(0, B, 8000):
            s = np.where(np.arange(8000) % 2 == 0, 1.0, -1.0)
            z = pl.run(c, uA * 1e-3 * s * np.exp(1j * math.radians(ph[eng])), noise=1.0, engine=eng, seed=880000 + b + int(uA) + int(dt * 1e6), dt=dt)["z"][-1]
            k += int(((z * np.conj(ax)).real * s < 0).sum())
        res[(eng, dt)] = (k, B)
        sh, lo, hi = pl.wrong_share(k, B)
        q = dict(engine=eng, dt_fs=dt * 1e3, uA=uA, wrong=k, runs=B, share=sh, interval=[lo, hi], sigma_uA=uA / pl.F_of(k, B)[0], share_expected=float(norm.sf(uA / sg[(eng, dt)])))
        out["counts"].append(q)
        print("%-4s step %.2f fs, %.1f uA: %d of %d wrong = %.3f %% (%.3f to %.3f), noise %.2f uA ; the linear method says %.3f %% ; %.0f s" % (eng, dt * 1e3, uA, k, B, 100 * sh, 100 * lo, 100 * hi, q["sigma_uA"], 100 * q["share_expected"], time.time() - T0), flush=True)
        json.dump(out, open(os.path.join(HERE, "u0_engines.json"), "w"), indent=1)
    (a, na), (b, nb) = res[("p4", 0.0025)], res[("fast", 0.005)]
    p = (a + b) / (na + nb)
    z = (a / na - b / nb) / math.sqrt(p * (1 - p) * (1 / na + 1 / nb))
    out.setdefault("difference", []).append(dict(uA=uA, chance_errors=z))
    print("   Part IV's integrator against mine at %.1f uA: %.2f chance errors apart" % (uA, z), flush=True)
json.dump(out, open(os.path.join(HERE, "u0_engines.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
