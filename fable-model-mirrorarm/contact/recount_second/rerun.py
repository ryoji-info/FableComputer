# -*- coding: utf-8 -*-
"""Extra check, not asked for: twelve stored rows with noise computed again on the PROCESSOR, first three slots only, with the reference engine of the morning (second/contact_second.py,
read only) and with my own fit of the phasor.  One row of test or step 4b from each set that has them, drawn by a fixed random number, plus one tuning row of rule A.
What it shows: that a row stored under a seed, noise size, contact, law, clock and arm is the run with exactly these values.
usage: python -B -X utf8 rerun.py          runs and compares
Subagent "recount_second", 23 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); CONTACT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import reader as R
import recount as Q

NS = 3
rows, _ = Q.read_files(); rng = random.Random(20261223); pick = []
for s in Q.ADD["sets_with_noise"]:
    mine = [r for r in rows if (r["design"], r["R"], r["law"], r["rule"]) == (s["design"], s["R"], s["law"], s["rule"]) and r["scale"]]
    x = [r for r in mine if r["what"] != "tune"] or ([r for r in mine] if s["R"] == 57.2 else [])
    if x:
        pick.append(rng.choice(sorted(x, key=lambda r: (r["what"], r["scale"], r["pair"], r["arm"]))))
print("%d rows drawn" % len(pick), flush=True)


def phasor(t, y, end, w):
    """least squares over the one carrier period that ends at "end": mean + first and second harmonic; y = Im(Z e^{i w t}) for the first"""
    k = (t >= end - 2 * math.pi / w) & (t < end); a = w * t[k]
    M = np.stack([np.ones(k.sum()), np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)], 1); c = np.linalg.lstsq(M, y[k], rcond=None)[0]
    return complex(c[1], c[2])


def main():
    import torch
    torch.set_num_threads(2); sys.path.insert(0, os.path.join(CONTACT, "second"))
    import contact_second as C                                                      # the reference engine; it changes nothing in the package
    t0 = time.time()
    bits = dict(A=[p[0] for p in R.PAIRS], B=[p[1] for p in R.PAIRS])
    e = C.Engine([C.row(0, r["clock"], Q.PLAN["designs"][r["design"]]["bias_of_threshold"], levels=[Q.LEVELS[b] for b in bits[r["arm"]]], noise=r["noise"], seed=r["seed"], R=r["R"], Rlaw=float(r["law"])) for r in pick], dev="cpu", ncell=240, m=1751)
    res = e.run(NS * C.P.SLOT + 1.0, log=C.log); out = []; w = 2 * math.pi * 0.247350
    for i, r in enumerate(pick):
        t, y, um = (np.asarray(res[k][i], float) for k in ("t", "y", "um")); S = C.P.SLOT
        Z = np.array([[phasor(t, y, k * S + x, w) for x in R.READ_ENDS] for k in range(NS)]); u = [float(um[(t > k * S + 1e-9) & (t <= (k + 1) * S + 1e-9)].max()) for k in range(NS)]
        dz = float(np.abs(Z - r["Z"][:NS]).max()); du = max(abs(a - b) for a, b in zip(u, r["umax_slot"][:NS])); out.append((dz, du))
        nz = float(np.abs(r["Z"][:NS] - [q for q in rows if q["scale"] == 0 and (q["set"], q["clock"], q["arm"]) == (r["set"], r["clock"], r["arm"])][0]["Z"][:NS]).max())
        print("  %-14s clock %.3f, %s, noise %g x, pair %d, arm %s, seed %d: difference of a phasor %.1e, of the largest speed of a slot %.1e (largest part of the noise in these phasors %.4f)" % (r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"], r["seed"], dz, du, nz), flush=True)
    ok = max(x[0] for x in out) < 1e-6 and max(x[1] for x in out) < 1e-6
    print("largest differences: phasor %.1e, speed %.1e: %s (limit 1e-6); %d rows, slots 0 to %d, %.0f s, finished %s" % (max(x[0] for x in out), max(x[1] for x in out), "passed" if ok else "FAILED", len(pick), NS - 1, time.time() - t0, time.strftime("%Y-%m-%d %H:%M:%S")))
    json.dump(dict(rows=[{k: r[k] for k in ("set", "clock", "what", "scale", "pair", "arm", "seed", "noise")} | dict(difference_phasor=x[0], difference_speed=x[1]) for r, x in zip(pick, out)], passed=ok), open(os.path.join(HERE, "rerun.json"), "w"), indent=1)
    return ok


if __name__ == "__main__":
    for r in pick:
        print("  ", r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"], r["seed"], flush=True)
    if "list" not in sys.argv:
        sys.exit(0 if main() else 1)
