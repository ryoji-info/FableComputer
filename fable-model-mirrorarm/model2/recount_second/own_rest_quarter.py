# -*- coding: utf-8 -*-
"""Noise at rest of the quarter cell in the recount's own program, W = 1 um, at the levels 0 (the driver's test T5: 0.00799), -0.20 and +0.40 (the bits), for the three conditions of the stress at the source end:
kept at zero (fluid flows in), free (fluid flows out), half way (what the smooth switch gives at rest).      -> own_rest_quarter.log"""
import math, time
import numpy as np
import torch
import own_model2 as M

tic = time.time(); LEV = (0.0, -0.20, 0.40)
for name, soft in (("free", 0.0), ("half way", 0.01), ("kept at zero", -1.0)):
    rows = [dict(levels={"Ss": l}, clock=0.0, tau=M.S85, J=0.0) for l in LEV]; c = M.Cell("quarter", (136.056, 85.290, 136.056), "M", rows, 2.0, 15.0); c.memory = 6.0; c.soft = max(soft, 0.0)
    if soft < 0:                                                                       # stress at x = 0 kept at zero whatever the flow does: a switch that is always closed
        class In(float):
            def __bool__(self): return True
        s = torch.sigmoid; torch.sigmoid = lambda x: torch.zeros_like(x); c.soft = 1.0
    r = c.go(7.0 * M.T0); q = [math.sqrt(0.5 * np.trace(C)) for C in r["cov"]]
    if soft < 0: torch.sigmoid = s
    print("stress at the source end %-13s level 0: %.6f   -0.20: %.6f   +0.40: %.6f   levels over level 0: %.4f, %.4f   (%.0f s)" % (name + ";", *q, q[1] / q[0], q[2] / q[0], time.time() - tic), flush=True)
print(time.strftime("%Y-%m-%d %H:%M:%S"))
