# -*- coding: utf-8 -*-
"""Quick check while building: cell2.Cell2 (quarter cell, form P, no noise) against the contact test's own engine (contact\\second2\\contact_fast.py, read only) on the same rows:
the whole state after some thousand steps, and the largest fluid speed.  usage: t0_quick.py [number of blocks of 32 steps]"""
import os, sys, time
import numpy as np, torch
torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell2 as M
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "second2"))
import contact_second as C, contact_fast as CF                               # the frozen modules of the contact test

nb = int(sys.argv[1]) if len(sys.argv) > 1 else 160
rows, old = [], []
for R in (0.0, 57.2, 150.0):
    for clk in (0.12, 0.40):
        for lv in ([-0.20, 0.40, -0.20], [0.40, -0.20, 0.40]):
            rows.append(M.row(dict(Ss=lv), [("T", 1, clk)], "P", R)); old.append(C.row(0, clk, 0.0, levels=lv, R=R))
g = M.quarter(240); new = M.Cell2(g, rows); ref = CF.FastEngine(old, dev="cpu", m=1751)
print("m", new.T.m, "needed", new.T.m_need, "old needed", ref.m_need, "dt equal", new.dt == ref.dt, "h_s at rest differs by", float((new.h - ref.h).abs().max()))
a = time.time(); r = new.run(nb * 32 * new.dt); b = time.time()
s = ref.run(nb * 32 * ref.dt); c = time.time()
print("blocks", len(r["t"]), s["y"].shape, "time per step: new %.3f ms, old %.3f ms" % (1000 * (b - a) / r["nsteps"], 1000 * (c - b) / s["nsteps"]))
print("largest difference: h %.1e, q %.1e, P %.1e, y %.1e, speed %.1e, speed at x = 0 %.1e" % (float((new.h - ref.h).abs().max()), float((new.q - ref.q).abs().max()), float((new.Pf[:, 1:] - ref.Pf[:, 1:]).abs().max()),
      np.abs(r["yr"].T - s["y"]).max(), np.abs(r["umax"].T - s["um"]).max(), np.abs(r["x0speed"] - ref.uf.numpy()).max()))
print("largest density change %.3f, largest speed %.3f" % (float((new.h - 1).abs().max()), r["umax"].max()))
