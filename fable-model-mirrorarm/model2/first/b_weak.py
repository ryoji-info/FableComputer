# -*- coding: utf-8 -*-
"""Stage B, parts B2 and B3: from which pump on do the pumped states have a jump from node to node, and what are the rates below that?  Written 24 December 2026.
  b_weak.py card     (through common\\with_gpu.py) run B's cell and cell W, law M, x 0.3 ... 1.0 on two grids: rates by the matrix, largest change of the density from node to node;
                     Part V's cell, law M and G, the pumps of the table with 0, 20, 57.2 ohm um on 80 and 160 cells: largest change from node to node of the pumped state            b_weak.json
  b_weak.py cpu      (processor) the same scales of run B's cell with the second program b_indep.py                                                                                  b_weak_cpu.json"""
import json
import os
import sys
import time

import numpy as np

from cell3 import HERE

SC = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)


def card():
    import b_card as C
    import b_closed as Q
    import b_pump as B
    out = dict(closed=[], part5=[])

    def jumps(job, S, n0, width, phases=20):
        eng = C.Engine(job, None, width, nt=job.npp // phases, records=False); s = eng.dev(S); J = np.zeros(job.B)
        for i in range(phases):
            s = eng.go(s, n0 + i * (job.npp // phases), job.npp // phases)["state"]; J = np.maximum(J, np.abs(np.diff(s[:, 0].cpu().numpy(), axis=1)).max(1))
        return J
    for name, law, k in (("run_B", "M", 1), ("run_B", "M", 2), ("cell_W", "M", 1), ("run_B", "G", 1), ("run_B", "G", 2)):
        t = time.time(); c, row, d, npp = Q.build(name, k); job = C.steady(c, [row(s) for s in SC], law, npp); P = C.pumped(job, 0.0, "odd"); A, E = C.matrix(job, P["S"], P["n0"], 0.0, "odd"); J = jumps(job, P["S"], P["n0"], 0.0)
        for i, s in enumerate(SC):
            z = np.linalg.eigvals(A[i]); z = z[np.argsort(-np.abs(z))]; fr = np.abs(np.angle(z)) / np.pi; w = np.nonzero(fr > 0.5)[0][0]; r = float(np.log(abs(z[w])) / C.M.TP / C.M.PS); out["closed"].append(dict(cell=name, law=law, cells=c.N, npp=npp, scale=s, rate_per_ps=r, in_step=bool(abs(z[w].imag) < 1e-9), umax=float(P["umax"][i]), density_min=float(P["hmin"][i]), largest_step=float(J[i]), residual=float(P["residual"][i])))
        print("%s law %s, %d cells, %d steps (%.0f s): " % (name, law, c.N, npp, time.time() - t) + "; ".join("x %.1f %+.4f (speed %.3f, step %.3f)" % (x["scale"], x["rate_per_ps"], x["umax"], x["largest_step"]) for x in out["closed"][-len(SC):]), flush=True)
    for law in "MG":
        for N, npp in ((80, 400), (160, 800)):
            t = time.time(); c = B.part5(N); R = [(0.0, "density"), (20.0, "density"), (57.2, "density"), (20.0, "both")]; p = (0.10, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36); job = C.steady(c, [B.row5(x, r, e) for r, e in R for x in p], law, npp); P = C.pumped(job, B.WIDTH); J = jumps(job, P["S"], P["n0"], B.WIDTH)
            for i, (r, e) in enumerate(R):
                out["part5"] += [dict(law=law, cells=N, npp=npp, R_ohm_um=r, source_end=e, p=x, largest_step=float(J[i * len(p) + j]), umax=float(P["umax"][i * len(p) + j]), lost=bool(P["lost"][i * len(p) + j]), residual=float(P["residual"][i * len(p) + j])) for j, x in enumerate(p)]; print("Part V's cell, law %s, %d cells, R %.1f %s: largest step from node to node " % (law, N, r, e) + "; ".join("p %.2f %.3f" % (x, J[i * len(p) + j]) for j, x in enumerate(p)) + (" (%.0f s)" % (time.time() - t)), flush=True)
    json.dump(dict(what="fronts of the pumped states, rates at weaker pumps", time=time.strftime("%Y-%m-%d %H:%M:%S"), **out), open(os.path.join(HERE, "b_weak.json"), "w", encoding="utf-8"))


def cpu():
    import b_indep as I
    out = []; f = os.path.join(HERE, "b_weak_cpu.json"); S = (0.3, 0.5, 0.6, 0.7, 0.8)
    for N, per, filt in ((166, 1200, 0.002), (332, 2400, 0.002)):
        t = time.time(); r = I.Prog("run_B", S, "M", N, per, filt).rate(); out.append(dict(cells=N, steps_per_period=per, filter=filt, scales=S, **r)); json.dump(dict(what="second program, run B's cell, law M, weaker pumps", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(f, "w", encoding="utf-8"))
        print("second program, run B law M, %d cells, %d steps per period, filter %g: " % (N, per, filt) + "; ".join("x %.1f %+.4f (speed %.3f)" % (s, a, u) for s, a, u in zip(S, r["rate_per_ps"], r["umax"])) + "; %.0f s" % (time.time() - t), flush=True)


if __name__ == "__main__":
    dict(card=card, cpu=cpu)[sys.argv[1]]()
