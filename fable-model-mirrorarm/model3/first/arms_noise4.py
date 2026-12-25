# -*- coding: utf-8 -*-
"""Does the noise of the arms of a group add up like independent noise?  Reads the row files only; used for no choice.  Written 24 December 2026.   writes arms_noise4.json
For every file with noise: e = Re((y with noise - y without) exp(-i theta)) of every single arm and counted slot at 42.864.
  single   root mean square of e over all arms and slots
  sum      root mean square over the slots of the sum of the arms = the spread of the set
  quotient sum / (sqrt(n) single): 1 for independent arms; chance about 1/sqrt(2 x slots)
  along    the same quotient for one arm over neighbouring slots: sqrt(mean of (e_k + e_(k+1))^2 / (2 mean e^2))"""
import json
import os
import time

import numpy as np

import cell4 as M
import ladder4 as L
import rows4 as R

if __name__ == "__main__":
    out = []
    for s in R.SETS:
        f = os.path.join(R.HERE, "cut_%s.json" % s.name)
        if not os.path.exists(f):
            continue
        z = R.load(f)["clocks"]
        for what in ("tune",) + (R.TESTS if s.n == 3 else R.TESTS[:2]):
            if not os.path.exists(os.path.join(R.ROWS, "%s_%s.json" % (what, s.name))):
                continue
            for i, c in enumerate(s.clocks if what == "tune" else [s.nominal]):
                kind, scale = ("tune", 1) if what == "tune" else (what[:-1] if what.startswith("random") else what[:5], int(what[-1])); fn = "%s_%s.json" % (what, s.name); a, b = R.groups(fn, kind, c, scale), R.groups(fn, kind, c, 0, scale); rot = L.rot(z[s.clocks.index(c)][R.RE]["theta_deg"])
                e = np.real((a["Y"][R.RE] - b["Y"][R.RE])[:, :, R.CNT] * rot); one = np.sqrt((e ** 2).mean()); tot = np.sqrt((e.sum(1) ** 2).mean()); n = s.n; bit = b["bits"][:, :, R.CNT]; g = np.sqrt((e.sum(1) ** 2).mean(1))
                q = dict(set=s.name, rows=what, clock=c, noise_scale=scale, arms=n, slots=int(e.shape[0] * e.shape[2]), single=float(one), single_bit0=float(np.sqrt((e[bit == 0] ** 2).mean())), single_bit1=float(np.sqrt((e[bit == 1] ** 2).mean())), sum=float(tot), quotient=float(tot / one / n ** 0.5), chance=float((2 * e.shape[0] * e.shape[2]) ** -0.5), along=float(np.sqrt(((e[:, :, 1:] + e[:, :, :-1]) ** 2).mean() / (2 * (e ** 2).mean()))), mean=float(e.sum(1).mean()), chance_of_the_mean=float(tot / (e.shape[0] * e.shape[2]) ** 0.5), largest_group=float(g.max()), smallest_group=float(g.min()))
                out.append(q); print("%-6s %-8s clock %.3f scale %d: single arm %.5f (bit 0 %.5f, bit 1 %.5f); sum of %d arms %.5f; quotient %.3f (chance %.3f); neighbouring slots %.3f; mean %+.5f (chance %.5f); groups from %.4f to %.4f" % (s.name, what, c, scale, one, q["single_bit0"], q["single_bit1"], n, tot, q["quotient"], q["chance"], q["along"], q["mean"], q["chance_of_the_mean"], g.min(), g.max()))
    json.dump(dict(rows=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(M.HERE, "arms_noise4.json"), "w", encoding="utf-8"), indent=1)
