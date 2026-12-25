# -*- coding: utf-8 -*-
"""Test T7, second part: the graphics processor against the processor (round 1's test 6) with the new terms: rows of two slots, laws M and G, mirrored arm and quarter cell.
usage: t7_card_cpu.py cpu   (stores the processor's results, no graphics processor)  |  t7_card_cpu.py card   (compares; only through with_gpu.py)
seeds: 3,900,000,000 + 100 job + row"""
import json
import os
import sys

import numpy as np

import cell3 as M
from arms3 import ARMS, BITS, W1

NSL = 2
FILE = os.path.join(M.HERE, "t7_cpu.npz")


def jobs():
    a, c2 = ARMS["M220"], ARMS["MC2"]; out = []; b = BITS["B"][:NSL]; s = lambda j, k: 3900000000 + 100 * j + k
    mir = lambda j: [dict(a.row(0.14, b)), dict(a.row(0.14, b), noise=1.0, seed=s(j, 1)), dict(a.row(0.22, b), noise=2.0, seed=s(j, 2), kappa=1.0, tau=M.TAU["40"]), dict(a.row(0.05, b), form="P", noise=1.0, seed=s(j, 3)),
                     dict(a.row(0.0, b), fast=[dict(electrode="So", THz=2, a=0.1, phase_deg=30.0), dict(electrode="T", THz=2, a=0.05, phase_deg=-40.0), dict(electrode="SoR", THz=1, a=0.05, phase_deg=90.0)], lv0={"T": 0.2, "So": 0.1}, lv1={"T": -0.1, "Si": 0.3}, noise=1.0, seed=s(j, 4))]
    for k, law in enumerate("MG"):
        out.append(("mirror, law " + law, M.Job(a.cell(), mir(k), law, nslots=NSL)))
    out.append(("mirror 255/50/110, law G, noise of round 1", M.Job(c2.cell(), [dict(c2.row(0.15, b), noise=1.0, seed=s(2, 0)), dict(c2.row(0.15, b), kappa=0.0)], "G", nslots=NSL, sigma=0.0)))
    q = M.Cell("quarter"); lv = dict(lv0={"S1": -0.2}, lv1={"S1": 0.4}, bits=b, W=W1)
    for k, law in enumerate("MG"):
        rows = [dict(lv, form="P", fast={"T": 0.06}), dict(lv, form="P", fast={"T": 0.06}, J=0.05975, noise=1.0, seed=s(3 + k, 1)), dict(lv, form="V", fast={"T": 0.12}, J=0.05975, R=150.0, noise=1.0, seed=s(3 + k, 2), tau=M.TAU["40"]),
                dict(lv, form="V", fast=[dict(electrode="S1", THz=2, a=0.05, phase_deg=20.0), dict(electrode="S2", THz=2, a=-0.05)], R=57.2, noise=1.0, seed=s(3 + k, 3))]
        if law == "M":
            rows.append(dict(lv, form="P", fast={"T": 0.06}, end="pressure", J=0.05975, noise=1.0, seed=s(3, 4)))
        out.append(("quarter, law " + law, M.Job(q, rows, law, nslots=NSL)))
    return out


if __name__ == "__main__":
    J = jobs()
    if sys.argv[1] == "cpu":
        import sim3
        d = {}
        for k, (name, job) in enumerate(J):
            r = sim3.run(job); print("%-45s %d rows, %d steps, %.0f s; largest speed %s; lost %s" % (name, job.B, job.nsteps, r["seconds"], np.round(r["umax"], 3), r["dead"].tolist()), flush=True)
            for key in ("Z", "Zr", "Zl", "Y", "Z1", "state", "umax", "hmin", "qin", "dead"):
                d["%d_%s" % (k, key)] = np.array(r[key])
            d["%d_E2" % k] = r["two"]["E"]
        np.savez(FILE, **d)
    else:
        import card3
        D = np.load(FILE); out = []; use = slice(0, NSL - 1)
        for k, (name, job) in enumerate(J):
            r = card3.run(job); r["E2"] = r["two"]["E"]; e = dict(job=name, rows=job.B, steps=job.nsteps, seconds_card=r["seconds"]); dif = lambda key: np.abs(np.asarray(r[key], complex if np.iscomplexobj(r[key]) else float) - D["%d_%s" % (k, key)])
            for key in ("Z", "Zr", "Zl", "Y", "Z1", "E2"):
                e[key] = float(dif(key)[:, :, use].max())
            for key in ("state", "umax", "hmin", "qin"):
                e[key] = float(dif(key).max())
            e["lost"] = bool(r["dead"].any()); out.append(e); print(json.dumps(e), flush=True)
        json.dump(out, open(os.path.join(M.HERE, "t7_card_cpu.json"), "w"), indent=1)
