# -*- coding: utf-8 -*-
"""Steps 3 and 4 of the plan in Part VI's second code with a contact at the source end: tuning rows, choice of the clock, test rows, and the read.

usage (start it on the processor; it starts one job per batch on the graphics processor itself, each through common/with_gpu.py):
    python drive_rows.py plan  <table.json>      what would be run: rows, batches, estimated time
    python drive_rows.py tune  <table.json>      tuning rows of all designs, contacts and clocks
    python drive_rows.py test  <table.json>      reads the tuning rows, chooses the clocks by rule 9, runs the test rows at the chosen clocks
    python drive_rows.py read  <table.json>      reads everything that is stored; writes <out>/read.json and prints the tables
    python drive_rows.py all   <table.json>      tune, test, read
    python drive_rows.py batch <job.json> [cpu]  one batch (the driver calls this)
    python drive_rows.py selftest                the reader against the package's stored reading, the row builder against the package's stored jobs
A batch whose result is stored is not run again, so a run that was stopped goes on where it stood.

table.json (every entry but noise_size can be left out; then the plan's values stand, see common/plan_values.json):
    noise_size      {"B": {"0": 0.00384, "20": A_n(20), "57.2": ..., "100": ..., "150": ...}, "A": {"57.2": 0.00384, "100": 0.00384}}
                    noise size A_n per rule and contact; only contacts named here are run
    clocks          {"N": {"20": [0.140, ...], ...}, "D": {...}}
    designs         {"B": {"N": [0, 20, 57.2, 100, 150], "D": [0, 57.2]}, "A": {"N": [57.2, 100]}}
    tuning_pairs    8
    test_pairs      {"1": 64, "2": 64, "3": 32, "4": 32}         (3 and 4 only without a contact)
    test_at         {"N": {"57.2": 0.200}}                        clock forced for the test rows (then rule 9 is not asked; the result says so)
    rows_per_batch  768
    out             "rows"                                        folder for the results, inside this one

Names of the rows: (design, contact, rule, clock, kind, pair, arm); kind "nf" (no noise) or "x<m>" (m times the noise size); "tune" and "test" rows differ
in their seeds.  Without a contact the rows are those of control/source_rows.py, with their stored seeds.
Read rules: Appendix C of Part VI, with the functions of recount/recount.py, as control/source_rows.py and control/run_control.py use them.
Subagent "second" of the contact test, 23 December 2026 (Claude Opus 5.6)."""
import importlib.util
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
PL = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
WITH_GPU = os.path.join(HERE, "..", "common", "with_gpu.py")
CONT = PL["contact_ohm_um"]; LEV = [PL["levels"]["bit0"], PL["levels"]["bit1"]]; UCAP = PL["speed_limit_of_the_rule"]; VF = PL["velocity_ceiling"]
_s = importlib.util.spec_from_file_location("recount", os.path.join(PKG, "recount", "recount.py")); R = importlib.util.module_from_spec(_s); _s.loader.exec_module(R)
BITS = dict(A=[int(x) for x in R.A_BITS], B=[int(x) for x in R.B_BITS])
LONG = dict(N="no drift", D="final design (drift 0.5 of the threshold)")
ck = lambda r: "%g" % r
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------- what to run
def table(fn):
    t = load(fn); d = PL["designs"]
    t.setdefault("designs", dict(B=dict(N=PL["contact_noise_rows_no_drift"], D=PL["contact_noise_rows_drift"]), A=dict(N=[57.2, 100])))
    std = {k: {ck(r): (d[k]["tuning_clocks_at_contact_0"] if r == 0 else d[k]["tuning_clocks"]) for r in CONT} for k in "ND"}
    for k in "ND":
        std[k].update({ck(float(r)): v for r, v in t.get("clocks", {}).get(k, {}).items()})
    t["clocks"] = std; t.setdefault("tuning_pairs", 8); t.setdefault("test_pairs", PL["test_pairs"]["second"]); t.setdefault("rows_per_batch", 768)
    t["noise_size"] = {a: {ck(float(r)): float(v) for r, v in x.items()} for a, x in t["noise_size"].items()}
    t["out"] = os.path.join(HERE, t.get("out", "rows")); t.setdefault("test_at", {})
    if "0" in t["noise_size"].get("B", {}):
        assert t["noise_size"]["B"]["0"] == PL["noise_size_part_vi"]["second"], "without a contact the noise size is Part VI's"
    return t


