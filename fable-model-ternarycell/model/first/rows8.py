# -*- coding: utf-8 -*-
"""Arm rows of Part VIII, first code: from a list of row descriptions to stored row files and back.  Written 27 December 2026.
  spec(...)            what one arm row is (a dict; nothing is run)
  run(specs, ...)      runs them with fast8.py in batches of at most 32 rows (rows of one batch share the length error and "with noise or not") and returns the rows with their outputs
  save(f, rows, ...)   one JSON file;   load(f) reads it back;   read_set(folder, what) all rows of a set and kind of row from the files <what>_*.json
  pool(tasks, n)       runs tasks (file, specs, nslots) in n processes of one thread each, and leaves out every file that is there already
Layout of a file: ROWS8.md."""
import hashlib
import json
import os
import platform
import sys
import time

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"                                              # one thread per process; the number of processes is the number of threads

import numpy as np
import scipy

import arms8 as A
import cell8 as M
import fast8

HERE = M.HERE; ROWS = os.path.join(HERE, "rows"); BATCH = int(os.environ.get("FIRST_BATCH", "32")); KEYS = ("set", "what", "group", "cell", "kind", "eps", "friction_ps", "clock", "trit", "zero", "levels", "g", "input", "noise_scale", "seed", "tag")
now = lambda: time.strftime("%Y-%m-%d %H:%M:%S"); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); jload = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
ENGINE = dict(code="first", program="fast8.py + cell8.py + arms8.py", device="processor, one thread", python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, executable=os.path.basename(os.path.dirname(os.path.dirname(sys.executable))) + "\\" + os.path.basename(sys.executable))


def num(a, digits=12):
    a = np.asarray(a, float)
    return [num(x, digits) for x in a] if a.ndim else float("%.*g" % (digits, a)) if np.isfinite(a) else None


def dump(d, f, **kw):
    os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(d, open(f + ".part", "w", encoding="utf-8"), allow_nan=False, **kw); os.replace(f + ".part", f)


def spec(set, what, kind, levels, g, fr, group=None, cell=None, eps=0.0, trit=None, zero=None, input=None, noise=0, seed=0, tag=None, clock=None, lv0=None, lv1=None):
    """levels: "H" or "L" for every slot; g: clock factor of every slot; lv0, lv1: other gate levels for L and H (T0 (e) and the trim)"""
    assert len(levels) == len(g) and kind in "PN" and (seed or not noise)
    d = dict(set=set, what=what, group=group, cell=cell, kind=kind, eps=float(eps), friction_ps=A.FR[fr]["ps"], clock=A.FR[fr]["clock"] if clock is None else float(clock), trit=trit, zero=zero, levels=list(levels), g=[float(x) for x in g], input=input, noise_scale=noise, seed=int(seed) if noise else None, tag=tag, _fr=fr)
    if lv0 or lv1:
        d["gate_levels"] = dict(L=lv0 or A.SETS_LV["L"], H=lv1 or A.SETS_LV["H"])
    return d


def engine_row(s):
    gl = s.get("gate_levels") or {}
    return A.row(s["kind"], s["levels"], s["g"], s["_fr"], eps=s["eps"], noise=s["noise_scale"], seed=s["seed"] or 0, clock=s["clock"], lv0=gl.get("L"), lv1=gl.get("H"))


