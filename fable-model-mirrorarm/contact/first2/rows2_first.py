# -*- coding: utf-8 -*-
"""Driver for steps 3, 4 and 4b of PLAN.md (second part, added on 23 December 2026) with Part VI's first code.
Made from this morning's first/rows_first.py.  New here: the sets, noise sizes and seeds come from plan_values.json, key added_2026_12_23; a contact law per set; 64 test pairs;
step 4b; the seed check before every job; the results in the layout of common/result_schema.md.
The rows go through the package's own row program g3_row.py (clock, levels, switching edge, noise and phasors unchanged); only the class of the cell is the one of
contact_first.py of this folder, with the row keys R (ohm um at the rest density 1) and law (exponent).  Each job holds the graphics processor through common/with_gpu.py.

usage:  rows2_first.py tune      tuning rows (step 3), then choice.json: tables, axes, thresholds, read ends, the clock of every set by rule 9
        rows2_first.py test      test rows (step 4) at the clocks of choice.json, then the counts
        rows2_first.py quarter   step 4b: half and a quarter of the noise for every set whose test rows with the noise size 1 show a wrong output
        rows2_first.py result    reads all rows again and writes result_first.json (numpy only)
        rows2_first.py jobs tune|test|quarter        writes the job files only
A job whose result is there is not run again if its rows are the same; if they differ the program stops.  Between two jobs the program waits 25 s, longer than the 20 s after
which with_gpu.py looks at the lock again, so that a job of others that waits gets its turn.

Seeds (plan_values.json):  tuning  7,000,000 + 100,000 (2 d + a) + 10,000 r + 1000 c + 40,000,000 e + k           arm B: + 500
                           test    8,000,000 + 100,000 d + 10,000 r + 1000 m + 40,000,000 e + 6,000,000 w + k       arm B: + 500
d 0/1 = no drift/drift, a 0/1 = noise rule B/A, r = place of the contact, c = place of the clock in held_clocks, e = contact law, m = noise multiple, w = 0 (step 4), 1 (half), 2 (a quarter), k = pair.
Without a contact: the stored rows of Part VI's package with their stored seeds, as control/source_rows.py builds them.  This code has 20 and 10 stored test pairs at the noise 1 and 2;
the pairs 20 to 63 and 10 to 63 that the plan's 64 and 64 pairs need beyond them take the plan's formula with r = 0."""
import importlib.util
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(HERE, "..", "common"); ROWS = os.path.join(HERE, "rows")
PACK = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V = load(COMMON, "plan_values.json"); P2 = V["added_2026_12_23"]; DES = V["designs"]
S0, S1 = V["levels"]["bit0"], V["levels"]["bit1"]
JD = dict(N=0.0, D=DES["D"]["J_first"]); A0 = V["noise_size_part_vi"]["first"]
UCAP, VF = V["speed_limit_of_the_rule"], V["velocity_ceiling"]
spec = importlib.util.spec_from_file_location("recount", os.path.join(PACK, "recount", "recount.py")); RC = importlib.util.module_from_spec(spec); spec.loader.exec_module(RC)
A_BITS, B_BITS = [int(x) for x in RC.A_BITS], [int(x) for x in RC.B_BITS]
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)
OUT3 = ("SUM", "CARRY", "OR"); BATCH = 700
NT, NP = P2["tuning_pairs"]["thermal"], {1: P2["test_pairs_both_codes"]["1"], 2: P2["test_pairs_both_codes"]["2"], 3: P2["test_pairs_both_codes"]["3_at_contact_0"], 4: P2["test_pairs_both_codes"]["4_at_contact_0"]}
NQ, WQ = P2["step_4b"]["pairs"], {float(k): v for k, v in P2["step_4b"]["index_w"].items()}