def cases(t):
    """(design, contact, rule) of the table"""
    return [(k, r, a) for a in "BA" for k in "ND" for r in t["designs"].get(a, {}).get(k, []) if ck(r) in t["noise_size"].get(a, {})]


def stored_seeds():
    """without a contact: the rows of the package as control/source_rows.py takes them.  {(design, clock, 'tune'|'test'): [(m, pair, seed of arm A)]}"""
    g = {x["group"]: x for x in load(PKG, "phase", "r3", "runs", "cfg_A.json")["groups"]}
    c = {x["group"]: x for f in ("tune", "test") for x in load(PKG, "control", "second", f + ".json")["cfg"]["groups"]}
    out = {}
    for key, x, clock in ((("D", 0.060, "tune"), g["G09"], 0.060), (("D", 0.060, "test"), g["D1_test"], 0.060), (("N", 0.140, "tune"), c["C5"], 0.140), (("N", 0.140, "test"), c["T"], 0.140),
                          (("N", 0.120, "tune"), c["C4"], 0.120), (("N", 0.120, "test"), c["T"], None)):
        assert (clock is None or x["A_clk"] == clock) and x["f"] == PL["designs"][key[0]]["bias_of_threshold"] and [x["s0"], x["s1"]] == LEV
        out[key] = [(r["mult"], r["row"], r["seedbase"]) for r in x["rows"] if r["mult"]]
    return out


STORED = {}


def seeds(design, contact, rule, clock, what, m, pairs):
    """[(pair number, seed of arm A)]; the seed of arm B is one higher"""
    if contact == 0:
        if not STORED:
            STORED.update(stored_seeds())
        s = [(p, q) for mm, p, q in STORED[design, clock, what] if mm == m]
        assert len(s) >= pairs, (design, clock, what, m, len(s))
        return s[:pairs]
    d, a, r = "ND".index(design), "BA".index(rule), CONT.index(contact)
    if what == "tune":
        c = PL["designs"][design]["held_clocks"].index(clock); base = 9000000 + 100000 * (2 * d + a) + 10000 * r + 1000 * c
    else:
        base = 10000000 + 100000 * d + 10000 * r + 2000 * m
    return [(p, base + 10 * p) for p in range(1, pairs + 1)]


def tuning_rows(t):
    out, nf = [], set()
    for k, r, a in cases(t):
        An = t["noise_size"][a][ck(r)]
        for c in t["clocks"][k][ck(r)]:
            for arm in "AB":
                if (k, r, c, arm) not in nf:                                    # the noise-free pair is the same for both noise rules
                    nf.add((k, r, c, arm)); out.append(dict(design=k, contact=r, rule="", clock=c, what="tune", kind="nf", mult=0, pair=0, arm=arm, noise=0.0, seed=None))
            for p, s in seeds(k, r, a, c, "tune", 1, t["tuning_pairs"]):
                out += [dict(design=k, contact=r, rule=a, clock=c, what="tune", kind="x1", mult=1, pair=p, arm=arm, noise=An, seed=s + i) for i, arm in enumerate("AB")]
    return out


def test_rows(t, clocks):
    """clocks: {(design, contact): clock}"""
    out = []
    for (k, r), c in clocks.items():
        for m in (PL["test_pairs"]["noise_multiples_at_contact_0"] if r == 0 else PL["test_pairs"]["noise_multiples_with_a_contact"]):
            n = t["test_pairs"].get(str(m), 0)
            for p, s in seeds(k, r, "B", c, "test", m, n) if n else []:
                out += [dict(design=k, contact=r, rule="B", clock=c, what="test", kind="x%d" % m, mult=m, pair=p, arm=arm, noise=m * t["noise_size"]["B"][ck(r)], seed=s + i) for i, arm in enumerate("AB")]
    return out