def run(specs, k=1, every=True, source="numpy", batch=BATCH):
    """the rows with y [read end][slot] (complex), umax, hmin, lost, lost_at; k: cells and steps k times as many (no noise then)"""
    out = [None] * len(specs); todo = {}
    for i, s in enumerate(specs):
        todo.setdefault((s["eps"], bool(s["noise_scale"]), len(s["g"])), []).append(i)
    for (eps, noisy, nslots), idx in todo.items():
        n = max(1, -(-len(idx) // batch))
        for part in np.array_split(np.array(idx), n):
            job = A.job([engine_row(specs[i]) for i in part], eps=eps, nslots=nslots, k=k); r = fast8.run(job, source, every=every); ends = job.reads.reshape(len(M.TR5), nslots)[:3]; reach = 800 * k * job.dt
            for n_, i in enumerate(part):
                t = r["dead_t"][n_]; y = np.array(r["S"][n_])
                if np.isfinite(t):
                    y[ends > t - reach] = np.nan
                out[i] = dict({q: v for q, v in specs[i].items() if not q.startswith("_")}, y=y, umax=float(r["umax"][n_]), hmin=float(r["hmin"][n_]), lost=bool(np.isfinite(t)), lost_at=float(t) if np.isfinite(t) else None, _seconds=r["seconds"] / len(part), _cells=job.cell.N, _dt=job.dt)
    return out


def save(f, rows, k=1, **extra):
    c = A.cell(0.0, k); secs = float(sum(r["_seconds"] for r in rows))
    d = dict(what="arm rows, Part VIII, round 1, first code", engine=dict(ENGINE, sha256={p: sha(os.path.join(HERE, p))[:16] for p in ("fast8.py", "cell8.py", "arms8.py")}, seconds_of_one_thread=round(secs, 2)),
             job=dict(arm="A85S", law="G", kappa=float(A.MOD["kappa"]), noise_sigma_nm=float(A.MOD["noise_sigma_nm"]), read="strip over the last 60 nm (times 1 + eps) of each end, odd part", read_ends=A.READS, slot=M.SLOT, Tset=M.TSET, cells=c.N, dt=rows[0]["_dt"], hold_steps=8 * k, noise_numbers=fast8.GENERATOR, layout="y_re, y_im: [read end 38.864, 42.864, 46.864][slot 0, 1, ...]; y(t) = Im((y_re + i y_im) exp(i w0 t))"), time=now(), **extra)
    d["rows"] = [dict({q: v for q, v in r.items() if not q.startswith("_") and q not in ("y", "umax", "hmin", "lost", "lost_at")}, y_re=num(r["y"].real), y_im=num(r["y"].imag), umax=num(r["umax"]), hmin=num(r["hmin"]), lost=r["lost"], lost_at=num(r["lost_at"]) if r["lost"] else None) for r in rows]
    dump(d, f)
    return secs


def load(f):
    d = jload(f); nan = lambda a: np.array(a, float)
    for r in d["rows"]:
        r["y"] = nan(r.pop("y_re")) + 1j * nan(r.pop("y_im"))
    return d


def files(folder, what):
    p = os.path.join(ROWS, folder)
    return [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.startswith(what + "_") and f.endswith(".json")] if os.path.isdir(p) else []


def read_set(folder, what):
    return [r for f in files(folder, what) for r in load(f)["rows"]]


def task(t):
    f, specs, extra = t
    if os.path.exists(f):
        return "%s is there already" % os.path.basename(f)
    t0 = time.time(); rows = run(specs); s = save(f, rows, **extra)
    return "%s %s\\%s: %d rows, %.1f s of one thread (%.2f s per row), lost %d, largest speed %.4f, lowest density %.4f, wall %.1f s" % (now(), os.path.basename(os.path.dirname(f)), os.path.basename(f), len(rows), s, s / len(rows), sum(r["lost"] for r in rows), max(r["umax"] for r in rows), min(r["hmin"] for r in rows), time.time() - t0)


def pool(tasks, n=3):
    """tasks: list of (file, specs, extra); n processes, or fewer if the environment variable FIRST_PROCS says so"""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    n = min(n, int(os.environ.get("FIRST_PROCS", n))); tasks = [t for t in tasks if not os.path.exists(t[0])]; seeds = [s["seed"] for _, sp, _ in tasks for s in sp if s["noise_scale"]]; assert len(set(seeds)) == len(seeds), "seeds are not all different"
    print("%s: %d tasks, %d arm rows, %d processes" % (now(), len(tasks), sum(len(t[1]) for t in tasks), n), flush=True)
    if not tasks:
        return
    with ProcessPoolExecutor(min(n, len(tasks))) as ex:
        for x in as_completed([ex.submit(task, t) for t in tasks]):
            print(x.result(), flush=True)
