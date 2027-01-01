# -*- coding: utf-8 -*-
"""Recount of the first code, step 6: stored arm rows run again with the code's own engine (fast8.py, cell8.py, arms8.py: unchanged copies in this
folder, their SHA-256 are those that every row file names).

  sample A   random rows of every set and every kind of row, T0, table and trim included (my own random choice)
  sample B   every arm row behind the wrong reads at noise scale 1 (plain decoding) of the smallest K at which a set has one: the reads that decide where a row fails
  sample C   every arm row behind the other wrong reads at noise scale 1
Rows of different sets, friction times and noise scales are mixed in one batch (they share the length error and the number of slots).

usage: rerun8.py plan             writes rerun_plan.json
       rerun8.py run <i> <n>      worker i of n: every n-th batch; a batch that is stored is left out
       rerun8.py sum              rerun8.json and a printed table"""
import os

for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "1"
import collections
import hashlib
import json
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first", "rows")
DIR = os.path.join(HERE, "rerun")
SETS = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40", "T0-85", "T0-40"]
TAKE = {"tune_nf": 4, "tune_n1": 4, "test_n1": 12, "test_n2": 10, "twin_nf": 6, "table": 6, "trim": 10, "a": 2, "b": 5, "c": 4, "d": 6, "e": 4}


def index():
    """(file, place in the file) of every stored row, with what is needed to choose"""
    out = []
    for s in SETS:
        for f in sorted(os.listdir(os.path.join(ROWS, s))):
            for i, r in enumerate(json.load(open(os.path.join(ROWS, s, f), encoding="utf-8"))["rows"]):
                out.append(dict(file=s + "/" + f, i=i, set=s, what=r["what"], group=r["group"], cell=r["cell"], eps=r["eps"], slots=len(r["g"])))
    return out


def plan():
    I = index()
    rng = np.random.default_rng(8270112)
    by = collections.defaultdict(list)
    for x in I:
        by[x["set"], x["what"]].append(x)
    A = []
    for k in sorted(by):
        L = by[k]
        for j in rng.choice(len(L), min(TAKE[k[1]], len(L)), replace=False):
            A.append(dict(L[int(j)], sample="A"))
    W = json.load(open(os.path.join(HERE, "blind", "recount8_wrong_reads.json"), encoding="utf-8"))["wrong"]
    bad = [w for w in W if w["noise_scale"] == 1 and w["plain"] != w["c"]]
    first = {}
    for w in bad:
        first[w["set"]] = min(first.get(w["set"], 99), w["K"])
    rowsof = lambda L: {(w["set"], "test_n1", c // 16 + 1, c % 16 + 1) for w in L for c in range((w["read"] - 1) * w["K"], w["read"] * w["K"])}
    needB, needC = rowsof([w for w in bad if w["K"] == first[w["set"]]]), rowsof(bad)
    why = collections.Counter((w["set"], w["K"]) for w in bad)
    have = {(x["file"], x["i"]) for x in A}
    key = lambda x: (x["set"], x["what"], x["group"], x["cell"])
    Bs = [dict(x, sample="B") for x in I if key(x) in needB and (x["file"], x["i"]) not in have]
    Cs = [dict(x, sample="C") for x in I if key(x) in needC and key(x) not in needB and (x["file"], x["i"]) not in have]
    batches = []
    for part in (A, Bs, Cs):
        g = collections.defaultdict(list)
        for x in part:
            g[x["eps"], x["slots"]].append(x)
        for k in sorted(g):
            L = [g[k][int(j)] for j in rng.permutation(len(g[k]))]
            for a in range(0, len(L), 32):
                batches.append(L[a:a + 32])
    json.dump(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), sample_A=len(A), sample_B=len(Bs), sample_C=len(Cs), smallest_K_that_fails=first, wrong_reads_behind_B_and_C={"%s K %d" % k: v for k, v in why.items()}, batches=batches),
              open(os.path.join(HERE, "rerun_plan.json"), "w", encoding="utf-8"), indent=0)
    print("sample A %d rows, sample B %d rows more, sample C %d rows more, %d batches" % (len(A), len(Bs), len(Cs), len(batches)))
    print("wrong reads behind samples B and C:", dict(why), "smallest K that fails:", first)
    print("sample A by set:", dict(collections.Counter(x["set"] for x in A)))


