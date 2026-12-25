# -*- coding: utf-8 -*-
"""Driver for steps 3 and 4 of PLAN.md with the first code: tuning rows, choice of the clock by rule 9, test rows, and the reading by the rules of Appendix C
(functions of recount/recount.py of Part VI's package, as control/source_rows.py uses them).

The rows go through the package's own row program g3_row.py (clock, levels, switching edge, noise, phasors unchanged); only the class of the cell is the one of
contact_first.py, with the resistance of every row under the row key R.  They run on the graphics processor through common/with_gpu.py.

usage (from anywhere; <dir> is a folder for the results, made if missing; <table> a json file, see below):
    rows_first.py tune  <table> <dir>        builds the tuning rows, runs them in batches, prints and stores the tables and the choice (choice.json)
    rows_first.py test  <table> <dir>        builds the test rows at the chosen clocks, runs them, prints and stores the counts (result.json)
    rows_first.py read  <table> <dir>        reads what is there again (numpy only), writes choice.json and result.json
    rows_first.py all   <table> <dir>        tune, then test
    rows_first.py jobs  <table> <dir>        writes the job files of the tuning rows only and says how many rows and batches there are
A batch whose result is there already is not run again if its job is the same; if the job differs the program stops.
The environment variable GPU_STARTER may name gpu_go.py of this folder: it calls with_gpu.py at the moment at which the lock is free.  Its jobs then go ahead of all others that
wait, so do not set it while other subagents wait for the graphics processor.

The table:
    {"A_n": {"0": 0.0038, "20": ..., "57.2": ..., "100": ..., "150": ...}}        size of thermal noise for every contact used (rule B); needed
    "clocks": {"N": {"57.2": [0.14, 0.2]}, ...}                                     optional: other clocks than plan_values.json (they must be in held_clocks: the seeds use the place)
    "sets":   [["N", 57.2, "B"], ["D", 57.2, "B"], ["N", 57.2, "A"]]                optional: design, contact, noise rule; default: all of the plan
    "tuning_pairs": 8, "test_pairs": {"1": 20, "2": 10}, "test_pairs_0": {...}      optional: fewer pairs, for trials only
    "batch": 1024                                                                   optional: largest number of rows of one batch (one batch of 684 rows takes about 5 minutes, of 60 rows about 3)
Noise rule A: Part VI's size 0.0038 at every contact (tuning rows of N at 57.2 and 100 only).  Rule B: the size of the table.
Seeds: plan_values.json.  Without a contact: the stored rows of Part VI's package with their stored seeds, as control/source_rows.py builds them
(D: gridC G09, p1, p2; N: control/first tune C4 and C5, test T with the clock chosen here)."""
import importlib.util
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(HERE, "..", "common")
PACK = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
V = json.load(open(os.path.join(COMMON, "plan_values.json"), encoding="utf-8"))
RS, DES = V["contact_ohm_um"], V["designs"]
S0, S1 = V["levels"]["bit0"], V["levels"]["bit1"]
JD = dict(N=0.0, D=DES["D"]["J_first"]); A0 = V["noise_size_part_vi"]["first"]
UCAP, VF = V["speed_limit_of_the_rule"], V["velocity_ceiling"]
spec = importlib.util.spec_from_file_location("recount", os.path.join(PACK, "recount", "recount.py")); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
A_BITS, B_BITS = [int(x) for x in RC.A_BITS], [int(x) for x in RC.B_BITS]
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
name = lambda d, R, rule, c: "%s_R%g_%s_c%.3f" % (d, R, rule, c)


class Table:
    def __init__(self, f):
        t = self.t = load(f); self.An = {float(k): float(v) for k, v in t["A_n"].items()}
        full = [("N", R, "B") for R in V["contact_noise_rows_no_drift"]] + [("D", R, "B") for R in V["contact_noise_rows_drift"]] + [("N", 57.2, "A"), ("N", 100, "A")]
        self.sets = [(d, float(R), r) for d, R, r in t.get("sets", full)]
        self.nt = t.get("tuning_pairs", 8); tp = V["test_pairs"]["first"]
        self.tp = {int(k): v for k, v in t.get("test_pairs", {"1": tp["1"], "2": tp["2"]}).items()}
        self.tp0 = {int(k): v for k, v in t.get("test_pairs_0", tp).items()}; self.batch = t.get("batch", 1024)
        for d, R, r in self.sets:
            assert R in [float(x) for x in RS] and (r == "A" or R in self.An), (d, R, r)

    def clocks(self, d, R):
        c = self.t.get("clocks", {}).get(d, {}).get("%g" % R)
        c = c or (DES[d]["tuning_clocks_at_contact_0"] if R == 0 else DES[d]["tuning_clocks"])
        assert all(x in DES[d]["held_clocks"] or R == 0 for x in c)
        return c

    def noise(self, R, rule):
        return A0 if rule == "A" or R == 0 and 0.0 not in self.An else self.An[R]


