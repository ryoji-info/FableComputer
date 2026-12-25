# -*- coding: utf-8 -*-
"""Step 5, tables for the report: noise in the stored rows (noise_rows.json) against the recount's own program (own_<job>.json).   -> noise_tables.json, printed"""
import json, math, os, time
import numpy as np
from second_reading import everything, group, READ_ENDS, PAIRS_AB, COUNTED, HERE

J = lambda n: json.load(open(os.path.join(HERE, n), encoding="utf-8")); N = J("noise_rows.json"); ME = J("recount_second.json"); W = {1: 0.686, 2: 0.1715}; T = {}; D = everything("rows"); D.update(everything("b_rows"))


def own(job):
    if job.startswith("P6"): return J("own2_%s_soft0.01.json" % job) if os.path.exists(os.path.join(HERE, "own2_%s_soft0.01.json" % job)) else None      # quarter cells: only with the smooth switch at the source end (see own_model2.py, option soft)
    return next((J(q % job) for q in ("own2_%s.json", "own_%s.json") if os.path.exists(os.path.join(HERE, q % job))), None)      # own2_: the faster form (last 7 periods only); own_: the first form (whole slot)


def cov(job, clock):
    j = own(job); C = {} if j is None else {r["bit"]: np.array(r["cov"]) for r in j["rows"] if abs(r["clock"] - clock) < 1e-9 and "cov" in r}; return C if len(C) == 2 else None


def port(C, axis, w):
    u = np.array([math.cos(math.radians(axis)), math.sin(math.radians(axis))]); return math.sqrt(np.mean([u @ (C[a] + C[b]) @ u for a, b in (PAIRS_AB[s] for s in COUNTED)]) / w)


SETS = [("M220-M-85", 0.14, "M220-M-85"), ("MC2-M-85", 0.13, "MC2-M-85"), ("MC2-M-85", 0.15, "MC2-M-85_015"), ("M220-G-85", 0.14, "M220-G-85"), ("MC2-G-85", 0.19, "MC2-G-85"), ("A85-G-85", 0.185, "A85-G-85"), ("A40-G-40", 0.255, "A40-G-40"), ("MC2-G-40", 0.27, "MC2-G-40"), ("P6N-M", 0.12, "P6N-M"), ("P6N-G", 0.12, "P6N-G"), ("P6D-M", 0.06, "P6D-M"), ("P6D-G", 0.06, "P6D-G")]
L = ["| set, clock | noise | rows | SUM: spread in the rows; at rest; under the clock | rows over rest; over clock | CARRY: spread in the rows; at rest; under the clock | rows over rest; over clock |", "|---|---|---|---|---|---|---|"]; Q = []; rat = {"rest": [], "clock": []}
for n, c, job in SETS:
    for key, what, sc, j in (("test %.3f x1", "plan", 1, job), ("test %.3f x2", "plan", 2, job), ("r1noise %.3f", "noise of round 1", 1, job + "_sigma0"), ("kappa1 %.3f", "kappa 1", 1, job + "_kappa1"), ("finetest %.3f", "twice the cells, read end 38.864 (section 3: 42.864)", 1, job)):
        k = key % c; r = N.get(n, {}).get(k)
        if r is None: continue
        C0, C1 = cov(j, 0.0), cov(j, c); s = "| %s, %.3f | x %d | %s |" % (n, c, sc, what); e = dict(set=n, clock=c, rows=k)
        for o in ("SUM", "CARRY"):
            m = r["ports"][o]["spread"]; a = port(C0, r["axes"][o], W[sc]) if C0 else None; b = port(C1, r["axes"][o], W[sc]) if C1 else None; f = lambda x: "%.5f" % x if x else "-"; g = lambda x: "%.3f" % (m / x) if x else "-"; s += " %.5f; %s; %s | %s; %s |" % (m, f(a), f(b), g(a), g(b)); e[o] = dict(rows=m, rest=a, clock=b)
            if a and b: rat["rest"].append((n, k, o, m / a)); rat["clock"].append((n, k, o, m / b))
        L.append(s); Q.append(e)
