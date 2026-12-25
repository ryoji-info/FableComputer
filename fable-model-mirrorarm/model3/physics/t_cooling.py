# -*- coding: utf-8 -*-
"""Test (physics check of round 3, second subagent): how fast does a warm arm A85S cool in kin3.py with the clock off?  Start 699 K, cooling time 10 ps (energy), side contact on or off.
Expected without the contact: energy above that of 353 K falls as exp(-t/10 ps).  With the contact faster (heat goes into the leads).
usage: python t_cooling.py"""
import json, math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
import kin_ft as kf
from kin3 import Arm3
EF, KB = kf.EF, kf.KB
rows = [dict(lam=0.0, A=0.0, tau=0.85, tc=10.0), dict(lam=1.0, A=0.0, tau=0.85, tc=10.0)]
out = {}
for contact in (True, False):
    a = Arm3(rows, scale=0.76, tau=0.85, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0)
    if not contact:
        a.gc = a.gc * 0
        a.Xc = a.Xc * 0
    th = np.full((2, a.N), 699.0 * KB / EF)
    a.f = a.fd(np.zeros_like(th), th, kf.Gas.z_of_n(a.neq, th))
    E = lambda T: np.array([kf.Gas.en(a.neq[i], np.full(a.N, KB * T / EF)).mean() for i in (0, 1)])
    e353 = E(353.0)
    o = a.run3(T_end=4.0)
    n, Pi, e, j = a.moments(a.f)
    e_end = (e - a.eoff).mean(1)
    x = (e_end - e353) / (E(699.0) - e353)
    out["contact" if contact else "no_contact"] = dict(share_of_the_heat_left_after_4_ps=x.tolist(), T_by_period=o["T"].tolist(), time_constant_ps=(-4.0 / np.log(x)).tolist())
    print("contact %-5s: mean T by period (bit 0) %s ; (bit 1) %s K ; heat left after 4 ps %.3f / %.3f, that is a time constant of %.1f / %.1f ps ; by the cooling time alone %.3f ; %.0f s" % (contact, " ".join("%.0f" % v for v in o["T"][0]), " ".join("%.0f" % v for v in o["T"][1]), *x, *(-4.0 / np.log(x)), math.exp(-0.4), o["seconds"]), flush=True)
json.dump(dict(out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "t_cooling.json"), "w"), indent=1)