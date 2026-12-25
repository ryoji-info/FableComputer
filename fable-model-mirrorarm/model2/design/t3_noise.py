# -*- coding: utf-8 -*-
"""t3_noise.py (lane C, round 2): thermal noise of the read at rest in time (core2.py, smoothed over 15 nm) against the linear value of lin2.py on the same grid.  Mirrored arm M0 with c220 at level 0 (or an arm of its own levels), no clock, W = 1 um.
usage: t3_noise.py <out.json> <cells> <rows> <law> <seed> [sigma_n]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import run, arm
from lin2 import Lin
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
N, B, law, seed = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
sig = float(sys.argv[6]) if len(sys.argv) > 6 else 15.0
d = arm(len_=(136.056, 85.290, 136.056), lc=220.0, gc=0.7258, Si=(0.0, 0.0), So=(0.0, 0.0), A=0.0)
row = dict(d, Si=0.0, SoL=0.0, SoR=0.0)
o = run([row] * B, law=law, N=N, nslot=17, theta=THETA1, seed=seed, sigma_n=sig, dtype=torch.float32, log=20000)
z = o["Z"][:, 1:]                       # the first slot starts at rest without noise
q = np.concatenate([z.real.ravel(), z.imag.ravel()])
s = float(np.sqrt((q ** 2).mean()))
# neighbouring read ends are 4 periods apart (partly the same noise): error from the 10 independent-row estimates
g = [float(np.sqrt((np.concatenate([w.real.ravel(), w.imag.ravel()]) ** 2).mean())) for w in np.array_split(z, 16)]
err = float(np.std(g, ddof=1) / 4)
X = min(40.0, N / 100 * 14.0)
l = {x: float(Lin(row, N).noise((sig,), x)[0]) for x in (8.0, 14.0, 20.0)}
out = dict(what=__doc__, cells=N, rows=B, law=law, seed=seed, sigma_n_nm=sig, made=time.strftime("%Y-%m-%d %H:%M:%S"), rms_per_quadrature_in_time=s, error_of_it=err, linear_same_grid={"%g f0" % k: v for k, v in l.items()}, ratio=s / l[14.0], error_of_ratio=err / l[14.0], mean=[float(z.real.mean()), float(z.imag.mean())], seconds=o["seconds"], lost=int(np.isfinite(o["dead"]).sum()), umax=float(o["umax"].max()), hmin=float(o["hmin"].min()))
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("cells %d rows %d law %s sigma_n %g: in time %.6f +- %.6f, linear on the same grid %s, ratio %.4f +- %.4f; %.0f s, lost %d" % (N, B, law, sig, s, err, " ".join("%g f0: %.6f" % t for t in l.items()), s / l[14.0], err / l[14.0], o["seconds"], out["lost"]))
