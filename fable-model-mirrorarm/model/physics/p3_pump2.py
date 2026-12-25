# -*- coding: utf-8 -*-
"""P3, second step: the largest drop of the odd wave's decay rate by a weak pump at 2 f, with a fine scan of f, in both pictures (same cell and same meaning as p3_pump.py).
For a weak pump theory gives   decay = g - sqrt(k^2 - d^2)  (d: detuning), so the effect is seen only within |d| < k: the scan must be finer than k.
The decay is read from the odd density at both ends (value and value a quarter period later -> size), straight line through the logarithm between 8 and 19.5 ps.
kinetic: lengths x 0.88; every row has its own frequency.  usage: python p3_pump2.py fluid | kin"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
MAIN = (136.056, 85.290, 136.056)
T0 = time.time()
APS = (0.0, 0.0125, 0.025, 0.05)


def slope(t, y, f, t0=8.0, t1=19.5):
    q = 0.25 / f
    tt = np.arange(t0, t1 - q, 0.05)
    a = np.interp(tt, t, y)
    b = np.interp(tt + q, t, y)
    g = 0.8
    l = np.log(np.sqrt(a * a + (b * math.exp(g * q)) ** 2) + 1e-300)
    p = np.polyfit(tt, l, 1)
    return -p[0]


if __name__ == "__main__":
    job = sys.argv[1]
    seed = 1e-3
    res = {}
    if job == "fluid":
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror")
        sys.path.insert(1, d)
        import par
        src = open(os.path.join(d, "mir6.py"), encoding="utf-8").read()
        a1 = "carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0"
        a2 = 'h, q, P = s0["hc"].clone(), Jt.repeat(1, M + 1), torch.zeros((B, M), dtype=dtype)'
        assert src.count(a1) == 1 and src.count(a2) == 1
        src = src.replace(a1, "carrier = lambda t: min(max(t / 6.0, 0.0), 1.0) * math.sin(2 * FP * W0 * t) if t >= 0 else 0.0")
        src = src.replace(a2, a2 + "\n    h = h * (1 + SEED * torch.sin(math.pi * torch.tensor(cl.xc / cl.L) / 2))")
        g = dict(__name__="mir6_pump", __file__=os.path.join(d, "mir6.py"))
        exec(compile(src, "mir6_pump", "exec"), g)
        for f in np.arange(0.90, 1.081, 0.02):
            g["FP"], g["SEED"] = float(f), seed
            rec = []

            def trace(t, h, q, P, s0, c0):
                rec.append((t, (0.5 * (h[:, -1] - h[:, 0])).numpy().copy(), (0.5 * (h[:, -1] + h[:, 0])).numpy().copy() - 1.0))
            rows = [dict(A=A, Si=0.0, SoL=0.0, SoR=0.0, len=MAIN, gc=0.0, lc=0.0, clock=dict(Si=1.0, SoL=-1.0, SoR=-1.0)) for A in APS]
            g["run"](rows, N=100, nslot=1, trace=trace, reads=(20.0, 40.0), stop_after=80.0)
            t = np.array([r[0] for r in rec]) * par.F0
            y, e = np.array([r[1] for r in rec]), np.array([r[2] for r in rec])
            last = t > t[-1] - 2.0
            r = [slope(t, y[:, i], f) for i in range(len(APS))]
            ev = [float(np.abs(e[last, i]).max()) for i in range(len(APS))]
            res["%.3f" % f] = dict(rate=r, even=ev)
            print("model    2 x %.3f THz: " % f + "  ".join("AP %.4f: decay %.4f, even wave %.3f" % (APS[i], r[i], ev[i]) for i in range(len(APS))) + "   %.0f s" % (time.time() - T0), flush=True)
            json.dump(res, open(os.path.join(HERE, "p3_pump2_fluid.json"), "w"), indent=1)
    if job == "kin":
        import kin_nl2 as k2
        fs = np.arange(0.94, 1.121, 0.02)
        for A in APS:
            a = k2.Arms([dict(si=0.0, so=0.0, A=0.0, AP=A) for _ in fs], MAIN, scale=0.88)
            om = 2 * math.pi * fs[:, None]
            a.drive = lambda t: (0.0 * om, A * min(max(t / 1.5, 0.0), 1.0) * np.sin(2 * om * t))
            rec = []
            a.w = a.w * (1 + seed * np.sin(math.pi * a.x / 2 / a.x[-1]))[None, :, None]
            ns = int(19.8 / a.dt)
            for _ in range(ns):
                t = a.t
                n = a.step()
                rec.append((t, 0.5 * (n[:, -1] - n[:, 0]), 0.5 * (n[:, -1] + n[:, 0]) - 1.0))
            t, y, e = np.array([r[0] for r in rec]), np.array([r[1] for r in rec]), np.array([r[2] for r in rec])
            last = t > t[-1] - 2.0
            r = [slope(t, y[:, i], float(fs[i])) for i in range(len(fs))]
            ev = [float(np.abs(e[last, i]).max()) for i in range(len(fs))]
            res["%.4f" % A] = dict(f=fs.tolist(), rate=r, even=ev)
            print("kinetic  AP %.4f: " % A + "  ".join("2 x %.2f: %.4f, %.3f" % (fs[i], r[i], ev[i]) for i in range(len(fs))) + "   (decay per ps, even wave)   %.0f s" % (time.time() - T0), flush=True)
            json.dump(res, open(os.path.join(HERE, "p3_pump2_kin.json"), "w"), indent=1)