def run(i, n):
    import arms8
    import fast8
    P = json.load(open(os.path.join(HERE, "rerun_plan.json"), encoding="utf-8"))["batches"]
    os.makedirs(DIR, exist_ok=True)
    cache = {}
    for b in range(i, len(P), n):
        out = os.path.join(DIR, "batch_%03d.json" % b)
        if os.path.exists(out):
            continue
        R = []
        for x in P[b]:
            if x["file"] not in cache:
                cache[x["file"]] = json.load(open(os.path.join(ROWS, x["file"]), encoding="utf-8"))["rows"]
            R.append(cache[x["file"]][x["i"]])
        job = []
        for r in R:
            kw = {"lv0": r["gate_levels"]["L"], "lv1": r["gate_levels"]["H"]} if r.get("gate_levels") else {}
            job.append(arms8.row(r["kind"], r["levels"], r["g"], "0.85" if r["friction_ps"] == 0.85 else "0.40", eps=r["eps"], noise=r["noise_scale"], seed=r["seed"] or 0, clock=r["clock"], **kw))
        t0 = time.time()
        q = fast8.run(arms8.job(job, eps=R[0]["eps"], nslots=len(R[0]["g"])), start="zero", every=True)
        sec = time.time() - t0
        L = []
        for k, (x, r) in enumerate(zip(P[b], R)):
            y = np.array(r["y_re"]) + 1j * np.array(r["y_im"])
            L.append(dict(x, kind=r["kind"], noise_scale=r["noise_scale"], y=float(np.abs(q["S"][k] - y).max()), speed=float(abs(q["umax"][k] - r["umax"])), density=float(abs(q["hmin"][k] - r["hmin"])),
                          lost_same=bool(q["dead"][k]) == bool(r["lost"])))
        json.dump(dict(batch=b, seconds_of_one_thread=round(sec, 1), time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=L), open(out, "w", encoding="utf-8"), indent=0)
        print("%s batch %d of %d: %d rows in %.0f s, largest difference of an output %.1e" % (time.strftime("%H:%M:%S"), b, len(P), len(L), sec, max(z["y"] for z in L)), flush=True)


def summary():
    P = json.load(open(os.path.join(HERE, "rerun_plan.json"), encoding="utf-8"))
    L, sec, n = [], 0.0, 0
    for b in range(len(P["batches"])):
        f = os.path.join(DIR, "batch_%03d.json" % b)
        if os.path.exists(f):
            d = json.load(open(f, encoding="utf-8"))
            L += d["rows"]
            sec += d["seconds_of_one_thread"]
            n += 1
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("fast8.py", "cell8.py", "arms8.py")}
    out = dict(what="stored arm rows of the first code run again with its own engine", made_by="recount", time=time.strftime("%Y-%m-%d %H:%M:%S"), batches_done=n, batches=len(P["batches"]), rows=len(L),
               engine_sha256=sha, seconds_of_one_thread=round(sec, 1), wrong_reads_behind_samples_B_and_C=P["wrong_reads_behind_B_and_C"], smallest_K_that_fails=P["smallest_K_that_fails"], samples={}, by_set={})
    for s in "ABC":
        q = [x for x in L if x["sample"] == s]
        if q:
            out["samples"][s] = dict(rows=len(q), largest_difference_of_an_output=max(x["y"] for x in q), of_speed=max(x["speed"] for x in q), of_density=max(x["density"] for x in q), lost_flag_differs=sum(not x["lost_same"] for x in q))
    for s in SETS:
        q = [x for x in L if x["set"] == s]
        if q:
            out["by_set"][s] = dict(rows=len(q), kinds_of_row=dict(collections.Counter(x["what"] for x in q)), largest_difference_of_an_output=max(x["y"] for x in q))
    json.dump(out, open(os.path.join(HERE, "rerun8.json"), "w", encoding="utf-8"), indent=1)
    print("%d of %d batches, %d rows, %.0f s of one thread (%.2f s a row)" % (n, len(P["batches"]), len(L), sec, sec / max(len(L), 1)))
    print("samples", json.dumps(out["samples"]))
    for s, v in out["by_set"].items():
        print("  %-9s %4d rows %s: %.1e" % (s, v["rows"], v["kinds_of_row"], v["largest_difference_of_an_output"]))


if __name__ == "__main__":
    {"plan": plan, "run": lambda: run(int(sys.argv[2]), int(sys.argv[3])), "sum": summary}[sys.argv[1]]()