class Set:
    """one entry of sets_with_noise"""
    def __init__(self, s):
        self.design, self.R, self.law, self.rule, self.clocks = s["design"], float(s["R"]), float(s["law"]), s["rule"], s["clocks"]
        self.tuning_only = bool(s.get("tuning_rows_only")); self.multiples = s.get("test_multiples", [1, 2])
        key = "%g" % self.R + (" law %g" % self.law if self.law else ""); b = P2["noise_sizes_rule_B"][key]
        self.An = P2["noise_size_rule_A"]["first"] if self.rule == "A" else b["first"]
        self.Rb = [self.R * (1 + lv) ** -self.law for lv in (S0, S1)]
        assert self.R == 0 or max(abs(x - b[k]) for x, k in zip(self.Rb, ("R_bit0", "R_bit1"))) < 0.006, (self.Rb, b)
        self.d, self.a, self.r, self.e = "ND".index(self.design), "BA".index(self.rule), P2["contact_index"]["%g" % self.R], P2["law_index_e"]["%g" % self.law]
        self.name = "%s_R%g%s_%s" % (self.design, self.R, "a%g" % self.law if self.law else "", self.rule)
        assert self.R == 0 or all(c in DES[self.design]["held_clocks"] for c in self.clocks)

    def group(self, clk):
        return "%s_c%.3f" % (self.name, clk)

    def tune_base(self, clk):
        return 7000000 + 100000 * (2 * self.d + self.a) + 10000 * self.r + 1000 * DES[self.design]["held_clocks"].index(clk) + 40000000 * self.e

    def test_base(self, m, w=0):
        return 8000000 + 100000 * self.d + 10000 * self.r + 1000 * m + 40000000 * self.e + 6000000 * w

    def row(self, kind, tag, arm, clk, size, seed, scale, pair):
        return dict(tag=tag, kind=kind, design=self.design, R=self.R, law=self.law, rule=self.rule, clock=clk, arm=arm, scale=scale, pair=pair, J=JD[self.design], A=clk, bits=A_BITS if arm == "A" else B_BITS,
                    lv0=[S0, 0.0], lv1=[S1, 0.0], noiseA=size, seed=seed)


SETS = [Set(s) for s in P2["sets_with_noise"]]


def stored(d, clk):
    """rows without a contact: stored rows of the package (their seeds, bits, levels), as first_rows() and control_rows() of control/source_rows.py   (function of this morning's driver)"""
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
    assert all(r["A"] == clk and r["J"] == JD[d] and r["lv0"] == [S0, 0.0] and r["lv1"] == [S1, 0.0] and r["bits"] == (A_BITS if k[0] == "A" else B_BITS) for x in (tune, test) for k, r in x.items())
    return tune, test


def tuning_rows():
    out = []
    for s in SETS:
        for clk in s.clocks:
            g = s.group(clk); st = stored(s.design, clk)[0] if s.R == 0 else None
            for a, off in (("A", 0), ("B", 500)):
                if st is None:
                    out.append(s.row("tune", "%s_%s_nf" % (g, a), a, clk, 0.0, 0, 0, 0))
                    out += [s.row("tune", "%s_%s_t%d" % (g, a, k), a, clk, s.An, s.tune_base(clk) + off + k, 1, k) for k in range(NT)]
                else:
                    out.append(dict(s.row("tune", "%s_%s_nf" % (g, a), a, clk, 0.0, st[a, "nf"]["seed"], 0, 0), src=st[a, "nf"]["tag"]))
                    out += [dict(s.row("tune", "%s_%s_t%d" % (g, a, k), a, clk, st[a, "t%d" % k]["noiseA"], st[a, "t%d" % k]["seed"], 1, k), src=st[a, "t%d" % k]["tag"]) for k in range(NT)]
    return out


def test_rows(clock_of):
    """clock_of: set name -> clock"""
    out = []
    for s in SETS:
        if s.tuning_only:
            continue
        clk = clock_of[s.name]; g = s.group(clk); st = stored(s.design, clk)[1] if s.R == 0 else {}
        for m in s.multiples:
            for a, off in (("A", 0), ("B", 500)):
                for k in range(NP[m]):
                    t = "%s_%s_n%d_%d" % (g, a, m, k)
                    if (a, m, k) in st:
                        out.append(dict(s.row("test", t, a, clk, st[a, m, k]["noiseA"], st[a, m, k]["seed"], m, k), src=st[a, m, k]["tag"]))
                    else:
                        out.append(s.row("test", t, a, clk, m * s.An, s.test_base(m) + off + k, m, k))
    return out


