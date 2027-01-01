# -*- coding: utf-8 -*-
"""Runs stored arm rows again with the engine that made them and compares every stored number.  For the second sitting and for the recount (PLAN8.md, Section 3).  Writes nothing into this folder: prints one JSON line per file.

    again8.py <row file> [...] [cells=1-16]
Rows of the card (engine.device = "card"): PY_VENV, through common\\with_gpu.py; double precision (cell8_gpu.py) or single (cell8_f4.py), as the file says.  They come out again to the last stored digit, in any batch.
Rows of the processor (engine.device = "processor"): PY_SYS (the Python that made them); in tiles of 16 rows as they were run, so ask for cells=1-8, 9-16 or 1-16 (about 15 s per arm row).  R-SG-85_tune1_g01 was run in one tile of 32.
Subagent "second, first sitting, taken over" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import os
import sys
import time

import numpy as np

import arms8 as A

DROP = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by")


def again(path, cells=(1, 16)):
    d = A.load(path); old = [r for r in d["rows"] if cells[0] <= r["cell"] <= cells[1]]; todo = [{k: v for k, v in r.items() if k not in DROP} for r in old]; t = time.time(); run = d["runs"][0]; prec = run["precision"]
    if d["engine"]["device"] == "card":
        import card8 as K
        if prec == "f4":
            import cell8_f4 as F; new, info = K.run_rows(todo, batch=F.run_batch)
        else:
            new, info = K.run_rows(todo)
    else:
        noisy = old[0]["noise_scale"] > 0; lanes = (601 if "noise" not in run or run["noise"].startswith("601") else 72) if noisy else None; new, info = A.run(todo, prec, per=run["rows"], lanes=lanes)
    pk = lambda r: A.unpack(A.pack(r["y"])); y0, y1 = np.array([r["y"] for r in old]), np.array([pk(r) for r in new]); q = np.abs(y1 - y0)
    return dict(file=os.path.basename(path), device=d["engine"]["device"], engine=d["engine"]["engine"], precision=prec, rows=len(old), values=int(np.isfinite(q).sum()), missing_the_same=bool(np.array_equal(np.isnan(y0), np.isnan(y1))), largest_difference_y=float(np.nanmax(q)), largest_difference_speed=float(max(abs(a["umax"] - b["umax"]) for a, b in zip(new, old))),
                largest_difference_density=float(max(abs(a["density_min"] - b["density_min"]) for a, b in zip(new, old))), same_losses=all(a["lost"] == b["lost"] and (not a["lost"] or a["lost_at"] == b["lost_at"]) for a, b in zip(new, old)), seconds=round(time.time() - t, 1), finished=time.strftime("%Y-%m-%d %H:%M:%S"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    c = [x for x in a if x.startswith("cells=")]; c = tuple(int(x) for x in c[0][6:].split("-")) if c else (1, 16)
    for f in a:
        if not f.startswith("cells="):
            print(json.dumps(again(f, c)), flush=True)
