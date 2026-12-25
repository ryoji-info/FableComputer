# -*- coding: utf-8 -*-
"""check_rows2.py - step 4: the rows themselves against the plan.
Planned values come from common\\plan2_values.json, design\\design_choice2.json and the text of PLAN2.md, not from the driver.
Every deviation is printed; at the end the number of values looked at."""
import collections
import glob
import json
import math
import os

import numpy as np

import reader2 as R

HERE = os.path.dirname(os.path.abspath(__file__))
M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIRST = os.path.join(M2, "first")
J = lambda p: json.load(open(p, encoding="utf-8"))
V = J(os.path.join(M2, "common", "plan2_values.json"))
D = J(os.path.join(M2, "design", "design_choice2.json"))
arms = {k: v for k, v in V["arms"].items() if isinstance(v, dict)}
for a in D["arms"]:
    arms[a["name"]] = a
LEVELKEYS = ("Si", "SoL", "SoR")
bad, looked = [], 0


def want(ok, text):
    global looked
    looked += 1
    if not ok:
        bad.append(text)


def near(x, y, tol=1e-12):
    return x is not None and y is not None and abs(x - y) <= tol * max(1.0, abs(y))


SETS = {}
for s in V["sets_stage_A"]:
    a = arms[s["arm"]]
    clocks = s["clocks"] if isinstance(s["clocks"], list) else (a["clocks"] if s["friction"] == "85" else a.get("clocks_at_040", a["clocks"]))
    nominal = s["nominal"] if not isinstance(s["nominal"], str) else D["nominal_clocks"].get(s["name"], a.get("nominal_clock") if s["friction"] == "85" or s["arm"] == "A40" else a.get("nominal_clock_at_040"))
    SETS[s["name"]] = dict(arm=a, law=s["law"], tau=V["friction_times"][s["friction"]]["tau"], clocks=clocks, nominal=nominal)
print("sets, clocks and nominal clocks of the plan:")
for k, v in SETS.items():
    print("   %-10s law %s tau %.4f clocks %s nominal %s" % (k, v["law"], v["tau"], v["clocks"], v["nominal"]))
B1 = V["stage_B"]["B1_part_VI"]
for k, (law, dsg) in {"P6N-M": ("M", "N"), "P6N-G": ("G", "N"), "P6D-M": ("M", "D"), "P6D-G": ("G", "D")}.items():
    SETS[k] = dict(law=law, design=dsg, tau=V["friction_times"]["85"]["tau"], clocks=[B1["designs"][dsg]["clock"]], nominal=B1["designs"][dsg]["clock"], J=B1["designs"][dsg]["drift_J"])