def quarter_rows(clock_of, names):
    out = []
    for s in SETS:
        if s.name in names:
            clk = clock_of[s.name]; g = s.group(clk)
            for f, w in sorted(WQ.items(), reverse=True):
                out += [s.row("quarter", "%s_%s_w%d_%d" % (g, a, w, k), a, clk, f * s.An, s.test_base(1, w) + off + k, f, k) for a, off in (("A", 0), ("B", 500)) for k in range(NQ)]
    return out


# ------------------------------------------------------------------ running
def job_files(kind):
    out = []
    while os.path.exists(os.path.join(ROWS, "%s_%d.job.json" % (kind, len(out)))):
        out.append(os.path.join(ROWS, "%s_%d" % (kind, len(out))))
    return out


def make(rows, kind):
    os.makedirs(ROWS, exist_ok=True); files = []
    n = int(math.ceil(len(rows) / BATCH)); per = int(math.ceil(len(rows) / n / 2.0)) * 2
    for i in range(n):
        f = os.path.join(ROWS, "%s_%d" % (kind, i)); job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=rows[i * per:(i + 1) * per])
        if os.path.exists(f + ".job.json"):
            if load(f + ".job.json") != json.loads(json.dumps(job)):
                sys.exit("%s.job.json is there with other rows" % f)
        else:
            json.dump(job, open(f + ".job.json", "w"), indent=0)
        files.append(f)
    return files


def check_seeds(text=True):
    """all job files of this folder together: every noisy row has its own seed; none is in Part VI's package (package_seeds.json) nor among this morning's rows at rest, except the rows
    without a contact that repeat a stored row of the package (row key src): these must have the seed of that row, which must be in the package"""
    K = load(HERE, "package_seeds.json"); pack, morn = set(K["package"]), set(K["morning"]); rows = [r for k in ("tune", "test", "quarter") for f in job_files(k) for r in load(f + ".job.json")["rows"]]
    noisy = [r for r in rows if r["noiseA"] > 0]; new = [r["seed"] for r in noisy if "src" not in r]; rep = [r["seed"] for r in noisy if "src" in r]
    ok = len({r["tag"] for r in rows}) == len(rows) and len(set(new + rep)) == len(new) + len(rep) and not set(new) & pack and not set(new) & morn and set(rep) <= pack and all(r["R"] == 0 for r in rows if "src" in r)
    if text or not ok:
        say("seed check: %d rows in the job files, %d with noise; %d new seeds, %d of the package repeated on purpose (no contact); all different: %s; new ones in the package: %d, in this morning's rows at rest or T6: %d -> %s" % (
            len(rows), len(noisy), len(new), len(rep), len(set(new + rep)) == len(new) + len(rep), len(set(new) & pack), len(set(new) & morn), "passed" if ok else "FAILED"))
    if not ok:
        sys.exit("seed check failed: nothing is run")


def run(files):
    first = True
    for f in files:
        n = len(load(f + ".job.json")["rows"])
        if os.path.exists(f + ".json"):
            say(os.path.basename(f), "is there already"); continue
        if not first:
            time.sleep(25)                                                  # so that a job of others that waits for the lock (it looks every 20 s) goes before my next one
        first = False; check_seeds(); t0 = time.time()
        rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(COMMON, "with_gpu.py"), "first2_" + os.path.basename(f), sys.executable, "-B", "-X", "utf8", os.path.abspath(__file__), "worker", f + ".job.json", f + ".json"])
        if rc:
            sys.exit("%s failed with code %d" % (f, rc))
        s = load(f + ".json")["seconds"]; say("%s: %d rows in %.0f s (%.2f s per row), with the wait %.0f s" % (os.path.basename(f), n, s, s / n, time.time() - t0))


