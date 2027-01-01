# -*- coding: utf-8 -*-
"""Stored rows of the card (single precision) run once more on the processor in double precision (cell8.Tile, 601 lanes: the same random numbers), and compared: a test of the card's single-precision engine on rows whose levels
change in every slot (S-SG) or whose burst sizes change (A8), over whole rows of 17 slots.  PY_SYS, one thread.      card_rows_on_processor.py <row file> <first cell>-<last cell>      -> scratch\\cross_<file>.json"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP); sys.dont_write_bytecode = True
import arms8 as A
import numpy as np
STEP = {0.85: 0.57354, 0.40: 0.39800}
DROP = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by")
if __name__ == "__main__":
    path, c = sys.argv[1], [int(x) for x in sys.argv[2].split("-")]; d = A.load(path); old = [r for r in d["rows"] if c[0] <= r["cell"] <= c[1]]; t = time.time(); noisy = old[0]["noise_scale"] > 0
    new, info = A.run([{k: v for k, v in r.items() if k not in DROP} for r in old], "f8", per=16, **(dict(lanes=601) if noisy else {})); y0, y1 = np.array([r["y"] for r in old]), np.array([r["y"] for r in new]); s = STEP[old[0]["friction_ps"]]; q = np.abs(y1 - y0)[:, 1:] / s
    rec = dict(file=os.path.basename(path), stored_by=d["engine"]["engine"] + ", card, single precision", run_again_by="cell8.Tile, processor, double precision", rows=len(old), kinds="".join(sorted({r["kind"] for r in old})), noise_scale=old[0]["noise_scale"], values=int(np.isfinite(q).sum()), missing_the_same=bool(np.array_equal(np.isnan(y0), np.isnan(y1))), largest_difference_steps=float(np.nanmax(q)), rms_difference_steps=float(np.sqrt(np.nanmean(q[:, :, 1] ** 2))), level_changes=sum(a != b for r in old for a, b in zip(r["states"], r["states"][1:])), sizes=len({abs(g) for r in old for g in r["g"]}), seconds=round(time.time() - t, 1), engine=A.engine(), finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(rec, open(os.path.join(HERE, "cross_" + os.path.basename(path)), "w"), indent=1); print(json.dumps({k: v for k, v in rec.items() if k != "engine"}))