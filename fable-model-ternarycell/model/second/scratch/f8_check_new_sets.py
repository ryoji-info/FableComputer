# -*- coding: utf-8 -*-
"""Whole groups of the full sizes, made by the card's single-precision engine, run once more on the card in double precision with the same random numbers: swapped weights, two bits per slot, one slot per activation, lost rows, unequal
arms, noise scales 1 and 2.  PY_VENV through common\\with_gpu.py.   f8_check_new_sets.py run <file name> ...  -> scratch\\f8_new_sets.json (every file as soon as it is done)
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP); sys.dont_write_bytecode = True
import numpy as np
import arms8 as A, card8 as K
STEP = {0.85: 0.57354, 0.40: 0.39800}; DROP = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by"); OUT = os.path.join(HERE, "f8_new_sets.json")
rec = json.load(open(OUT)) if os.path.exists(OUT) else dict(what="stored by cell8_f4.KernelF (card, single precision), run again by cell8_gpu.Kernel8 (card, double precision), the same random numbers", files=[])
names = [n for n in sys.argv[2:] if n not in {f["file"] for f in rec["files"]}]; D = {n: A.load(os.path.join(TOP, "rows", n + ".json")) for n in names}; old = [r for n in names for r in D[n]["rows"]]; assert all(D[n]["runs"][0]["precision"] == "f4" and D[n]["engine"]["device"] == "card" for n in names); t = time.time()
new, info = K.run_rows([{k: v for k, v in r.items() if k not in DROP} for r in old]); sec = time.time() - t; i = 0
for n in names:
    a, b = old[i:i + 32], new[i:i + 32]; i += 32; s = STEP[a[0]["friction_ps"]]; ya = np.array([r["y"] for r in a]); yb = np.array([A.unpack(A.pack(r["y"])) for r in b]); d = np.abs(yb - ya)[:, 1:] / s
    rec["files"].append(dict(file=n, rows=32, noise_scale=a[0]["noise_scale"], values=int(np.isfinite(d).sum()), missing_the_same=bool(np.array_equal(np.isnan(ya), np.isnan(yb))), largest_steps=float(np.nanmax(d)), rms_steps=float(np.sqrt(np.nanmean(d[:, :, 1] ** 2))), lost=[sum(r["lost"] for r in a), sum(r["lost"] for r in b)], lost_at=[[r["lost_at"] for r in x if r["lost"]] for x in (a, b)], density_min=[min(r["density_min"] for r in x) for x in (a, b)]))
rec["seconds"] = rec.get("seconds", 0) + sec; rec["finished"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(rec, open(OUT, "w"), indent=1); print(json.dumps(rec, indent=0))