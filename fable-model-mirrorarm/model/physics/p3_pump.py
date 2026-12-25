# -*- coding: utf-8 -*-
"""P3: how strongly does a pump at twice the carrier act on the odd wave of the mirrored cell?  The same test in the plan's fluid model and in the kinetic picture (zero temperature).
Cell: M0, all levels 0, no contact (passive middle, no loss at the node).  Pump: inner S gates +, outer S gates -, amplitude AP (density asked for over an S stretch), frequency 2 f.
Seed: a small odd wave.  The pump is even, so the odd part of the density belongs to the seed alone.  Its size falls (or grows) as exp(-t/T): 1/T is read from the last periods.
fluid: lane C's mir6.py with two changes made in memory (carrier, start values); kinetic: kin_nl2.py with lengths x s.
usage: python p3_pump.py fluid | kin"""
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


def rate(t, y, f, t0, t1):
    """decay rate (1/ps) of the odd part from the envelope: largest size in each half period of the pump-free frequency between t0 and t1, straight line through the logarithm"""
    per = 0.5 / f
    ts, ls = [], []
    a = t0
    while a + per <= t1 + 1e-9:
        m = (t >= a) & (t < a + per)
        i = np.argmax(np.abs(y[m]))
        ts.append(t[m][i])
        ls.append(math.log(abs(y[m][i]) + 1e-300))
        a += per
    p = np.polyfit(ts, ls, 1)
    return -p[0], float(np.std(np.array(ls) - np.polyval(p, ts)))


if __name__ == "__main__":
    job = sys.argv[1]
    AP = (0.0, 0.025, 0.05, 0.10, 0.20)
    seed = 1e-3
    if job == "fluid":
        d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror")
        sys.path.insert(1, d)
        import par
        src = open(os.path.join(d, "mir6.py"), encoding="utf-8").read()
        a1 = "carrier = lambda t: window(t) * math.sin(W0 * (t + PHASE0)) if t >= 0 else 0.0"
        a2 = 'h, q, P = s0["hc"].clone(), Jt.repeat(1, M + 1), torch.zeros((B, M), dtype=dtype)'
        assert src.count(a1) == 1 and src.count(a2) == 1
        src = src.replace(a1, "carrier = lambda t: min(max(t / 6.0, 0.0), 1.0) * math.sin(2 * FP * W0 * t + PHP) if t >= 0 else 0.0")
        src = src.replace(a2, a2 + "\n    h = h * (1 + SEED * torch.sin(math.pi * torch.tensor(cl.xc / cl.L) / 2))")
        g = dict(__name__="mir6_pump", __file__=os.path.join(d, "mir6.py"))
        exec(compile(src, "mir6_pump", "exec"), g)
        res = {}
        for f in (0.94, 0.98, 1.02, 1.06):
            for php in (0.0,):
                g["FP"], g["PHP"], g["SEED"] = f, php, seed
                rec = []

                def trace(t, h, q, P, s0, c0):
                    rec.append((t, (0.5 * (h[:, -1] - h[:, 0])).numpy().copy(), (0.5 * (h[:, -1] + h[:, 0])).numpy().copy() - 1.0))
                rows = [dict(A=A, Si=0.0, SoL=0.0, SoR=0.0, len=MAIN, gc=0.0, lc=0.0, clock=dict(Si=1.0, SoL=-1.0, SoR=-1.0)) for A in AP]
                o = g["run"](rows, N=100, nslot=1, trace=trace, reads=(20.0, 40.0), stop_after=80.0)
                t = np.array([r[0] for r in rec]) * par.F0                  # ps
                y = np.array([r[1] for r in rec])
                e = np.array([r[2] for r in rec])
                last = t > t[-1] - 1.5
                rr = [rate(t, y[:, i], f, 8.0, 19.5) for i in range(len(AP))]
                res["f %.2f phase %.0f" % (f, math.degrees(php))] = dict(AP=AP, rate=[r[0] for r in rr], scatter=[r[1] for r in rr], umax=o["umax"].tolist(), even=[float(np.abs(e[last, i]).max()) for i in range(len(AP))])
                print("model    pump 2 x %.2f THz, phase %3.0f: " % (f, math.degrees(php)) + "  ".join("AP %.2f: decay %.4f per ps (scatter %.2f), speed %.2f v_F, even wave %.2f" % (AP[i], rr[i][0], rr[i][1], o["umax"][i] / 0.429, np.abs(e[last, i]).max()) for i in range(len(AP))) + "   %.0f s" % (time.time() - T0), flush=True)
                json.dump(res, open(os.path.join(HERE, "p3_pump_fluid.json"), "w"), indent=1)
    if job == "kin":
        import kin_nl2 as k2
        res = {}
        s = 0.88
        for f in (0.94, 0.98, 1.02, 1.06):
            for php in (0.0,):
                a = k2.Arms([dict(si=0.0, so=0.0, A=0.0, AP=A) for A in AP], MAIN, scale=s)
                rec = []

                def trace(t, n):
                    rec.append((t, 0.5 * (n[:, -1] - n[:, 0]), 0.5 * (n[:, -1] + n[:, 0]) - 1.0))
                o = a.run(T_on=0.0, rise=1.5, T_end=19.8, f=f, php=php, seed=seed, trace=trace)
                t, y, e = np.array([r[0] for r in rec]), np.array([r[1] for r in rec]), np.array([r[2] for r in rec])
                last = t > t[-1] - 1.5
                rr = [rate(t, y[:, i], f, 8.0, 19.5) for i in range(len(AP))]
                res["f %.2f phase %.0f" % (f, math.degrees(php))] = dict(AP=AP, rate=[r[0] for r in rr], scatter=[r[1] for r in rr], bmax=o["bmax"].tolist(), even=[float(np.abs(e[last, i]).max()) for i in range(len(AP))])
                print("kinetic  pump 2 x %.2f THz, phase %3.0f: " % (f, math.degrees(php)) + "  ".join("AP %.2f: decay %.4f per ps (scatter %.2f), speed %.2f v_F, even wave %.2f" % (AP[i], rr[i][0], rr[i][1], o["bmax"][i], np.abs(e[last, i]).max()) for i in range(len(AP))) + "   %.0f s" % (time.time() - T0), flush=True)
                json.dump(res, open(os.path.join(HERE, "p3_pump_kin.json"), "w"), indent=1)
