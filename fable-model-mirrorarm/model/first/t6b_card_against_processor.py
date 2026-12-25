# -*- coding: utf-8 -*-
"""Test 6 for the modules of the second sitting: card2.py against msim2.py on rows with noise and switching bits (the rows of t6_card_against_processor.py, new read, no random stress within 15 nm of x = 0).
usage:  t6b_card_against_processor.py cpu <case>      runs the rows of a case on the processor, writes t6b_<case>.npz
        t6b_card_against_processor.py card <case ...>  (through with_gpu.py) runs the same rows on the graphics processor and compares; writes t6b_card_against_processor.json
cases:  quarter, mirror: 2 slots on the base grid;   quarter_17, mirror_17: 17 slots;   quarter_nint2, mirror_nint2: 2 slots, twice the cells, half the time step, random numbers of the coarse cells (first 3 rows)"""
import json
import os
import sys
import time

import numpy as np

import cell2 as M2
import cellmodel as M
from t6_card_against_processor import rows

KEYS = ("Zr", "Zl", "Yr", "Yl", "Zc", "umax", "umean", "hmin")


def job(case):
    kind = case.split("_")[0]; ns = 17 if case.endswith("17") else 2
    if case.endswith("nint2"):
        return M2.Job(M.Geo(kind, N=2 * M.Geo(kind).N), rows(kind, ns)[1:4], nslots=ns, npp=800, dec=4, hold=16, nint=2)
    return M2.Job(M.Geo(kind), rows(kind, ns), nslots=ns)


if __name__ == "__main__":
    f = lambda c: os.path.join(M.HERE, "t6b_%s.npz" % c)
    if sys.argv[1] == "cpu":
        import msim2
        msim2.torch.set_num_threads(2); c = sys.argv[2]; j = job(c); r = msim2.run(j)
        np.savez(f(c), seconds=r["seconds"], qin=r["sim"].qin, dead=r["dead"], **{k: r[k] for k in KEYS})
        print("%s: %d rows of %d slots on %d cells on the processor in %.0f s; failed rows %d" % (c, j.B, j.nslots, j.geo.N, r["seconds"], r["dead"].sum()))
    else:
        import card2
        g = os.path.join(M.HERE, "t6b_card_against_processor.json"); out = json.load(open(g)) if os.path.exists(g) else dict(test="6, modules of the second sitting", cases={})
        for c in sys.argv[2:]:
            o = np.load(f(c)); j = job(c); r = card2.run(j, chunk=2 * j.npp); d = {k: float(np.nanmax(np.abs(r[k] - o[k]))) for k in KEYS}; same = bool((r["dead"] == o["dead"]).all())
            out["cases"][c] = dict(rows=j.B, slots=j.nslots, cells=j.geo.N, distances=d, charge_in=float(np.abs(r["qin"] - o["qin"]).max()), same_failed_rows=same, seconds_processor=float(o["seconds"]), seconds_card=r["seconds"], passed=bool(same and max(d["Zr"], d["Zl"]) < 1e-6))
            print("%-14s %d rows of %d slots on %d cells: processor %.0f s, card %.2f s; same failed rows %s (%d); largest distances %s; charge in %.1e: %s" % (
                c, j.B, j.nslots, j.geo.N, o["seconds"], r["seconds"], same, r["dead"].sum(), ", ".join("%s %.1e" % x for x in d.items()), out["cases"][c]["charge_in"], "passed" if out["cases"][c]["passed"] else "FAILED"), flush=True)
        out["passed"] = all(v["passed"] for v in out["cases"].values()); out["time"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(g, "w"), indent=1)
        print("test 6, second sitting:", "passed" if out["passed"] else "FAILED")
