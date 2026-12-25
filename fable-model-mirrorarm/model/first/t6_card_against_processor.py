# -*- coding: utf-8 -*-
"""Test 6 of the plan's stage 1: graphics processor (card.py) against processor (msim.py) on rows with noise and switching bits.
usage:  t6_card_against_processor.py cpu quarter|mirror [slots]     runs the rows on the processor, writes t6_<kind>_<slots>.npz
        t6_card_against_processor.py card [slots]                   (through with_gpu.py) runs the same rows on the graphics processor and compares"""
import json
import os
import sys
import time

import numpy as np

import cellmodel as M

BITS_A = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]            # recount.py, arm A
BITS_B = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
SEED = 790000000


def rows(kind, ns):
    a = [1, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0][:ns] if ns < 5 else BITS_A[:ns]
    b = [0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0][:ns] if ns < 5 else BITS_B[:ns]
    out = []
    if kind == "quarter":
        for i, (R, form, end, clk, n) in enumerate([(0, "P", "density", 0.12, 0.0), (0, "P", "pressure", 0.12, 1.0), (150, "P", "pressure", 0.4, 1.0), (150, "V", "pressure", 0.4, 1.0), (150, "P", "pressure", 0.4, 2.0),
                                                    (57.2, "V", "density", 0.2, 1.0), (150, "V", "pressure", 0.4, 0.0), (0, "P", "pressure", 0.12, 0.5)]):
            out.append(dict(tag="q%d" % i, form=form, fast={"T": clk}, lv0={"S1": -0.2}, lv1={"S1": 0.4}, bits=a if i % 2 else b, R=R, end=end, noise=n, seed=SEED + i))
    else:
        for i, (gc, lc, form, clk, n) in enumerate([(0, 0, "P", 0.14, 0.0), (0, 0, "P", 0.14, 1.0), (0.1650, 50, "V", 0.14, 1.0), (0.7258, 220, "V", 0.18, 1.0), (0.7258, 220, "V", 0.14, 2.0), (0.1650, 50, "V", 0.24, 1.0),
                                                    (0.7258, 220, "P", 0.10, 0.0), (0.1650, 50, "V", 0.06, 0.5)]):
            out.append(dict(tag="m%d" % i, form=form, fast={"TL": -clk, "TR": clk}, lv0={"Si": -0.2}, lv1={"Si": 0.4}, bits=a if i % 2 else b, gc=gc, lc=lc, noise=n, seed=SEED + 100 + i))
        if ns < 5:                                                    # outer gates with a slow level and a clock too, 2-THz voltage: the parts that the designs of lane C may need
            out.append(dict(tag="m8", form="V", fast={"TL": -0.1, "TR": 0.1, "SoL": [0.05, 0.02], "SoR": [-0.05, 0.02], "Si": [0.0, -0.03]}, lv0={"Si": -0.2, "SoL": 0.2, "SoR": 0.2}, lv1={"Si": 0.4, "SoL": -0.4, "SoR": -0.4}, bits=b, gc=0.1650, lc=50, noise=1.0, seed=SEED + 108))
    return out


KEYS = ("Zr", "Zl", "Zc", "umax", "umean", "hmin", "dead")
if __name__ == "__main__":
    if sys.argv[1] == "cpu":
        kind, ns = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 17
        import msim
        msim.torch.set_num_threads(2)
        job = M.Job(M.Geo(kind), rows(kind, ns), nslots=ns); r = msim.run(job)
        np.savez(os.path.join(M.HERE, "t6_%s_%d.npz" % (kind, ns)), seconds=r["seconds"], qin=r["sim"].qin, charge=r["sim"].charge(), **{k: r[k] for k in KEYS})
        print("%s: %d rows of %d slots on the processor in %.0f s; failed rows %d" % (kind, job.B, ns, r["seconds"], r["dead"].sum()))
    else:
        ns = int(sys.argv[2]) if len(sys.argv) > 2 else 17
        import card
        out = dict(test=6, slots=ns, geometries={})
        for kind in ("quarter", "mirror"):
            f = os.path.join(M.HERE, "t6_%s_%d.npz" % (kind, ns))
            if not os.path.exists(f):
                print(kind, "not there"); continue
            o = np.load(f); job = M.Job(M.Geo(kind), rows(kind, ns), nslots=ns); r = card.run(job)
            d = {k: float(np.nanmax(np.abs(r[k] - o[k]))) for k in KEYS if k != "dead"}
            same = bool((r["dead"] == o["dead"]).all())
            per = np.nanmax(np.abs(r["Z"] - (o["Zr"] - o["Zl"]) / 2 if kind == "mirror" else r["Zr"] - o["Zr"]), axis=(1, 2))
            print("%s: %d rows of %d slots, processor %.0f s, card %.2f s; same failed rows: %s (%d); largest distances: %s; charge in %.1e" % (
                kind, job.B, ns, o["seconds"], r["seconds"], same, r["dead"].sum(), ", ".join("%s %.1e" % x for x in d.items()), np.abs(r["qin"] - o["qin"]).max()))
            print("   per row, output phasors:", " ".join("%s %.1e" % (job.rows[i]["tag"], per[i]) for i in range(job.B)))
            print("   largest speed, node by node", np.round(r["umax"], 4), "mean over 32 steps", np.round(r["umean"], 4), "lowest density", np.round(r["hmin"], 3))
            out["geometries"][kind] = dict(rows=job.B, distances=d, same_failed_rows=same, per_row=per.tolist(), seconds_processor=float(o["seconds"]), seconds_card=r["seconds"], passed=bool(same and max(d["Zr"], d["Zl"]) < 1e-6))
        out["passed"] = len(out["geometries"]) == 2 and all(v["passed"] for v in out["geometries"].values()); out["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
        print("test 6 (%d slots): %s" % (ns, "passed" if out["passed"] else "FAILED"))
        json.dump(out, open(os.path.join(M.HERE, "t6_card_against_processor_%d.json" % ns), "w"), indent=1)
