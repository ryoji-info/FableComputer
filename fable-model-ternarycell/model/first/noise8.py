# -*- coding: utf-8 -*-
"""Addition: where the spread of a read comes from.  Tuning rows with noise less the same rows without it, arm by arm, in steps of the set; and the noise at rest of Part VII's linear program for comparison.  Written 27 December 2026.
usage: noise8.py       writes noise8.json and prints a table.  Used for no choice and for no count."""
import json
import math
import os

import numpy as np

import reader8 as R
import sets8 as T
import rows8 as W
from rows8 import A, HERE, now
from scipy.special import erfcinv as _erfcinv

LIN = os.path.normpath(os.path.join(HERE, "..", "..", "..", "part7", "model3", "first", "lin_first.json"))


def one(n):
    s = T.S[n]; ax = T.axis_of(s); a, b = T.arrays(s, "tune_n1"), T.arrays(s, "tune_nf"); e = (a["y"] - b["y"]) * np.exp(-1j * ax["theta"]) / ax["step"]; hi = a["high"]; g = np.repeat(a["g"][:, None], 2, 1); rms = lambda x: float(np.sqrt((x ** 2).mean())) if x.size else None; out = dict(set=n, step=ax["step"], arm={}, cells=len(e))
    for i, k in enumerate("PN"):
        for lv, m in (("H", hi[:, i]), ("L", ~hi[:, i])):
            for name, sel in (("burst", np.abs(g[:, i]) == 1), ("no burst", g[:, i] == 0)):
                x = e[:, i][m & sel]
                if x.size:
                    out["arm"]["%s%s %s" % (k, lv, name)] = dict(reads=int(x.size), along=rms(x.real), across=rms(x.imag), mean_along=float(x.real.mean()), chance=1 / math.sqrt(2 * x.size))
    z = e.sum(1); t, q = a["t"], a["g"]; sel = {"weight +-1, burst": (t != 0) & (q != 0), "weight +-1, no burst": (t != 0) & (q == 0), "weight 0, burst": (t == 0) & (q != 0), "weight 0, no burst": (t == 0) & (q == 0)}; out["cell"] = {k: dict(reads=int(m.sum()), along=rms(z[m].real), across=rms(z[m].imag)) for k, m in sel.items() if m.any()}
    out["all_cells_along"] = rms(z.real); out["neighbouring_slots"] = float((z[:, 1:].real * z[:, :-1].real).mean() / (z.real ** 2).mean()); out["arms_of_a_cell"] = float((e[:, 0].real * e[:, 1].real).mean() / math.sqrt((e[:, 0].real ** 2).mean() * (e[:, 1].real ** 2).mean()))          # correlations: 0 for independent noise
    sc = {K: rms(z.real.reshape(-1, K, 16).sum(1)) for K in (1, 2, 4, 8, 16, 32, 64) if len(z) % K == 0}; out["spread_over_root_K"] = {str(K): v / math.sqrt(K) for K, v in sc.items()}
    if s.kind == "R-SG":                                              # the mean shift by the noise in the sense of the input: does the noise make the read smaller
        c = t * a["q"]; m = c != 0; out["shift_towards_zero"] = dict(reads=int(m.sum()), mean=float((z.real * np.sign(c))[m].mean()), chance=float(z.real[m].std() / math.sqrt(m.sum())))
    out["shape"] = {}
    for w in ("test_n1", "test_n2"):                                  # is v - c of single cells Gaussian: skewness 0, excess kurtosis 0 (chance sqrt(6/N), sqrt(24/N)), largest deviation in units of its rms
        x = T.arrays(s, w)
        if x:
            v = R.steps(x["y"].sum(1), ax)[0] - x["t"] * x["q"]; c = (x["t"] * x["q"])[np.isfinite(v)]; v = v[np.isfinite(v)]; gain = float((v * c).sum() / (c ** 2).sum()); err = float(v.std() / math.sqrt((c ** 2).sum())); u = (v - v.mean()) / v.std(); out["shape"][w] = dict(gain_less_1=gain, chance_of_the_gain=err, reads=int(v.size), rms=rms(v), mean=float(v.mean()), skewness=float((u ** 3).mean()), excess_kurtosis=float((u ** 4).mean() - 3), chance=[math.sqrt(6 / v.size), math.sqrt(24 / v.size)], largest_in_rms=float(np.abs(u).max()), expected_largest=float(math.sqrt(2) * _erfcinv(1 / v.size)))
    return out


if __name__ == "__main__":
    L = {(e["friction_ps"], e["bit"]): e["rms"] for e in json.load(open(LIN, encoding="utf-8"))["noise"] if e["arm"] == "A85S" and e["width"] == 1.0}; out = []
    for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40"):
        if W.files(n, "tune_n1"):
            d = one(n); fr = A.FR[T.S[n].fr]["ps"]; d["linear_noise_at_rest"] = {"H": L[fr, 1] / d["step"], "L": L[fr, 0] / d["step"]}; out.append(d)
            print("%s: step %.5f; linear noise at rest of an arm at H %.5f, at L %.5f steps" % (n, d["step"], *d["linear_noise_at_rest"].values()))
            for k, v in d["arm"].items():
                print("   arm %-14s %4d reads: along %.5f, across %.5f (chance %.1f %%), mean along %+.5f" % (k, v["reads"], v["along"], v["across"], 100 * v["chance"], v["mean_along"]))
            for k, v in d["cell"].items():
                print("   cell %-22s %4d reads: along %.5f, across %.5f" % (k, v["reads"], v["along"], v["across"]))
            print("   all cells %.5f; spread / root K: %s; correlation of neighbouring slots %+.3f, of the two arms of a cell %+.3f; %s" % (d["all_cells_along"], ", ".join("%s: %.5f" % x for x in d["spread_over_root_K"].items()), d["neighbouring_slots"], d["arms_of_a_cell"], d.get("shift_towards_zero")))
            for k, v in d["shape"].items():
                print("   %s, single cells: %d reads, rms %.5f, mean %+.5f, skewness %+.3f (chance %.3f), excess kurtosis %+.3f (chance %.3f), largest %.2f rms (Gaussian: about %.2f); size of the step with noise less without: %+.5f (chance %.5f) of it" % (k, v["reads"], v["rms"], v["mean"], v["skewness"], v["chance"][0], v["excess_kurtosis"], v["chance"][1], v["largest_in_rms"], v["expected_largest"], v["gain_less_1"], v["chance_of_the_gain"]))
    W.dump(dict(code="first", made_by="driver", time=now(), what="noise of single arms and cells, in steps; Part VII's linear program for comparison", sets=out), os.path.join(HERE, "noise8.json"), indent=1)
