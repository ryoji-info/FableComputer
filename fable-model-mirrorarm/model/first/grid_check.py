# -*- coding: utf-8 -*-
"""Extra, not in the plan: the sets QB0, QB150, M50, M220 at their chosen clock on twice as many cells with half the time step (the random numbers held for the same time, 16 steps).
Per set one noise-free pair, 8 pairs (axes, thresholds, read end) and 64 pairs, all at noise scale 1.  Question: do F, the counts and the two speeds depend on the grid?
Seeds: formula of rows_first.py with kind 6 (the 8 pairs) and 7 (the 64 pairs).     usage: grid_check.py run (through with_gpu.py) | table"""
import json
import os
import sys

import numpy as np

import cellmodel as M
import rows_first as R

SETS = ["QB0", "QB150", "M50", "M220"]; F = lambda n: os.path.join(M.HERE, "rows_extra", "grid2_%s.json" % n)
res = {c["name"]: c for c in R.load(M.HERE, "result_first.json")["sets"]}


def rows(s, clk):
    out = [s.row("tune", clk, a, 0.0, 0) for a in "AB"]
    for kind, n in ((6, 8), (7, 64)):
        for a in "AB":
            for k in range(n):
                r = s.row("test", clk, a, 1.0, k); r["seed"] += (kind - 1) * 1000000; r["tag"] = "%s_c%.3f_%s_%s%d" % (s.name, clk, a, "gt" if kind == 6 else "gn", k); r["kind"] = "grid"; out.append(r)
    return out


def run():
    import card
    os.makedirs(os.path.join(M.HERE, "rows_extra"), exist_ok=True)
    for n in SETS:
        s = R.BY[n]; clk = res[n]["chosen_clock"]; q = rows(s, clk); R.check_new(q); g = M.Geo(s.geometry, N=2 * M.Geo(s.geometry).N); job = M.Job(g, q, npp=800, dec=4, hold=16); r = card.run(job, chunk=1600)
        json.dump(dict(job=dict(cells=g.N, steps_per_period=800, hold_steps=16, mean_speed_steps=job.nmean, rows=q), Zre=r["Z"].real.tolist(), Zim=r["Z"].imag.tolist(), umax=r["umax"].tolist(), umean=r["umean"].tolist(), hmin=r["hmin"].tolist(), dead=[bool(x) for x in r["dead"]], seconds=r["seconds"]), open(F(n), "w"))
        print(n, "%d rows on %d cells, %.1f s, failed %d" % (len(q), g.N, r["seconds"], r["dead"].sum()), flush=True)


def table():
    print("| set | clock | cells | wave for unequal bits | F SUM / CARRY / OR (64 pairs, 1x) | wrong | largest speed at a node (noise-free) | mean over the same time, 40 fs (noise-free) |\n|---|---|---|---|---|---|---|---|")
    for n in SETS:
        c = res[n]; b = [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]; t = c["test"][0]
        print("| %s | %.3f | %d | %.4f | %s | %s | %.4f (%.4f) | %.4f (%.4f) |" % (n, c["chosen_clock"], M.Geo(c["geometry"]).N, b["wave_unequal"], R.t3(t["F"]), R.t3(t["wrong"], "%d", "/"), t["speed"], b["speed_noise_free"], t["speed_mean_32_steps"], b["speed_mean_32_steps"]["noise_free"]))
        d = json.load(open(F(n))); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"]); i = {r["tag"]: k for k, r in enumerate(d["job"]["rows"])}; g = "%s_c%.3f" % (n, c["chosen_clock"]); z = lambda a, m: Z[i["%s_%s_%s" % (g, a, m)]]
        best, _ = R.RC.choose(z("A", "nf"), z("B", "nf"), [(z("A", "gt%d" % k), z("B", "gt%d" % k)) for k in range(8)]); _, j, ax, _ = best
        x = R.RC.count(ax, R.RC.ports(z("A", "nf"), z("B", "nf"), j), [R.RC.ports(z("A", "gn%d" % k), z("B", "gn%d" % k), j) for k in range(64)])
        v = z("B", "nf")[j][1:]; w = abs(v[R.RC.b == 1].mean() - v[R.RC.b == 0].mean()); no = [k for t_, k in i.items() if "_gn" in t_]; nf = [i[g + "_A_nf"], i[g + "_B_nf"]]; u, m = np.array(d["umax"]), np.array(d["umean"])
        print("| | | %d | %.4f | %s | %s | %.4f (%.4f) | %.4f (%.4f) |" % (d["job"]["cells"], w, " / ".join("%.2f" % f for f in x["F"]), "/".join("%d" % f for f in x["wrong"]), u[no].max(), u[nf].max(), m[no].max(), m[nf].max()))


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else None
    table()