def worker(jf, of):
    os.environ.setdefault("HA_DEVICE", "cuda"); sys.path.insert(0, HERE)
    import contact_first as C
    assert os.path.dirname(os.path.abspath(C.__file__)) == HERE, C.__file__
    C.torch.set_num_threads(2)
    rows = load(jf)["rows"]
    C.install(ends="wave", R=[r.get("R", 0.0) for r in rows], law=[r.get("law", 0.0) for r in rows], form=[r.get("form", "density") for r in rows], graph=C.G.DEV.type == "cuda")
    import g3_row
    sys.argv = ["g3_row.py", jf, of + ".part"]; g3_row.main(); os.replace(of + ".part", of)


# ------------------------------------------------------------------ reading (rules of Appendix C; functions of recount/recount.py)
def results(kind, folder=ROWS):
    D = {}; i = 0
    while os.path.exists(os.path.join(folder, "%s_%d.json" % (kind, i))):
        d = load(folder, "%s_%d.json" % (kind, i)); Z = np.array(d["Zre"], float) + 1j * np.array(d["Zim"], float)
        for k, r in enumerate(d["job"]["rows"]):
            bad = bool(d["dead"][k]) or not np.isfinite(Z[k]).all()                      # a row that failed may hold no number: its phasors are read as zero, and it is reported as failed
            D[r["tag"]] = dict(Z=np.nan_to_num(Z[k]), u=float(d["umax"][k]), slow=min(d["slow0"][k], d["slow1"][k]), dead=bad, row=r)
        i += 1
    return D


num = lambda x: None if x is None or not math.isfinite(float(x)) else float(x)
three = lambda v, f=num: {k: f(x) for k, x in zip(OUT3, v)}


def speed(rows):
    """largest fluid speed of the rows that did not fail; None if all failed"""
    u = [x["u"] for x in rows if not x["dead"]]; return max(u) if u else None


def one_clock(D, s, clk):
    g = s.group(clk); nA, nB = D[g + "_A_nf"], D[g + "_B_nf"]; tune = [(D["%s_A_t%d" % (g, k)], D["%s_B_t%d" % (g, k)]) for k in range(NT)]
    (best, every) = RC.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
    z = nB["Z"][j][1:]; b0, b1 = z[RC.b == 0].mean(), z[RC.b == 1].mean(); m3 = [ax["m_S"], ax["m_C"], ax["m_O"]]
    failed = [x["row"]["tag"] for pq in tune + [(nA, nB)] for x in pq if x["dead"]]; ut, un = speed([x for pq in tune for x in pq]), speed([nA, nB]); slow = min(nA["slow"], nB["slow"])
    v = RC.proj(ax, *RC.ports(nA["Z"], nB["Z"], j)); dec = [np.abs(v[0]) > ax["c_S"], v[1] > ax["c_C"], v[2] > ax["c_O"]]; w0 = [int((d != t).sum()) for d, t in zip(dec, (RC.MNE, RC.M11, RC.MANY))]
    why = ["%s wrong without noise (margin %.4f)" % (k, m) for k, m in zip(OUT3, m3) if m <= 0]
    if ut is None or ut > UCAP:
        why.append("fluid speed %s above %.3f" % ("unknown" if ut is None else "%.4f" % ut, UCAP))
    if JD[s.design] and slow < VF:
        why.append("slowest wave %.4f below %.3f" % (slow, VF))
    if failed:
        why.append("rows that failed: " + ", ".join(failed))
    return dict(clock=clk, read_end=RC.TR[j], size0=float(abs(b0)), size1=float(abs(b1)), angle_deg=float(np.degrees(np.angle(b1 / b0))) if abs(b0) > 0 else None, wave_unequal=float(abs(b1 - b0)),
                margin=three(m3), F=three(cnt["F"]), wrong_tuning=three(cnt["wrong"], int), slots_tuning=cnt["n"], wrong_noise_free=three(w0, int), speed_thermal=num(ut), speed_noise_free=num(un),
                slowest_wave=float(slow), rows_failed=len(failed), admissible=not why, why_not="; ".join(why),
                more=dict(j=int(j), axes={k: float(x) for k, x in ax.items()}, spread=three(cnt["spread"]), lowest_right=three(cnt["lowest"]), min_F=float(mn), min_F_of_the_five_read_ends=[num(x[0]) for x in every], failed=failed))


