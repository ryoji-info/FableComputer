# -*- coding: utf-8 -*-
"""Arm rows of Part VIII on the graphics card, second code: cell8_gpu.Kernel8 (double precision) or cell8_f4.KernelF (single precision).  Everything here runs with PY_VENV through common\\with_gpu.py; the row files have the
layout of ROWS8.md.

    card8.py go <seconds> [f8|f4|auto] <step> ...     steps as in drive8.py and sets8b.py (tune:S-SG-85, test:R-OO-85:1, test:R-SG-85:1:17-64, twin:A8-85 ...): the groups that have no file yet, in the order given, many
                                         groups in one batch; a file per group; no batch is started that would end after <seconds>.  A set is frozen as soon as its tuning rows are complete, before its first test row;
                                         test steps of a set that is not frozen wait.  f8 (default) double precision; f4 single; auto: rows with noise single, rows without noise double
    card8.py plan <step> ...             what is missing and how long it would take in double precision; no card
Module: run_rows(rows) -> rows with their outputs, facts of the batches;  store(path, rows, info, **head) (as arms8.store, with the card's engine in the head)
Subagent "second, first sitting, taken over" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import platform
import sys
import time

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np

import arms8 as A

HERE = A.HERE; say = A.say; PACK = 34; GROUPS = 17                              # rows that run side by side (one per multiprocessor of the NVIDIA graphics processor 12 GB); groups of 32 rows in one batch: 17 x 32 = 16 x 34 rows
SEC = 22.5                                                                      # seconds of one packet of 34 rows of 17 slots with noise, double precision (without noise 15)


def seconds(nrows, slots=A.NSLOT):
    return SEC * math.ceil(nrows / PACK) * slots / 17


def run_batch(rows, tend=None):
    """one batch: rows of one arm length and one number of slots; anything else may differ from row to row"""
    import torch
    torch.set_num_threads(1); torch.set_grad_enabled(False)
    import cell4 as C, cell8 as E, cell8_gpu as K8
    r0 = rows[0]; n = len(r0["g"]); assert len({(r["eps"], len(r["g"])) for r in rows}) == 1; geo = E.geometry(r0["eps"]); t0 = time.time()
    k = K8.Kernel8(geo, [E.model_row(A.levels(r), r["clock"], r["kind"], A.TAU[r["friction_ps"]], None if r["noise_scale"] == 0 else A.W0_UM / r["noise_scale"] ** 2, r["seed"], r["eps"]) for r in rows], [r["g"] for r in rows], n)
    o = k.run((n - 1) * C.SLOT + A.ENDS[-1] + 0.1 if tend is None else tend, lambda s: say(s)); y, um, lo, tl = outputs(o, n); out = finish(rows, y, um, lo, tl, o)
    info = dict(rows=len(rows), cells=geo.n, dx_nm=geo.dx * C.LU, m=k.T.m, m_needed=k.T.m_need, dt=k.dt, nsteps=int(o["nsteps"]), seconds=round(time.time() - t0, 1), seconds_on_card=round(o["seconds"], 1), precision="f8", eps=r0["eps"], extremes_every=1, noise="none" if not k.T.noise else "601 lanes (cell8_gpu.Kernel8)", engine="cell8_gpu.Kernel8"); k.close(); return named(out, info), info


def outputs(o, n):
    """y [row][slot][read end], largest speed, lowest density, time of the loss, as in arms8.run_tile"""
    import cell8 as E
    z = E.strip_reads(o, n, A.ENDS); y = 0.5 * (z[..., 0] - z[..., 1]); tl = E.lost_at(o); ok = o["t"][:, None] < tl[None]; return y, np.where(ok, o["umax"], 0.0).max(0), np.where(ok, o["low"], np.inf).min(0), tl


def finish(rows, y, um, lo, tl, o):
    import cell4 as C
    out = []
    for i, r in enumerate(rows):
        lost = bool(np.isfinite(tl[i])); yy = y[i].copy()
        if lost:                                                                # a slot counts only if its read end lies before the loss
            for s in range(len(r["g"])):
                for j, e in enumerate(A.ENDS):
                    if s * C.SLOT + e >= tl[i]:
                        yy[s, j] = np.nan
        out.append(dict(r, y=yy, umax=float(um[i]), density_min=float(lo[i]), lost=lost, lost_at=float(tl[i]) if lost else None))
    return out


def named(rows, info):
    """every row names its engine and the generator of its noise (amendment A1, item 5)"""
    e = "%s, card, %s precision" % (info["engine"], {"f8": "double", "f4": "single"}[info["precision"]]); return [dict(r, device="card", engine=e, generator=None if r["seed"] is None else "xorshift64*, 601 lanes, first states numpy.random.default_rng(seed)") for r in rows]


def run_rows(rows, per=PACK * 16, batch=None):
    """rows of any length and number of slots, in batches of equal ones"""
    batch = batch or run_batch; out = [None] * len(rows); info = []; key = lambda r: (r["eps"], len(r["g"])); order = sorted(range(len(rows)), key=lambda i: key(rows[i]))
    while order:
        k = key(rows[order[0]]); idx = [i for i in order if key(rows[i]) == k][:per]; s = set(idx); order = [i for i in order if i not in s]; r, f = batch([rows[i] for i in idx]); info.append(f)
        for i, x in zip(idx, r):
            out[i] = x
        say("   batch: %d rows of %d slots, eps %+.2f, %.0f s (%.2f s per arm row), %d lost" % (len(idx), k[1], k[0], f["seconds"], f["seconds"] / len(idx), sum(x["lost"] for x in r)))
    return out, info


def engine(name="cell8_gpu.Kernel8", files=("cell8_gpu.py", "cell4_gpu.py", "cell8.py", "cell4.py")):
    import scipy, torch
    return dict(python=platform.python_version(), executable=sys.executable, numpy=np.__version__, scipy=scipy.__version__, torch=torch.__version__, device="card", card=torch.cuda.get_device_name(0), cuda=torch.version.cuda, engine=name, **{f.replace(".py", "_sha256"): A.sha(os.path.join(HERE, f)) for f in files})


def store(path, rows, info, eng=None, **head):
    """arms8.store with the card's engine; the file is written whole under another name first"""
    os.makedirs(os.path.dirname(path), exist_ok=True); assert not os.path.exists(path), path + " exists"; res = dict(code="second", made_by="driver", finished=time.strftime("%Y-%m-%d %H:%M:%S"), engine=eng or engine(), read_ends=A.ENDS, layout="rows[i].y[slot][read end] = [re, im]; see ROWS8.md", runs=info, **head)
    res["rows"] = [{k: (A.pack(v) if k == "y" else v) for k, v in r.items()} for r in rows]; json.dump(res, open(path + ".tmp", "w"), allow_nan=False); os.replace(path + ".tmp", path); return path


