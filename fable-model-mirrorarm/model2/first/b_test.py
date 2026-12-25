# -*- coding: utf-8 -*-
"""Stage B: tests of b_card.py.  Written 24 December 2026.  Only through common\\with_gpu.py.   writes b_test.json
B-T1  the changed card program against the processor's twin (sim3.py with b_card.close_end), three forms of the source end, sharp and spread change, R = 0 and 57.2 ohm um, laws M and G, Part V's pump of 0.15: ten carrier
      periods from rest with a wave of 0.02 (fluid flows in and out at the source); largest difference of any number of the state
B-T2  the changed program against stage A's program (card3.py as it is on disk) for the density-kept end: the same numbers to the last digit?
B-T3  exact rate: the matrix of b_card against stage A's floquet on run B's cell, and on Part V's cell below the onset (control form of the end), and against the known decay of a small wave without a pump:
      quarter cell, one uniform sheet, law M, ends ideal: -(1/tau + nu k^2 ...)/2 is compared with the matrix on 80 and 160 cells
"""
import importlib.util
import json
import os
import sys
import time

import numpy as np

import b_card as C
import b_pump as B
import card3
import cell3 as M
import pump3
import sim3
from cell3 import HERE, PS, TC

out = {}


def t1():
    res = []
    for law in "MG":
        for w in (0.0, 0.01):
            C.WIDTH[0] = w; ends = ("density", "both") + (("pressure",) if law == "M" else ()); rows = [B.row5(0.15, R, e) for e in ends for R in ((0.0, 57.2) if e != "pressure" else (0.0,))]; c = B.part5(None); job = C.steady(c, rows, law, 400)
            s = job.start(0); s[:, 0] += 0.02 * np.sin(np.pi / 2 * c.x / c.L); n = 20 * job.npp; a = C.Engine(job, None, w).go(s.copy(), 0, n); p = sim3.run(job, nsteps=n, state=s.copy()); A = a["state"].cpu().numpy(); d = np.abs(A - p["state"]).reshape(len(rows), -1).max(1); u = p["state"][:, 1]
            for r, x, y, z in zip(rows, d, a["umax"] - p["umax"], p["umax"]):
                res.append(dict(law=law, width=w, end=r["end"], R=r["R"], largest_difference=float(x), difference_of_umax=float(y), umax=float(z))); print("B-T1", json.dumps(res[-1]), flush=True)
    C.WIDTH[0] = 0.0; out["T1"] = res; return max(x["largest_difference"] for x in res)


def t2():
    spec = importlib.util.spec_from_file_location("card3_disk", os.path.join(HERE, "card3.py")); disk = importlib.util.module_from_spec(spec); spec.loader.exec_module(disk); c = B.part5(None); worst = 0.0
    for law in "MG":
        rows = [B.row5(p, R) for p in (0.10, 0.20) for R in (0.0, 57.2)]; job = C.steady(c, rows, law, 400); n = 20 * job.npp; s = job.start(0); s[:, 0] += 0.02 * np.sin(np.pi / 2 * c.x / c.L); a = C.Engine(job).go(s.copy(), 0, n)["state"].cpu().numpy(); b = disk.run(job, nsteps=n, state=s.copy(), two=False)["state"]; worst = max(worst, float(np.abs(a - b).max()))
    assert disk.SRC != card3.SRC; out["T2"] = worst; print("B-T2 largest difference to stage A's program: %.1e" % worst, flush=True); return worst


def t3():
    res = {}; c, row, d = pump3.pumped("run_B"); npp = pump3.steps_for(c); job = C.steady(c, [row(s) for s in (0, 0.9, 1.0)], "M", npp); P = C.pumped(job, 0.0, "odd"); A, E = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); mine = [C.wave_rate(C.rates(a, 12)) for a in A]; his = [pump3.floquet(c, row(s), "M", npp) for s in (0, 0.9, 1.0)]
    res["run_B"] = [dict(scale=s, matrix=m[0], frequency_THz=m[1], floquet_stage_A=h["rate_per_ps"], residual=float(r), umax=float(u), umax_stage_A=h["umax_settled"]) for s, m, h, r, u in zip((0, 0.9, 1.0), mine, his, P["residual"], P["umax"])]
    for x in res["run_B"]:
        print("B-T3 run B", json.dumps(x), flush=True)
    for N, n in ((80, 400), (160, 800)):                              # no pump, one stretch: K everywhere the same (stack with equal distances would not give that, so the gap's share f is set to 0)
        c = B.part5(N); c.f = np.zeros_like(c.f); K = float(c.K(np.ones(c.NN))[0]); job = C.steady(c, [B.row5(0.0, 0.0, "both")], "M", n); P = C.pumped(job, 0.0); A, E = C.matrix(job, P["S"], P["n0"]); m = C.wave_rate(C.rates(A[0], 12)); k = np.pi / 2 / c.L
        # linear theory of law M at rest: (s + 1/tau) s + K k^2 + nu(s) k^2 s = 0 with nu(s) = nu0/(1 + s t_ee); P = 0 and h = h_ref at x = 0, no flow at x = L: k = pi/(2 L)
        p = np.poly1d([1.0, 0.0]) * np.poly1d([1.0, 1 / M.TAU["85"]]) * np.poly1d([M.TEE, 1.0]) + K * k * k * np.poly1d([M.TEE, 1.0]) + M.NU0 * k * k * np.poly1d([1.0, 0.0]); r = p.roots; r = r[np.argmax(r.imag)]
        x = dict(cells=N, npp=n, K=K, matrix=m[0], frequency_THz=m[1], theory=float(r.real / PS), theory_THz=float(r.imag / (2 * np.pi) / M.F0)); res.setdefault("no_pump", []).append(x); print("B-T3 no pump", json.dumps(x), flush=True)
    out["T3"] = res; return res


if __name__ == "__main__":
    t = time.time(); t1(); t2(); t3(); out["time"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "b_test.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print("%.0f s" % (time.time() - t))
