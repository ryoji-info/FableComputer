# -*- coding: utf-8 -*-
"""t_kin8.py: kin8.Arm8 (faster form) against the copy of the cloud task's kin_gate.ArmG on Part VII's kin3.Arm3: same grid (118 cells), same steps, first 1.5 ps, clock on, floating strips and held strips; and the time per step."""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8
import cl_kin_gate as kg

torch = k8.torch
torch.set_num_threads(1)
G = kg.make(k8.kin3)
T_end = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5
rows = [dict(lam=0.0, A=0.26, group="a", weight=0.5, gam=60.0, kc=0.1), dict(lam=1.0, A=0.26, group="a", weight=0.5, gam=60.0, kc=0.1), dict(lam=1.0, A=0.26, group="b", weight=1.0, gam=0.0, kc=0.0), dict(lam=0.0, A=-0.26, group="c", weight=1.0, gam=0.0, kc=0.0)]
a = G(rows, scale=0.76, tau=0.85, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=2.5)
b = k8.Arm8(rows, scale=0.76, tau=0.85, dx=5.0)
print("grid %d and %d cells ; strip %s" % (a.N, b.N, b.strip))
a.g, a.om, a.T_on = np.ones((4, 1)), 2 * np.pi, 0.1
b.env, b.om = k8.bursts(np.ones((4, 1))), 2 * np.pi
ns = int(round(T_end / 0.005))


def loop(o, dens):
    fl = o.fly(o.f, o.ph2)
    for s in range(ns):
        tm = (s + 0.5) * o.dt
        n = dens(fl)
        fl = o.push(fl, o.force(n, tm) * o.dt / 2)
        fl, q = o.collide(fl, tm, o.dt)
        n2 = dens(fl)
        fl = o.push(fl, o.force(n2, tm) * o.dt / 2)
        fl = o.fly(fl, o.ph1)
    return fl, n, q


t0 = time.time()
fa, na, qa = loop(a, lambda fl: (fl[:, 0] - fl[:, 1]).sum((-1, -2)).double().numpy() * a.mw)
t1 = time.time()
fb, nb, qb = loop(b, b.dens)
t2 = time.time()
print("after %.2f ps: largest difference of the occupation numbers %.1e, of the density %.1e (density goes from %.3f to %.3f), of the temperature %.2e (in kT/E_F, up to %.3f)" % (T_end, float((fa - fb).abs().max()), np.abs(na - nb).max(), na.min(), na.max(), np.abs(qa["T"] - qb["T"]).max(), qa["T"].max()))
print("time per row and step: %.2f ms (kin_gate on kin3), %.2f ms (kin8)" % (1e3 * (t1 - t0) / ns / 4, 1e3 * (t2 - t1) / ns / 4))
