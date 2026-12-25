# -*- coding: utf-8 -*-
"""Time per step on the graphics processor against the number of rows in a batch: contact_fast.FastEngine (used by the driver) and contact_second.Engine (reference).
Rows as in the driver (switched levels, clock in the slot window, thermal noise, contact 57.2 ohm um), 240 grid cells, short runs.  Stores raw/timing.json.
usage: python timing.py            (through common/with_gpu.py)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C, contact_fast as CF
import drive_rows as DR
NB = 200                                            # blocks of 32 steps per measurement; the first tenth, with the capture of the graph, is not counted
out = dict(what="milliseconds per step; a row of 17 slots has 863,520 steps at m = 1751", device=torch.cuda.get_device_name(0), fast=[], reference=[])
for name, E, sizes in (("fast", CF.FastEngine, (16, 64, 128, 256, 384, 512, 768, 1024, 1536)), ("reference", C.Engine, (16, 128, 512))):
    for n in sizes:
        rows = [C.row(0, 0.140, 0.0, levels=[DR.LEV[b] for b in DR.BITS["AB"[i % 2]]], noise=C.NOISE, seed=i + 1, R=57.2) for i in range(n)]
        t0 = time.time(); eng = E(rows, dev="cuda", m=1751); t1 = time.time(); T = []
        r = eng.run(NB * 32 * eng.dt * (1 - 1e-9), use_graph=True, log=lambda *a: T.append(time.time()))          # the engine calls log every tenth of the run, after waiting for the graphics processor
        ms = 1000 * (T[-1] - T[0]) / ((len(T) - 1) * (NB // 10) * 32); full = ms * 863520 / 1000
        out[name].append(dict(rows=n, ms_per_step=ms, steps=r["nsteps"], seconds_setup=t1 - t0, seconds_17_slots=full, seconds_per_row=full / n, memory_MB=torch.cuda.max_memory_allocated() / 2 ** 20))
        print("%-9s %5d rows: %.3f ms per step over %d steps; 17 slots %.0f s = %.1f min, %.2f s per row; setting up %.1f s; memory %.0f MB" % (name, n, ms, r["nsteps"], full, full / 60, full / n, t1 - t0, out[name][-1]["memory_MB"]), flush=True)
        del eng; torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
json.dump(out, open(os.path.join(HERE, "raw", "timing.json"), "w"), indent=1)