def row(tag, arm, d, R, clk, size, seed):
    return dict(J=JD[d], A=clk, bits=A_BITS if arm == "A" else B_BITS, lv0=[S0, 0.0], lv1=[S1, 0.0], tag=tag, noiseA=size, seed=seed, R=R)


def stored(d, clk):
    """rows without a contact: stored rows of the package (their seeds, bits, levels), as first_rows() and control_rows() of control/source_rows.py"""
    if d == "D":
        g = {r["tag"]: r for r in load(PACK, "gain", "r2", "runs", "grid", "gridC.json")["job"]["rows"]}
        p = [r for f in ("p1", "p2") for r in load(PACK, "gain", "r3", "runs", f, f + ".json")["job"]["rows"]]; tune, test = {}, {}
        for a in "AB":
            tn = [r for t, r in g.items() if t.startswith("G09_%s_" % a) and not t.endswith("nf")]; assert len(tn) == 8
            tune[a, "nf"] = g["G09_%s_nf" % a]; tune.update({(a, "t%d" % k): r for k, r in enumerate(tn)})
            for m in (1, 2, 3, 4):
                q = [r for r in p if r["tag"].startswith("R2D1_%s_n%s" % (a, ("%.4f" % (m * 0.0038)).rstrip("0"))) and abs(r["noiseA"] - m * 0.0038) < 1e-9]
                assert len(q) == {1: 20, 2: 10, 3: 32, 4: 32}[m]; test.update({(a, m, k): r for k, r in enumerate(q)})
        assert clk == 0.060
    else:
        ct = {r["tag"]: r for f in ("tune", "test") for r in load(PACK, "control", "first", f + ".json")["job"]["rows"]}; group = {0.120: "C4", 0.140: "C5"}[clk]
        tune = {(a, "nf"): ct["%s_%s_nf" % (group, a)] for a in "AB"}; tune.update({(a, "t%d" % k): ct["%s_%s_n1_%d" % (group, a, k)] for a in "AB" for k in range(8)})
        test = {(a, m, k): dict(ct["T_%s_n%d_%d" % (a, m, k)], A=clk) for a in "AB" for m, n in ((1, 20), (2, 10), (3, 32), (4, 32)) for k in range(n)}
    keep = lambda r: dict({k: r[k] for k in ("J", "A", "bits", "lv0", "lv1", "noiseA", "seed")}, src=r["tag"], R=0.0)
    tune, test = ({k: keep(r) for k, r in x.items()} for x in (tune, test))
    assert all(r["A"] == clk and r["J"] == JD[d] and r["lv0"] == [S0, 0.0] and r["lv1"] == [S1, 0.0] and r["bits"] == (A_BITS if k[0] == "A" else B_BITS) for x in (tune, test) for k, r in x.items())
    return tune, test


def tuning_rows(T):
    out = []
    for d, R, rule in T.sets:
        for clk in T.clocks(d, R):
            g = name(d, R, rule, clk)
            if R == 0:
                tune, _ = stored(d, clk)
                out += [dict(tune[a, k], tag="%s_%s_%s" % (g, a, k)) for a in "AB" for k in ["nf"] + ["t%d" % i for i in range(T.nt)]]
                continue
            base = 7000000 + 100000 * (2 * "ND".index(d) + "BA".index(rule)) + 10000 * [float(x) for x in RS].index(R) + 1000 * DES[d]["held_clocks"].index(clk)
            for a, off in (("A", 0), ("B", 500)):
                out.append(row("%s_%s_nf" % (g, a), a, d, R, clk, 0.0, 0))
                out += [row("%s_%s_t%d" % (g, a, k), a, d, R, clk, T.noise(R, rule), base + off + k) for k in range(T.nt)]
    return out


def test_rows(T, choice):
    out = []
    for c in choice:
        d, R, rule, clk = c["design"], c["contact"], c["rule"], c["clock"]; g = name(d, R, rule, clk)
        if rule == "A":
            continue
        if R == 0:
            _, test = stored(d, clk)
            out += [dict(test[a, m, k], tag="%s_%s_n%d_%d" % (g, a, m, k)) for a in "AB" for m, n in T.tp0.items() for k in range(n)]
            continue
        for m, n in T.tp.items():
            base = 8000000 + 100000 * "ND".index(d) + 10000 * [float(x) for x in RS].index(R) + 1000 * m
            out += [row("%s_%s_n%d_%d" % (g, a, m, k), a, d, R, clk, m * T.noise(R, rule), base + off + k) for a, off in (("A", 0), ("B", 500)) for k in range(n)]
    return out


