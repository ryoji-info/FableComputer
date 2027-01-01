# -*- coding: utf-8 -*-
"""Part VIII, second code: the sets of PLAN8.md, Section 2.  First sitting: R-SG-85, R-SG-40, R-OO-85, R-OO-40 in base size.

    drive8.py check                          seeds, trits, inputs; no run
    drive8.py queue <workers> <step> ...     one queue over all steps (what was used); drive8.py run ...: one step after the other.  What is stored already is left out
        tune:<set>                           noise-free groups (double precision) and the same groups with noise (single precision)
        freeze:<set>                         rows\\choice8_<set>.json: step, axis, zeros, spread, F, from the tuning rows, before any test row of the set
        test:<set>[:1|:2][:<first>-<last>]   test groups at noise scale 1 or 2 (base size unless a range of groups is given)
    drive8.py read                           everything stored -> result8_second.json, logs\\sets8.md
One file per group (32 arm rows): rows\\<set>_<part>_g<group>.json, part = tune0, tune1, test1, test2.  Layout: ROWS8.md.
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import glob
import json
import os
import sys
import time

import numpy as np

import arms8 as A
import reader8 as R

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "rows"); say = A.say; NS = A.NSLOT
R_ = dict(weights="resident", tune=4, base={1: 16, 2: 8}, full={1: 64, 2: 32}); SG, OO = dict(R_, input="sign"), dict(R_, input="on or off")
SETS = {"R-SG-85": dict(SG, S=0, friction=0.85), "R-SG-40": dict(SG, S=1, friction=0.40), "R-OO-85": dict(OO, S=2, friction=0.85), "R-OO-40": dict(OO, S=3, friction=0.40)}
PART = dict(tune0=(0, 0), tune1=(0, 1), test1=(1, 1), test2=(2, 2))                                 # part -> (number in the seed, noise scale)
STATE = {(1, "P"): "H", (1, "N"): "L", (-1, "P"): "L", (-1, "N"): "H"}


# ================================================================ rows
def seed(name, part, group, arm):
    """arm = 2 (cell - 1) + (0 for P, 1 for N)"""
    return 8000000000 + 100000000 * SETS[name]["S"] + 10000000 * PART[part][0] + 1000 * group + arm


def draws(name, part, group):
    """trits [cell][slot], bits [cell][slot], kind of zero [cell][slot] ("H", "L" or "") of a group"""
    s = SETS[name]; g = np.random.default_rng([seed(name, part, group, 0), 8]); assert s["weights"] == "resident"; t = np.repeat(g.integers(-1, 2, 16)[:, None], NS, 1); b = g.integers(0, 2, (16, NS)); b[:, 0] = 1; z = np.full((16, NS), "", dtype="U1"); n = 0
    for c in range(16):
        if t[c, 0] == 0:
            z[c] = "HL"[n % 2]; n += 1
    return t, b, z


def group_rows(name, part, group):
    s = SETS[name]; t, b, z = draws(name, part, group); sc = PART[part][1]; out = []; q = 2 * b - 1 if s["input"] == "sign" else b; g = q.astype(float)
    for c in range(16):
        for k, kind in enumerate("PN"):
            st = "".join(z[c, i] if t[c, i] == 0 else STATE[int(t[c, i]), kind] for i in range(NS)); sd = seed(name, part, group, 2 * c + k)
            out.append(A.spec(kind, st, g[c], s["friction"], scale=sc, seed=sd if sc else None, set=name, part=part, group=group, cell=c + 1, trit=[int(x) for x in t[c]], zero=["" if not x else "zero-high" if x == "H" else "zero-low" for x in z[c]][0], input_bit=[int(x) for x in b[c]], q=[int(x) for x in q[c]], draw_seed=[seed(name, part, group, 0), 8]))
    return out


fname = lambda name, part, group: os.path.join(OUT, "%s_%s_g%02d.json" % (name, part, group))


def files(name, part, n=None):
    f = sorted(glob.glob(os.path.join(OUT, "%s_%s_g[0-9][0-9].json" % (name, part)))); return f if n is None else [x for x in (fname(name, part, g) for g in range(1, n + 1)) if os.path.exists(x)]


def jobs_of(step):
    p = step.split(":"); name = p[1]; s = SETS[name]
    if p[0] == "tune":
        return [(fname(name, part, g), group_rows(name, part, g), "f8" if part == "tune0" and name == "R-SG-85" else "f4", dict(set=name, part=part, group=g)) for part in ("tune0", "tune1") for g in range(1, s["tune"] + 1)]      # R-SG-85 without noise: double precision; the other sets single (time), see scratch\precision_check.py
    assert p[0] == "test" and frozen(name), "no frozen choice for " + name; sc = [int(p[2])] if len(p) > 2 and p[2] else [1, 2]; r = [int(x) for x in p[3].split("-")] if len(p) > 3 else None
    return [(fname(name, "test%d" % x, g), group_rows(name, "test%d" % x, g), "f4", dict(set=name, part="test%d" % x, group=g)) for x in sc for g in (range(r[0], r[1] + 1) if r else range(1, s["base"][x] + 1))]


# ================================================================ frozen choice
def frozen(name):
    f = os.path.join(OUT, "choice8_%s.json" % name); return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else None


def tuned(name):
    n = SETS[name]["tune"]; f0, f1 = files(name, "tune0", n), files(name, "tune1", n)
    if len(f0) < n or len(f1) < n:
        return None
    D0, D1 = R.Set(f0), R.Set(f1); c = R.choice(D0); par = SETS[name]["input"] == "sign"; c["per_K"] = []
    for K in R.KS:
        if K > 16 * len(D0.groups):                                             # sets with two tuning groups have no read of 64 cells
            continue
        s, e, m = R.spread(D1, D0, c, K); nf, wrong = R.count(D0, K, c); c["per_K"].append(dict(K=K, tuning_reads=m, spread=s, spread_across=e, F_plain=0.5 / s, F_parity=1.0 / s if par else None, noise_free={k: nf[k] for k in ("reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c")}))
    c.update(speed_with_noise_tuning=float(D1.umax.max()), density_min_with_noise_tuning=float(D1.low.min()), rows_lost_tuning=int(D1.lost.sum())); return c, D0, D1


def freeze(name):
    fn = os.path.join(OUT, "choice8_%s.json" % name); x = tuned(name)
    if x is None:
        raise SystemExit("tuning rows of %s are missing" % name)
    now = json.loads(json.dumps(dict(set=name, what="step and axis (PLAN8.md, 1.3) from the noise-free tuning rows, spread and F from the tuning rows with noise; frozen before any test row of the set was run", read_end=A.ENDS[A.MAIN], **x[0]), allow_nan=False))
    if os.path.exists(fn):
        old = json.load(open(fn, encoding="utf-8")); assert {k: v for k, v in old.items() if k != "written"} == now, "the frozen choice of %s is another one" % name; say(name, "is frozen already, the same"); return
    assert not files(name, "test1") and not files(name, "test2"), "test rows of %s exist already" % name; json.dump(dict(now, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w"), indent=1); k = {p["K"]: p for p in now["per_K"]}
    say("%s frozen: step %.5f, theta %.3f deg, zeros H %s L %s, F_plain %s; SHA-256 %s" % (name, now["step"], now["theta_deg"], ["%.4f" % v for v in now["zeros"]["H"]], ["%.4f" % v for v in now["zeros"]["L"]], {K: round(p["F_plain"], 2) for K, p in k.items()}, A.sha(fn)))


def queue(workers, steps):
    """like run, but with one queue: a worker that is free takes the first job in the order of the steps whose set is frozen already (tuning rows need nothing); a set is frozen as soon as its tuning rows are complete.
    A step may name several sets: tune:R-SG-85,R-SG-40"""
    import multiprocessing as mp
    todo, t0 = [], time.time()
    for s in steps:
        p = s.split(":")
        for n in p[1].split(","):
            todo.append([":".join([p[0], n] + p[2:]), n, None])
    for n in dict.fromkeys(x[1] for x in todo):                                # a set may be complete already
        if frozen(n) is None and len(files(n, "tune0", SETS[n]["tune"])) == SETS[n]["tune"] == len(files(n, "tune1", SETS[n]["tune"])):
            freeze(n)
    active, nd, na = {}, 0, 0; say("queue:", " ".join(x[0] for x in todo), "with %d workers" % workers)
    with mp.get_context("spawn").Pool(workers) as pool:
        while todo or active:
            while len(active) < workers:
                j = None
                for x in todo:
                    if x[0].startswith("tune") or frozen(x[1]):
                        if x[2] is None:
                            x[2] = [tuple(y) + (({},) if len(y) == 4 else ()) for y in jobs_of(x[0]) if not os.path.exists(y[0])]
                        x[2] = [y for y in x[2] if y[0] not in active]
                        if x[2]:
                            j = x[2].pop(0); break
                todo = [x for x in todo if x[2] is None or x[2]]
                if j is None:
                    break
                active[j[0]] = (pool.apply_async(A.one_job, (j,)), len(j[1])); na += 1
            if not active:
                assert not todo, "jobs left that wait for a choice that nobody makes: %s" % [x[0] for x in todo]; break
            time.sleep(1.0)
            for path in [k for k, a in active.items() if a[0].ready()]:
                a, n = active.pop(path); _, s, lost, what = a.get(); nd += 1; say("%s: %s, %.0f s (%.1f s per arm row), %d lost; %d jobs done after %.0f s" % (os.path.basename(path), what, s, s / n, lost, nd, time.time() - t0)); name = os.path.basename(path).split("_")[0]
                if "_tune" in path and frozen(name) is None and len(files(name, "tune0", SETS[name]["tune"])) == SETS[name]["tune"] == len(files(name, "tune1", SETS[name]["tune"])):
                    freeze(name)
    say("queue empty, %.0f s" % (time.time() - t0))


def run(workers, steps):
    t0 = time.time()
    for s in steps:
        say("step", s, "after %.0f s" % (time.time() - t0)); p = s.split(":")
        if p[0] == "freeze":
            freeze(p[1])
        else:
            A.pool(jobs_of(s), workers)
    say("all steps done, %.0f s" % (time.time() - t0))


# ================================================================ results
def one_set(name):
    s = SETS[name]; x = tuned(name)
    if x is None:
        return None, []
    now, D0, D1 = x; c = frozen(name) or now; par = s["input"] == "sign"; assert abs(c["step"] - now["step"]) < 1e-15 and abs(c["theta"] - now["theta"]) < 1e-15; T = {}; W = []; info = []
    for part in ("test1", "test2"):
        f = files(name, part)
        if f:
            T[part] = R.Set(f)
    allf = files(name, "tune0") + files(name, "tune1") + files(name, "test1") + files(name, "test2"); twins = 32 * len(files(name, "twin1"))
    for f in allf:
        d = json.load(open(f, encoding="utf-8")); dev = d["engine"]["device"]
        for i in d["runs"]:                                                     # a file of the card holds a part of its batch
            n = i.get("rows_of_this_file", i["rows"]); info.append((dev, i["precision"], d["rows"][0]["noise_scale"] > 0, n, i["seconds"] * n / i["rows"]))
    sec = {}
    for dev, p_, noisy, n, t in info:
        a = sec.setdefault("%s, %s precision, %s noise" % (dev, dict(f8="double", f4="single")[p_], "with" if noisy else "without"), [0, 0.0]); a[0] += n; a[1] += t
    sec = {k: dict(arm_rows=n, seconds_per_arm_row=round(t / n, 2)) for k, (n, t) in sec.items()}; size = "base" if len(files(name, "test1")) >= s["base"][1] and len(files(name, "test2")) >= s["base"][2] else "part of the base size"; size = "full" if len(files(name, "test1")) >= s["full"][1] and len(files(name, "test2")) >= s["full"][2] else size
    q = dict(name=name, friction_ps=s["friction"], clock=A.CLOCK[s["friction"]], weights=s["weights"], input=s["input"], size=size, theta_deg=c["theta_deg"], step=c["step"], a=c["a"], zeros=c["zeros"], largest_y_at_g_0=c["largest_y_at_g_0"], seconds_per_arm_row=min((x["seconds_per_arm_row"] for k, x in sec.items() if "with noise" in k)), seconds_per_arm_row_by_engine=sec, seconds_per_arm_row_note="processor: seconds of one thread, three such processes ran side by side; card: seconds of a batch over its rows; the number above is that of the faster engine for rows with noise", arm_rows=32 * len(allf), rows_lost=int(sum(D.lost.sum() for D in [D0, D1] + list(T.values()))),
             speed_noise_free=c["speed_noise_free"], density_min_noise_free=c["density_min_noise_free"], speed_with_noise_tuning=now["speed_with_noise_tuning"], density_min_with_noise_tuning=now["density_min_with_noise_tuning"], choice_file="rows\\choice8_%s.json" % name, per_K=[], **(dict(arm_rows_of_noise_free_twins=twins) if twins else {}))
    more = []                                                                       # K = 64 of a set with two tuning groups: no tuning read, so no spread; counted from the test rows (second sitting)
    for K in R.KS:
        if K not in {p["K"] for p in now["per_K"]} and any((len(D.groups) // (K // 16)) * 16 >= 64 for D in T.values()):
            f = files(name, "twin1"); nf = None
            if len(f) >= K // 16:
                nf, _ = R.count(R.Set(f), K, c); nf = dict({k: nf[k] for k in ("reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c")}, from_="noise-free twins of the test groups 1 to %d (an addition; the tuning groups have no read of %d cells)" % (len(f), K))
            more.append(dict(K=K, tuning_reads=0, spread=None, F_plain=None, F_parity=None, noise_free=nf))
    for p in now["per_K"] + more:
        K = p["K"]; e = dict(K=K, tuning_reads=p["tuning_reads"], spread=p["spread"], F_plain=p["F_plain"], F_parity=p["F_parity"], tests=[], noise_free=None if p["noise_free"] is None else dict(p["noise_free"], **({} if par else dict(wrong_parity=None)))); ok1 = None        # the parity rule is for the sign input only
        for part, D in T.items():
            sc = PART[part][1]
            if K > 16 and (len(D.groups) // (K // 16)) * 16 < 64:                # K = 32, 64 only where the test groups allow at least 64 reads
                continue
            t, wrong = R.count(D, K, c); sp, _, shift = R.about_model(D, c, K); t.update({} if par else dict(wrong_parity=None, lowest_right_parity=None)); e["tests"].append(dict(noise_scale=sc, groups=len(D.groups), **{k: v for k, v in t.items()}, spread_of_test_reads=sp, F_plain_test=0.5 / sp, F_parity_test=1.0 / sp if par else None, mean_shift=shift, rows_lost=int(D.lost.sum()), speed_with_noise=float(D.umax.max()), density_min_with_noise=float(D.low.min()))); W += [dict(set=name, K=K, noise_scale=sc, **(x if par else dict(x, parity=None))) for x in wrong if par or x["plain"] != x["count"]]; by = e["tests"][-1]["by_engine"] = {}
            for n, only in R.engines(D, K).items():
                a, _ = R.count(D, K, c, only=only); x, _, _ = R.about_model(D, c, K, only=only); by[n] = dict(reads=a["reads"], wrong_plain=a["wrong_plain"], wrong_parity=a["wrong_parity"] if par else None, mean_v_minus_c=a["mean_v_minus_c"], rms_v_minus_c=a["rms_v_minus_c"], chance_error_of_rms=a["rms_v_minus_c"] / (2 * a["reads"]) ** 0.5, largest_abs_v_minus_c=a["largest_abs_v_minus_c"], spread_of_test_reads=x, arm_rows=int(only.sum() * 2 * K), rows_lost=int(sum(D.lost[g].sum() for g in range(len(D.groups)) if K <= 16 and (D.device[g] == n).all())) if K <= 16 else None)
            if sc == 1 and len(D.groups) >= s["base"][1]:                       # "works" only for a complete base size
                ok1 =t["wrong_parity" if par else "wrong_plain"] == 0 and not D.lost.any()
        nf = None if p["noise_free"] is None else p["noise_free"]["wrong_parity" if par else "wrong_plain"] == 0; e["works"] = None if ok1 is None or (nf is None and ok1) else bool(ok1 and nf and not D1.lost.any()); q["per_K"].append(e)
    return q, W


f_ = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)


def tables(L, W):
    P = []; p = P.append; p("### Step, axis, zeros (noise-free tuning groups, read end 42.864)\n\n| set | friction (ps), clock | weights, input | size | step | theta (deg) | zero-high: along, across | zero-low: along, across | largest y at g = 0 | largest speed, lowest density without noise | with noise, tuning | arm rows (lost) |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        p("| %s | %.2f, %.3f | %s, %s | %s | %.5f | %.3f | %+.4f, %+.4f | %+.4f, %+.4f | %s | %.4f, %.4f | %.4f, %.4f | %d (%d) |" % (s["name"], s["friction_ps"], s["clock"], s["weights"], s["input"], s["size"], s["step"], s["theta_deg"], *s["zeros"]["H"], *s["zeros"]["L"], "-" if s["largest_y_at_g_0"] is None else "%.1e" % s["largest_y_at_g_0"], s["speed_noise_free"], s["density_min_noise_free"], s["speed_with_noise_tuning"], s["density_min_with_noise_tuning"], s["arm_rows"], s["rows_lost"]))
    p("\n### Spread and F (tuning groups), noise-free reads\n\n| set | K | tuning reads | spread (steps) | F plain | F parity | noise-free reads: wrong plain, wrong parity | largest size of v - c without noise |\n|---|---|---|---|---|---|---|---|")
    for s in L:
        for k in s["per_K"]:
            n = k["noise_free"]; p("| %s | %d | %d | %s | %s | %s | %s | %s |" % (s["name"], k["K"], k["tuning_reads"], f_(k["spread"], 5), f_(k["F_plain"], 2), f_(k["F_parity"], 2), "-" if n is None else "%d: %d, %s%s" % (n["reads"], n["wrong_plain"], "-" if n["wrong_parity"] is None else n["wrong_parity"], " (twins of test groups)" if "from_" in n else ""), "-" if n is None else "%.4f" % n["largest_abs_v_minus_c"]))
    p("\n### Counted reads (test groups)\n\n\"F of the test reads\" (an addition): 0.5 (plain) or 1 (parity) over the root mean square of v less the v that the four mean outputs of the noise-free tuning rows give for the same read.\n\n| set | K | noise scale | groups | reads | wrong, plain | wrong, parity | mean of v - c | root mean square of v - c | largest size of v - c | lowest right: plain, parity | F of the test reads: plain; parity | works |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        for k in s["per_K"]:
            for t in k["tests"]:
                p("| %s | %d | %g | %d | %d | %d | %s | %+.4f | %.4f | %.4f | %s, %s | %.2f; %s | %s |" % (s["name"], k["K"], t["noise_scale"], t["groups"], t["reads"], t["wrong_plain"], t["wrong_parity"] if s["input"] == "sign" else "-", t["mean_v_minus_c"], t["rms_v_minus_c"], t["largest_abs_v_minus_c"], f_(t["lowest_right_plain"], 3), f_(t["lowest_right_parity"], 3) if s["input"] == "sign" else "-", t["F_plain_test"], f_(t["F_parity_test"], 2), {None: "-", True: "yes", False: "no"}[k["works"]] if t["noise_scale"] == 1 else ""))
    two = [(s, k, t) for s in L for k in s["per_K"] if k["K"] in (1, 16) for t in k["tests"] if len(t.get("by_engine", {})) > 1]
    if two:
        p("\n### Test reads per engine, for the sets that hold rows of more than one engine (amendment A1, item 5), K = 1 and K = 16\n\nThe other K are in result8_second.json (by_engine; \"both\" there: reads joined from groups of two engines). The chance error of a root mean square from n reads is taken as 1 / sqrt(2 n) of it.\n\n| set | K | noise scale | engine | reads | wrong, plain | wrong, parity | mean of v - c | root mean square of v - c (chance error) | largest size of v - c |\n|---|---|---|---|---|---|---|---|---|---|")
        for s, k, t in two:
            for n, a in t["by_engine"].items():
                p("| %s | %d | %g | %s | %d | %d | %s | %+.4f | %.4f (%.4f) | %.4f |" % (s["name"], k["K"], t["noise_scale"], n, a["reads"], a["wrong_plain"], "-" if a["wrong_parity"] is None else a["wrong_parity"], a["mean_v_minus_c"], a["rms_v_minus_c"], a["chance_error_of_rms"], a["largest_abs_v_minus_c"]))
    p("\n### Seconds per arm row of 17 slots, by engine\n\n| set | engine | arm rows | seconds per arm row |\n|---|---|---|---|")
    for s in L:
        for n, a in s["seconds_per_arm_row_by_engine"].items():
            p("| %s | %s | %d | %.2f |" % (s["name"], n, a["arm_rows"], a["seconds_per_arm_row"]))
    p("\n### Speed and density of the test groups\n\n| set | noise scale | largest speed | lowest density | rows lost |\n|---|---|---|---|---|")
    for s in L:
        for t in s["per_K"][0]["tests"]:
            p("| %s | %g | %.4f | %.4f | %d |" % (s["name"], t["noise_scale"], t["speed_with_noise"], t["density_min_with_noise"], t["rows_lost"]))
    p("\nWrong reads, one by one (first 40 of each set and K with the decoding of the set):\n"); n = {}
    for x in W:
        s = [y for y in L if y["name"] == x["set"]][0]; bad = x["parity" if s["input"] == "sign" else "plain"] != x["count"]; k = (x["set"], x["K"], x["noise_scale"])
        if bad:
            n[k] = n.get(k, 0) + 1
            if n[k] <= 40:
                p("- %s, K = %d, scale %g, groups %s, first cell %d, slot %d: count %d (%d cells with a nonzero trit), v = %.4f, plain %d, parity %s" % (x["set"], x["K"], x["noise_scale"], x["groups"], x["first_cell"], x["slot"], x["count"], x["nonzero"], x["v"], x["plain"], "-" if x["parity"] is None else x["parity"]))
    if not n:
        p("- none")
    return "\n".join(P)


def result():
    L, W = [], []
    for n in SETS:
        q, w = one_set(n)
        if q:
            L.append(q); W += w
    get = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) else None; t0, te = get("t0.json"), get("tests_list.json"); u, b = get("u8.json"), get("sets8b.json"); e = A.engine()
    rec = dict(code="second", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), python=e["python"], libraries={k: e[k] for k in ("numpy", "scipy", "torch")}, device="processor and card", engine="processor: cell8.Tile and noise8.Tile (rows with noise in single precision; rows without noise of T0 and R-SG-85 in double, of the other sets in single precision); card: cell8_gpu.Kernel8 (double precision: the base size of the R-OO sets, set U's trims) and cell8_f4.KernelF (single precision: set U's counted rows, the sets S-SG, B2, A8 and all full sizes); every row file names its engine, generator and seeds", engine_of_this_file="the Python and libraries above are those of the program that counted", tests=te or [], T0=(t0 or {}).get("T0", []), sets=L + (b["sets"] if b else []), U=u or {}, tables=(t0 or {}).get("tables", {}), wrong_reads=W)
    rec["additions"] = [dict(file=f_, what=w_, sha256=A.sha(os.path.join(HERE, f_))) for f_, w_ in (("noise_facts8.json", "noise of the reads: normal law, following slots, number of cells, size of the burst"), ("u_rates8.json", "rates of wrong reads with unequal arms from the table of cells and the noise; arithmetic, not a count"), ("read_ends8.json", "the same rows at the two other stored read ends"), ("summary8.json", "Gaussian estimates from F")) if os.path.exists(os.path.join(HERE, f_))]
    fn = os.path.join(HERE, "result8_second.json"); json.dump(rec, open(fn + ".tmp", "w"), indent=1, allow_nan=False); os.replace(fn + ".tmp", fn); t = tables(L, W) if L else "no set complete"; open(os.path.join(HERE, "logs", "sets8.md"), "w", encoding="utf-8").write(t + "\n"); print(t); say("result8_second.json: %d sets, SHA-256 %s" % (len(L), A.sha(fn)))


def check():
    sd = []
    for name in SETS:
        for part in PART:
            n = SETS[name]["tune"] if part.startswith("tune") else SETS[name]["full"][PART[part][1]]; T, B = [], []
            for g in range(1, n + 1):
                r = group_rows(name, part, g); t, b, z = draws(name, part, g); T.append(t[:, 0]); B.append(b[:, 1:])
                if part != "tune0":
                    sd += [x["seed"] for x in r]
                for c in range(16):
                    a, b_ = r[2 * c], r[2 * c + 1]; w = {("H", "L"): 1, ("L", "H"): -1, ("H", "H"): 0, ("L", "L"): 0}[a["states"][0], b_["states"][0]]; assert w == a["trit"][0] and len(set(a["states"])) == 1 and a["g"] == b_["g"] and a["g"][0] == 1.0
                zz = [r[2 * c]["states"][0] for c in range(16) if r[2 * c]["trit"][0] == 0]; assert all(x == "HL"[i % 2] for i, x in enumerate(zz))
            T, B = np.array(T), np.array(B); print("%s %s: %d groups; share of trits -1, 0, +1: %s; share of bits 1: %.3f" % (name, part, n, ["%.3f" % (T == x).mean() for x in (-1, 0, 1)], B.mean()))
    print("seeds with noise (full size):", len(sd), "different:", len(set(sd)), "from", min(sd), "to", max(sd)); r = group_rows("R-SG-85", "tune1", 1); print("R-SG-85, tuning group 1:", [(x["cell"], x["kind"], x["trit"][0], x["zero"], x["states"][0], "".join("+" if g > 0 else "-" for g in x["g"])) for x in r[:8]])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    dict(run=run, queue=queue)[a[0]](int(a[1]), a[2:]) if a[0] in ("run", "queue") else dict(check=check, read=result)[a[0]]()