T["noise_ports"] = "\n".join(L)
L = ["| set, clock | bit | single arm, one quadrature: rows x 1 | at rest | under the clock | smallest, largest direction: rows; under the clock |", "|---|---|---|---|---|---|"]
for n, c, job in SETS:
    r = N[n]["test %.3f x1" % c]; C0, C1 = cov(job, 0.0), cov(job, c)
    for b in (0, 1):
        q = lambda C: "%.5f" % math.sqrt(np.trace(C[b]) / 2 / 0.686) if C else "-"; ev = "%.5f, %.5f; " % tuple(np.sqrt(np.linalg.eigvalsh(np.array(r["bit%d" % b]["cov"])))) + ("%.5f, %.5f" % tuple(np.sqrt(np.linalg.eigvalsh(C1[b]) / 0.686)) if C1 else "-"); ce = r["bit%d" % b]["per_quadrature"] / 2 / math.sqrt(r["bit%d" % b]["n"]); L.append("| %s, %.3f | %d | %.5f +- %.5f | %s | %s | %s |" % (n, c, b, r["bit%d" % b]["per_quadrature"], ce, q(C0), q(C1), ev))
T["noise_arms"] = "\n".join(L); ar = []
for n, c, job in SETS:
    r = N[n]["test %.3f x1" % c]; C1 = cov(job, c)
    for b in (0, 1):
        if C1: ar.append((r["bit%d" % b]["per_quadrature"] / math.sqrt(np.trace(C1[b]) / 2 / 0.686), n, c, b))
ar.sort(); x_ = np.array([v[0] for v in ar]); T["noise_arm_ratio"] = "%d single-arm values, rows over the noise under the clock: smallest %s; largest %s; mean %.3f; rms distance from 1 %.1f %%, without the smallest one %.1f %%" % (len(ar), ", ".join("%.3f (%s, %.3f, bit %d)" % v for v in ar[:2]), ", ".join("%.3f (%s, %.3f, bit %d)" % v for v in ar[-2:]), x_.mean(), 100 * math.sqrt(((x_ - 1) ** 2).mean()), 100 * math.sqrt(((x_[1:] - 1) ** 2).mean()))
L = ["| set | clock | arms | SUM | CARRY |", "|---|---|---|---|---|"]; R = []
for n, o in N.items():
    if n == "written": continue
    for k in o:
        if k.endswith("x2"): a, b = o[k], o[k.replace("x2", "x1")]; v = (a["all"] / b["all"], *(a["ports"][p]["spread"] / b["ports"][p]["spread"] for p in ("SUM", "CARRY"))); R.append(v); L.append("| %s | %s | %.3f | %.3f | %.3f |" % (n, k.split()[1], *v))
R = np.array(R); T["noise_scale"] = "\n".join(L); T["noise_scale_mean"] = "Mean over the eight cases: arms %.3f, SUM %.3f, CARRY %.3f" % tuple(R.mean(0))
L = ["| set, clock | bit 0 from rest: size, phase; stored, own | bit 1: size, phase; stored, own | wave for unequal bits: stored, own (cells) | largest speed: stored, own | lowest density: stored, own |", "|---|---|---|---|---|---|"]; dv = []
for n, c, job in SETS:
    S = next(s for s in ME["sets"] + ME["B1"] if s["name"] == n); k = next(k for k in S["clocks"] if abs(k["clock"] - c) < 1e-9); e = READ_ENDS.index(k["read_end"]); A, B = group(D, n, "tune", 0, c)[0]; z0 = A["y"][0][e]; z1 = np.mean([B["y"][s][e] for s in COUNTED if PAIRS_AB[s][1] == 1]); zb = np.mean([B["y"][s][e] for s in COUNTED if PAIRS_AB[s][1] == 0])
    for tag in ("", "_coarse1"):
        j = own(job + tag)
        if j is None: continue
        r = {q["bit"]: q for q in j["rows"] if abs(q["clock"] - c) < 1e-9}
        if len(r) < 2: continue
        y = {b: complex(*r[b]["y"]) for b in r}; p = lambda z: "%.4f, %.1f" % (abs(z), math.degrees(np.angle(z))); dw = abs(y[1] - y[0]); dv.append((n, dw / abs(z1 - zb) - 1)); L.append("| %s, %.3f | %s; %s | %s; %s | %.4f, %.4f (%d) %+.1f %% | %.4f, %.4f | %.4f, %.4f |" % (n, c, p(z0), p(y[0]), p(z1), p(y[1]), abs(z1 - zb), dw, j["cells"], 100 * dv[-1][1], k["speed_noise_free"], max(r[b]["umax"] for b in r), k["density_min_noise_free"], min(r[b]["density_min"] for b in r)))
