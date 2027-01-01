# -*- coding: utf-8 -*-
"""u3_raised.py (lane pump, U3): F of the reader's decision from counts at raised noise, at the operating points of u4_points3.py.
A single decision one count from the threshold, seed's best phase, hot arms' noise (new in every decision) and the pair's noise, every noise made x times larger in size (x^2 in power); x is chosen so that about one in a hundred decisions is wrong.
If the decision is a normal one, x times the F of that count is the F at the true noise.  With larger noise the pair decides earlier and averages its own noise for a shorter time, so the F found is rather too small than too large (checked: x 1.5, 2 and 3 at two points).
usage: python u3_raised.py scan|check ; written: u3_raised_<job>.json, printed: u3_raised_<job>.out
In-model, one program (Part IV's circuit, my integrator with the stub)."""
import json
import math
import os
import sys
import time

import numpy as np

import pumplib as pl
import seqlib as sq
import u3_counts as u3
import u4_points3 as up

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
job = sys.argv[1] if len(sys.argv) > 1 else "scan"
PT = json.load(open(os.path.join(HERE, "u4_points3.json")))["points"]
out = dict(what=__doc__.split("\n")[0], job=job, rows=[])
CELL = {}


def pt(f, K, p, N):
    return [q for q in PT if q["friction_ps"] == f and q["K"] == K and abs(q["pump"] - p) < 1e-9 and q["slots"] == N][0]


def count(f, K, p, N, x, B, seed):
    if (f, K) not in CELL:
        CELL[(f, K)] = up.reader_cell(f, K)[0]
    kw, q, m = CELL[(f, K)], pt(f, K, p, N), up.MK[K]
    c = u3.seqc(q["V"], p, 1.5, N, m)
    u = np.exp(1j * math.radians(q["phi0_deg"]))
    ax = sq.run_seq(c, u3.IC[f] * u * np.ones((1, 1)), noise=0.0, **kw)[0, 0]
    sp = u3.HOT[f] * math.sqrt(K)
    k = 0
    for b in range(0, B, 8000):
        r = np.random.default_rng([13, seed, b])
        s = np.where(np.arange(8000) % 2 == 0, 1.0, -1.0)
        S = u3.IC[f] * (s + x * sp * (r.standard_normal(8000) + 1j * r.standard_normal(8000))) * u
        z = sq.run_seq(c, S[None], noise=x * x, seed=seed * 1000081 + b, **kw)[0]
        k += int(((z * np.conj(ax)).real * s < 0).sum())
    F, lo, hi = pl.F_of(k, B)
    Fl = 1 / math.hypot(q["sigma_uA"] / m / (u3.IC[f] * 1e3) * math.sqrt(m), sp)
    e = dict(friction_ps=f, K=K, m=m, pump=p, slots=N, noise_size=x, wrong=k, decisions=B, F=x * F, F_low=x * lo, F_high=x * hi, F_linear_method=Fl, level_mV=q["level_mV"])
    out["rows"].append(e)
    print("%s ps, %d cells, %2.0f %%, %d slot(s): %d of %d wrong at %.1f times the noise, so F %.2f (%.2f to %.2f) ; linear method %.2f ; level %.0f mV ; %.0f s" % (f, K, 100 * p, N, k, B, x, x * F, x * lo, x * hi, Fl, q["level_mV"], time.time() - T0), flush=True)
    json.dump(out, open(os.path.join(HERE, "u3_raised_%s.json" % (job if job == "check" else job + "_" + f[2:])), "w"), indent=1)
    return x * F


if __name__ == "__main__":
    if job == "check":
        for f, K, p in (("0.40", 4, 0.22), ("0.85", 2, 0.22)):
            for i, x in enumerate((1.5, 2.0, 3.0)):
                count(f, K, p, 1, x if f == "0.40" else x * 1.5, 80000 if i == 0 else 24000, 50 + i)
    else:
        only = sys.argv[2] if len(sys.argv) > 2 else "0.40"                       # one friction time per process
        LIST = {("0.40", 2): [(p, 1) for p in (0.10, 0.13, 0.18, 0.22, 0.26)] + [(p, 2) for p in (0.28, 0.30, 0.32, 0.34)],
                ("0.40", 4): [(p, 1) for p in (0.10, 0.18, 0.22, 0.26)] + [(p, 2) for p in (0.28, 0.30, 0.32)] + [(p, 3) for p in (0.32, 0.34)],
                ("0.85", 2): [(p, 1) for p in (0.10, 0.13, 0.16, 0.20, 0.24, 0.28)],
                ("0.85", 4): [(p, 1) for p in (0.10, 0.18, 0.24, 0.26, 0.28)] + [(p, 2) for p in (0.28, 0.30, 0.32)]}
        i = 0 if only == "0.40" else 100
        for (f, K), l in LIST.items():
            if f != only:
                continue
            for p, N in l:
                q = pt(f, K, p, N)
                Fl = 1 / math.hypot(q["sigma_uA"] / math.sqrt(q["m"]) / (u3.IC[f] * 1e3), u3.HOT[f] * math.sqrt(K))
                i += 1
                count(f, K, p, N, round(max(1.5, Fl * 1.15 / 2.4) * 2) / 2, 16000, i)
    print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
