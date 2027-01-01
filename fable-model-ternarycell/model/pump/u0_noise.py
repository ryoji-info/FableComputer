# -*- coding: utf-8 -*-
"""u0_noise.py (lane pump): the pair's own noise as a current at its input, first look: linear receiver method with both engines, and counted signs at 40 uA.
Case as the cloud record states it: supply 0.94 V, pump 25 % or 35 %, edge 3 ps, noise of the 1-THz-class cell (353 K, full shot noise).
The seed here lasts from t = 0 to the end of the run (constant envelope); the supply edge is centred at 5 ps."""
import json
import math
import os
import sys
import time

import numpy as np

import pumplib as pl

HERE = os.path.dirname(os.path.abspath(__file__))
out = dict(what=__doc__.split("\n")[0], linear=[], counts=[])
t0 = time.time()
for p in (0.25, 0.35):
    for eng, B in (("fast", 4000), ("p4", 1000)):
        for tr in (12.0, 14.0):
            c = pl.case(p=p, tr=tr)
            r = pl.linear(c, engine=eng, B=B)
            r.update(engine=eng, pump=p, tr=tr, runs=B)
            out["linear"].append(r)
            print("pump %.0f %%, %-4s read at %4.1f ps: best seed phase %7.2f deg, sigma %.2f uA (+- %.1f %%), axes %.0f : 1, largest level %.2f mV ; %.0f s" % (100 * p, eng, tr, r["phi0_deg"], r["sigma_uA"], 100 * r["chance"], r["ratio_of_axes"], r["level_mV"], time.time() - t0), flush=True)
# counted signs at 40 uA with the best phase
for p in (0.25, 0.35):
    lin = [r for r in out["linear"] if r["pump"] == p and r["engine"] == "fast" and r["tr"] == 14.0][0]
    for eng, B in (("fast", 8000), ("p4", 2000)):
        c = pl.case(p=p, tr=17.0)
        ax = pl.axis_of(c, lin["phi0_deg"], engine=eng)
        S = 0.0402 * np.exp(1j * math.radians(lin["phi0_deg"])) * np.where(np.arange(B) % 2 == 0, 1.0, -1.0)
        z = pl.run(c, S, noise=1.0, engine=eng, seed=21)["z"][-1]
        d = np.where((z * np.conj(ax)).real > 0, 1.0, -1.0)
        k = int((d != np.where(np.arange(B) % 2 == 0, 1.0, -1.0)).sum())
        s, lo, hi = pl.wrong_share(k, B)
        f, f0, f1 = pl.F_of(k, B)
        out["counts"].append(dict(engine=eng, pump=p, seed_uA=40.2, wrong=k, runs=B, share=s, interval=[lo, hi], F=f, F_interval=[f0, f1], sigma_uA=40.2 / f if f > 0 else None, level_mV=float(np.abs(z).mean() * 1e3)))
        print("pump %.0f %%, %-4s 40.2 uA: %d wrong of %d (%.2f %%, %.2f to %.2f), F %.2f (%.2f to %.2f), so sigma %.1f uA ; linear method predicts %.2f %% ; level %.0f mV ; %.0f s" % (
            100 * p, eng, k, B, 100 * s, 100 * lo, 100 * hi, f, f0, f1, 40.2 / f, 100 * 0.5 * math.erfc(40.2 / lin["sigma_uA"] / math.sqrt(2)), np.abs(z).mean() * 1e3, time.time() - t0), flush=True)
json.dump(out, open(os.path.join(HERE, "u0_noise.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
