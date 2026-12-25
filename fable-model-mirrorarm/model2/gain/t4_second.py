# -*- coding: utf-8 -*-
"""E0, test T4 of the plan: mirrored arm with Part VI's lengths, no contact, all levels 0, clock on TL and TR in antiphase (TL -A, TR +A) in form V, held, third slot, read period that ends at 42.864.
R2 = size of the even 2-THz part at the ends / (size of the odd 1-THz part of y)^2, at clocks 0.02 and 0.06, both laws, first program, two grids; against design\\law_reference.json.
Even 2-THz part as design's file defines it: the 2-THz phasor of the density at the wall (last two grid cells with 1.5 and -0.5).  Beside it the read of 1.5 taken at 2 w0.
usage: t4_second.py [<grid> ...]   (4 = 32/20/32 cells, u126 = 126 equal cells per half)"""
import os; import time

from gtools import *

t0, out = time.time(), []
ref = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "law_reference.json"), encoding="utf-8"))["T4_second_harmonic"]
CL = (0.002, 0.02, 0.06, 0.10, 0.14)
for m in [int(a) if a.isdigit() else a for a in sys.argv[1:]] or [4, "u126"]:
    for law in "MG":
        rows = [dict(stack=(5, 5, 5), len=G.MAIN, form="V", dr=[("TR", 1, A, 0.0, "clk"), ("TL", 1, -A, 0.0, "clk")]) for A in CL]
        c = G.Slots("mirror", rows, m, envs={"clk": window}, law=law)
        t1 = 2 * G.SLOT + 42.864                                                       # own loop: keep the wall values over the period that ends at 42.864 of the third slot
        k1 = int(round(t1 / c.dt))
        keep, dens, ts = [], [], []
        for k in range(k1):
            t = k * c.dt
            if k >= k1 - c.npp:
                h, P = c.h, c.P
                hw = torch.stack([1.5 * h[0] - 0.5 * h[1], 1.5 * h[-1] - 0.5 * h[-2]]).numpy()
                Pw = torch.stack([1.5 * P[0] - 0.5 * P[1], 1.5 * P[-1] - 0.5 * P[-2]]).numpy()
                sw = sum(c.amp(key, t) * v for key, v in c.end_potential)
                keep.append(c.g.mKe * (hw - 1) - sw - Pw), dens.append(hw), ts.append(t)
            c.one_step(t)
        V, H, ts = np.array(keep), np.array(dens), np.array(ts)                        # [time, wall, rows]
        nuh = lambda s: G.NU0 / (1 + s * G.TEE)
        s1, s2 = 1j * c.w0, 2j * c.w0
        sw = np.array([sum(c.amp(key, t) * v for key, v in c.end_potential) for t in ts]) / c.g.mKe
        p1 = lambda y, n: 2j * (y * np.exp(-1j * n * c.w0 * ts)[:, None, None]).mean(0)
        y1 = (p1(V, 1) - nuh(s1) * s1 * p1(sw, 1)) / (c.g.mKe + nuh(s1) * s1)
        y2 = p1(V, 2) / (c.g.mKe + nuh(s2) * s2)
        h2 = p1(H, 2)
        odd1, even2, evenh = 0.5 * (y1[1] - y1[0]), 0.5 * (y2[1] + y2[0]), 0.5 * (h2[1] + h2[0])
        R2, R2y = np.abs(evenh) / np.abs(odd1) ** 2, np.abs(even2) / np.abs(odd1) ** 2
        want = [ref["values_law_" + law]["%.3f" % A] for A in CL]
        off = [float(r / w["R2"] - 1) for r, w in zip(R2, want)]
        offo = [float(r / w["odd_1THz"] - 1) for r, w in zip(np.abs(odd1), want)]
        out.append(dict(grid=m, law=law, clocks=list(CL), R2=R2.tolist(), R2_design=[w["R2"] for w in want], R2_off=off, odd1=np.abs(odd1).tolist(), odd1_design=[w["odd_1THz"] for w in want], odd1_off=offo, even2=np.abs(evenh).tolist(), R2_read_at_2w0=R2y.tolist()))
        print("grid %s, law %s | clock: R2 here / design (off by), odd 1-THz part here / design (off by)\n   %s | %.0f s" % (m, law, "\n   ".join("%.3f: %.4f / %.4f (%+.2f %%), %.5f / %.5f (%+.2f %%)" % (A, r, w["R2"], 100 * o, y, w["odd_1THz"], 100 * p) for A, r, w, o, y, p in zip(CL, R2, want, off, np.abs(odd1), offo)), time.time() - t0), flush=True)
dump(out, "t4_second.json")
