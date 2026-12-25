# -*- coding: utf-8 -*-
"""Second sitting: thermal noise in time (mir3.py) at rest against the linear values, with the plan's rules of part A: read V / (m K + (m/h_s) nu^ s); quarter cell with the density form of the source end and no
random stress within 15 nm of it, and with the pressure kept; mirrored arms (lane C).
usage: t7_noise.py <cells per half> <rows per case> <slots> <float32|float64> <q|m> <out.json>"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lin, mir3
from par import *            # noqa

N, B, S = [int(v) for v in sys.argv[1:4]]
dt = dict(float32=torch.float32, float64=torch.float64)[sys.argv[4]]
RD = tuple(10.864 + 4 * i for i in range(12))
wide = 25.0
nh = NU0 * 1j * W0 / (1 + 1j * W0 * TEE)
out = []


def go(cases, geom, **kw):
    rows = [dict(r) for _, r, _ in cases for _ in range(B)]
    o = mir3.run(rows, N=N, geom=geom, nslot=S, theta=THETA1 / wide, seed=20261224 + len(out), reads=RD, dtype=dt, every=10, **kw)
    for i, (name, r, ref) in enumerate(cases):
        hs = 1 + (r.get("SoR", 0.0) if geom == "mirror" else 0.0)
        cf = 1 / abs(1 + nh / (float(K_of(hs, G_S)) * hs))
        z = o["Zt"][i * B:(i + 1) * B].reshape(B, -1) * cf * np.sqrt(wide)
        y = o["Z"][i * B:(i + 1) * B].reshape(B, -1) * np.sqrt(wide)
        v = (np.abs(z) ** 2).mean(1) / 2
        rms, err = float(np.sqrt(v.mean())), float(v.std(ddof=1) / np.sqrt(B) / (2 * np.sqrt(v.mean())))
        out.append(dict(case=name, cells=N, time=rms, error=err, linear=ref, ratio=rms / ref, error_ratio=err / ref, wall_density=float(np.sqrt((np.abs(y) ** 2).mean() / 2)), reads=int(z.size), dtype=sys.argv[4]))
        print("%-44s %d cells: time %.6f +- %.6f, linear %.6f, ratio %.3f +- %.3f; density of the wall as it stands %.6f; %d reads" % (name, N, rms, err, ref, rms / ref, err / ref, out[-1]["wall_density"], z.size), flush=True)
    print("   %d steps per period, %.0f s" % (o["npp"], o["seconds"]), flush=True)


if sys.argv[5] == "q":
    L = [("quarter R %g" % R, dict(A=0.0, R=R), lin.sigma("quarter", 0.0, R=R)) for R in (0.0, 57.2, 150.0)]
    go([(n + ", density form, quiet 15 nm", r, s) for n, r, s in L], "quarter", quiet_nm=15.0)
    go([(n + ", pressure kept", r, s) for n, r, s in L], "quarter", pressure_end=True)
    go([(n + ", density form, stress noise everywhere", r, s) for n, r, s in L], "quarter")
else:
    c = dict(len=(255.0, 50.0, 110.0), gc=0.8248, lc=250.0)
    C = [("MC1 bit 0", dict(c, A=0.0, Si=-0.5, SoL=1.0, SoR=1.0)), ("MC1 bit 1", dict(c, A=0.0, Si=1.0, SoL=0.1, SoR=0.1)), ("MC2 bit 0", dict(c, A=0.0, Si=-0.3, SoL=0.5, SoR=0.5)), ("MC2 bit 1", dict(c, A=0.0, Si=0.5, SoL=0.05, SoR=0.05))]
    go([(n, r, lin.sigma("mirror", r["Si"], r["SoR"], r["len"], r["gc"], r["lc"])) for n, r in C], "mirror")
json.dump(out, open(sys.argv[6], "w"), indent=1)
