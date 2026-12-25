# -*- coding: utf-8 -*-
"""Second sitting, D3(a): is there a fold (two stable states at one clock)?  All runs of d3a_wave.py and s18 start from rest, so they cannot see a second state.
Here the odd 1-THz clock (TR +A, TL -A, form V, no contact, 0.85 ps) goes slowly up from 0 to A and down again, 50 periods each.  The odd wave at the same clock on the way up and on the way down is compared.
A slow sweep lags a little even in a linear cell; the row with A = 0.001 shows how much.   usage: s40_fold.py <m>"""
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(2)
N = 50
T0 = 1 / F0
tri = lambda t: max(0.0, min(t / (N * T0), 2 - t / (N * T0)))
m, tic = int(sys.argv[1]), time.time()
F, AA = [0.60, 0.64, 0.72, 0.80, 0.90, 1.00, 1.10, 1.20], [0.001, 0.08, 0.15, 0.30]
cells = [dict(stack=st, len=tuple(f * v for v in ln), form="V", dr=[("TR", 1, a, 0.0, "tri"), ("TL", 1, -a, 0.0, "tri")], A=a, f=f) for st, ln in (((5, 5, 5), MAIN), ((2, 2, 2), PART5)) for f in F for a in AA]
r = Run("mirror", cells, m, envs={"tri": tri})
g = r.go(2 * N)
z = np.abs(g["odd"][1])
out = []
for i, w in enumerate(cells):
    up, dn = z[:N, i], z[N:, i][::-1]                                 # period k on the way up and period 2N - 1 - k on the way down have the same mean clock
    dead = bool(~np.isnan(g["dead"][i]))
    d = float(np.abs(up - dn).max() / max(up.max(), dn.max())) if not dead else None
    out.append(dict(stack="/".join(map(str, w["stack"])), f=w["f"], A=w["A"], dead=dead, largest_difference=d, speed=float(g["umax"][:, i].max()), largest_wave=float(z[:, i].max()), up=[float(v) for v in up], down=[float(v) for v in dn]))
json.dump(out, open(os.path.join(HERE, "s40_fold_m%d.json" % m), "w"), indent=0)
for st in ("5/5/5", "2/2/2"):
    for f in F:
        print("%s lengths x %.2f: %s" % (st, f, "   ".join("A %.3f: %s" % (o["A"], "fails" if o["dead"] else "up against down %.3f (speed %.2f, wave %.3f)" % (o["largest_difference"], o["speed"], o["largest_wave"])) for o in out if o["stack"] == st and o["f"] == f)))
print("%.0f s" % (time.time() - tic))