def missing(steps):
    import drive8 as D
    try:
        import sets8b                                                           # adds the sets of the second sitting to drive8
    except Exception as e:
        say("sets8b not loaded:", e)
    out = []
    for s in steps:                                                             # no group twice, if steps overlap
        out += [j for j in D.jobs_of(s) if not os.path.exists(j[0]) and j[0] not in {x[0] for x in out}]
    return out


def run_jobs(J, batch=None, eng=None, per=PACK * 16):
    """all jobs [(path, rows, any, head)] that have no file yet, their rows together in batches of equal arm length and number of slots; every job's file is written at the end"""
    J = [j for j in J if not os.path.exists(j[0])]; rows = [r for j in J for r in j[1]]; say("%d files to make, %d arm rows" % (len(J), len(rows)))
    if not J:
        return
    out, info = run_rows(rows, per=per, batch=batch); e = eng or engine(); t = 0
    for j in J:
        n = len(j[1]); part = out[t:t + n]; t += n; used = {(r["eps"], len(r["g"])) for r in part}; slots = {len(r["g"]) for r in part}; store(j[0], part, [dict(x, rows_of_this_file=sum(r["eps"] == x["eps"] for r in part) / max(1, sum(y["eps"] == x["eps"] for y in info)), note="one batch of the card holds rows of several files; rows, seconds: of the batch") for x in info if x["eps"] in {u[0] for u in used}], e, **j[3])
    say("%d files stored, %d rows lost" % (len(J), sum(r["lost"] for r in out)))


