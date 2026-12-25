# -*- coding: utf-8 -*-
"""Stage B, part B3: does the pumped state of the closed cells have steep fronts that the grids do not resolve?  Written 24 December 2026.   writes b_profile_card.npz, b_profile_cpu_<tag>.npz, prints
  b_profile.py card          (through common\\with_gpu.py) pumped states of this lane's program: run B's cell, law M, x 1.0 and 0.9, on 332 and 664 cells (more than 1,023 cells do not fit the program); cell W, x 1.0; law G cell, law G; 8 phases of one pump period
  b_profile.py cpu N per f   (processor) the same state of run B's cell from the second program b_indep.py
  b_profile.py compare       (processor) largest change of the density from cell to cell, times the number of cells; differences between the states"""
import glob
import json
import os
import sys
import time

import numpy as np

from cell3 import HERE

PH = 8


def card():
    import b_card as C
    import b_closed as Q
    import cell3 as M
    out = {}
    for name, law, S, ks in (("run_B", "M", (0.5, 0.7, 0.9, 1.0), (1, 2)), ("cell_W", "M", (0.6, 0.8, 0.9, 1.0), (1, 2)), ("cell_W", "G", (0.9, 1.0), (1, 2)), ("law_G_closed", "G", (1.0,), (1, 2)), ("run_B", "G", (0.9, 1.0), (1, 2))):
        for k in ks:
            t = time.time(); c, row, d, npp = Q.build(name, k); npp = npp if npp % PH == 0 else npp; job = C.steady(c, [row(s) for s in S], law, npp); eng = C.Engine(job, None, 0.0, nt=npp // PH, records=False)
            s = eng.go(job.start(0), 0, 120 * npp)["state"]; H, U = [], []
            for i in range(PH):
                a = s.cpu().numpy(); H.append(a[:, 0]); U.append(a[:, 1]); s = eng.go(s, 120 * npp + i * (npp // PH), npp // PH)["state"]
            H, U = np.array(H), np.array(U); a = s.cpu().numpy(); tag = "%s_%s_%d" % (name, law, c.N); out[tag + "_h"], out[tag + "_w"], out[tag + "_x"] = H, U, c.x
            for i, sc in enumerate(S):
                print("%s law %s x %.1f, %d cells, %d steps: largest change of the density from node to node %.4f (times cells / 332: %.4f), at |x| = %.0f nm; repeats after half a carrier period within %.1e; %.0f s" % (name, law, sc, c.N, npp, np.abs(np.diff(H[:, i], axis=1)).max(), np.abs(np.diff(H[:, i], axis=1)).max() * c.N / 332, abs(c.x[np.abs(np.diff(H[:, i], axis=1)).max(0).argmax()]) * 576.62, np.abs(a[i, 0] - H[0, i]).max(), time.time() - t), flush=True)
    np.savez_compressed(os.path.join(HERE, "b_profile_card.npz"), **out)


def cpu(N, per, f):
    import b_indep as I
    t = time.time(); S = (0.9, 1.0); p = I.Prog("run_B", S, "M", N, per, f); env = lambda t: 1.0 if t >= 6.0 else 0.5 * (1 - np.cos(np.pi * t / 6.0)); h, q, P = np.tile(p.hs, (2, 1)), np.zeros((2, N - 1)), np.zeros((2, N)); n = 60 * per; h, q, P, um, hm, _ = p.run(h, q, P, 0, n, env); H, U = [], []; g = per // 2 // PH
    for i in range(PH):
        H.append(h.copy()); U.append(q.copy()); h, q, P, um, hm, _ = p.run(h, q, P, n + i * g, g, env)
    H = np.array(H); np.savez_compressed(os.path.join(HERE, "b_profile_cpu_%d_%d_%g.npz" % (N, per, f)), h=H, q=np.array(U), x=p.x)
    for i, sc in enumerate(S):
        print("second program, run B, x %.1f, %d cells, %d steps, filter %g: largest change of the density from cell to cell %.4f (times cells / 332: %.4f), at |x| = %.0f nm; repeats within %.1e; %.0f s" % (sc, N, per, f, np.abs(np.diff(H[:, i], axis=1)).max(), np.abs(np.diff(H[:, i], axis=1)).max() * N / 332, abs(p.x[np.abs(np.diff(H[:, i], axis=1)).max(0).argmax()]) * 576.62, np.abs(h[i] - H[0, i]).max(), time.time() - t), flush=True)


def compare():
    a = np.load(os.path.join(HERE, "b_profile_card.npz")); base = {}
    for k in sorted(x[:-2] for x in a.files if x.endswith("_h")):
        H, x = a[k + "_h"], a[k + "_x"]; key = k.rsplit("_", 1)[0]
        if key not in base:
            base[key] = (k, x, H); continue
        k0, x0, H0 = base[key]; print("%s against %s: largest difference of the density %s" % (k, k0, " ".join("%.4f" % max(np.abs(np.interp(x0, x, H[p, i]) - H0[p, i]).max() for p in range(PH)) for i in range(H.shape[1]))))
    x0, H0 = a["run_B_M_664_x"], a["run_B_M_664_h"]
    for f in sorted(glob.glob(os.path.join(HERE, "b_profile_cpu_*.npz"))):
        b = np.load(f); print("%s against this lane's 664 cells: largest difference %s, root mean square %s" % (os.path.basename(f), " ".join("%.4f" % max(np.abs(np.interp(b["x"], x0, H0[p, i + 2]) - b["h"][p, i]).max() for p in range(PH)) for i in (0, 1)), " ".join("%.4f" % np.sqrt(np.mean([(np.interp(b["x"], x0, H0[p, i + 2]) - b["h"][p, i]) ** 2 for p in range(PH)])) for i in (0, 1))))


if __name__ == "__main__":
    if sys.argv[1] == "card":
        card()
    elif sys.argv[1] == "cpu":
        cpu(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]))
    else:
        compare()
