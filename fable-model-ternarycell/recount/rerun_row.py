# -*- coding: utf-8 -*-
"""rerun_row.py -- runs stored arm rows again with the code that made them, on the processor, and sets the outputs beside the stored ones.

    python recount/rerun_row.py first [<row file> [<number of rows>]]          default: model/first/rows/R-SG-85/tune_nf_g01.json, its 32 rows (numpy and scipy; about 30 s)
    python recount/rerun_row.py second [<row file> [cells=1-8]]                default: model/second/rows/R-SG-85_tune0_g01.json, cells 1 to 8 = 16 rows (numpy; about 2 min)

What a row needs (levels, clock factors, seed, noise, friction time, clock, length error) is taken from its file.  A row with noise (tune_n1, test_n1, test_n2; tune1, test1, test2) comes out again too if the processor made it: all rows
of the first code; of the second code those whose file says "processor".  Rows that the graphics card made need it again: model/second/again8.py, through model/common/with_gpu.py.
The second code gives the last stored digit with the Python that made its rows on the processor (numpy 1.26.4), and works with numpy 2.4.6 as well.

Beside this package must stand: for the first code Part VII's package in plain form as a folder named part7; for the second code Part VI's package fable-model-driftgate (or the environment variable DRIFTGATE).
Run it in a working copy with plain .json files (README.md).  Nothing is written.
"""
import json
import os
import sys
import time

import numpy as np

TOP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUTPUT = ("y_re", "y_im", "umax", "hmin", "lost", "lost_at")


def first(path, n):
    sys.path.insert(0, os.path.join(TOP, "model", "first"))
    import rows8                                                       # the lane's own function that runs a list of rows
    d = json.load(open(path, encoding="utf-8"))
    old = d["rows"][:n]
    new = rows8.run([dict({k: v for k, v in r.items() if k not in OUTPUT}, _fr="%.2f" % r["friction_ps"]) for r in old])
    y0, y1 = (np.array([np.array(r["y_re"], float) + 1j * np.array(r["y_im"], float) for r in L]) for L in (old, [dict(y_re=np.real(b["y"]), y_im=np.imag(b["y"])) for b in new]))
    return old, y0, y1


def second(path, cells):
    sys.path.insert(0, os.path.join(TOP, "model", "second"))
    import arms8 as A
    d = json.load(open(path, encoding="utf-8"))
    if d["engine"]["device"] == "card":
        sys.exit("these rows were made on a graphics card: use model/second/again8.py through model/common/with_gpu.py")
    old = [r for r in d["rows"] if cells[0] <= r["cell"] <= cells[1]]
    drop = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by")
    run = d["runs"][0]
    lanes = (601 if "noise" not in run or run["noise"].startswith("601") else 72) if old[0]["noise_scale"] else None
    new, _ = A.run([{k: v for k, v in r.items() if k not in drop} for r in old], run["precision"], per=run["rows"], lanes=lanes)
    c = lambda v: np.array(v, float)[..., 0] + 1j * np.array(v, float)[..., 1]
    return old, np.array([c(r["y"]) for r in old]), np.array([A.unpack(A.pack(r["y"])) for r in new])               # new outputs with the digits that a row file keeps


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("first", "second"):
        sys.exit(__doc__)
    t0 = time.time()
    if a[0] == "first":
        p = a[1] if len(a) > 1 else os.path.join(TOP, "model", "first", "rows", "R-SG-85", "tune_nf_g01.json")
        old, y0, y1 = first(p, int(a[2]) if len(a) > 2 else 32)
    else:
        p = a[1] if len(a) > 1 else os.path.join(TOP, "model", "second", "rows", "R-SG-85_tune0_g01.json")
        lo, hi = a[2].split("=")[1].split("-") if len(a) > 2 else ("1", "8")
        old, y0, y1 = second(p, (int(lo), int(hi)))
    r = old[0]
    print("%s code, %s: %d arm rows, noise scale %s, %.2f ps" % (a[0], os.path.relpath(p, TOP).replace("\\", "/"), len(old), r["noise_scale"], r["friction_ps"]))
    print("%d outputs, largest size %.4f; largest difference between new and stored: %.1e; %.0f s; numpy %s" % (y0.size, np.nanmax(np.abs(y0)), np.nanmax(np.abs(y1 - y0)), time.time() - t0, np.__version__))


if __name__ == "__main__":
    main()