# ---------------------------------------------------------------- running
def batch(fn, dev="cuda"):
    import torch
    torch.set_num_threads(2)
    import contact_second as C, contact_fast as CF
    job = load(fn); t0 = time.time()
    rows = [C.row(0, r["clock"], PL["designs"][r["design"]]["bias_of_threshold"], levels=[LEV[b] for b in BITS[r["arm"]]], noise=r["noise"] or None, seed=r["seed"], R=r["contact"]) for r in job["rows"]]
    eng = CF.FastEngine(rows, dev=dev, m=job["m"]); C.log("rows", len(rows), "m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res))
    if eng.m < eng.m_need:
        raise SystemExit("time step too long for a row")
    n = 17; t1 = time.time(); res = eng.run(n * C.P.SLOT + 1.0, use_graph=dev == "cuda", log=C.log); t2 = time.time(); Z, um, uf = C.read_rows(eng, res, n)
    out = dict(job=os.path.basename(fn), device=dev, cells=eng.n, m=eng.m, m_need=eng.m_need, dt=eng.dt, nsteps=res["nsteps"], ms_per_step=1000 * (t2 - t1) / res["nsteps"], seconds_setup=t1 - t0, seconds_run=t2 - t1,
               read_ends=C.RT, slot=C.P.SLOT,
               rows=[dict(r, umax=float(um[i]), umax_x0=float(uf[i]), bad=bool(res["bad"][i]), Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]]) for i, r in enumerate(job["rows"])])
    of = fn.replace(".job.json", ".json"); json.dump(out, open(of + ".tmp", "w")); os.replace(of + ".tmp", of)
    C.log("stored %s: %d rows, %.3f ms per step, %.0f s in all, %.2f s per row; blown up: %d" % (os.path.basename(of), len(rows), out["ms_per_step"], time.time() - t0, (time.time() - t0) / len(rows), sum(r["bad"] for r in out["rows"])))


key = lambda r: (r["design"], r["contact"], r["rule"], r["clock"], r["what"], r["kind"], r["pair"], r["arm"], r["seed"], r["noise"])


def results(t):
    """{(design, contact, rule, clock, what, kind, pair, arm): dict(Z [read end][slot], u, u0, dead)}"""
    D = {}
    if os.path.isdir(t["out"]):
        for f in sorted(os.listdir(t["out"])):
            if f.startswith(("tune_", "test_")) and f.endswith(".json") and not f.endswith(".job.json"):
                for r in load(t["out"], f)["rows"]:
                    z = np.array(r["Z"]); D[key(r)[:8]] = dict(Z=(z[..., 0] + 1j * z[..., 1]).T, u=r["umax"], u0=r["umax_x0"], dead=r["bad"], full=key(r))
    return D


