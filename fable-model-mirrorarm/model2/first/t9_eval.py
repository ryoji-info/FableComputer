# -*- coding: utf-8 -*-
"""Test T9: the whole procedure of a set at its nominal clock on twice the cells and half the time step (rows\\fine_<set>.json) against the rows on the usual grid.  Processor only.  usage: t9_eval.py <set>   writes t9.json
Chance: the F of 64 pairs is margin over an rms of 1,024 values; with two reads of the same slot pair counted as independent its relative error is 1/sqrt(2 n), n the number of independent values.  Here it is taken from the rows: the
spread is computed for the 64 pairs one by one, and the error of the mean square follows from their scatter."""
import json
import math
import os
import sys

import numpy as np

import rows3 as R

name = sys.argv[1]; s = R.BY[name]; ch = R.choice(name); clk = ch["nominal_clock"]; a, b = R.tested(s, clk, "test", 1.0, ch), R.tested(s, clk, "fine", 1.0, ch); ta, tb = [x for x in ch["clocks"] if x["clock"] == clk][0], b["tuning"]


def chance(file, mark, nfile, axes, j):
    """relative error of F (SUM, CARRY) from the scatter of the pairs"""
    D, N = R.results(file), R.results(nfile); g = "%s_c%.3f" % (name, clk); nf = [N["%s_%s_nf" % (g, x)] for x in "AB"]; v0 = R.RC.proj(axes, *R.RC.ports(nf[0]["Z"], nf[1]["Z"], j)); out = []
    sq = np.array([[np.mean((v - w) ** 2) for v, w in zip(R.RC.proj(axes, *R.RC.ports(D["%s_A_%s_%d" % (g, mark, k)]["Z"], D["%s_B_%s_%d" % (g, mark, k)]["Z"], j)), v0)] for k in range(R.NTEST)])
    return (sq.std(0, ddof=1) / math.sqrt(len(sq)) / sq.mean(0) / 2).tolist()


ea, eb = chance("test_%s_c%.3f.json" % (name, clk), "n1", "tune_%s.json" % name, ta["axes"], ta["read_index"]), chance("fine_%s.json" % name, "fn1", "fine_%s.json" % name, tb["axes"], tb["read_index"])
Fa, Fb = [a["F"][k] for k in R.OUT3], [b["F"][k] for k in R.OUT3]; ratio = [y / x for x, y in zip(Fa, Fb)]; err = [math.hypot(x, y) for x, y in zip(ea, eb)]; ok = not b["rows_lost"] and all(abs(r - 1) <= 0.05 + 2 * e for r, e in zip(ratio, err))
short = "**%s** %s at %.3f: F of SUM / CARRY / OR %.2f / %.2f / %.2f on 214 cells and %.2f / %.2f / %.2f on 428 cells, ratio %.3f / %.3f / %.3f with a chance of %.3f; rows lost %d; wrong %d; wave for unequal bits %.4f and %.4f" % ("passed." if ok else "FAILED.", name, clk, *Fa, *Fb, *ratio, max(err), b["rows_lost"], sum(b["wrong"].values()), ta["wave_unequal"], tb["wave_unequal"])
d = dict(set=name, clock=clk, passed=ok, F_usual=Fa, F_twice_the_cells=Fb, ratio=ratio, chance=err, spread_usual=a["spread"], spread_twice=b["spread"], margin_usual=ta["margin"], margin_twice=tb["margin"], read_end=[ta["read_end"], tb["read_end"]], wave=[ta["wave_unequal"], tb["wave_unequal"]], speed_noise_free=[ta["speed_noise_free"], tb["speed_noise_free"]], density_noise_free=[ta["density_min_noise_free"], tb["density_min_noise_free"]],
         density_with_noise=[a["density_min_with_noise"], b["density_min_with_noise"]], rows_lost=[a["rows_lost"], b["rows_lost"]], wrong=[a["wrong"], b["wrong"]], short=short.replace("on 214 cells", "on %d cells" % s.arm.cell().N).replace("on 428 cells", "on %d cells" % (2 * s.arm.cell().N)))
json.dump(d, open(os.path.join(R.HERE, "t9.json"), "w"), indent=1); print(json.dumps(d, indent=1))