seeds = collections.defaultdict(list)
files = sorted(glob.glob(os.path.join(FIRST, "rows", "*.json")) + glob.glob(os.path.join(FIRST, "b_rows", "*.json")))
times = {}
print("\nfile, rows (noise-free / scale 1 / scale 2), cells, dx in nm, steps per half period, time written")
for f in files:
    base = os.path.basename(f)
    if base.startswith("bridge"):
        continue
    d = J(f)
    job, rows = d["job"], d["job"]["rows"]
    name = job["set"]
    kind = base.split("_")[0]
    S = SETS[name]
    quarter = name.startswith("P6")
    times[base] = d["time"]
    # ---- head
    want(job["law"] == S["law"], "%s: law %s" % (base, job["law"]))
    want(job["noise_sigma_nm"] == (0 if kind == "old" else 15), "%s: smoothing %s" % (base, job["noise_sigma_nm"]))
    want(job["k_edge_nm"] == 10 and job["stack_nm"] == [5, 5, 5], base + ": edge or stack")
    want(job["read_ends"] == V["model"]["read_ends"] and job["slot"] == V["model"]["slot"] and job["slots"] == 17, base + ": slot or read ends")
    want(job["entering_fluid_at_rest"] is True, base + ": rule of the contact")
    lens = [136.056, 85.290, 136.056] if quarter else [S["arm"]["lengths_nm"][k] for k in ("inner_S", "gap", "outer_S")]
    want(job["lengths_nm"] == lens, "%s: lengths %s" % (base, job["lengths_nm"]))
    L = (1 if quarter else 2) * sum(lens)
    want(near(job["dx"] * job["cells"] * V["model"]["length_unit_nm"], L, 1e-9), base + ": dx x cells is not the length")
    want(near(job["dt"] * job["steps_per_half_period"], 0.5 / V["model"]["f0"], 1e-9), base + ": time step")
    if quarter:
        want(job.get("geometry") == "quarter" and job.get("design") == S["design"] and job.get("drift_J") == S["J"], base + ": quarter head")
    # ---- rows
    n = collections.Counter()
    for k, r in enumerate(rows):
        w = "%s row %d" % (base, k)
        n[(r["clock"], r["noise_scale"], r["arm"], r["tag"].split("_")[3])] += 1
        want(r["set"] == name, w + ": set")
        want(r["bits"] == (R.A_BITS if r["arm"] == "A" else R.B_BITS), w + ": bits")
        want(r["tau"] == S["tau"], "%s: friction time %s" % (w, r["tau"]))
        want(r["W"] == 0.686 and r["noise"] == r["noise_scale"], w + ": width or noise scale")
        want(near(r["W_um_equivalent"], 0.686 / r["noise_scale"] ** 2) if r["noise_scale"] else r["W_um_equivalent"] is None, w + ": equivalent width")
        want(("_%s_" % r["arm"]) in r["tag"] and ("_c%.3f_" % r["clock"]) in r["tag"] and r["tag"].startswith(name), w + ": tag")
        if quarter:
            want(r["form"] == "P" and r["fast"] == {"T": r["clock"]}, w + ": clock form")
            want(r["lv0"] == {"S1": -0.20} and r["lv1"] == {"S1": 0.40}, "%s: levels %s %s" % (w, r["lv0"], r["lv1"]))
            want(r["J"] == S["J"] and r["R"] == 0 and r["end"] == "density" and r["gc"] == 0 and r["kappa"] == 0, w + ": J, R, end, contact")
        else:
            a = S["arm"]
            want(r["form"] == "V" and r["fast"] == {"TL": -r["clock"], "TR": r["clock"]}, w + ": clock form")
            for lv, bit in (("lv0", "bit0"), ("lv1", "bit1")):
                want(all(r[lv].get(e, 0.0) == a["levels"][bit][e] for e in LEVELKEYS), "%s: levels %s" % (w, r[lv]))
            want(r["gc"] == a["contact"]["g_c"] and r["lc"] == a["contact"]["l_c_nm"], w + ": contact")
            want(near(r["gc"], 169.75 * 2 * r["lc"] / 1000 / (150.0 * 0.686), 1e-3), w + ": g_c from the formula")
            want(r["kappa"] == (1.0 if kind == "kap1" else 0.45), "%s: kappa %s" % (w, r["kappa"]))
            want(r["J"] == 0 and r["R"] == 0, w + ": J or R")
        want((r["seed"] == 0) == (r["noise_scale"] == 0), w + ": seed of a noise-free row")
        if r["noise_scale"]:
            seeds[r["seed"]].append((base, r["tag"]))
    # ---- numbers of rows
    clocks = sorted({c for c, *_ in n})
    if kind == "tune":
        want(clocks == sorted(S["clocks"]), "%s: clocks %s" % (base, clocks))
        for c in clocks:
            for arm in "AB":
                want(sum(v for (cc, s, a, _), v in n.items() if cc == c and a == arm and s == 0) == 1, "%s %.3f %s: noise-free rows" % (base, c, arm))
                want(sum(v for (cc, s, a, _), v in n.items() if cc == c and a == arm and s == 1) == 8, "%s %.3f %s: tuning rows" % (base, c, arm))
        want(len(rows) == 18 * len(clocks), base + ": number of rows")
    elif kind == "test":
        want(len(clocks) == 1, base + ": one clock per test file")
        scales = [1.0] if quarter else [1.0, 2.0]
        for s in scales:
            for arm in "AB":
                want(sum(v for (cc, q, a, _), v in n.items() if a == arm and q == s) == 64, "%s x%g %s: number of rows" % (base, s, arm))
        want(len(rows) == 128 * len(scales), base + ": number of rows")
    elif kind == "old":
        want(clocks == [S["nominal"]] and len(rows) == 128 and all(r["noise_scale"] == 1 for r in rows), base + ": rows")
    elif kind == "kap1":
        want(clocks == [S["nominal"]] and len(rows) == 130 and sum(r["noise_scale"] == 0 for r in rows) == 2, base + ": rows")
    else:                                                                    # fine, half, finehalf: 2 + 16 + 128
        want(clocks == [S["nominal"]] and len(rows) == 146 and sum(r["noise_scale"] == 0 for r in rows) == 2, base + ": rows")
        want(sum(1 for r in rows if "ft1_" in r["tag"] or "_t1_" in r["tag"]) == 16, base + ": tuning rows")
    # ---- stored numbers
    Z = R.cplx(d["Z_re"], d["Z_im"])
    Zr, Zl = R.cplx(d["Zright_re"], d["Zright_im"]), R.cplx(d["Zleft_re"], d["Zleft_im"])
    dev = np.nanmax(np.abs(Z - ((Zr - Zl) / 2 if not quarter else Zr)))
    want(dev < 2e-12, "%s: Z is not the odd part of the two ends (%.2g)" % (base, dev))
    for k in range(len(rows)):
        ends = np.array([[150 + 58.58 * s + e for s in range(17)] for e in R.READ_ENDS])
        gone = ends > d["lost_at"][k] if d["lost"][k] else np.zeros((5, 17), bool)
        want(bool((np.isnan(Z[k]) == gone).all()), "%s %s: the phasors that are missing are not those after the loss" % (base, rows[k]["tag"]))
        want((d["lost_at"][k] is None) == (not d["lost"][k]), base + ": lost_at")
    c = collections.Counter(r["noise_scale"] for r in rows)
    print("   %-32s %3d (%d / %d / %d)  %d  %.4f  %d  %s" % (base, len(rows), c[0], c[1], c[2], job["cells"], job["dx"] * 576.62, job["steps_per_half_period"], d["time"]))