def steps_ready(steps):
    """freezes every set of the steps whose tuning rows are complete, and returns the steps that can be run now: tuning rows and noise-free twins always, test rows only of a frozen set (drive8.jobs_of asks for it again)"""
    import drive8 as D
    try:
        import sets8b                                                           # adds the sets of the second sitting to drive8
    except Exception as e:
        say("sets8b not loaded:", e)
    for n in dict.fromkeys(s.split(":")[1] for s in steps):
        k = D.SETS[n]["tune"]
        if k and D.frozen(n) is None and len(D.files(n, "tune0", k)) == k == len(D.files(n, "tune1", k)):
            D.freeze(n)
    return [s for s in steps if not s.startswith("test") or D.frozen(s.split(":")[1])]


ENGINES = {"f8": (None, None, SEC, GROUPS), "f4": ("cell8_f4", None, 1.7, 2 * GROUPS)}                      # precision -> module, -, seconds of a packet of 34 rows of 17 slots with noise, groups in one batch


def engine_of(prec):
    """(run_batch, facts of the engine for the files, seconds per packet, groups per batch)"""
    if prec == "f8":
        return run_batch, engine(), ENGINES["f8"][2], ENGINES["f8"][3]
    import cell8_f4 as F
    return F.run_batch, F.engine(), ENGINES["f4"][2], ENGINES["f4"][3]


def go(limit, prec, steps):
    """prec: "f8", "f4", or "auto" = rows with noise in single, rows without noise in double precision"""
    t0 = time.time(); done = 0; want = lambda j: prec if prec != "auto" else "f4" if j[1][0]["noise_scale"] else "f8"
    while True:
        J = missing(steps_ready(steps))
        if not J:
            break
        p = want(J[0]); same = [j for j in J if want(j) == p]; batch, e, sec, most = engine_of(p); left = limit - (time.time() - t0); k = min(most, len(same)); need = lambda k: sec * math.ceil(32 * k / PACK) + 8
        while k and need(k) > left:
            k -= 1
        say("%d groups open; next %d in %s precision: %s" % (len(J), k, p, " ".join(os.path.basename(j[0])[:-5] for j in same[:k])))
        if not k:
            say("no time left for a batch: %.0f s of %.0f s used" % (time.time() - t0, limit)); break
        now = same[:k]; rows = [r for j in now for r in j[1]]; out, info = run_rows(rows, per=len(rows), batch=batch); t = 0
        for j in now:
            n = len(j[1]); part = out[t:t + n]; assert [(r["set"], r["part"], r["group"], r["cell"], r["kind"]) for r in part] == [(r["set"], r["part"], r["group"], r["cell"], r["kind"]) for r in j[1]]; t += n; store(j[0], part, [dict(x, rows_of_this_file=n, note="one batch of the card holds several files; rows, seconds: of the batch") for x in info], e, **j[3]); done += 1
        say("stored %d groups (%s to %s), %d rows lost; %d done, %.0f s" % (len(now), os.path.basename(now[0][0]), os.path.basename(now[-1][0]), sum(r["lost"] for r in out), done, time.time() - t0))
    say("end: %d groups stored in %.0f s" % (done, time.time() - t0))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "plan":
        J = missing(a[1:]); print(len(J), "groups,", sum(len(j[1]) for j in J), "arm rows, about %.0f s on the card:" % seconds(sum(len(j[1]) for j in J)), " ".join(os.path.basename(j[0])[:-5] for j in J))
    elif a[0] == "go":
        prec = a[2] if a[2] in ("f8", "f4", "auto") else "f8"; go(float(a[1]), prec, a[3:] if a[2] in ("f8", "f4", "auto") else a[2:])
