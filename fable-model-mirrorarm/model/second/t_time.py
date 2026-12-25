# -*- coding: utf-8 -*-
"""Time per step of the kernel for batches of different size (rows with noise).  Through with_gpu.py."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
import cell2 as M, cell2_gpu as G

for geo, sizes in ((M.quarter(240), (128, 512, 1024)), (M.mirror(480), (64, 256, 512))):
    for B in sizes:
        rng = np.random.default_rng(1); lv = lambda: [float(x) for x in rng.choice([-0.2, 0.4], 17)]
        R = [M.row(dict(Ss=lv()), [("T", 1, 0.4)], "V", 150.0, W=0.686, seed=5 + i) if not geo.mirror else M.row(dict(Si=lv()), [("TL", 1, -0.1), ("TR", 1, 0.1)], "V", gc=0.7258, lc=220.0, W=0.686, seed=5 + i) for i in range(B)]
        k = G.Kernel2(geo, R); tend = 4.0 if B < 500 else 3.0; o = k.run(tend); full = (17 * M.SLOT + 1) / tend * o["seconds"]
        k.begin(tend); torch.cuda.synchronize(); t = time.time(); k.advance(32); torch.cuda.synchronize(); t = (time.time() - t) / 1024
        print("%s %4d rows: %.4f ms per step, %.0f million cell steps per second; 17 slots %.0f s (from the last launch %.0f s); registers %d; finite %s" % (
            geo.kind, B, 1e3 * o["seconds"] / o["nsteps"], B * geo.n * o["nsteps"] / o["seconds"] / 1e6, full, t * 863520, k.regs, o["finite"].all()), flush=True); k.close()