# test files at every chosen and nominal clock, and nowhere else
rec = {s["name"]: s for s in J(os.path.join(HERE, "recount_first.json"))["sets"]}
print("\ntest files against the clocks that the rule asks for (own choice of my recount, nominal clock of the plan):")
for name, s in rec.items():
    if s.get("same_rows_as"):
        continue
    folder = "b_rows" if name.startswith("P6") else "rows"
    have = sorted(float(os.path.basename(f).split("_c")[1][:-5]) for f in glob.glob(os.path.join(FIRST, folder, "test_%s_c*.json" % name)))
    need = sorted({c for c in (s["chosen_clock"], SETS[name]["nominal"]) if c is not None})
    print("   %-10s have %s, needed %s" % (name, have, need))
    want(have == need, "%s: test files at %s, needed %s" % (name, have, need))
# order in time: tuning rows before the test rows of the same set
for b, t in times.items():
    if b.startswith("test_") or b.startswith("old_") or b.startswith("kap1_"):
        nm = b[:-5].split("_")[1]
        want(times["tune_%s.json" % nm] < t, "%s was written before the tuning rows" % b)
# seeds
rep = {s: v for s, v in seeds.items() if len(v) > 1}
print("\nseeds: %d different ones in %d rows with noise; seeds used more than once: %d" % (len(seeds), sum(len(v) for v in seeds.values()), len(rep)))
g = collections.Counter(tuple(sorted(x[0] for x in v)) for v in rep.values())
for k, v in g.items():
    print("   shared by", k, ":", v, "seeds")
main = [s for s, v in seeds.items() if len([x for x in v if x[0].split("_")[0] in ("tune", "test", "old", "kap1")]) > 1]
want(not main, "a seed is used twice in the rows of the plan")
for s, v in rep.items():                                                       # repeats must be the same row (arm and pair)
    want(len({(x[1].split("_")[2], x[1].split("_")[-1]) for x in v}) == 1, "seed %d: used for different rows %s" % (s, v))
tun = {s for s, v in seeds.items() if any(x[0].startswith("tune") for x in v)}
tes = {s for s, v in seeds.items() if any(x[0].startswith("test") for x in v)}
want(not (tun & tes), "a tuning seed is in a test row")
print("\n%d values looked at; different from the plan: %d" % (looked, len(bad)))
for b in bad[:60]:
    print("   ", b)
