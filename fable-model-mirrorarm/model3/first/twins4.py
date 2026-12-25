# -*- coding: utf-8 -*-
"""How far the test groups WITHOUT noise (twins) lie outside the bounds [L_j, U_j] that the single arms of the noise-free tuning rows give (amendment A2), and how near they come to a threshold.  Reads only; used for no choice.  Written 24 December 2026.   writes twins4.json
The bounds hold for every way to put slots of the tuning rows together.  A test row can hold a history of bits that no tuning row has, so its output can lie a little outside."""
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
        x = R.load(f)["clocks"][s.clocks.index(s.nominal)][R.RE]; lo, up = (np.array([b[k] for b in x["level_bounds"]]) for k in "LU"); c, m = np.array(x["thresholds"]), np.array(x["margins"]); one = x["single_arm"]
        for what in R.TESTS if s.n == 3 else R.TESTS[:2]:
            if not os.path.exists(os.path.join(R.ROWS, "%s_%s.json" % (what, s.name))):
                continue
            w = R.groups("%s_%s.json" % (what, s.name), what[:-1] if what.startswith("random") else what[:5], s.nominal, 0, int(what[-1])); b = w["bits"][:, :, R.CNT]; t = b.sum(1); rot = L.rot(x["theta_deg"]); v = np.real(L.total(w["Y"][R.RE])[:, R.CNT] * rot); out_ = np.maximum(np.maximum(lo[t] - v, v - up[t]), 0)
            y = np.real(w["Y"][R.RE][:, :, R.CNT] * rot); a = np.maximum(np.where(b == 1, np.maximum(one["a1_min"] - y, y - one["a1_max"]), np.maximum(one["a0_min"] - y, y - one["a0_max"])), 0)          # the same for the single arms
            d = np.abs(v[..., None] - c); k = d.argmin(-1); near = np.take_along_axis(d, k[..., None], -1)[..., 0] / m[k]
            e = dict(set=s.name, rows=what, slots=int(v.size), slots_outside=int((out_ > 1e-12).sum()), largest_distance_outside=float(out_.max()), in_units_of_the_smallest_margin=float(out_.max() / m.min()), single_arm_slots=int(y.size), single_arm_slots_outside=int((a > 1e-12).sum()), single_arm_largest=float(a.max()), nearest_to_a_threshold_in_margins=float(near.min())); out.append(e); print(json.dumps(e))
    json.dump(dict(rows=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(M.HERE, "twins4.json"), "w", encoding="utf-8"), indent=1)
