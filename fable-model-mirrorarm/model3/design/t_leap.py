# -*- coding: utf-8 -*-
"""t_leap.py (lane C, round 3): tests of leap.py against run3 (Runge-Kutta, core3.py), noise-free, same grid: arms A85 and A85S, widths 1 and 1.2088, both friction times, levels that change (0, 1, 0.3), three slots, three read ends.
usage: t_leap.py cmp <cells> <f> [<f> ...]   |   t_leap.py speed <cells> <rows> [<rows> ...]"""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, width, with_lam, A85, A85S, TAUS, NOM, theta_of
from leap import runl
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
RE = (38.864, 42.864, 46.864)
if sys.argv[1] == "cmp":
    N = int(sys.argv[2])
    ds, lam = [], []
    for ps in (0.85, 0.40):
        for d in (dict(A85, A=NOM[ps]), dict(width(A85, 1.2088), A=NOM[ps]), dict(A85S, A={0.85: 0.262, 0.40: 0.376}[ps])):
            for l in ((0, 1, 0.3), (1, 0.6, 0)):
                ds.append(dict(d, tau=TAUS[ps]))
                lam.append(l)
    o = run3([with_lam(d, l) for d, l in zip(ds, lam)], N=N, nslot=3, reads=RE)
    st = np.array([bool(d.get("strip")) for d in ds])
    y0 = np.where(st[:, None, None], o["Zs"], o["Z"])
    print("run3 (Runge-Kutta 4, 64 bit): %d steps per period, %.0f s" % (o["npp"], o["seconds"]), flush=True)
    for f in [float(v) for v in sys.argv[3:]]:
        for dt in (torch.float64, torch.float32):
            p = runl(ds, lam, N=N, f=f, reads=RE, dtype=dt, every=2)
            print("leap f %.2f %s: %d steps per period, %.0f s; largest |difference of y| %.2e (rows %s); speed off by at most %.1e, density by %.1e" % (f, str(dt)[-7:], p["npp"], p["seconds"], np.abs(p["y"] - y0).max(), " ".join("%.0e" % v for v in np.abs(p["y"] - y0).max((1, 2))), np.abs(p["umax"].max(1) - o["umax"]).max(), np.abs(p["hmin"].min(1) - o["hmin"]).max()), flush=True)
else:
    N = int(sys.argv[2])
    for B in [int(v) for v in sys.argv[3:]]:
        ds = [dict(A85, A=NOM[0.85], tau=TAUS[0.85])] * B
        lam = np.random.default_rng(1).integers(0, 2, (B, 1)).astype(float)
        p = runl(ds, lam, N=N, theta=theta_of(1.0), reads=RE)
        print("leap, %d cells per half, %d rows with noise, 32 bit: %d steps in %.1f s, %.3f ms per step, %.4f s per row and full slot" % (N, B, p["steps"], p["seconds"], 1000 * p["seconds"] / p["steps"], p["seconds"] / p["steps"] * p["npp"] * 58.58 / 4.0428 / B), flush=True)
print("done", time.strftime("%H:%M:%S"))