def choose(folder=ROWS, sets=None):
    """step 3 read: every clock of every set, and the clock by rule 9"""
    D = results("tune", folder); out = []
    for s in sets or SETS:
        q = [one_clock(D, s, c) for c in s.clocks]; ok = [x for x in q if x["admissible"]]; best = max(ok or q, key=lambda x: x["more"]["min_F"])
        note = [] if ok else ["none admissible, best one anyway"]
        if len(q) > 1 and best["clock"] == max(s.clocks):
            note.append("at the end of the list")
        out.append(dict(name=s.name, design=s.design, R=s.R, law=s.law, R_bit0=s.Rb[0], R_bit1=s.Rb[1], noise_rule=s.rule, A_n=s.An, clocks=q, chosen_clock=best["clock"], chosen_note="; ".join(note)))
    return out


def best_of(c):
    return [x for x in c["clocks"] if x["clock"] == c["chosen_clock"]][0]


def count(Dt, D, c, tag, n):
    """one noise level of one set: axes, thresholds and read end frozen from choice.json"""
    b = best_of(c); g = "%s_c%.3f" % (c["name"], b["clock"]); j = b["more"]["j"]; nf = RC.ports(Dt[g + "_A_nf"]["Z"], Dt[g + "_B_nf"]["Z"], j)
    q = [(D["%s_A_%s_%d" % (g, tag, k)], D["%s_B_%s_%d" % (g, tag, k)]) for k in range(n)]; every = [y for pr in q for y in pr]
    x = RC.count(b["more"]["axes"], nf, [RC.ports(p["Z"], r["Z"], j) for p, r in q], names=list(range(n)))
    r0 = q[0][0]["row"]; assert all(y["row"]["noiseA"] == r0["noiseA"] and y["row"]["clock"] == b["clock"] for y in every)
    return dict(noise_scale=r0["scale"], A_n=r0["noiseA"], pairs=n, slots=x["n"], wrong=three(x["wrong"], int), lowest_right=three(x["lowest"]), F=three(x["F"]), speed=num(speed(every)), rows_failed=sum(y["dead"] for y in every),
                more=dict(spread=three(x["spread"]), wrong_slots=x["wrong_slots"], failed=[y["row"]["tag"] for y in every if y["dead"]]))


def tests(choice, kind="test"):
    """step 4 (kind test) or 4b (kind quarter) read: set name -> list of counts"""
    Dt, D = results("tune"), results(kind); out = {}
    for c in choice:
        s = [x for x in SETS if x.name == c["name"]][0]; g = s.group(c["chosen_clock"])
        if kind == "test" and not s.tuning_only:
            out[s.name] = [count(Dt, D, c, "n%d" % m, NP[m]) for m in s.multiples]
        if kind == "quarter" and "%s_A_w1_0" % g in D:
            out[s.name] = [count(Dt, D, c, "w%d" % w, NQ) for f, w in sorted(WQ.items(), reverse=True)]
    return out


# ------------------------------------------------------------------ tables
t3 = lambda d, f="%.2f", sep=" / ": sep.join("-" if d[k] is None else f % d[k] for k in OUT3)
title = lambda c: "design %s, contact %g ohm um%s, noise rule %s (A_n = %.6f)" % (c["design"], c["R"], ", law %g (bit 0 %.2f, bit 1 %.2f)" % (c["law"], c["R_bit0"], c["R_bit1"]) if c["law"] else "", c["noise_rule"], c["A_n"])


