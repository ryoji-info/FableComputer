# -*- coding: utf-8 -*-
"""Second sitting, first look with the new read (not a set of the plan).  Through with_gpu.py.
1  the new programs against the first sitting's: noise-free rows of the bridge sets and of M50, M220 (Part VI's read must come out bit for bit, the new read equals it but for the clock's swing at the wall)
2  rest noise with the new read on two grids (short version of test 5)
3  mean shift and scatter of the phasors with a clock, on two grids, with own random numbers per fine cell (nint 1) and with those of the coarse cells (nint 2)"""
import json
import os
import sys
import time

import numpy as np

import card2 as X
import cell2 as M2
import cellmodel as M
import rows_first as R

SD = 780000000                                                        # seeds of this look: 780,000,000 ... 780,099,999
part = sys.argv[1:] or ["1", "2", "3"]
if "1" in part:
    for n in ("QB0", "QB150", "QV150", "M50", "M220"):
        s = R.BY[n]; g = M.Geo(s.geometry); clk = s.clocks[len(s.clocks) // 2]; rows = [s.row("tune", clk, a, 0.0, 0) for a in "AB"]; r = X.run(M2.Job(g, rows)); T = R.results("tune", n)
        old = np.array([T[q["tag"]]["Z"] for q in rows]); w = M2.swing_at_walls(r_job := M2.Job(g, rows)); sh = lambda e: (w[e] * w[e + "_share"])[:, None]
        add = (sh("right") - sh("left")) / 2 if g.mirror else sh("right")
        print("%-6s clock %.3f noise-free pair: Part VI's read against the first sitting's %.1e; new read less Part VI's read: largest %.5f (clock x %.4f); less the clock's share at the wall (first four read ends): %.5f" % (
            n, clk, np.abs(r["Y"] - old).max(), np.abs(r["Z"] - r["Y"]).max(), np.abs(r["Z"] - r["Y"]).max() / clk, np.abs(r["Z"] - r["Y"] - add)[:, :4].max()), flush=True)
if "2" in part:
    lin = json.load(open(os.path.join(M.HERE, "lin_noise.json"))); lq = {(x["R"], x["level"]): x["model"] for x in lin["quarter"]}; lm = {(x["contact"], x["level"]): x["model"] for x in lin["mirror"]}
    CON = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0)); C = 64
    for k in (1, 2):
        for kind, st in (("quarter", [(a, 0.0) for a in (0, 57.2, 150)]), ("mirror", [(c, 0.0) for c in CON])):
            rows = [dict(noise=1.0, W=1.0, seed=SD + 1000 * k + 500 * (kind == "mirror") + i * C + c, **(dict(R=a) if kind == "quarter" else dict(gc=CON[a][0], lc=CON[a][1]))) for i, (a, l) in enumerate(st) for c in range(C)]
            r = X.run(M2.Job(M.Geo(kind, N=k * M.Geo(kind).N), rows, npp=400 * k, dec=2 * k, hold=8 * k), chunk=800 * k)
            for i, (a, l) in enumerate(st):
                q = slice(i * C, (i + 1) * C); t = (lq if kind == "quarter" else lm)[a, l]; f = lambda z: np.sqrt((np.abs(z[q]) ** 2 / 2).mean()); v = (np.abs(r["Z"][q]) ** 2 / 2).mean(axis=(1, 2)); e = v.std(ddof=1) / np.sqrt(C) / 2 / v.mean()
                print("rest %-7s %-5s grid x%d: new read %.6f (%.4f +- %.4f of the linear value %.6f), Part VI's read %.6f (%.4f)" % (kind, a, k, f(r["Z"]), f(r["Z"]) / t, e, t, f(r["Y"]), f(r["Y"]) / t), flush=True)
if "3" in part:
    C = 64
    for n, clk in (("QB0", 0.120), ("M220", 0.100)):
        s = R.BY[n]; got = {}
        for name, k, nint in (("coarse", 1, 1), ("fine, own numbers", 2, 1), ("fine, coarse numbers", 2, 2)):
            rows = [s.row("tune", clk, "B", 0.0, 0)] + [dict(s.row("tune", clk, "B", 1.0, 0), seed=SD + 10000 + c) for c in range(C)]
            r = X.run(M2.Job(M.Geo(s.geometry, N=k * M.Geo(s.geometry).N), rows, npp=400 * k, dec=2 * k, hold=8 * k, nint=nint), chunk=800 * k); got[name] = r
            for lab in ("Z", "Y"):
                e = (r[lab][1:, 1, 1:] - r[lab][0, 1, 1:])
                print("%-5s %.3f %-21s %s: " % (n, clk, name, "new read      " if lab == "Z" else "Part VI's read") + "; ".join("bit %d mean shift %+.5f%+.5fi (+-%.5f), scatter re %.5f im %.5f" % (
                    b, x.mean().real, x.mean().imag, x.std() / np.sqrt(x.size * 2), x.real.std(), x.imag.std()) for b in (0, 1) for x in [e[:, np.array(M2.np.array(R.BITS["B"])[1:]) == b]]) + "; largest speed %.4f, 40-fs mean %.4f" % (r["umax"][1:].max(), r["umean"][1:].max()), flush=True)
        d = got["fine, coarse numbers"]["Z"][1:, 1, 1:] - got["coarse"]["Z"][1:, 1, 1:]; d0 = got["fine, coarse numbers"]["Z"][0, 1, 1:] - got["coarse"]["Z"][0, 1, 1:]
        print("      same noise on both grids, slot by slot: rms distance of the phasors %.5f, mean %+.5f%+.5fi (without noise %.5f)" % (np.sqrt((np.abs(d) ** 2 / 2).mean()), d.mean().real, d.mean().imag, np.abs(d0).max()), flush=True)