# ------------------------------------------------------------------ running
def make(rows, kind, T, out):
    """job files of at most T.batch rows; rows of one group stay in one batch where they fit"""
    os.makedirs(out, exist_ok=True); jobs, cur = [], []
    grp = {}
    for r in rows:
        grp.setdefault(r["tag"].split("_A_")[0].split("_B_")[0], []).append(r)
    for q in grp.values():
        if cur and len(cur) + len(q) > T.batch:
            jobs.append(cur); cur = []
        cur = cur + q
    jobs.append(cur); files = []
    for i, q in enumerate(jobs):
        f = os.path.join(out, "%s_%d" % (kind, i)); job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=q)
        if os.path.exists(f + ".job.json"):
            if load(f + ".job.json") != json.loads(json.dumps(job)):
                sys.exit("%s.job.json is there with other rows: take another folder" % f)
        else:
            json.dump(job, open(f + ".job.json", "w"), indent=0)
        files.append(f)
    return files


def run(files):
    for f in files:
        n = len(load(f + ".job.json")["rows"])
        if os.path.exists(f + ".json"):
            say(os.path.basename(f), "is there already"); continue
        t0 = time.time()
        rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.environ.get("GPU_STARTER") or os.path.join(COMMON, "with_gpu.py"), "first_" + os.path.basename(f), sys.executable, "-B", "-X", "utf8", os.path.abspath(__file__), "worker", f + ".job.json", f + ".json"])
        if rc:
            sys.exit("%s failed with code %d" % (f, rc))
        s = load(f + ".json")["seconds"]; say("%s: %d rows in %.0f s (%.2f s per row), with the wait %.0f s" % (os.path.basename(f), n, s, s / n, time.time() - t0))


def worker(jf, of):
    os.environ.setdefault("HA_DEVICE", "cuda")
    import contact_first as C
    C.torch.set_num_threads(2)
    rows = load(jf)["rows"]
    C.install(ends=os.environ.get("CONTACT_ENDS", "wave"), R=[r.get("R", 0.0) for r in rows], form=[r.get("form", "density") for r in rows], graph=C.G.DEV.type == "cuda")
    import g3_row
    sys.argv = ["g3_row.py", jf, of + ".part"]; g3_row.main(); os.replace(of + ".part", of)


# ------------------------------------------------------------------ reading (rules of Appendix C; recount.py)
def results(out, kind):
    D = {}; i = 0
    while os.path.exists(os.path.join(out, "%s_%d.json" % (kind, i))):
        d = load(out, "%s_%d.json" % (kind, i)); Z = np.nan_to_num(np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float))        # a row that failed (dead) may hold no number: read as zero, and reported as failed
        for k, r in enumerate(d["job"]["rows"]):
            D[r["tag"]] = dict(Z=Z[k], u=float(d["umax"][k]), slow=min(d["slow0"][k], d["slow1"][k]), dead=bool(d["dead"][k]), row=r)
        i += 1
    return D


def one_clock(D, T, d, R, rule, clk):
    g = name(d, R, rule, clk); nA, nB = D[g + "_A_nf"], D[g + "_B_nf"]; tune = [(D["%s_A_t%d" % (g, k)], D["%s_B_t%d" % (g, k)]) for k in range(T.nt)]
    (best, _) = RC.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
    z = nB["Z"][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); um = max(x["u"] for pq in tune for x in pq); dead = sum(x["dead"] for pq in tune + [(nA, nB)] for x in pq)
    nf = min(ax["m_S"], ax["m_C"], ax["m_O"]) > 0; slow = min(nA["slow"], nB["slow"])
    return dict(design=d, contact=R, rule=rule, clock=clk, noise=tune[0][0]["row"]["noiseA"], j=int(j), t_r=RC.TR[j], axes=ax, F=cnt["F"], wrong=cnt["wrong"], n=cnt["n"], lowest=cnt["lowest"], spread=cnt["spread"], min_F=float(mn),
                umax_tune=um, umax_nf=max(nA["u"], nB["u"]), slowest=slow, noise_free_ok=bool(nf), dead=dead, admissible=bool(nf and um <= UCAP and (JD[d] == 0 or slow >= VF) and not dead),
                sizes=[float(abs(b0)), float(abs(b1))], dphase=float(np.degrees(np.angle(b1 / b0))), unequal=float(abs(b1 - b0)))


