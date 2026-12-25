# -*- coding: utf-8 -*-
"""d3_modes.py (lane C, round 3): G3's program modes from the rows of job 'modes' (d3_modes.npz), read with the frozen ladder read of three arms from the pool (d3_pool_read.json).  Writes d3_modes_read.json."""
import json
import os
import sys
import time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
RE = (38.864, 42.864, 46.864)
z = np.load(os.path.join(H, sys.argv[1] if len(sys.argv) > 1 else "d3_modes.npz"))
pr = json.load(open(os.path.join(H, "d3_pool_read.json"), encoding="utf-8"))
res = []
for ps in (0.85, 0.40):
    q = pr["%.2f" % ps]["n3"]
    j, e, c, m = RE.index(q["read_end"]), np.exp(-1j * np.radians(q["theta_deg"])), np.array(q["thresholds"]), np.array(q["margins"])
    for mode in (1, 2):
        s0 = (np.abs(z["w_ps"] - ps) < 1e-9) & (z["w_mode"] == mode)
        ref = None
        for sc in (0, 1, 2):
            s = s0 & (z["w_scale"] == sc)
            o = np.lexsort((z["w_member"][s], z["w_group"][s]))
            y, b = z["y"][s][o][:, 1:, j], z["lam"][s][o].round().astype(int)
            G = len(y) // 3
            v = (y.reshape(G, 3, 16).sum(1) * e).real
            B = b.reshape(G, 3, 17)
            lev = B[:, :, 1:].sum(1)
            p, chg = B[:, 2, 1:], B[:, 2, 1:] != B[:, 2, :-1]
            d = (v[..., None] > c).sum(-1)
            if sc == 0:
                ref = v
            wm = (d >= 2) != (lev >= 2)
            r = dict(friction_ps=ps, mode=mode, noise_scale=sc, groups=G, slots=int(v.size), wrong_level=int((d != lev).sum()), wrong_MAJ=int(wm.sum()), wrong_AND=int(wm[p == 0].sum()), slots_AND=int((p == 0).sum()), wrong_OR=int(wm[p == 1].sum()), slots_OR=int((p == 1).sum()),
                     first_slots_after_a_change=dict(slots=int(chg.sum()), wrong=int(wm[chg].sum())), spread=None if sc == 0 else float(np.sqrt(((v - ref) ** 2).mean())), F_min=None if sc == 0 else float(m.min() / np.sqrt(((v - ref) ** 2).mean())),
                     lowest_right=float((np.abs(v[..., None] - c) / m)[d == lev].min()), rows_lost=int(np.isfinite(z["dead"][s]).sum()))
            res.append(r)
            print(r)
json.dump(dict(made_by="d3_modes.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), results=res), open(os.path.join(H, "d3_modes_read.json"), "w", encoding="utf-8"), indent=1)
