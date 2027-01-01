# -*- coding: utf-8 -*-
"""Arm rows of Part VIII, second code: specification, running (cell8.Tile on the processor), row files.  Layout of the files: ROWS8.md.

    r = spec("P", "HHLL...", g, 0.85, scale=1, seed=..., eps=0.0, **labels)      one arm row: kind, level set of every slot (H = Part VII's bit 1, L = bit 0), clock factor of every slot
    rows, info = run(rows, dtype="f4")                                           in this process, one thread; tiles of equal friction time, arm length, precision, number of slots and noise on/off
    store(path, rows, info, **head);  load(path)
    pool(jobs, workers=3)                                                        jobs = [(path, rows, dtype, head)]: worker processes, one thread each; every job's file is written as soon as it is done

Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import os

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import hashlib
import json
import platform
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ENDS = [38.864, 42.864, 46.864]; MAIN = 1; NSLOT = 17      # read ends that are stored; the second one is the read end of every set
TAU = {0.85: 3.4359, 0.40: 1.6169}; CLOCK = {0.85: 0.260, 0.40: 0.375}; W0_UM = 0.686
LEVEL = {"H": dict(Si=1.0, So=0.2), "L": dict(Si=-0.2, So=1.0)}                                             # PLAN8.md, 1.2: inner S gate, both outer S gates
PER = {"f8": 16, "f4": 16}                                                                                  # rows of one tile
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()


def spec(kind, states, g, friction_ps, scale=0, seed=None, eps=0.0, clock=None, inner=None, outer=None, **labels):
    """inner, outer: levels per slot in place of those of the level sets (T0 (e), trims); they are stored with the row"""
    n = len(g); assert kind in ("P", "N") and friction_ps in TAU and (scale == 0) == (seed is None) and len(states) == n and set(states) <= {"H", "L"}
    r = dict(labels, kind=kind, eps=float(eps), states="".join(states), g=[float(x) for x in g], friction_ps=friction_ps, clock=float(CLOCK[friction_ps] if clock is None else clock), noise_scale=scale, seed=None if seed is None else int(seed))
    for name, v in (("inner", inner), ("outer", outer)):
        if v is not None:
            assert len(v) == n; r[name] = [float(x) for x in v]
    return r


def levels(r):
    si = r.get("inner") or [LEVEL[s]["Si"] for s in r["states"]]; so = r.get("outer") or [LEVEL[s]["So"] for s in r["states"]]; return dict(Si=si, SoL=so, SoR=so)


def run_tile(rows, dtype, times=1, m=None, ext=8, tend=None, lanes=None):
    """one tile; returns the rows with their outputs, and the facts of the run.  lanes: 601 = the noise is drawn as in Part VII (cell8.Tile; the digits of its rows come out again), 72 = the same law from fewer numbers (noise8.Tile);
    if not given: 601 in double, 72 in single precision"""
    import torch
    torch.set_num_threads(1); torch.set_grad_enabled(False)
    import cell4 as C, cell8 as E, noise8 as N
    r0 = rows[0]; n = len(r0["g"]); assert len({(r["friction_ps"], r["eps"], r["noise_scale"] > 0, len(r["g"])) for r in rows}) == 1; geo = E.geometry(r0["eps"], times); t0 = time.time(); noisy = r0["noise_scale"] > 0; lanes = lanes or (601 if dtype == "f8" else 72); assert lanes in (601, 72)
    k = (N if noisy and lanes == 72 else E).Tile(geo,[E.model_row(levels(r), r["clock"], r["kind"], TAU[r["friction_ps"]], None if r["noise_scale"] == 0 else W0_UM / r["noise_scale"] ** 2, r["seed"], r["eps"]) for r in rows], [r["g"] for r in rows], n, dtype, m, ext)
    o = k.run((n - 1) * C.SLOT + ENDS[-1] + 0.1 if tend is None else tend); z = E.strip_reads(o, n, ENDS); y = 0.5 * (z[..., 0] - z[..., 1]); tl = E.lost_at(o); ok = o["t"][:, None] < tl[None]; um, lo = np.where(ok, o["umax"], 0.0).max(0), np.where(ok, o["low"], np.inf).min(0); out = []
    for i, r in enumerate(rows):
        lost = bool(np.isfinite(tl[i])); yy = y[i].copy()
        if lost:                                                                # a slot counts only if its read end lies before the loss
            for s in range(n):
                for j, e in enumerate(ENDS):
                    if s * C.SLOT + e >= tl[i]:
                        yy[s, j] = np.nan
        out.append(dict(r, y=yy, umax=float(um[i]), density_min=float(lo[i]), lost=lost, lost_at=float(tl[i]) if lost else None))
    return out, dict(rows=len(rows), cells=geo.n, dx_nm=geo.dx * C.LU, m=k.T.m, m_needed=k.T.m_need, dt=k.dt, nsteps=int(o["nsteps"]), seconds=round(time.time() - t0, 1), precision=dtype, eps=r0["eps"], extremes_every=ext, noise="none" if not noisy else "601 lanes (cell8.Tile)" if lanes == 601 else "72 and 32 numbers (noise8.Tile)")


def run(rows, dtype="f4", per=None, **kw):
    per = per or PER[dtype]; out = [None] * len(rows); info = []; key = lambda r: (r["friction_ps"], r["eps"], r["noise_scale"] > 0, len(r["g"])); order = sorted(range(len(rows)), key=lambda i: key(rows[i]))
    while order:
        k = key(rows[order[0]]); idx = [i for i in order if key(rows[i]) == k][:per]; order = [i for i in order if i not in set(idx)]; r, f = run_tile([rows[i] for i in idx], dtype, **kw); info.append(f)
        for i, x in zip(idx, r):
            out[i] = x
    return out, info


# ---------------------------------------------------------------- row files
def pack(z):
    if np.ndim(z) == 0:
        return [round(float(z.real), 12), round(float(z.imag), 12)] if np.isfinite(z) else [None, None]
    return [pack(x) for x in z]


def unpack(v):
    a = np.array(v, float); return a[..., 0] + 1j * a[..., 1]


def engine():
    import scipy, torch
    return dict(python=platform.python_version(), executable=sys.executable, numpy=np.__version__, scipy=scipy.__version__, torch=torch.__version__, device="processor", engine="cell8.Tile", cell8_sha256=sha(os.path.join(HERE, "cell8.py")), cell4_sha256=sha(os.path.join(HERE, "cell4.py")), noise8_sha256=sha(os.path.join(HERE, "noise8.py")))


def store(path, rows, info, **head):
    os.makedirs(os.path.dirname(path), exist_ok=True); res = dict(code="second", made_by="driver", finished=time.strftime("%Y-%m-%d %H:%M:%S"), engine=engine(), read_ends=ENDS, layout="rows[i].y[slot][read end] = [re, im]; see ROWS8.md", runs=info, **head)
    res["rows"] = [{k: (pack(v) if k == "y" else v) for k, v in r.items()} for r in rows]; json.dump(res, open(path + ".tmp", "w"), allow_nan=False); os.replace(path + ".tmp", path); return path


def load(path):
    d = json.load(open(path, encoding="utf-8")); label = d["engine"]["device"] if d["engine"]["device"] != "card" else "card, " + {"f8": "double", "f4": "single"}[d["runs"][0]["precision"]]
    for r in d["rows"]:
        r["y"] = unpack(r["y"]); r["file"] = os.path.basename(path); r["made_by"] = label
        if "device" not in r:                                                   # which engine made the row: from the head of the file (rows of the card's later files name it themselves)
            r["device"] = d["engine"]["device"]
    return d


# ---------------------------------------------------------------- worker processes
def one_job(job):
    path, rows, dtype, head, kw = job; t = time.time()
    if os.path.exists(path):
        return path, 0.0, 0, "there already"
    out, info = run(rows, dtype, **kw); store(path, out, info, **head); return path, time.time() - t, sum(r["lost"] for r in out), "%d rows, %s" % (len(out), dtype)


def pool(jobs, workers=3):
    """runs the jobs that have no file yet; says when each is done"""
    import multiprocessing as mp
    jobs = [j if len(j) == 5 else tuple(j) + ({},) for j in jobs if not os.path.exists(j[0])]; t0 = time.time(); done = 0; say("%d jobs to run, %d arm rows, %d workers" % (len(jobs), sum(len(j[1]) for j in jobs), workers))
    if not jobs:
        return
    with mp.get_context("spawn").Pool(min(workers, len(jobs)), maxtasksperchild=None) as p:
        for path, s, lost, what in p.imap_unordered(one_job, jobs, chunksize=1):
            done += 1; say("%s: %s, %.0f s, %d lost; %d of %d done after %.0f s" % (os.path.basename(path), what, s, lost, done, len(jobs), time.time() - t0))
