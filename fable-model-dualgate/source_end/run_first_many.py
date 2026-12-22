# -*- coding: utf-8 -*-
"""Runs several stored jobs of Part V's first code in one batch, with a chosen source end, and writes one result per stored job, as if each had been run
alone.  Saves time only: the rows of a batch do not act on each other, and every row keeps its own pump depth, inputs, noise level and noise phases (drawn
job by job with the job's own seed, as ha_engine.Sim does for a job of its own).
usage: run_first_many.py <form> <name> <job> <job> ...       job = a name in ../ha/jobs or ../ha/r11_jobs, but not reg (it has no noise level); env HA_DEVICE = cuda | cpu
       <job>@<a>:<b> runs only the rows a to b-1 of a job, with the noise phases they have in the whole job; the part goes to first/<form>/parts, and
       the job's result is put together when all its rows are there
Result: first/<form>/<job>.json (ha_run's format plus the keys source_end and batch).  A job whose result is already there from a run of its own is not
overwritten; the batch's rows are then compared with it and the largest difference is printed.  A checkpoint stands in first/<form>/batch; the same
command resumes it.
The noise sum over the 64 tones is taken as a matrix product (sin(a+b) = sin a cos b + cos a sin b); it gives the same numbers to rounding.
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are and the rows
of the new batch are only compared with them."""
import json
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 4:
    sys.exit(__doc__)
form, name, names = sys.argv[1], sys.argv[2], sys.argv[3:]
timing = int(os.environ.get("SE_TIME", "0"))
HA = os.path.join(os.path.dirname(HERE), "ha")
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "first", form)
BD = os.path.join(OUT, "batch"); os.makedirs(BD, exist_ok=True)


def stored(n):
    for d in ("jobs", "r11_jobs"):
        p = os.path.join(HA, d, n + ".json")
        if os.path.exists(p):
            return json.load(open(p))
    raise SystemExit("no such job: " + n)


part = [tuple(int(x) for x in n.split("@")[1].split(":")) if "@" in n else None for n in names]
names = [n.split("@")[0] for n in names]
jobs = [stored(n) for n in names]
whole = [len(j["rows"]) for j in jobs]
for j, c in zip(jobs, part):
    if c:
        j["rows"] = j["rows"][c[0]:c[1]]; assert len(j["rows"]) == c[1] - c[0]
common = {k: v for k, v in jobs[0].items() if k not in ("rows", "noise_rng")}
for n, j in zip(names, jobs):
    assert {k: v for k, v in j.items() if k not in ("rows", "noise_rng")} == common, "settings differ: " + n
JD = os.path.join(BD, "jobs"); os.makedirs(JD, exist_ok=True)
batch = dict(common, noise_rng=0, of=[[n, j["noise_rng"], c] for n, j, c in zip(names, jobs, part)], rows=[r for j in jobs for r in j["rows"]]); jf = os.path.join(JD, name + ".json")
if any(os.path.exists(os.path.join(BD, name + e)) for e in (".json", ".ckpt")) and (not os.path.exists(jf) or json.load(open(jf)) != json.loads(json.dumps(batch))):
    sys.exit("the batch %s is there already, with other jobs or without its list of jobs (jobs/%s.json): take another name" % (name, name))
json.dump(batch, open(jf, "w"))
os.environ["HA_JOBS"] = JD
os.environ["HA_OUT"] = BD
sys.path.insert(0, HERE); sys.path.insert(0, HA)
sys.argv = ["ha_run.py", name]
import torch
import ha_run
import forms
E = ha_run.E
forms.first(E, form)
init_as_used, tables_as_used = E.Sim.__init__, E.Sim._tables


def init(self, *a, **kw):
    init_as_used(self, *a, **kw)
    ph = np.concatenate([np.random.default_rng(j["noise_rng"]).uniform(0, 2 * np.pi, size=(w, self.C, 64))[slice(*(c or (0, w)))] for j, w, c in zip(jobs, whole, part)])
    assert ph.shape == self.nph.shape
    self.nph = ph
    self.ph_c, self.ph_s = np.cos(ph).reshape(-1, 64).T, np.sin(ph).reshape(-1, 64).T


def tables(self, n0, nt):
    A = self.noiseA
    self.noiseA = np.zeros_like(A)
    try:
        Es, x = tables_as_used(self, n0, nt)
    finally:
        self.noiseA = A
    if np.any(A > 0):
        arg = 2 * np.pi * self.nf[None, :] * ((n0 + np.arange(nt)) * self.dt)[:, None]
        s = (np.sin(arg) @ self.ph_c + np.cos(arg) @ self.ph_s).reshape(nt, self.B, self.C) * (A[None, :, None] / 8.0)
        x = x + torch.tensor(s, dtype=E.DT, device=E.DEV)
    return Es, x


E.Sim.__init__, E.Sim._tables = init, tables
if timing:
    import time
    run_as_used = E.Sim.run

    def run(self, nsteps, record=True):
        run_as_used(self, 300, record); t0 = time.time(); run_as_used(self, timing, record)
        ms = 1e3 * (time.time() - t0) / timing
        print("TIMING %s %s: %d rows x %d cells on %s, %.2f ms per step" % (form, name, self.B, self.C, E.DEV, ms)); sys.exit(0)
    E.Sim.run = run
res = os.path.join(BD, name + ".json")
rc = ha_run.run(name, 1e9)
if rc:
    sys.exit(rc)
d = json.load(open(res))
first = 0
for n, j, w, c in zip(names, jobs, whole, part):
    runs = d["runs"][first:first + len(j["rows"])]; first += len(j["rows"])
    for r, jr in zip(runs, j["rows"]):
        assert r["name"] == jr["name"] and r["p"] == jr["p"] and r["noiseA"] == jr["noiseA"]
    if c:
        PD = os.path.join(OUT, "parts"); os.makedirs(PD, exist_ok=True)
        fp = os.path.join(PD, "%s@%d-%d.json" % (n, c[0], c[1]))
        json.dump(dict(rows=list(c), runs=runs), open(fp + ".tmp", "w")); os.replace(fp + ".tmp", fp); print("saved", fp, len(runs), "rows")
        have = {}
        for f in os.listdir(PD):
            if f.startswith(n + "@") and f.endswith(".json"):
                q = json.load(open(os.path.join(PD, f)))
                have.update({q["rows"][0] + i: r for i, r in enumerate(q["runs"])})
        if len(have) < w:
            print(n, "%d of %d rows are there" % (len(have), w)); continue
        runs = [have[i] for i in range(w)]
    fn = os.path.join(OUT, n + ".json")
    if os.path.exists(fn):
        b = json.load(open(fn))["runs"]
        z = lambda r: np.array(r["Zre"]) + 1j * np.array(r["Zim"])
        print("%s %s: %d rows of the batch against the run of its own: largest difference of a wave %.1e, of a speed %.1e" % (
            form, n, len(runs), max(np.abs(z(x) - z(y)).max() for x, y in zip(runs, b)), max(np.abs(np.array(x["umax"]) - np.array(y["umax"])).max() for x, y in zip(runs, b))))
        continue
    o = dict({k: v for k, v in d.items() if k != "runs"}, job=n, noise_rng=j["noise_rng"], source_end=form, batch=name, runs=runs)
    json.dump(o, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    print("saved", fn, len(runs), "rows")
print("JOB DONE")
