# -*- coding: utf-8 -*-
"""Steps 3, 4 and 4b of the contact test in Part VI's second code: tuning rows, choice of the clock, test rows, rows with less noise, and the read.
The sets are exactly the list "sets_with_noise" of common/plan_values.json (key added_2026_12_23).  Written from this morning's drive_rows.py; new are the contact
that follows the density, the contact 65 ohm um, the noise sizes of the plan's table, step 4b, the watch on the smallest density, and the common result layout.

usage (start it on the processor; it starts one job per batch on the graphics card itself, each through common/with_gpu.py, one after the other):
    python drive2.py check          all checks that need no run
    python drive2.py plan           rows and batches that are still to be run
    python drive2.py tune           step 3: tuning rows of all sets
    python drive2.py choose         reads the tuning rows, chooses the clocks by rule 9, freezes axes, thresholds and read end in rows/choice.json
    python drive2.py test           step 4: test rows at the frozen clocks
    python drive2.py less           step 4b: half and a quarter of the noise, for the sets whose test rows at the plain noise size show a wrong output
    python drive2.py read           reads everything stored, writes result_second.json, prints the tables
    python drive2.py batch <job>    one batch (the driver calls this)
A batch whose result is stored is not run again.  Folder of the rows: rows/ (or the environment variable DRIVE2_ROWS, for trials with made-up rows).

Rows: (set, clock, what, scale, pair, arm).  what: tune | test | less.  scale: 0 without noise, 1 the set's noise size, 2, 3, 4 times it, 0.5 and 0.25 of it.
Read rules: Appendix C of Part VI, rules 1 to 9, with the functions of the package's recount/recount.py (ports, axes, count, choose).
Subagent "second2" of the contact test, 23 December 2026 (Claude Opus 5.6)."""
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CONTACT = os.path.dirname(HERE)
PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
WITH_GPU = os.path.join(CONTACT, "common", "with_gpu.py")
PL = json.load(open(os.path.join(CONTACT, "common", "plan_values.json"), encoding="utf-8")); ADD = PL["added_2026_12_23"]
OUT = os.environ.get("DRIVE2_ROWS") or os.path.join(HERE, "rows")
LEV = [PL["levels"]["bit0"], PL["levels"]["bit1"]]; UCAP = PL["speed_limit_of_the_rule"]; VF = PL["velocity_ceiling"]; JTH = 0.119222; PER = 600                    # rows per batch at most: with 567 rows the first batch held the card for about 13 minutes
_s = importlib.util.spec_from_file_location("recount", os.path.join(PKG, "recount", "recount.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
BITS = dict(A=[int(x) for x in R.A_BITS], B=[int(x) for x in R.B_BITS])
OUTPUTS = ("SUM", "CARRY", "OR")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
three = lambda v: dict(zip(OUTPUTS, v))


# ================================================================ the sets and their rows
def make_sets():
    out = {}
    for s in ADD["sets_with_noise"]:
        d, r, a, rule = s["design"], s["R"], s["law"], s["rule"]; z = ADD["noise_sizes_rule_B"]["%g" % r + (" law %g" % a if a else "")]
        name = "%s_%g" % (d, r) + ("_law%g" % a if a else "") + ("_ruleA" if rule == "A" else "")
        rb = [r * (1 + x) ** (-a) for x in LEV]
        assert name not in out and rule in "AB" and (r == 0 or max(abs(rb[0] - z["R_bit0"]), abs(rb[1] - z["R_bit1"])) < 0.006), name
        out[name] = dict(name=name, design=d, R=r, law=a, rule=rule, R_bit=rb, A_n=ADD["noise_size_rule_A"]["second"] if rule == "A" else z["second"], clocks=list(s["clocks"]),
                         multiples=[] if s.get("tuning_rows_only") else list(s.get("test_multiples", [1, 2])), J=PL["designs"][d]["bias_of_threshold"] * JTH)
    assert abs(out["D_57.2"]["J"] - PL["designs"]["D"]["J_second"]) < 1e-12
    return out


SETS = make_sets()
N_TUNE = ADD["tuning_pairs"]["thermal"]
N_TEST = {1: ADD["test_pairs_both_codes"]["1"], 2: ADD["test_pairs_both_codes"]["2"], 3: ADD["test_pairs_both_codes"]["3_at_contact_0"], 4: ADD["test_pairs_both_codes"]["4_at_contact_0"]}
LESS = {float(k): w for k, w in ADD["step_4b"]["index_w"].items()}; N_LESS = ADD["step_4b"]["pairs"]
_ST = {}


def stored_pairs(design, clock, what):
    """without a contact: [(noise multiple, pair, seed of arm A)] of the package's rows, as control/source_rows.py takes them"""
    if not _ST:
        g = {x["group"]: x for x in load(PKG, "phase", "r3", "runs", "cfg_A.json")["groups"]}
        c = {x["group"]: x for f in ("tune", "test") for x in load(PKG, "control", "second", f + ".json")["cfg"]["groups"]}
        for key, x, clk in ((("D", 0.060, "tune"), g["G09"], 0.060), (("D", 0.060, "test"), g["D1_test"], 0.060), (("N", 0.140, "tune"), c["C5"], 0.140), (("N", 0.140, "test"), c["T"], 0.140),
                            (("N", 0.120, "tune"), c["C4"], 0.120), (("N", 0.120, "test"), c["T"], None)):       # the test rows of the clock 0.120 are those of 0.140 with the other clock (source_rows.py)
            assert (clk is None or x["A_clk"] == clk) and x["f"] == PL["designs"][key[0]]["bias_of_threshold"] and [x["s0"], x["s1"]] == LEV
            _ST[key] = [(r["mult"], r["row"], r["seedbase"]) for r in x["rows"] if r["mult"]]
    return _ST[design, clock, what]


def seeds(st, clock, what, scale, pairs):
    """[(pair, seed of arm A)]; the seed of arm B is one higher.  Formulas: plan_values.json, seeds and seeds_added"""
    d, a = "ND".index(st["design"]), "BA".index(st["rule"]); r = ADD["contact_index"]["%g" % st["R"]]; e = ADD["law_index_e"]["%g" % st["law"]]
    if st["R"] == 0 and what != "less":
        s = [(p, q) for m, p, q in stored_pairs(st["design"], clock, what) if m == scale]; assert len(s) >= pairs, (st["name"], clock, what, scale, len(s))
        return s[:pairs]
    if what == "tune":
        assert scale == 1
        base = 9000000 + 100000 * (2 * d + a) + 10000 * r + 1000 * PL["designs"][st["design"]]["held_clocks"].index(clock)
    else:
        assert a == 0
        base = 10000000 + 100000 * d + 10000 * r + 2000 * (scale if what == "test" else 1) + (6000000 * LESS[scale] if what == "less" else 0)
    return [(p, base + 40000000 * e + 10 * p) for p in range(1, pairs + 1)]


def one(st, clock, what, scale, pair, arm, seed):
    return dict(set=st["name"], design=st["design"], R=st["R"], law=st["law"], rule=st["rule"], J=st["J"], clock=clock, what=what, scale=scale, pair=pair, arm=arm, noise=scale * st["A_n"], seed=seed)


def pairs_of(st, clock, what, scale, n):
    return [one(st, clock, what, scale, p, arm, s + i) for p, s in seeds(st, clock, what, scale, n) for i, arm in enumerate("AB")]


def tuning_rows(st):
    return [x for c in st["clocks"] for x in [one(st, c, "tune", 0, 0, arm, None) for arm in "AB"] + pairs_of(st, c, "tune", 1, N_TUNE)]


def test_rows(st, clock):
    return [x for m in st["multiples"] for x in pairs_of(st, clock, "test", m, N_TEST[m])]


def less_rows(st, clock):
    return [x for w in sorted(LESS, reverse=True) for x in pairs_of(st, clock, "less", w, N_LESS)]


key = lambda r: (r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"])
full = lambda r: key(r) + (r["seed"], r["noise"])


# ================================================================ seeds
def package_seeds():
    """every number stored under a key with "seed" in it in any .json file of the package; a seedbase stands for two rows (arm A, arm B)"""
    S = set()

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if "seed" in k.lower():
                    q = [int(y) for y in (v if isinstance(v, list) else [v]) if isinstance(y, (int, float)) and not isinstance(y, bool)]
                    S.update(q); S.update(y + 1 for y in q if "base" in k.lower())
                walk(v)
        elif isinstance(x, list):
            for y in x:
                if isinstance(y, (dict, list)):
                    walk(y)
    n = 0
    for dp, _, fs in os.walk(PKG):
        for f in fs:
            if f.endswith(".json"):
                walk(load(dp, f)); n += 1
    return S, n


_PS = []


def check_seeds(rows, text):
    """all seeds of the given noisy rows differ; none of a row with a contact (or of step 4b) is in the package; rows without a contact have the package's own seeds"""
    if not _PS:
        _PS.append(package_seeds())
    S, nf = _PS[0]; s = [r["seed"] for r in rows if r["scale"]]; rep = [r for r in rows if r["scale"] and r["R"] == 0 and r["what"] != "less"]; new = [r for r in rows if r["scale"] and not (r["R"] == 0 and r["what"] != "less")]
    same = len(s) - len(set(s)); hit = [r for r in new if r["seed"] in S]; miss = [r for r in rep if r["seed"] not in S]; none = [r for r in rows if bool(r["scale"]) != (r["seed"] is not None)]
    ok = not (same or hit or miss or none)
    say("seeds, %s: %d noisy rows, %d different seeds; %d rows with new seeds, %d of these seeds are in the package (%d seeds in %d files); %d rows repeat rows of the package, %d of them without a stored seed: %s"
        % (text, len(s), len(set(s)), len(new), len(hit), len(S), nf, len(rep), len(miss), "good" if ok else "NOT GOOD"))
    if not ok:
        raise SystemExit("seeds are not good, nothing is run")


# ================================================================ running
def batch(fn, dev="cuda"):
    import torch
    torch.set_num_threads(2)
    import engine2 as E
    C = E.C; job = load(fn); t0 = time.time(); n = 17
    rows = []
    for r in job["rows"]:
        q = C.row(0, r["clock"], PL["designs"][r["design"]]["bias_of_threshold"], levels=[LEV[b] for b in BITS[r["arm"]]], noise=r["noise"] or None, seed=r["seed"], R=r["R"], Rlaw=float(r["law"]))
        assert q["J"] == r["J"] and len(q["l1"]) == n
        rows.append(q)
    eng = E.Fast2(rows, dev=dev, m=job["m"]); C.log("rows", len(rows), "m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res))
    if eng.m < eng.m_need:
        raise SystemExit("time step too long for a row")
    t1 = time.time(); res = eng.run(job.get("slots", n) * C.P.SLOT + 1.0, use_graph=dev == "cuda", log=C.log); t2 = time.time()
    x = E.read(eng, res, job.get("slots", n))
    out = dict(job=os.path.basename(fn), device=dev, engine="engine2.Fast2 (contact_fast.py)", cells=eng.n, m=eng.m, m_need=eng.m_need, dt=eng.dt, nsteps=res["nsteps"], ms_per_step=1000 * (t2 - t1) / res["nsteps"],
               seconds_setup=t1 - t0, seconds_run=t2 - t1, finished=time.strftime("%Y-%m-%d %H:%M:%S"), read_ends=C.RT, slot=C.P.SLOT, layout="rows[i].Z[slot 0..16][read end 0..4] = [re, im]", rows=[dict(r, **y) for r, y in zip(job["rows"], x)])
    of = fn.replace(".job.json", ".json"); json.dump(out, open(of + ".tmp", "w")); os.replace(of + ".tmp", of)
    C.log("stored %s: %d rows, %.3f ms per step, %.0f s in all, %.2f s per row; failed: %d" % (os.path.basename(of), len(rows), out["ms_per_step"], time.time() - t0, (time.time() - t0) / len(rows), sum(r["failed"] for r in out["rows"])))


def files():
    return [f for f in sorted(os.listdir(OUT)) if f.startswith(("tune_", "test_", "less_")) and f.endswith(".json") and not f.endswith(".job.json")] if os.path.isdir(OUT) else []


def stored():
    """{(set, clock, what, scale, pair, arm): dict(Z [read end][slot], u, u0, low, failed, full, file)}"""
    D = {}
    for f in files():
        for r in load(OUT, f)["rows"]:
            z = np.array(r["Z"], float); assert key(r) not in D, (f, key(r))
            D[key(r)] = dict(Z=(z[..., 0] + 1j * z[..., 1]).T, u=r["umax"], u0=r["umax_x0"], low=r["density_min"], failed=r["failed"], full=full(r), R=r["R"], what=r["what"], scale=r["scale"], seed=r["seed"], file=f)
    return D


def run(what, rows, dry=False):
    D = stored(); have = {v["full"] for v in D.values()}; todo = [r for r in rows if full(r) not in have]
    clash = [r for r in todo if key(r) in D]
    if clash:
        raise SystemExit("%d rows are stored under the same name with another seed or noise size, e.g. %s" % (len(clash), full(clash[0])))
    n = math.ceil(len(todo) / PER); parts = [todo[i * len(todo) // n:(i + 1) * len(todo) // n] for i in range(n)]
    say("%s: %d rows, stored already %d, to run %d in %d batches of %s" % (what, len(rows), len(rows) - len(todo), len(todo), n, "/".join(str(len(p)) for p in parts) or "0"))
    if dry:
        return parts
    os.makedirs(OUT, exist_ok=True)
    for p in parts:
        D = stored(); check_seeds([dict(scale=v["scale"], seed=v["seed"], R=v["R"], what=v["what"]) for v in D.values()] + p, "all stored rows and this job")
        i = 1
        while os.path.exists(os.path.join(OUT, "%s_%02d.json" % (what, i))):
            i += 1
        jf = os.path.join(OUT, "%s_%02d.job.json" % (what, i)); json.dump(dict(m=1751, rows=p), open(jf, "w")); lf = jf.replace(".job.json", ".log")
        env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2"); t0 = time.time()
        with open(lf, "w", encoding="utf-8") as f:
            rc = subprocess.run([sys.executable, "-B", "-X", "utf8", WITH_GPU, "second2_%s_%02d" % (what, i), sys.executable, "-B", "-X", "utf8", os.path.abspath(__file__), "batch", jf], stdout=f, stderr=subprocess.STDOUT, env=env).returncode
        say("  %s_%02d: %d rows, return code %d, %.0f s with the wait for the card; log %s" % (what, i, len(p), rc, time.time() - t0, lf))
        if rc:
            raise SystemExit("batch failed: " + lf)


# ================================================================ reading (Appendix C, rules 1 to 9)
def slowest(design):
    """slowest wave against the drift in the two bit states as the study computed it (phase/code/r3_read.py, slowest): smallest sqrt(K h_s) - J/h_s along the cell, model units"""
    if design not in SLOW:
        sys.path.insert(0, os.path.join(PKG, "phase", "code")); import r3_read as RR
        SLOW[design] = [RR.slowest("G1", PL["designs"][design]["bias_of_threshold"] * JTH, s) * RR.VF for s in LEV]
    return SLOW[design]


SLOW = {}
rowname = lambda k: "%s, clock %.3f, %s, noise x %g, pair %d, arm %s" % k


def wrong_without_noise(ax, nf):
    """rule 6: wrong outputs of the noise-free pair with its own axes; a margin of zero or less counts as at least one"""
    v = R.proj(ax, *nf); dec = (np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]); w = [int((d != t).sum()) for d, t in zip(dec, (R.MNE, R.M11, R.MANY))]
    return [max(x, int(not m > 0)) for x, m in zip(w, (ax["m_S"], ax["m_C"], ax["m_O"]))]


def point(D, st, c):
    """one clock of a set: read end, axes, F, speeds, admissible or not.  None if its rows are not all stored"""
    n = st["name"]; ks = [(n, c, "tune", 0, 0, a) for a in "AB"] + [(n, c, "tune", 1, p, a) for p, _ in seeds(st, c, "tune", 1, N_TUNE) for a in "AB"]
    if any(k not in D for k in ks):
        return None
    failed = [rowname(k) for k in ks if D[k]["failed"]]; nA, nB = D[ks[0]], D[ks[1]]; pq = [(D[ks[i]], D[ks[i + 1]]) for i in range(2, len(ks), 2)]; good = [x for x in pq if not (x[0]["failed"] or x[1]["failed"])]
    x = dict(set=n, clock=c, rows_failed=len(failed), failed=failed, slowest_wave=min(slowest(st["design"])), slowest_both=slowest(st["design"]), read_end=None, axes=None, margin=None, F=None, spread=None, lowest=None, wrong=None, n=0,
             size0=None, size1=None, angle=None, unequal=None, wrong_nf=None, min_F=None, speed=None, speed_x0=None, low=None, speed_nf=None if nA["failed"] or nB["failed"] else max(nA["u"], nB["u"]))
    if good:
        x.update(speed=max(y["u"] for q in good for y in q), speed_x0=max(y["u0"] for q in good for y in q), low=min(y["low"] for q in good for y in q))
    if good and not (nA["failed"] or nB["failed"]):
        (best, every) = R.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in good]); mn, j, ax, cnt = best
        z = nB["Z"][j][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean()                                       # as control/source_rows.py: arm B, means over the counted slots without noise
        x.update(j=int(j), read_end=R.TR[j], axes={k: float(v) for k, v in ax.items()}, margin=[float(ax[k]) for k in ("m_S", "m_C", "m_O")], F=[float(v) for v in cnt["F"]], spread=cnt["spread"], lowest=cnt["lowest"], wrong=cnt["wrong"], n=cnt["n"],
                 size0=float(abs(b0)), size1=float(abs(b1)), angle=float(np.degrees(np.angle(b1 / b0))), unequal=float(abs(b1 - b0)), wrong_nf=wrong_without_noise(ax, R.ports(nA["Z"], nB["Z"], j)), min_F=float(mn),
                 every_read_end=[dict(read_end=R.TR[q[1]], min_F=float(q[0])) for q in every])
    why = []
    if failed:
        why.append("rows failed: " + "; ".join(failed))
    if x["wrong_nf"] is not None and max(x["wrong_nf"]) > 0:
        why.append("wrong output without noise")
    if x["speed"] is not None and not x["speed"] <= UCAP:
        why.append("fluid speed %.4f above %.3f" % (x["speed"], UCAP))
    if not x["slowest_wave"] >= VF:
        why.append("slowest wave %.4f below %.3f" % (x["slowest_wave"], VF))
    x.update(admissible=not why and x["min_F"] is not None, why_not="; ".join(why))
    return x


def pick(pts):
    """rule 9: the admissible clock with the largest smaller F of SUM and CARRY; none admissible: the best one anyway (a clock with failed rows only if there is no other)"""
    ok = [p for p in pts if p["admissible"]]; rest = [p for p in pts if p["min_F"] is not None and not p["rows_failed"]] or [p for p in pts if p["min_F"] is not None]
    ch = max(ok or rest, key=lambda p: p["min_F"]); last = len(pts) > 1 and ch["clock"] == max(p["clock"] for p in pts)
    return ch, "none admissible, best one anyway" if not ok else "at the end of the list" if last else "", last


def choice(D):
    """{set: (points, chosen point, note, is it the last clock)} for the sets whose tuning rows are all stored"""
    out = {}
    for n, st in SETS.items():
        pts = [point(D, st, c) for c in st["clocks"]]
        if all(p is not None for p in pts):
            out[n] = (pts,) + pick(pts)
    return out


def frozen():
    fn = os.path.join(OUT, "choice.json")
    if not os.path.exists(fn):
        raise SystemExit("no rows/choice.json yet: run drive2.py choose first")
    return load(fn)["sets"]


def freeze():
    D = stored(); ch = choice(D); fn = os.path.join(OUT, "choice.json")
    if len(ch) != len(SETS):
        raise SystemExit("tuning rows missing for: " + ", ".join(n for n in SETS if n not in ch))
    rec = {n: dict(clock=c["clock"], read_end=c["read_end"], j=c["j"], axes=c["axes"], note=note) for n, (pts, c, note, last) in ch.items()}
    if os.path.exists(fn):
        same = load(fn)["sets"] == json.loads(json.dumps(rec)); say("rows/choice.json is there already and is", "the same" if same else "NOT the same"); assert same; return
    if any(f.startswith(("test_", "less_")) for f in files()):
        raise SystemExit("test rows are stored but no frozen choice")
    json.dump(dict(what="clock, read end, axes (degrees), thresholds and margins of every set, frozen from its tuning rows before any test row was run", written=time.strftime("%Y-%m-%d %H:%M:%S"), sets=rec), open(fn, "w"), indent=1)
    say("rows/choice.json written, SHA-256", hashlib.sha256(open(fn, "rb").read()).hexdigest())


def read_test(D, st, fz, what, scale):
    """rows with noise at the frozen clock, with the frozen axes, thresholds and read end"""
    n, c, j, ax = st["name"], fz["clock"], fz["j"], fz["axes"]; nf = R.ports(D[n, c, "tune", 0, 0, "A"]["Z"], D[n, c, "tune", 0, 0, "B"]["Z"], j)
    want = seeds(st, c, what, scale, N_LESS if what == "less" else N_TEST[scale]); ks = [[(n, c, what, scale, p, a) for a in "AB"] for p, _ in want]
    if any(k not in D for q in ks for k in q):
        return None
    failed = [rowname(k) for q in ks for k in q if D[k]["failed"]]; good = [q for q in ks if not (D[q[0]]["failed"] or D[q[1]]["failed"])]
    y = dict(noise_scale=scale, A_n=scale * st["A_n"], pairs=len(ks), slots=0, wrong=None, lowest_right=None, F=None, speed=None, rows_failed=len(failed), spread=None, speed_x0=None, density_min=None, wrong_slots=[], failed=failed)
    if good:
        q = R.count(ax, nf, [R.ports(D[a]["Z"], D[b]["Z"], j) for a, b in good], names=[a[4] for a, b in good]); fin = lambda v: [float(x) if math.isfinite(x) else None for x in v]; rows = [D[k] for g in good for k in g]
        y.update(slots=q["n"], wrong=three(q["wrong"]), lowest_right=three(fin(q["lowest"])), F=three(fin(q["F"])), spread=three(fin(q["spread"])), speed=max(r["u"] for r in rows), speed_x0=max(r["u0"] for r in rows), density_min=min(r["low"] for r in rows),
                 wrong_slots=[dict(pair=w[0], slot=w[1], input=w[2], output=w[3], level=w[4]) for w in q["wrong_slots"]])
    return y


def tests_of(D, st, fz):
    a = [(m, "test") for m in st["multiples"]] + ([(w, "less") for w in sorted(LESS, reverse=True)] if st["multiples"] else [])
    return [y for y in (read_test(D, st, fz, what, s) for s, what in a) if y]


def needs_less(D, st, fz):
    """step 4b is run where the test rows at the plain noise size show any wrong output (a row that failed counts as such)"""
    y = read_test(D, st, fz, "test", 1) if st["multiples"] else None
    if st["multiples"] and y is None:
        raise SystemExit("test rows missing for " + st["name"])
    return bool(y and (y["rows_failed"] or max(y["wrong"].values()) > 0))


def result():
    D = stored(); ch = choice(D); fz = frozen() if os.path.exists(os.path.join(OUT, "choice.json")) else {}; sets = []
    for n, (pts, c, note, last) in ch.items():
        st = SETS[n]
        if n in fz:
            assert fz[n]["clock"] == c["clock"] and fz[n]["axes"] == json.loads(json.dumps(c["axes"])), n
        tt = tests_of(D, st, fz[n]) if n in fz else []; t1 = [y for y in tt if y["noise_scale"] == 1]
        works = None if not t1 else bool(max(c["wrong_nf"]) == 0 and t1[0]["rows_failed"] == 0 and max(t1[0]["wrong"].values()) == 0)
        sets.append(dict(set=n, design=st["design"], R=st["R"], law=st["law"], R_bit0=st["R_bit"][0], R_bit1=st["R_bit"][1], noise_rule=st["rule"], A_n=st["A_n"], J=st["J"],
                         clocks=[dict(clock=p["clock"], read_end=p["read_end"], size0=p["size0"], size1=p["size1"], angle_deg=p["angle"], wave_unequal=p["unequal"], margin=p["margin"] and three(p["margin"]), F=p["F"] and three(p["F"]),
                                      wrong_tuning=p["wrong"] and three(p["wrong"]), slots_tuning=p["n"], wrong_noise_free=p["wrong_nf"] and three(p["wrong_nf"]), speed_thermal=p["speed"], speed_noise_free=p["speed_nf"], slowest_wave=p["slowest_wave"],
                                      rows_failed=p["rows_failed"], admissible=p["admissible"], why_not=p["why_not"], spread=p["spread"] and three(p["spread"]), lowest_right=p["lowest"] and three(p["lowest"]), speed_thermal_x0=p["speed_x0"], density_min=p["low"], failed=p["failed"],
                                      axes=p["axes"]) for p in pts],
                         chosen_clock=c["clock"], chosen_note=note, chosen_is_last_of_list=last, test=tt, works=works))
    return dict(code="second", made_by="driver", written=time.strftime("%Y-%m-%d %H:%M:%S"), row_files=files(), sets=sets)


# ================================================================ tables
LONG = dict(N="N, no drift", D="D, drift 0.5 of the threshold")
f4 = lambda v: "-" if v is None else "%.4f" % v
tr = lambda v, f: "-" if v is None else " / ".join("-" if v[o] is None else f % v[o] for o in OUTPUTS)
nm = lambda s: "%s, %g ohm um%s%s" % (s["design"], s["R"], ", follows the density (exponent %g)" % s["law"] if s["law"] else "", ", rule A" if s["noise_rule"] == "A" else "")


def tables(rec):
    full_wave = {}
    for s in rec["sets"]:
        for c in s["clocks"]:
            if s["R"] == 0 and c["clock"] == dict(N=0.140, D=0.060)[s["design"]]:
                full_wave[s["design"]] = c["wave_unequal"]
    P = []; p = lambda *a: P.append(" ".join(str(x) for x in a))
    p("### All sets\n\n| design, contact | noise size | chosen clock (note) | wave for unequal bits | share of the wave without a contact at the published clock | smaller F of SUM and CARRY | largest fluid speed, tuning rows | wrong SUM / CARRY / OR of 1,024 at the plain noise size | at twice the noise | step 4b: half; a quarter | works |\n|---|---|---|---|---|---|---|---|---|---|---|")
    w = lambda y: "-" if y is None else (tr(y["wrong"], "%d") + ("" if y["slots"] == 1024 else " of %d" % y["slots"]) + (", %d rows failed" % y["rows_failed"] if y["rows_failed"] else ""))
    for s in rec["sets"]:
        c = [x for x in s["clocks"] if x["clock"] == s["chosen_clock"]][0]; t = {y["noise_scale"]: y for y in s["test"]}; fw = full_wave.get(s["design"])
        p("| %s | %.6f | %.3f%s | %s | %s | %s | %s | %s | %s | %s | %s |" % (nm(s), s["A_n"], s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else "", f4(c["wave_unequal"]), "%.1f %%" % (100 * c["wave_unequal"] / fw) if fw and c["wave_unequal"] else "-",
              "%.2f" % min(c["F"]["SUM"], c["F"]["CARRY"]) if c["F"] else "-", f4(c["speed_thermal"]), w(t.get(1)), w(t.get(2)), w(t[0.5]) + "; " + w(t.get(0.25)) if 0.5 in t else "not run", {None: "-", True: "yes", False: "no"}[s["works"]]))
    p("\n### Tuning rows, set by set\n")
    for s in rec["sets"]:
        p("**%s** (noise size %.6f; R of bit 0 %.2f, of bit 1 %.2f ohm um)\n\n| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of %d slots | wrong without noise | fluid speed: thermal (at x = 0), noise-free | smallest density | slowest wave | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|" % (nm(s), s["A_n"], s["R_bit0"], s["R_bit1"], s["clocks"][0]["slots_tuning"]))
        for c in s["clocks"]:
            b = "**" if c["clock"] == s["chosen_clock"] else ""
            p("| %s%.3f%s | %s | %s, %s | %s | %s | %s | %s | %s | %s | %s (%s), %s | %s | %s | %s |" % (b, c["clock"], b, c["read_end"], f4(c["size0"]), f4(c["size1"]), "-" if c["angle_deg"] is None else "%.1f" % c["angle_deg"], f4(c["wave_unequal"]), tr(c["margin"], "%.4f"), tr(c["F"], "%.2f"), tr(c["wrong_tuning"], "%d"), tr(c["wrong_noise_free"], "%d"),
                  f4(c["speed_thermal"]), f4(c["speed_thermal_x0"]), f4(c["speed_noise_free"]), f4(c["density_min"]), f4(c["slowest_wave"]), "yes" if c["admissible"] else "no: " + c["why_not"]))
        p("\nchosen by rule 9: %.3f%s\n" % (s["chosen_clock"], "; " + s["chosen_note"] if s["chosen_note"] else ""))
    p("\n### Test rows, set by set (frozen axes, thresholds, read end)\n\n| design, contact | clock, read end | noise | wrong SUM / CARRY / OR | slots | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | fluid speed (at x = 0) | smallest density | rows failed |\n|---|---|---|---|---|---|---|---|---|---|")
    for s in rec["sets"]:
        c = [x for x in s["clocks"] if x["clock"] == s["chosen_clock"]][0]
        for y in s["test"]:
            p("| %s | %.3f, %.3f | %g x (%.6f) | %s | %d | %s | %s | %s (%s) | %s | %d |" % (nm(s), s["chosen_clock"], c["read_end"], y["noise_scale"], y["A_n"], tr(y["wrong"], "%d"), y["slots"], tr(y["lowest_right"], "%.3f"), tr(y["F"], "%.2f"), f4(y["speed"]), f4(y["speed_x0"]), f4(y["density_min"]), y["rows_failed"]))
    return "\n".join(P)


# ================================================================ checks without a run
def check():
    ok = True

    def tell(text, x):
        nonlocal ok
        ok &= bool(x); print("%s  %s" % ("yes" if x else "NO ", text), flush=True)
    # 1  the reader against the package's own reading of its stored rows with the ideal end (control/source_rows/second*.json, read.json)
    d = {}; name = dict(D_tune=("D_0", 0.060, "tune"), D_test=("D_0", 0.060, "test"), C_tune=("N_0", 0.140, "tune"), C_test=("N_0", 0.140, "test"), N_tune=("N_0", 0.120, "tune"), N_test=("N_0", 0.120, "test")); stored_ = []
    for f in ("second.json", "second_next.json"):
        for r in load(PKG, "control", "source_rows", f)["rows"]:
            k, c, what = name[r["group"]]; z = np.array(r["Z"]); m = r["mult"]; stored_.append((k, c, what, m, r["row"], r["arm"], r["seed"], round(r["noise"], 15), r["J"], [r["s1"] if b else r["s0"] for b in r["bits"]]))
            d[k, c, what, m, r["row"], r["arm"]] = dict(Z=(z[..., 0] + 1j * z[..., 1]).T, u=r["umax"], u0=math.nan, low=1.0, failed=r["bad"])
    ref = load(PKG, "control", "source_rows", "read.json")["second"]; worst = 0.0; n = 0
    for des, k, c in (("D", "D_0", 0.060), ("C", "N_0", 0.140), ("N", "N_0", 0.120)):
        x = point(d, SETS[k], c); y = ref[des]["density"]; tt = [read_test(d, SETS[k], dict(clock=c, j=x["j"], axes=x["axes"]), "test", m) for m in (1, 2, 3, 4)]
        q = [(x["read_end"], y["t_r"]), (x["angle"], y["dphase"]), (x["unequal"], y["unequal"]), (x["speed_nf"], y["umax_nf"]), (x["speed"], y["umax_tune"]), (x["size0"], y["sizes"][0]), (x["size1"], y["sizes"][1])] + list(zip(x["margin"], y["margins"])) + list(zip(x["F"], y["F_tune"])) + list(zip(x["wrong"], y["wrong_tune"]))
        for a, b in zip(tt, y["test"]):
            q += [(a["noise_scale"], b["noise"]), (a["slots"], b["n"]), (a["speed"], b["umax"])] + [(a[u][o], b[v][i]) for u, v in (("wrong", "wrong"), ("lowest_right", "lowest"), ("F", "F")) for i, o in enumerate(OUTPUTS)]
        worst = max(worst, max(abs(a - b) for a, b in q)); n += len(q)
    tell("reader against control/source_rows/read.json: %d numbers, largest difference %.1e" % (n, worst), worst < 1e-9)
    ch, note, last = pick([point(d, SETS["N_0"], c) for c in SETS["N_0"]["clocks"]])
    tell("rule 9 on the package's rows with the density kept chooses the clock %.3f without drift (Part VI, Section 7.9: 0.120)" % ch["clock"], ch["clock"] == 0.120)
    sl = [v / VF for v in slowest("D")]; tell("slowest wave of the final design %.3f and %.3f times the Fermi velocity (Part VI: 1.184 and 1.262)" % tuple(sl), abs(sl[0] - 1.184) < 6e-4 and abs(sl[1] - 1.262) < 6e-4)
    # 2  rows without a contact against the package's stored jobs
    mine = [(r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"], r["seed"], round(r["noise"], 15), r["J"], [LEV[b] for b in BITS[r["arm"]]]) for r in tuning_rows(SETS["N_0"]) + tuning_rows(SETS["D_0"]) + test_rows(SETS["D_0"], 0.060) + test_rows(SETS["N_0"], 0.140) + test_rows(SETS["N_0"], 0.120)]
    so = lambda v: sorted(v, key=lambda r: r[:6]); tell("rows without a contact against the package's stored jobs (seeds, noise sizes, levels, clocks, bias): %d rows, %d stored, the same" % (len(mine), len(stored_)), so(mine) == so(stored_))
    # 3  rows against this morning's row builder, where both have the set
    sys.path.insert(0, os.path.join(CONTACT, "second")); sp = importlib.util.spec_from_file_location("drive_rows_this_morning", os.path.join(CONTACT, "second", "drive_rows.py")); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); sys.path.remove(os.path.join(CONTACT, "second"))
    t = M.table(os.path.join(CONTACT, "second", "table_example.json"))
    t["noise_size"] = dict(B={"%g" % s["R"]: s["A_n"] for s in SETS.values() if s["rule"] == "B" and not s["law"]}, A={"%g" % s["R"]: s["A_n"] for s in SETS.values() if s["rule"] == "A"})
    clk = {("N", 0): 0.120, ("N", 20): 0.200, ("N", 57.2): 0.320, ("N", 100): 0.400, ("N", 150): 0.400, ("D", 0): 0.060, ("D", 57.2): 0.200}
    old = {(r["design"], r["contact"], r["rule"] or "B", r["clock"], r["what"], r["mult"], r["pair"], r["arm"]): (r["seed"], r["noise"]) for r in M.tuning_rows(t) + M.test_rows(t, clk)}
    name_of = {(s["design"], s["R"], s["rule"]): s for s in SETS.values() if not s["law"]}; new = {}
    for (k, r, a), s in name_of.items():
        if (k, r) in clk:
            for x in tuning_rows(s) + (test_rows(s, clk[k, r]) if a == "B" else []):
                if not (a == "A" and x["scale"] == 0):                          # this morning's driver has the noise-free pair once for both rules
                    new[k, r, a, x["clock"], x["what"], x["scale"], x["pair"], x["arm"]] = (x["seed"], x["noise"])
    tell("rows of the sets that this morning's driver knew: %d here, %d there, the same seeds and noise sizes" % (len(new), len(old)), new == old)
    # 4  seeds of the whole plan, every test row at every clock of the list left out on purpose: the seeds of the test rows do not depend on the clock
    every = [x for s in SETS.values() for x in tuning_rows(s) + ((test_rows(s, s["clocks"][0]) + less_rows(s, s["clocks"][0])) if s["multiples"] else [])]
    check_seeds(every, "whole plan with step 4b for every set")
    a = len([x for x in every if x["what"] == "tune"]), len([x for x in every if x["what"] == "test"]), len([x for x in every if x["what"] == "less"]); print("     rows of the whole plan: %d tuning, %d test, %d of step 4b if every set needs it" % a)
    ex = [(s["name"], x) for s in SETS.values() for x in tuning_rows(s)[2:3] + (test_rows(s, s["clocks"][0])[:1] + less_rows(s, s["clocks"][0])[:1] if s["multiples"] else [])]
    print("     first seeds:", "; ".join("%s %s x%g %d" % (n_, x["what"], x["scale"], x["seed"]) for n_, x in ex))
    # 5  seeds by a second way: the formulas written out again
    bad = 0
    for x in every:
        if x["scale"] and (x["R"] != 0 or x["what"] == "less"):
            r = [0, 10, 20, 30, 45, 57.2, 100, 150, 200, 65].index(x["R"]); dd = 1 if x["design"] == "D" else 0; e = {0: 0, 0.5: 1, 0.26: 2}[x["law"]]; cc = (0.06, 0.1, 0.14, 0.2, 0.26, 0.32, 0.4).index(x["clock"])if x["clock"] in (0.06, 0.1, 0.14, 0.2, 0.26, 0.32, 0.4) else -1
            b = 9000000 + 100000 * (2 * dd + (x["rule"] == "A")) + 10000 * r + 1000 * cc if x["what"] == "tune" else 10000000 + 100000 * dd + 10000 * r + 2000 * x["scale"] if x["what"] == "test" else 10000000 + 100000 * dd + 10000 * r + 2000 + {0.5: 6000000, 0.25: 12000000}[x["scale"]]
            bad += x["seed"] != b + 40000000 * e + 10 * x["pair"] + (x["arm"] == "B")
    tell("seeds of all rows with a contact and of step 4b against the formulas written out a second time: %d differ" % bad, bad == 0)
    for s in SETS.values():
        print("     set %-18s R bit 0 %.2f, bit 1 %.2f, noise size %.6f, J %.6f, clocks %s, test multiples %s" % (s["name"], *s["R_bit"], s["A_n"], s["J"], s["clocks"], s["multiples"]))
    print("checks " + ("passed" if ok else "FAILED")); return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "plan", "tune", "choose", "test", "less", "read", "batch"):
        sys.exit(__doc__)
    if a[0] == "batch":
        batch(a[1], "cpu" if "cpu" in a else "cuda")
    elif a[0] == "check":
        sys.exit(0 if check() else 1)
    elif a[0] == "plan":
        run("tune", [x for s in SETS.values() for x in tuning_rows(s)], dry=True)
        if os.path.exists(os.path.join(OUT, "choice.json")):
            fz_ = frozen(); run("test", [x for n_, s in SETS.items() for x in test_rows(s, fz_[n_]["clock"])], dry=True)
    elif a[0] == "tune":
        run("tune", [x for s in SETS.values() for x in tuning_rows(s)])
    elif a[0] == "choose":
        freeze()
    elif a[0] == "test":
        fz_ = frozen(); freeze(); run("test", [x for n_, s in SETS.items() for x in test_rows(s, fz_[n_]["clock"])])
    elif a[0] == "less":
        fz_ = frozen(); D_ = stored(); who = [n_ for n_, s in SETS.items() if needs_less(D_, s, fz_[n_])]; say("step 4b for: " + (", ".join(who) or "no set")); run("less", [x for n_ in who for x in less_rows(SETS[n_], fz_[n_]["clock"])])
    elif a[0] == "read":
        rec_ = result(); txt = tables(rec_); print(txt); base = HERE if OUT == os.path.join(HERE, "rows") else OUT
        fn_ = os.path.join(base, "result_second.json"); json.dump(rec_, open(fn_ + ".tmp", "w"), indent=1); os.replace(fn_ + ".tmp", fn_)
        open(os.path.join(base, "logs" if base == HERE else "", "tables_read.md"), "w", encoding="utf-8").write(txt + "\n"); say("result_second.json written: %d sets, SHA-256 %s" % (len(rec_["sets"]), hashlib.sha256(open(fn_, "rb").read()).hexdigest()))
