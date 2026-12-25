# -*- coding: utf-8 -*-
"""Second sitting: what makes the mean shift of the phasors with noise, and how does it depend on the grid, the size of the noise cells, the time step and the time a random number is held?
Rows: arm B (17 slots, switching bits) of M220 at the clock 0.100 and of QB0 at 0.120, one without noise and C with thermal noise; read end 42.864, new read.  Through with_gpu.py.
usage: s2_shift.py <list of cases>      seeds 780,020,000 ... 780,029,999 (the same ones in every case)"""
import json, os, sys, time
import numpy as np
import card2 as X
import cell2 as M2
import cellmodel as M
import rows_first as R

C = 64; SD = 780020000
CASES = dict(                                                         # grid factor, steps per half period, noise cells in nodes, hold in steps, parts
 base=(1, 400, 1, 8, (1, 1, 1, 1)), fine_same=(2, 800, 2, 16, (1, 1, 1, 1)), fine_own=(2, 800, 1, 16, (1, 1, 1, 1)), three_own=(3, 1200, 1, 24, (1, 1, 1, 1)), three_same=(3, 1200, 3, 24, (1, 1, 1, 1)),
 fine_own_hold8=(2, 800, 1, 8, (1, 1, 1, 1)), fine_own_hold32=(2, 800, 1, 32, (1, 1, 1, 1)), base_dt2=(1, 800, 1, 16, (1, 1, 1, 1)), base_hold1=(1, 400, 1, 1, (1, 1, 1, 1)), base_hold2=(1, 400, 1, 2, (1, 1, 1, 1)), base_hold32=(1, 400, 1, 32, (1, 1, 1, 1)),
 base_force=(1, 400, 1, 8, (1, 0, 1, 1)), base_stress=(1, 400, 1, 8, (0, 1, 0, 0)), fine_force=(2, 800, 1, 16, (1, 0, 1, 1)), fine_stress=(2, 800, 1, 16, (0, 1, 0, 0)),
 fine_own_dt2=(2, 1600, 1, 32, (1, 1, 1, 1)), fine_own_dt4=(2, 3200, 1, 64, (1, 1, 1, 1)), base_dt4=(1, 1600, 1, 32, (1, 1, 1, 1)), three_own_dt2=(3, 2400, 1, 48, (1, 1, 1, 1)),
 base_cells4=(1, 400, 3, 8, (1, 1, 1, 1)), fine_cells4=(2, 800, 6, 16, (1, 1, 1, 1)), base_cells9=(1, 400, 9, 8, (1, 1, 1, 1)), fine_cells9=(2, 800, 18, 16, (1, 1, 1, 1)))
sets = [a for a in sys.argv[1:] if a in R.BY] or ["M220", "QB0"]; cases = [a for a in sys.argv[1:] if a in CASES] or list(CASES)
f = os.path.join(M.HERE, "s2_shift.json"); out = json.load(open(f)) if os.path.exists(f) else {}
bits = np.array(R.BITS["B"])[1:]
print("| set | case | cells | noise cells (nm) | hold (time units) | mean shift bit 0 | mean shift bit 1 | standard error | scatter re, im, bit 0 | bit 1 | largest speed, any node | 40-fs mean |", flush=True)
for n in sets:
    s = R.BY[n]; clk = dict(M220=0.100, QB0=0.120)[n]
    for c in cases:
        k, npp, nint, hold, parts = CASES[c]; g = M.Geo(s.geometry, N=k * M.Geo(s.geometry).N)
        rows = [s.row("tune", clk, "B", 0.0, 0)] + [dict(s.row("tune", clk, "B", 1.0, 0), seed=SD + i) for i in range(C)]
        r = X.run(M2.Job(g, rows, npp=npp, dec=npp // 200, hold=hold, nint=nint, parts=parts), chunk=2 * npp); e = r["Z"][1:, 1, 1:] - r["Z"][0, 1, 1:]; x = [e[:, bits == b] for b in (0, 1)]
        o = dict(shift=[[float(v.mean().real), float(v.mean().imag)] for v in x], error=float(np.mean([v.std() / np.sqrt(2 * v.size) for v in x])), scatter=[[float(v.real.std()), float(v.imag.std())] for v in x], umax=float(r["umax"][1:].max()), umean=float(r["umean"][1:].max()), failed=int(r["dead"].sum()), seconds=r["seconds"],
                 cells=g.N, noise_cell_nm=nint * g.dx * M.LU, hold_units=hold * X.M2.M.TP / npp, zero_noise=[[float(np.mean(r["Z"][0, 1, 1:][bits == b]).real), float(np.mean(r["Z"][0, 1, 1:][bits == b]).imag)] for b in (0, 1)])
        out["%s %s" % (n, c)] = o; json.dump(out, open(f, "w"), indent=1)
        print("| %s | %s | %d | %.1f | %.4f | %+.5f%+.5fi | %+.5f%+.5fi | %.5f | %.5f, %.5f | %.5f, %.5f | %.3f | %.3f | %.0f s, failed %d" % (n, c, g.N, o["noise_cell_nm"], o["hold_units"], *o["shift"][0], *o["shift"][1], o["error"], *o["scatter"][0], *o["scatter"][1], o["umax"], o["umean"], r["seconds"], o["failed"]), flush=True)