T["own_free"] = "\n".join(L)
L = ["| set, clock | F SUM, CARRY: test rows x 1 | twice the F of the test rows x 2 | margin of the noise-free pair over my spread under the clock | expected smaller F at scale 1 |", "|---|---|---|---|---|"]
for n, c, job in SETS:
    C1 = cov(job, c)
    if C1 is None: continue
    S = next(s for s in ME["sets"] + ME["B1"] if s["name"] == n); k = next(k for k in S["clocks"] if abs(k["clock"] - c) < 1e-9); t = {q["noise_scale"]: q for q in S["tests"] if abs(q["clock"] - c) < 1e-9 and not q["variant"]}; f = [k["margin"][o] / port(C1, k["axis_deg"][o], 0.686) for o in ("SUM", "CARRY")]
    L.append("| %s, %.3f | %.2f, %.2f | %s | %.2f, %.2f | %.1f |" % (n, c, t[1]["F"]["SUM"], t[1]["F"]["CARRY"], "%.2f, %.2f" % (2 * t[2]["F"]["SUM"], 2 * t[2]["F"]["CARRY"]) if 2 in t else "-", *f, min(f)))
T["noise_F"] = "\n".join(L)


def words(w, keep):
    x = np.array([v for (n, k, o, v) in rat[w] if keep(n, k)]); y = [(n, k, o, v) for (n, k, o, v) in rat[w] if keep(n, k)]
    if not len(x): return "(no numbers yet)"
    i, j = int(x.argmin()), int(x.argmax()); return "%d ratios, mean %.3f, rms distance from 1 %.1f %%, smallest %.3f (%s, %s, %s), largest %.3f (%s, %s, %s)" % (len(x), x.mean(), 100 * math.sqrt(((x - 1) ** 2).mean()), x[i], *y[i][:3], x[j], *y[j][:3])


L = ["| set | rows over the noise at rest: from, to (mean) | rows over the noise under the clock: from, to (mean) | numbers |", "|---|---|---|---|"]
for n in dict.fromkeys(q[0] for q in SETS):
    a, b = ([v for (m, k, o, v) in rat[w] if m == n and k.startswith("test")] for w in ("rest", "clock")); f = lambda v: "%.3f, %.3f (%.3f)" % (min(v), max(v), sum(v) / len(v)) if v else "-"; L.append("| %s | %s | %s | %d |" % (n, f(a), f(b), len(a)))
T["noise_sets"] = "\n".join(L)
plan = lambda n, k: k.startswith("test"); T["noise_rest"] = words("rest", plan); T["noise_clock"] = words("clock", plan); T["noise_clock_other"] = "; ".join("%s: %s" % (t, words("clock", lambda n, k, s=s: k.startswith(s))) for s, t in (("r1noise", "round 1's noise"), ("kappa1", "kappa 1"), ("finetest", "twice the cells")))
x = np.array([v for (n, k, o, v) in rat["clock"] if plan(n, k)]); T["noise_chi"] = "chi-square %.1f for %d ratios (chance error 2.2 %% each)" % (float((((x - 1) / 0.0221) ** 2).sum()), len(x)) if len(x) else ""
json.dump(T, open(os.path.join(HERE, "noise_tables.json"), "w", encoding="utf-8"), indent=1); json.dump(Q, open(os.path.join(HERE, "noise_compare.json"), "w", encoding="utf-8"), indent=1)
for k, v in T.items(): print("## " + k + "\n\n" + v + "\n")
for w in rat:
    x = np.array([v for *_, v in rat[w]])
    if len(x): print("rows over '%s': %d ratios, mean %.3f, rms from 1 %.3f, smallest %.3f %s, largest %.3f %s" % (w, len(x), x.mean(), math.sqrt(((x - 1) ** 2).mean()), x.min(), rat[w][int(x.argmin())][:3], x.max(), rat[w][int(x.argmax())][:3]))
print(time.strftime("%Y-%m-%d %H:%M:%S"))