def table_tuning(c):
    print("\nfirst code, %s: tuning rows, %d counted slots per clock" % (title(c), c["clocks"][0]["slots_tuning"]))
    print("| clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong | lowest right | fluid speed, thermal (noise-free) | slowest wave | admissible |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for x in c["clocks"]:
        print("| %.3f%s | %.3f | %.4f, %.4f | %.1f | %.4f | %s | %s | %s | %s | %.4f (%.4f) | %.3f | %s |" % (x["clock"], " *" if x["clock"] == c["chosen_clock"] else "", x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], t3(x["margin"], "%.4f"), t3(x["F"]),
              t3(x["wrong_tuning"], "%d", "/"), t3(x["more"]["lowest_right"], "%.2f", "/"), x["speed_thermal"] or float("nan"), x["speed_noise_free"] or float("nan"), x["slowest_wave"], "yes" if x["admissible"] else "no: " + x["why_not"]))
    print("chosen: %.3f%s" % (c["chosen_clock"], " (%s)" % c["chosen_note"] if c["chosen_note"] else ""))


def table_tests(choice, T):
    print("\ntest rows, axes, thresholds and read end frozen from the tuning rows\n| design | contact | law | clock | noise | slots | wrong SUM / CARRY / OR | lowest right | F | largest fluid speed | rows that failed |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for c in choice:
        for x in T.get(c["name"], []):
            print("| %s | %g | %g | %.3f | %g x (%.6f) | %d | %s | %s | %s | %.4f | %d |" % (c["design"], c["R"], c["law"], c["chosen_clock"], x["noise_scale"], x["A_n"], x["slots"], t3(x["wrong"], "%d"), t3(x["lowest_right"], "%.3f"), t3(x["F"]), x["speed"] or float("nan"), x["rows_failed"]))


def write(name, obj):
    json.dump(obj, open(os.path.join(HERE, name), "w", encoding="utf-8"), indent=1, allow_nan=False)


def result(choice):
    T, Q = tests(choice), tests(choice, "quarter"); sets = []
    for c in choice:
        t = T.get(c["name"], []); w = None
        if t:
            w = bool(not sum(best_of(c)["wrong_noise_free"].values()) and min(best_of(c)["margin"].values()) > 0 and not sum(t[0]["wrong"].values())); assert t[0]["noise_scale"] == 1
        sets.append(dict(c, test=t + Q.get(c["name"], []), works=w))
    return dict(code="first", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=sets)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "worker":
        worker(sys.argv[2], sys.argv[3]); sys.exit()
    if what not in ("tune", "test", "quarter", "result", "jobs"):
        sys.exit(__doc__)
    kind = sys.argv[2] if what == "jobs" else what
    if kind == "tune":
        files = make(tuning_rows(), "tune")
    elif kind in ("test", "quarter"):
        ch = load(HERE, "choice.json")["sets"]; clock_of = {c["name"]: c["chosen_clock"] for c in ch}
        if kind == "test":
            files = make(test_rows(clock_of), "test")
        else:
            T = tests(ch); need = [n for n, t in T.items() if sum(t[0]["wrong"].values())]; say("step 4b for:", need); files = make(quarter_rows(clock_of, need), "quarter") if need else []
    if kind != "result":
        say("%s: %s rows in %d jobs" % (kind, " + ".join(str(len(load(f + ".job.json")["rows"])) for f in files), len(files))); check_seeds()
        if what != "jobs":
            run(files)
    if what == "tune":
        ch = choose()
        if os.path.exists(os.path.join(HERE, "choice.json")):
            assert load(HERE, "choice.json")["sets"] == json.loads(json.dumps(ch)), "choice.json is there with another choice"
        else:
            write("choice.json", dict(what="step 3: tuning rows read by Appendix C, clocks chosen by rule 9; axes, thresholds and read ends frozen for steps 4 and 4b", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=ch))
        for c in ch:
            table_tuning(c)
    if what in ("test", "quarter"):
        table_tests(ch, tests(ch, what))
    if what == "result":
        ch = load(HERE, "choice.json")["sets"]; assert ch == json.loads(json.dumps(choose())), "the tuning rows give another choice than choice.json"
        r = result(ch); write("result_first.json", r)
        for c in ch:
            table_tuning(c)
        table_tests(ch, {c["name"]: c["test"] for c in r["sets"]}); print("\nworks:", {c["name"]: c["works"] for c in r["sets"]})
