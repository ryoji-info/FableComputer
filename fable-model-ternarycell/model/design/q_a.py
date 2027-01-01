# -*- coding: utf-8 -*-
"""q_a.py (lane design, PLAN8 Section 4, 3 (a)): F against K for K = 1 to 128 from the design program's own rows with independent noise, plain and parity, for the sign input and for bursts on or off; and the same for every other set of the plan that has own rows.
Counts: the plan's reads (cells joined in their order, no arm row twice).  Spread: the plan's reads, and beside it the mean over 40 random ways to join the same cells (no cell twice inside one read; the arm rows are the same, so the chance error stays that of the number of arm-slots).
First order: predictions8.json, design_100.   Writes q_a.json."""
import glob
import json
import math
import os
import sys

import numpy as np
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import read8
from sets8 import SETS, fr

P = {s["name"]: s["programs"]["design_100"] for s in json.load(open(os.path.join(HERE, "predictions8.json"), encoding="utf-8"))["sets"]}
rng = np.random.Generator(np.random.PCG64([20261227, 5001]))
out = {}
for nm in SETS:
    for sc in (1.0, 2.0):
        if not glob.glob(os.path.join(HERE, "rows", "%s_t1_s%g_g*.npz" % (nm, sc))):
            continue
        d = read8.load(nm, 1, sc)
        ps = fr(nm)
        typ = nm[:-3]
        f = 3.0 if typ.startswith("B2") else 1.0
        z, z0, c, n = read8.reads(nm, d, ps)
        dev = ((z - z0).real * f).reshape(-1, 16)                                            # [cell, slot]
        co = read8.counts(nm, d, ps, (1, 2, 4, 8, 16, 32, 64, 128))
        fix = (z0.real * f - c * f).reshape(-1, 16)
        for r in co:
            K = r["K"]
            s2, m = [], len(dev) // K * K
            for _ in range(40):
                p = rng.permutation(len(dev))[:m]
                s2.append((dev[p].reshape(-1, K, 16).sum(1) ** 2).mean())
            r["spread_40_ways"] = math.sqrt(np.mean(s2))
            r["F_plain_40_ways"], r["F_parity_40_ways"] = 0.5 / r["spread_40_ways"], 1 / r["spread_40_ways"]
            q = [x for x in P[nm]["per_K"] if x["K"] == K]
            if typ == "A8":
                r["ratio_dB_first_order"] = q[0]["ratio_dB_with_noise"] if q else None
                r["rms_e_first_order"] = q[0]["rms_e_with_noise"] if q else None
                r["expected_signal_mean_square"] = K * 2 / 3 * (256 ** 2 - 1) / (3 * 255 ** 2)
                r["ratio_dB_with_the_expected_signal"] = float(10 * np.log10(r["expected_signal_mean_square"] / r["rms_v_minus_c"] ** 2))
                continue
            k1 = [x for x in P[nm]["per_K"] if x["K"] == 1][0]
            sp = (q[0]["spread"] if q else k1["spread"] * math.sqrt(K)) * sc
            r["F_plain_first_order"], r["F_parity_first_order"] = 0.5 / sp, 1 / sp
            e = np.abs(read8.join((z0.real * f - c * f), K))
            r["wrong_plain_expected"] = float((ndtr(-(0.5 - e) / sp) + ndtr(-(0.5 + e) / sp)).sum())
            r["wrong_parity_expected"] = float((ndtr(-(1 - e) / sp) + ndtr(-(1 + e) / sp)).sum())
        out["%s scale %g" % (nm, sc)] = dict(groups=len(d["groups"]), arm_rows=32 * len(d["groups"]), rows_lost=d["lost"], speed=d["umax"], density_min=d["hmin"], per_K=co)
        print("%s, noise scale %g, %d groups (%d arm rows), rows lost %d, speed %.3f, density %.3f" % (nm, sc, len(d["groups"]), 32 * len(d["groups"]), d["lost"], d["umax"], d["hmin"]))
        for r in co:
            if typ == "A8":
                print("   K %3d, %5d reads: rms e %.4f steps (first order %s), %.2f dB, with the expected signal %.2f dB (first order %s)" % (r["K"], r["reads"], r["rms_v_minus_c"], "-" if r["rms_e_first_order"] is None else "%.4f" % r["rms_e_first_order"], r["ratio_dB"], r["ratio_dB_with_the_expected_signal"], "-" if r["ratio_dB_first_order"] is None else "%.2f" % r["ratio_dB_first_order"]))
            else:
                par = "wrong_parity" in r
                print("   K %3d, %5d reads: F plain %6.2f (40 ways %6.2f, first order %6.2f, chance %.1f %%); wrong plain %d (expected %.3g)%s; rms v - c %.4f" % (
                    r["K"], r["reads"], r["F_plain"], r["F_plain_40_ways"], r["F_plain_first_order"], 100 * r["chance_error"], r["wrong_plain"], r["wrong_plain_expected"], ", parity %d (expected %.2g)" % (r["wrong_parity"], r["wrong_parity_expected"]) if par else "", r["rms_v_minus_c"]))
json.dump(out, open(os.path.join(HERE, "q_a.json"), "w"), indent=1)
