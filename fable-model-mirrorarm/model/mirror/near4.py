# -*- coding: utf-8 -*-
"""After the choice: levels that keep the density away from zero, on the common arm 255/50/110, contact 250 nm; rows of two slots, 100 cells per half, two clocks each, no noise (lane C, second sitting).
usage: near4.py <out.json>"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa

AA = (0.120, 0.155)
G = [(s0, s1, o0, o1) for s0 in (-0.5, -0.4, -0.3, -0.2) for s1 in (0.5, 0.75, 1.0) for o0 in (0.5, 1.0) for o1 in (0.1,)] + [(-0.3, 1.0, 1.0, -0.1), (-0.3, 1.0, 0.75, 0.1), (-0.4, 1.0, 1.0, 0.0), (-0.2, 1.0, 1.0, 0.0), (0.0, 1.0, 1.0, 0.1), (-0.1, 1.0, 1.0, 0.1)]
ds = [dict(A=A, clock=dict(T=1.0), Si=[s0, s1], So=[o0, o1], len=[255.0, 50.0, 110.0], lc=250.0, gc=0.8248, form="V") for s0, s1, o0, o1 in G for A in AA]
t0, r, hm = time.time(), [], []
for k in range(0, len(ds), 20):
    a, o = evaluate_switch(ds[k:k + 20], N=100, dt_factor=1.5, every=2)
    r += a
    n = len(o["hmin"]) // len(ds[k:k + 20])
    hm += [float(v) for v in np.asarray(o["hmin"]).reshape(-1, n).min(1)]
out = []
for i, g in enumerate(G):
    q, h = r[2 * i:2 * i + 2], hm[2 * i:2 * i + 2]
    f = (0.340 - q[0]["u"]) / (q[1]["u"] - q[0]["u"])
    A = AA[0] + f * (AA[1] - AA[0])
    D, hh = q[0]["D"] + f * (q[1]["D"] - q[0]["D"]), h[0] + f * (h[1] - h[0])
    # clock at which the lowest density is 0.42 (kept its rows at noise 1 in M220 and MC2)
    fh = (h[0] - 0.42) / (h[0] - h[1])
    Ah = AA[0] + fh * (AA[1] - AA[0])
    Dh = q[0]["D"] + fh * (q[1]["D"] - q[0]["D"])
    fb = min(f, fh)
    out.append(dict(levels=g, at_speed_0p340=dict(clock=A, D=D, D_over_noise=D / q[0]["sig"], lowest_density=hh), at_lowest_density_0p42=dict(clock=Ah, D=Dh, D_over_noise=Dh / q[0]["sig"]),
                    both=dict(clock=AA[0] + fb * (AA[1] - AA[0]), D_over_noise=(q[0]["D"] + fb * (q[1]["D"] - q[0]["D"])) / q[0]["sig"]), rows=q, lowest=h))
for x in sorted(out, key=lambda x: -x["both"]["D_over_noise"]):
    a, b, c = x["at_speed_0p340"], x["at_lowest_density_0p42"], x["both"]
    print("Si %+.2f/%+.2f So %+.2f/%+.2f: speed 0.340 at clock %.3f, D %.4f, D/noise %.1f, lowest density %.3f | lowest density 0.42 at clock %.3f, D/noise %.1f | both kept: clock %.3f, D/noise %.1f" % (
        *x["levels"], a["clock"], a["D"], a["D_over_noise"], a["lowest_density"], b["clock"], b["D_over_noise"], c["clock"], c["D_over_noise"]))
print("%.0f s" % (time.time() - t0))
json.dump(out, open(sys.argv[1], "w"), indent=1)