def run(t, what, rows, dry=False):
    """the rows that are not stored yet, in batches, each through with_gpu.py"""
    have = {v["full"] for v in results(t).values()}; todo = [r for r in rows if key(r) not in have]
    old = {v["full"][:8]: v["full"] for v in results(t).values()}
    clash = [r for r in todo if key(r)[:8] in old]
    if clash:
        raise SystemExit("%d rows are stored under the same name with another seed or noise size, e.g. %s against %s: use another folder (\"out\")" % (len(clash), key(clash[0]), old[key(clash[0])[:8]]))
    n = max(1, math.ceil(len(todo) / t["rows_per_batch"])); parts = [todo[i * len(todo) // n:(i + 1) * len(todo) // n] for i in range(n)] if todo else []
    say("%s rows: %d, stored already %d, to run %d in %d batches of %s" % (what, len(rows), len(rows) - len(todo), len(todo), len(parts), "/".join(str(len(p)) for p in parts) or "0"))
    if dry:
        return parts
    os.makedirs(t["out"], exist_ok=True)
    for p in parts:
        i = 1
        while os.path.exists(os.path.join(t["out"], "%s_%02d.json" % (what, i))):
            i += 1
        jf = os.path.join(t["out"], "%s_%02d.job.json" % (what, i)); json.dump(dict(m=t.get("m", 1751), rows=p), open(jf, "w")); lf = jf.replace(".job.json", ".log")
        env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2"); t0 = time.time()
        with open(lf, "w", encoding="utf-8") as f:
            rc = subprocess.run([sys.executable, "-B", "-X", "utf8", WITH_GPU, "second_%s_%02d" % (what, i), sys.executable, "-B", "-X", "utf8", os.path.abspath(__file__), "batch", jf], stdout=f, stderr=subprocess.STDOUT, env=env).returncode
        say("  %s_%02d: %d rows, return code %d, %.0f s with the wait for the graphics processor; log %s" % (what, i, len(p), rc, time.time() - t0, lf))
        if rc:
            raise SystemExit("batch failed: " + lf)


# ---------------------------------------------------------------- reading (Appendix C)
def slowest(design):
    """slowest wave against the drift in the two bit states, as the study computed it (phase/code/r3_read.py, slowest): sqrt(K h_s) - J/h_s, smallest along the cell, in velocity units"""
    sys.path.insert(0, os.path.join(PKG, "phase", "code")); import r3_read as RR
    J = PL["designs"][design]["bias_of_threshold"] * 0.119222
    return [RR.slowest("G1", J, s) * RR.VF for s in LEV]


SLOW = {}


def tuning_point(D, k, r, a, c, strict=True):
    """one clock of one design, contact and noise rule: read end, axes, F, speed, admissible or not"""
    g = lambda kind, p, arm, rule: D[k, r, rule, c, "tune", kind, p, arm]
    if (k, r, "", c, "tune", "nf", 0, "A") not in D:
        return None
    nA, nB = g("nf", 0, "A", ""), g("nf", 0, "B", ""); ps = sorted(q[6] for q in D if q[:6] == (k, r, a, c, "tune", "x1") and q[7] == "A")
    if not ps:
        return None
    tune = [(g("x1", p, "A", a), g("x1", p, "B", a)) for p in ps]
    (best, every) = R.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
    if k not in SLOW:
        SLOW[k] = slowest(k)
    um = max(x["u"] for pq in tune for x in pq); dead = any(x["dead"] for pq in tune for x in pq) or nA["dead"] or nB["dead"]
    nfok = min(ax["m_S"], ax["m_C"], ax["m_O"]) > 0; slow = min(SLOW[k]) >= VF
    z = nB["Z"][j][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean()
    return dict(design=k, contact=r, rule=a, clock=c, j=int(j), t_r=R.TR[j], axes=ax, margins=[ax["m_S"], ax["m_C"], ax["m_O"]], F=cnt["F"], wrong=cnt["wrong"], n=cnt["n"], lowest=cnt["lowest"], spread=cnt["spread"],
                min_F=float(mn), umax_tune=um, umax_tune_x0=max(x["u0"] for pq in tune for x in pq), umax_nf=max(nA["u"], nB["u"]), slowest=SLOW[k], noise_free_ok=bool(nfok), dead=bool(dead),
                admissible=bool(nfok and um <= UCAP and slow and not dead), sizes=[abs(b0), abs(b1)], dphase=float(np.degrees(np.angle(b1 / b0))), unequal=float(abs(b1 - b0)), pairs=len(tune))


def pick(res):
    """rule 9: among the admissible clocks the one with the largest min(F_S, F_C); None of them admissible: the largest one anyway, marked"""
    ok = [x for x in res if x["admissible"]]; ch = max(ok or res, key=lambda x: x["min_F"])
    last = max(x["clock"] for x in res)
    return dict(ch, marked="" if ok else "no clock of the list is admissible; best one anyway", end_of_list=bool(ch["clock"] == last and len(res) > 1))


def choices(t, D):
    out = {}
    for k, r, a in cases(t):
        res = [x for x in (tuning_point(D, k, r, a, c) for c in t["clocks"][k][ck(r)]) if x]
        if res:
            out[k, r, a] = (res, pick(res))
    return out


def test_clocks(t, D):
    c = {(k, r): ch["clock"] for (k, r, a), (_, ch) in choices(t, D).items() if a == "B"}
    for k, x in t["test_at"].items():
        for r, v in x.items():
            c[k, float(r) if float(r) % 1 else int(float(r))] = v
    return c


def read_test(t, D, k, r, tp):
    """test rows at the clock of tp with its frozen axes, thresholds and read end"""
    j, ax, c = tp["j"], tp["axes"], tp["clock"]; out = []
    nf = R.ports(D[k, r, "", c, "tune", "nf", 0, "A"]["Z"], D[k, r, "", c, "tune", "nf", 0, "B"]["Z"], j)
    for m in (1, 2, 3, 4):
        ps = sorted(q[6] for q in D if q[:6] == (k, r, "B", c, "test", "x%d" % m) and q[7] == "A")
        if ps:
            q = [[D[k, r, "B", c, "test", "x%d" % m, p, arm] for arm in "AB"] for p in ps]
            n = R.count(ax, nf, [R.ports(x["Z"], y["Z"], j) for x, y in q], names=["p%d" % p for p in ps])
            out.append(dict(noise=m, n=n["n"], wrong=n["wrong"], lowest=n["lowest"], F=n["F"], spread=n["spread"], umax=max(y["u"] for x in q for y in x), umax_x0=max(y["u0"] for x in q for y in x), dead=any(y["dead"] for x in q for y in x), wrong_slots=n["wrong_slots"]))
    return out


def read(t):
    D = results(t); ch = choices(t, D); tc = test_clocks(t, D); rec = dict(table={k: v for k, v in t.items()}, tuning=[], choice=[], test=[])
    sl = lambda v: "/".join(map(str, v)); f2 = lambda v: " / ".join("%.2f" % x for x in v); f4 = lambda v: " / ".join("%.4f" % x for x in v)
    for (k, r, a), (res, c) in ch.items():
        rec["tuning"] += res; rec["choice"].append(c)
        print("\n%s, contact %g ohm um, noise rule %s (size %.5f), tuning rows (%d slots per clock)" % (LONG[k], r, a, t["noise_size"][a][ck(r)], res[0]["n"]))
        print("| clock | read end | F SUM / CARRY / OR | wrong | margins | sizes bit 0, bit 1 | phase between | unequal-bit wave | fluid speed: thermal (at x = 0), noise-free | slowest wave / v_F, bit 0, 1 | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for x in res:
            print("| %.3f | %.3f | %s | %s | %s | %.4f, %.4f | %.1f | %.4f | %.4f (%.4f), %.4f | %.3f, %.3f | %s |" % (x["clock"], x["t_r"], f2(x["F"]), sl(x["wrong"]), f4(x["margins"]), *x["sizes"], x["dphase"], x["unequal"],
                  x["umax_tune"], x["umax_tune_x0"], x["umax_nf"], x["slowest"][0] / VF, x["slowest"][1] / VF, "yes" if x["admissible"] else "no"))
        print("chosen by rule 9: clock %.3f, min(F_S, F_C) %.2f%s%s" % (c["clock"], c["min_F"], "; at the end of the list" if c["end_of_list"] else "", "; " + c["marked"] if c["marked"] else ""))
        if a == "B":
            clock = tc[k, r]; tp = c if clock == c["clock"] else [x for x in res if x["clock"] == clock][0]; tt = read_test(t, D, k, r, tp)
            if tt:
                print("test rows at the clock %.3f%s, axes, thresholds and read end %.3f frozen\n| noise | wrong SUM / CARRY / OR | slots | lowest right level | F | fluid speed (at x = 0) |\n|---|---|---|---|---|---|" % (clock, "" if clock == c["clock"] else " (forced, not chosen)", tp["t_r"]))
                for x in tt:
                    print("| %d x | %s | %d | %s | %s | %.4f (%.4f)%s |" % (x["noise"], sl(x["wrong"]), x["n"], " / ".join("%.3f" % y for y in x["lowest"]), f2(x["F"]), x["umax"], x["umax_x0"], ", a row blew up" if x["dead"] else ""))
                    for w in x["wrong_slots"]:
                        print("      wrong: pair %s, slot %d, input %s, %s, level %+.3f" % (w[0], w[1], tuple(w[2]), w[3], w[4]))
                rec["test"].append(dict(design=k, contact=r, clock=clock, chosen=clock == c["clock"], t_r=tp["t_r"], axes=tp["axes"], rows=tt))
    os.makedirs(t["out"], exist_ok=True); json.dump(rec, open(os.path.join(t["out"], "read.json"), "w"), indent=1, default=float)
    return rec


# ---------------------------------------------------------------- the driver against the package
def selftest():
    """1  the reader on the package's stored rows with the ideal end (control/source_rows/second*.json) against the package's own reading of them (read.json)
       2  the row builder without a contact against the package's stored jobs"""
    d = {}
    name = dict(D_tune=("D", 0.060, "tune"), D_test=("D", 0.060, "test"), C_tune=("N", 0.140, "tune"), C_test=("N", 0.140, "test"), N_tune=("N", 0.120, "tune"), N_test=("N", 0.120, "test"))
    stored = []
    for f in ("second.json", "second_next.json"):
        for r in load(PKG, "control", "source_rows", f)["rows"]:
            k, c, what = name[r["group"]]; z = np.array(r["Z"]); m = r["mult"]; stored.append((k, c, what, m, r["row"], r["arm"], r["seed"], r["noise"], r["bits"]))
            d[k, 0, "B" if m else "", c, what, "x%d" % m if m else "nf", r["row"], r["arm"]] = dict(Z=(z[..., 0] + 1j * z[..., 1]).T, u=r["umax"], u0=math.nan, dead=r["bad"])
    t = dict(noise_size=dict(B={"0": 0.00384}), designs=dict(B=dict(N=[0], D=[0]), A={}), clocks=dict(N={"0": [0.120, 0.140]}, D={"0": [0.060]}), tuning_pairs=8, test_pairs=PL["test_pairs"]["second"], test_at={})
    ref = load(PKG, "control", "source_rows", "read.json")["second"]; worst = 0.0; n = 0
    for des, k, c in (("D", "D", 0.060), ("C", "N", 0.140), ("N", "N", 0.120)):
        x = tuning_point(d, k, 0, "B", c); y = ref[des]["density"]; tt = read_test(t, d, k, 0, x)
        pairs = [(x["t_r"], y["t_r"]), (x["dphase"], y["dphase"]), (x["unequal"], y["unequal"]), (x["umax_nf"], y["umax_nf"]), (x["umax_tune"], y["umax_tune"])] + list(zip(x["sizes"], y["sizes"])) + list(zip(x["margins"], y["margins"])) + list(zip(x["F"], y["F_tune"])) + list(zip(x["wrong"], y["wrong_tune"]))
        for a, b in zip(tt, y["test"]):
            assert a["noise"] == b["noise"] and a["n"] == b["n"]; pairs += list(zip(a["wrong"], b["wrong"])) + list(zip(a["lowest"], b["lowest"])) + list(zip(a["F"], b["F"])) + [(a["umax"], b["umax"])]
        assert len(tt) == len(y["test"]); w = max(abs(a - b) for a, b in pairs); worst = max(worst, w); n += len(pairs)
        print("  %s, clock %.3f: read end %.3f, F %s, fluid speed %.4f, admissible %s; %d numbers, largest difference from the package's reading %.1e" % (LONG[k], c, x["t_r"], " / ".join("%.2f" % v for v in x["F"]), x["umax_tune"], x["admissible"], len(pairs), w))
    print("1  reader against control/source_rows/read.json: %d numbers, largest difference %.1e" % (n, worst))
    print("   rule 9 on these rows chooses the clock %.3f without drift; slowest wave against the drift in the final design %.3f and %.3f times the Fermi velocity (Part VI: 1.184 and 1.262)" % (
        pick([tuning_point(d, "N", 0, "B", c) for c in (0.120, 0.140)])["clock"], *(v / VF for v in slowest("D"))))
    mine = [(r["design"], r["clock"], r["what"], r["mult"], r["pair"], r["arm"], r["seed"], r["noise"], BITS[r["arm"]]) for r in tuning_rows(t) + test_rows(t, {("D", 0): 0.060, ("N", 0): 0.140}) + test_rows(t, {("N", 0): 0.120})]
    f = lambda rows: sorted((a, b, c, d_, e, g, h or 0, round(i, 12), tuple(bb)) for a, b, c, d_, e, g, h, i, bb in rows)
    same = f(mine) == f(stored)
    print("2  row builder without a contact against the package's stored jobs: %d rows, %d stored, %s" % (len(mine), len(stored), "the same" if same else "NOT the same"))
    s = [r["seed"] for r in tuning_rows(dict(table_example())) + test_rows(dict(table_example()), {(k, r): PL["designs"][k]["tuning_clocks"][0] if r else PL["designs"][k]["tuning_clocks_at_contact_0"][0] for k, r in (("N", 0), ("N", 20), ("N", 57.2), ("N", 100), ("N", 150), ("D", 0), ("D", 57.2))}) if r["seed"]]
    print("3  seeds of the whole plan: %d noisy rows, %d different seeds" % (len(s), len(set(s))))
    return worst < 1e-9 and same and len(s) == len(set(s))


def table_example():
    fn = os.path.join(HERE, "table_example.json")
    if not os.path.exists(fn):
        json.dump(dict(note="Example only: Part VI's noise size at every contact. The orchestrator puts A_n(R) of rule B here.", noise_size=dict(B={ck(r): 0.00384 for r in PL["contact_noise_rows_no_drift"]}, A={"57.2": 0.00384, "100": 0.00384}), rows_per_batch=768, out="rows"), open(fn, "w"), indent=1)
    return table(fn)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        ok = selftest(); print("passed" if ok else "FAILED"); sys.exit(0 if ok else 1)
    if len(a) < 2 or a[0] not in ("plan", "tune", "test", "read", "all", "batch"):
        sys.exit(__doc__)
    if a[0] == "batch":
        batch(a[1], "cpu" if "cpu" in a else "cuda"); sys.exit(0)
    T_ = table(a[1])
    if a[0] == "plan":
        rows = tuning_rows(T_); p = run(T_, "tune", rows, dry=True); D_ = results(T_); tc_ = test_clocks(T_, D_)
        miss = {(k, r): T_["clocks"][k][ck(r)][-1] for k, r, a_ in cases(T_) if a_ == "B" and (k, r) not in tc_}; tc_.update(miss)
        p += run(T_, "test", test_rows(T_, tc_), dry=True)
        if miss:
            print("(test rows counted at the last clock of the list where the clock is not chosen yet)")
        fn_ = os.path.join(HERE, "raw", "timing.json")
        if os.path.exists(fn_):
            tm = load(fn_); x_ = [q["rows"] for q in tm["fast"]]; y_ = [q["ms_per_step"] for q in tm["fast"]]
            print("estimated time on the graphics processor, from raw/timing.json: " + ", ".join("%d rows %.0f min" % (len(q), np.interp(len(q), x_, y_) * 863520 / 6e4) for q in p) + "; in all %.1f h" % (sum(np.interp(len(q), x_, y_) for q in p) * 863520 / 3.6e6))
    if a[0] in ("tune", "all"):
        run(T_, "tune", tuning_rows(T_))
    if a[0] in ("test", "all"):
        D_ = results(T_); tc_ = test_clocks(T_, D_); print("clocks of the test rows:", {"%s %g" % k: v for k, v in tc_.items()}); run(T_, "test", test_rows(T_, tc_))
    if a[0] in ("read", "all", "tune", "test"):
        read(T_)
