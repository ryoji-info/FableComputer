# -*- coding: utf-8 -*-
"""t_bits8.py (lane physics): where the 1e-4 steps between the card's and the processor's rows of the arms 1 % short come from.  The two rows (H, L) of lengths x 0.76 x 0.99 once more on the processor with 64-bit numbers,
against the processor's stored 32-bit rows (p2_cell8_B_*.json).  If the 32-bit rows of the processor are off by as much, the difference is rounding.   usage: python t_bits8.py  -> t_bits8.json"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin8 as k8

k8.torch.set_num_threads(1)
c = lambda z: complex(*z)
out = []
for tau, t2 in ((0.85, "85"), (0.40, "40")):
    b = json.load(open(os.path.join(HERE, "p2_cell8_B_%s.json" % t2)))
    st = c(b["step"])
    a = k8.Arm8([dict(lam=(1.0, 0.2), A=k8.NOMS[tau]), dict(lam=(-0.2, 1.0), A=k8.NOMS[tau])], scale=0.76 * 0.99, tau=tau, dx=4.9, dt=0.005, dp=0.25, dtype=k8.torch.float64)
    a.b1, a.b2, a.b3 = [k8.torch.empty((a.B, a.N, a.npx, a.npy), dtype=k8.torch.float64) for _ in range(3)]
    o = a.go(k8.bursts(np.ones((2, 1))), 10.6, reads=[10.6], trace=False)
    S32 = np.array([c(z) for z in b["eps"]["-0.01"]["S"]])
    d = np.abs(o["S"][:, 0] - S32) / abs(st)
    out.append(dict(tau=tau, S64=k8.cx(o["S"][:, 0]), S32_processor=k8.cx(S32), difference_steps=d.tolist(), seconds=o["seconds"], written=time.strftime("%Y-%m-%d %H:%M:%S")))
    print("friction %.2f ps, arms -1 %%: processor 32 bit against processor 64 bit: %.2e (H), %.2e (L) steps ; %.0f s" % (tau, *d, o["seconds"]), flush=True)
    json.dump(out, open(os.path.join(HERE, "t_bits8.json"), "w"), indent=1)