def choose(T, out):
    D = results(out, "tune"); tab, choice = [], []
    for d, R, rule in T.sets:
        q = [one_clock(D, T, d, R, rule, c) for c in T.clocks(d, R)]; tab += q
        ok = [x for x in q if x["admissible"]]; best = max(ok or q, key=lambda x: x["min_F"])
        choice.append(dict(best, none_admissible=not ok, at_the_end_of_the_list=best["clock"] == max(T.clocks(d, R)) and len(q) > 1))
        print("\nfirst code, design %s, contact %g ohm um, noise rule %s (thermal = %.5f): tuning rows, %d slots per clock" % (d, R, rule, q[0]["noise"], q[0]["n"]))
        print("| clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong | lowest right | fluid speed, thermal (noise-free) | slowest wave | admissible |")
        for x in q:
            print("| %.3f%s | %.3f | %.4f, %.4f | %.1f | %.4f | %.4f / %.4f / %.4f | %.2f / %.2f / %.2f | %d/%d/%d | %.2f/%.2f/%.2f | %.4f (%.4f) | %.3f | %s |" % (x["clock"], " *" if x["clock"] == best["clock"] else "", x["t_r"], *x["sizes"], x["dphase"], x["unequal"],
                  *[x["axes"][k] for k in ("m_S", "m_C", "m_O")], *x["F"], *x["wrong"], *x["lowest"], x["umax_tune"], x["umax_nf"], x["slowest"], "yes" if x["admissible"] else "no" + (" (%d rows failed)" % x["dead"] if x["dead"] else "")))
        print("chosen: %.3f%s%s" % (best["clock"], ", at the end of the list" if choice[-1]["at_the_end_of_the_list"] else "", "" if ok else "  (NONE of the clocks is admissible; this is the best one anyway)"))
    json.dump(dict(tuning=tab, choice=choice, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(out, "choice.json"), "w"), indent=1); return choice


def count(T, out, choice):
    Dt, D = results(out, "tune"), results(out, "test"); res = []
    print("\ntest rows, axes, thresholds and read end frozen from the tuning rows\n| design | contact | clock | noise | slots | wrong SUM / CARRY / OR | lowest right | F | largest fluid speed | rows that failed |")
    for c in choice:
        if c["rule"] == "A":
            continue
        g = name(c["design"], c["contact"], c["rule"], c["clock"]); nf = RC.ports(Dt[g + "_A_nf"]["Z"], Dt[g + "_B_nf"]["Z"], c["j"])
        for m, n in (T.tp0 if c["contact"] == 0 else T.tp).items():
            q = [(D["%s_A_n%d_%d" % (g, m, k)], D["%s_B_n%d_%d" % (g, m, k)]) for k in range(n)]
            x = RC.count(c["axes"], nf, [RC.ports(p["Z"], r["Z"], c["j"]) for p, r in q], names=["%d" % k for k in range(n)]); um = max(y["u"] for pr in q for y in pr)
            res.append(dict(design=c["design"], contact=c["contact"], clock=c["clock"], noise_multiple=m, noise=q[0][0]["row"]["noiseA"], n=x["n"], wrong=x["wrong"], lowest=x["lowest"], F=x["F"], spread=x["spread"], umax=um, dead=sum(y["dead"] for pr in q for y in pr), wrong_slots=x["wrong_slots"]))
            print("| %s | %g | %.3f | %d x | %d | %d / %d / %d | %.3f / %.3f / %.3f | %.2f / %.2f / %.2f | %.4f | %d |" % (c["design"], c["contact"], c["clock"], m, x["n"], *x["wrong"], *x["lowest"], *x["F"], um, res[-1]["dead"]))
            for w in x["wrong_slots"]:
                print("      wrong: pair %s, slot %d, input %s, %s, level %+.3f" % (w[0], w[1], tuple(w[2]), w[3], w[4]))
    json.dump(dict(test=res, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(out, "result.json"), "w"), indent=1); return res


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("tune", "test", "read", "all", "jobs", "worker"):
        sys.exit(__doc__)
    what, a, b = sys.argv[1:]
    if what == "worker":
        worker(a, b)
    else:
        T = Table(a)
        if what in ("tune", "all", "jobs"):
            files = make(tuning_rows(T), "tune", T, b); say("tuning: %d rows in %d batches" % (sum(len(load(f + ".job.json")["rows"]) for f in files), len(files)))
            if what != "jobs":
                run(files)
        if what != "jobs":
            ch = choose(T, b)
        if what in ("test", "all"):
            files = make(test_rows(T, ch), "test", T, b); say("test: %d rows in %d batches" % (sum(len(load(f + ".job.json")["rows"]) for f in files), len(files))); run(files)
        if what in ("test", "all") or what == "read" and os.path.exists(os.path.join(b, "test_0.json")):
            count(T, b, ch)
