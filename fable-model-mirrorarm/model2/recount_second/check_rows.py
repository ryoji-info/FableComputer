# -*- coding: utf-8 -*-
"""Step 4: the rows themselves, against the plan.  What is expected is built here from PLAN2.md (sections 1.4, 1.6, 3, 4), plan2_values.json and design_choice2.json, not from the row files.
    check_rows.py  -> check_rows.json, printed log"""
import collections, glob, hashlib, json, math, os, sys, time
import numpy as np
from second_reading import everything, group, freeze, lost_time, BASE, SEC, HERE, PAIRS_AB, SLOT, READ_ENDS

J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); PV = J(BASE, "common", "plan2_values.json"); DF = J(BASE, "design", "design_choice2.json"); ME = J(HERE, "recount_second.json"); tests = [0, 0]; rep = {}


def ok(c, what, show=""):
    tests[0] += 1
    if not c:
        tests[1] += 1
    print("%-6s %s%s" % ("ok" if c else "FAILED", what, "   " + str(show) if show != "" else "")); return bool(c)


# ------------------------------------------------------------------------------------------------ what the plan asks for
arm = {a["name"]: a for a in DF["arms"]}; triple = lambda L: [L["inner_S"], L["gap"], L["outer_S"]]
cellof = {n: dict(lengths=triple(a["lengths_nm"]), g_c=a["contact"]["g_c"], l_c=a["contact"]["l_c_nm"], levels={g: [a["levels"]["bit0"][g], a["levels"]["bit1"][g]] for g in ("Si", "SoL", "SoR")}, clock=a["clock"]["electrodes"], form=a["clock"]["form"], stack=a["stack_nm"]) for n, a in list(arm.items()) + [(k, PV["arms"][k]) for k in ("M220", "MC2")]}
want = {}; plan = {}                                                         # want: {(set, what, scale, clock): rows}
for s in PV["sets_stage_A"]:
    n = s["name"]; tau = PV["friction_times"][s["friction"]]; c, nom = s["clocks"], s["nominal"]
    if n == "A85-G-85": c, nom = arm["A85"]["clocks"], arm["A85"]["nominal_clock"]
    if n == "A40-G-40": c, nom = arm["A40"]["clocks"], arm["A40"]["nominal_clock"]
    if n == "A85-G-40": c, nom = arm["A85"]["clocks_at_040"], arm["A85"]["nominal_clock_at_040"]
    if isinstance(nom, str): nom = DF["nominal_clocks"][n]
    plan[n] = dict(cell=cellof[s["arm"]], law=s["law"], ps=tau["ps"], tau=tau["tau"], clocks=c, nominal=nom, kappa=PV["contact"]["kappa"])
    if n == "A85-G-40": continue                                             # the same rows as A40-G-40 (design file: A40_is_A85)
    own = next(x for x in ME["sets"] if x["name"] == n)["chosen_clock"]
    for x in c: want[n, "tune", 0.0, x] = 2; want[n, "tune", 1.0, x] = 16
    for x in {nom, own}: want[n, "test", 1.0, x] = 128; want[n, "test", 2.0, x] = 128
    if s.get("bridge_to_round_1"):
        for b in range(4): want[n, "bridge%d" % b, 0.0, nom] = 2
        want[n, "r1noise", 1.0, nom] = 128; want[n, "r1noise", 0.0, nom] = 2  # the noise-free pair here is an extra of the driver, not asked for
    if n == "A85-G-85": want[n, "kappa1", 0.0, nom] = 2; want[n, "kappa1", 1.0, nom] = 128; want[n, "finetune", 0.0, nom] = 2; want[n, "finetune", 1.0, nom] = 16; want[n, "finetest", 1.0, nom] = 128
B1 = PV["stage_B"]["B1_part_VI"]
for d in "ND":
    for law in "MG":
        n = "P6%s-%s" % (d, law); q = B1["designs"][d]; b = B1["bit_levels_on_the_source_side_S_gate"]; plan[n] = dict(cell=dict(lengths=[136.056, 85.290, 136.056], g_c=0.0, l_c=0.0, levels={"Ss": [b["bit0"], b["bit1"]]}, clock={"T": 1.0}, form="P", stack=[5, 5, 5]), law=law, ps=0.85, tau=3.4359, clocks=[q["clock"]], nominal=q["clock"], J=q["drift_J"], R=0.0)
        want[n, "tune", 0.0, q["clock"]] = 2; want[n, "tune", 1.0, q["clock"]] = 16; want[n, "test", 1.0, q["clock"]] = 128

A, B = everything("rows"), everything("b_rows"); D = dict(A); D.update(B); rows = list(D.values()); got = collections.Counter(k[:4] for k in D)
print("rows: stage A %d, part B1 %d, together %d; batches %d\n" % (len(A), len(B), len(D), len(got)))
ok(dict(got) == want, "every batch the plan asks for is there with its number of rows, and no other batch", "missing or other: %s" % sorted(set(want.items()) ^ set(got.items())) if dict(got) != want else "%d batches" % len(want))
pairs_ok = all(sorted((k[4], k[5]) for k in D if k[:4] == b) == [(p, a) for p in range(n // 2) for a in "AB"] for b, n in got.items()); ok(pairs_ok, "pairs numbered from 0, both arms of every pair, no row twice")
print("       tuning rows with noise per clock 16 = 8 pairs; test rows 128 = 64 pairs = 1,024 counted slots")

# ------------------------------------------------------------------------------------------------ seeds, widths, labels
noisy = [r for r in rows if r["scale"]]; free = [r for r in rows if not r["scale"]]; seeds = [r["seed"] for r in noisy]
ok(all(r["seed"] is None and r["W_um"] is None and r["noise_sigma_nm"] is None for r in free), "%d rows without noise have no seed, no width, no smoothing" % len(free)); ok(len(set(seeds)) == len(seeds), "%d rows with noise, %d different seeds" % (len(noisy), len(set(seeds))), "from %d to %d" % (min(seeds), max(seeds)))
NUM = {n: i for i, n in enumerate(("M220-M-85", "MC2-M-85", "M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40", "MC2-G-40", "A85-G-40", "P6N-M", "P6N-G", "P6D-M", "P6D-G"))}; KIND = {("tune", 1): 0, ("test", 1): 1, ("test", 2): 2, ("less", .5): 3, ("r1noise", 1): 4, ("kappa1", 1): 5, ("finetune", 1): 6, ("finetest", 1): 7}
f = lambda r: 5000000000 + 20000000 * NUM[r["set"]] + 1000000 * KIND[r["what"], r["scale"]] + 10000 * plan[r["set"]]["clocks"].index(r["clock"]) + 10 * r["pair"] + "AB".index(r["arm"]); ok(all(f(r) == r["seed"] for r in noisy), "every seed is that of the formula in ROWS.md and ROWS_B.md")
old = set()
for p in glob.glob(os.path.join(os.path.dirname(BASE), "model", "second", "rows", "*.json")):
    if not os.path.basename(p).startswith("choice") and not p.endswith(".job.json"):
        old |= {r.get("seed") for r in (json.load(open(p, encoding="utf-8")).get("rows") or []) if isinstance(r, dict)}
ok(not old & set(seeds), "no seed of round 1's rows of this code is used again", "%d old seeds" % len(old - {None}))
ok(all(abs(r["W_um"] - 0.686 / r["scale"] ** 2) < 1e-12 for r in noisy), "width by noise scale 0.686 um / scale^2", collections.Counter((r["scale"], r["W_um"]) for r in noisy)); ok({r["what"] for r in noisy if r["scale"] == 2} == {"test"}, "scale 2 only in test rows")
lab = lambda r: (r["law"], r["friction_ps"]); ok(all(lab(r) == (plan[r["set"]]["law"], plan[r["set"]]["ps"]) for r in rows), "law and friction time of every row as the plan's set", collections.Counter((r["set"],) + lab(r) for r in rows))
kap = lambda r: {"kappa1": 1.0, "bridge0": 0.0, "bridge1": 0.0, "bridge3": 1.0}.get(r["what"], 0.45); ok(all(r["kappa"] == kap(r) for r in rows), "kappa 0.45, but 1 in kappa1 and bridge3 and 0 in bridge0 and bridge1", collections.Counter(r["kappa"] for r in rows)); print("       (kappa has no effect in the quarter cells of B1: g_c is 0 there)")
ok(all(r["noise_sigma_nm"] == (0.0 if r["what"] == "r1noise" else 15.0) for r in noisy), "smoothing 15 nm, 0 only in the rows with round 1's noise", collections.Counter((r["what"] == "r1noise", r["noise_sigma_nm"]) for r in noisy)); ok(all(r["k_edge_nm"] == (0.0 if r["what"] == "bridge0" else 10.0) for r in rows), "edge of K 10 nm, sharp only in bridge0")
std = {"M220": 480, "MC2": 558, "A85": 518, "A40": 518}; cells = lambda r: 240 if r["set"].startswith("P6") else std[r["set"].split("-")[0]] * (2 if r["what"].startswith("fine") else 1); ok(all(r["cells"] == cells(r) for r in rows), "number of cells: 480, 558, 518 (arms), 240 (quarter cell), 1036 in T9", collections.Counter(r["cells"] for r in rows))
print("       cell size: " + ", ".join("%s %.4f nm" % (n, 2 * sum(cellof[n]["lengths"]) / std[n]) for n in ("M220", "MC2", "A85")) + ", quarter %.4f nm" % (357.402 / 240))

# ------------------------------------------------------------------------------------------------ files: definitions of the sets, runs, times, hashes
H = J(SEC, "hashes.json"); mine = ME["files"]; order = {}; allok = True; runs = []
for folder in ("rows", "b_rows"):
    for p in sorted(glob.glob(os.path.join(SEC, folder, "*.json"))):
        b = os.path.basename(p); sha = hashlib.sha256(open(p, "rb").read()).hexdigest(); x = J(p); key = folder + "/" + b
        if b.startswith("choice"):
            order[x["set"], "choice"] = x["written"]; continue
        rec = H.get(key, {}).get("sha256"); allok &= sha == mine.get(b) and (rec is None or rec == sha); rep.setdefault("files", {})[key] = dict(sha256=sha, same_as_at_the_first_recount=sha == mine.get(b), in_the_drivers_list=rec is not None, finished=x["finished"])
        for s, v in x["sets"].items():
            q = plan[s]; c = q["cell"]; t = [v["law"] == q["law"], v["tau"] == q["tau"], v["friction_ps"] == q["ps"], [float(a) for a in v["lengths"]] == [float(a) for a in c["lengths"]], v["gc"] == c["g_c"], v["lc"] == c["l_c"], {g: [float(a) for a in l] for g, l in v["levels"].items()} == {g: [float(a) for a in l] for g, l in c["levels"].items()}, v["clock"] == c["clock"], v["form"] == c["form"],
                 v["clocks"] == q["clocks"], v["nominal"] in (q["nominal"], None), v["kappa"] == 0.45, [float(a) for a in v.get("stack", (5, 5, 5))] == [5.0, 5.0, 5.0], v.get("J", 0.0) == q.get("J", 0.0), v.get("R", 0.0) == 0.0]
            if not all(t):
                ok(False, "definition of %s in %s" % (s, b), t)
        kinds = {r["what"] for r in x["rows"]}
        for s in x["sets"]:
            for k in kinds:
                a = order.setdefault((s, k), [x["finished"], x["finished"]]); a[0], a[1] = min(a[0], x["finished"]), max(a[1], x["finished"])
        for i in x["runs"]:
            runs.append((b, i));
        ok(x["read_ends"] == READ_ENDS and x["slot"] == SLOT and x["slots"] == 17, "%s: read ends, slot, 17 slots; %d rows, finished %s" % (key, len(x["rows"]), x["finished"]))
ok(allok, "every row file has the hash that the first recount saw; those in the driver's hashes.json have that hash too", "%d files, %d of them in hashes.json" % (len(rep["files"]), sum(v["in_the_drivers_list"] for v in rep["files"].values())))
rb = open(os.path.join(SEC, "ROWS_B.md"), encoding="utf-8").read(); ok(all(v["sha256"] in rb for k, v in rep["files"].items() if k.startswith("b_rows")), "the hashes of the 8 files of B1 stand in ROWS_B.md")
print("\nsets as defined in the files are the plan's and the design file's (law, tau, friction time, lengths, g_c, l_c, levels of both bits, clock electrodes, form, clocks, stack, drift, series contact): no 'definition' line above says FAILED")
ok(all(i["m"] >= i["m_needed"] and i["nsteps"] * i["dt"] > 16 * SLOT + 54.864 and abs(i["dt"] * i["m"] - 0.5 / 0.24735) < 1e-9 for _, i in runs), "%d runs: time step short enough, last read end inside the run, half a carrier period = m steps" % len(runs), collections.Counter((i["m"], round(i["dt"], 7)) for _, i in runs))
print("\norder in time (finished):")
for s in list(plan):
    if (s, "tune") in order:
        t, c, e = order[s, "tune"], order[s, "choice"], order[s, "test"]; ok(t[1] <= c < e[0], "%s: tuning rows %s, choice frozen %s, first test file %s" % (s, t[1][11:], c[11:], e[0][11:]))

# ------------------------------------------------------------------------------------------------ frozen choice against the recount's own
print(); w = 0.0
for s in ME["sets"] + ME["B1"]:
    if s["name"] == "A85-G-40": continue
    p = os.path.join(SEC, "b_rows" if s["name"].startswith("P6") else "rows", "choice_%s.json" % s["name"]); x = J(p)["clocks"]; res = []
    for why, clk in (("own choice", s["chosen_clock"] or s["nominal_clock"]), ("nominal", s["nominal_clock"])):
        if why not in x: continue
        c = next(c for c in s["clocks"] if c["clock"] == clk); a = x[why]["axes"]; res.append(x[why]["clock"] == clk and x[why]["read_end"] == c["read_end"])
        for i, o in enumerate(("SUM", "CARRY", "OR")):
            w = max(w, abs(math.remainder(a["th_" + "SCO"[i]] - c["axis_deg"][o], 360)), abs(a["c_" + "SCO"[i]] - c["threshold"][o]), abs(a["m_" + "SCO"[i]] - c["margin"][o]))
    tested = sorted({k[3] for k in D if k[0] == s["name"] and k[1] == "test"}); ok(all(res) and tested == sorted({v["clock"] for v in x.values()}), "%s: frozen clocks %s and read ends = mine; test rows ran at %s" % (s["name"], {k: (v["clock"], v["read_end"]) for k, v in x.items()}, tested))
ok(w < 1e-9, "axes, thresholds and margins in the frozen files = the recount's", "largest difference %.1e" % w)

# ------------------------------------------------------------------------------------------------ inside the rows
z = lambda v: np.array([[[np.nan if q is None else q for q in p] for p in s] for s in v], float) @ np.array([1, 1j]); d1 = d2 = 0.0; miss = 0
for r in rows:
    R, L, Z = z(r["Z_ends"]["right"]), z(r["Z_ends"]["left"]), z(r["Z"]); y = R if r["set"].startswith("P6") else (R - L) / 2; m = np.isfinite(Z) & np.isfinite(y); d1 = max(d1, np.abs(y - Z)[m].max() if m.any() else 0.0); miss += int((np.isfinite(Z) != np.isfinite(y)).sum())
    if not r["lost"]:
        d2 = max(d2, abs(max(r["umax_slots"]) - r["umax"]), abs(min(r["density_min_slots"]) - r["density_min"]))
ok(d1 < 2e-12 and miss == 0, "the stored output Z is the odd part (right - left)/2 of the two ends, or the right end of the quarter cell", "largest difference %.1e" % d1); ok(d2 < 1e-5, "largest speed and lowest density of a row = extremes of its slots (last slot's rest included)", "largest difference %.1e" % d2)
lost = [r for r in rows if r["lost"]]; ok(all((r["lost_at"] is not None) == r["lost"] for r in rows), "lost and lost_at agree"); print("\nlost rows: %d" % len(lost), dict(collections.Counter((r["set"], r["what"], r["scale"], r["clock"]) for r in lost)))
for r in lost:
    s, t = divmod(r["lost_at"], SLOT); s = int(s); R, L = z(r["Z_ends"]["right"]), z(r["Z_ends"]["left"]); fin = [(k, READ_ENDS[e]) for k in range(17) for e in range(5) if np.isfinite(R[k, e]) and np.isfinite(L[k, e]) and k * SLOT + READ_ENDS[e] >= r["lost_at"]]
    print("   %s %.3f scale %g pair %d arm %s: at %.2f = %.2f of slot %d (bit %d); largest speed %.4f, lowest density %.4f up to then; finite phasors that end after the loss: %d" % (r["set"], r["clock"], r["scale"], r["pair"], r["arm"], r["lost_at"], t, s, PAIRS_AB[s]["AB".index(r["arm"])], r["umax"], r["density_min"], len(fin)))
rep["lost"] = [dict(set=r["set"], clock=r["clock"], scale=r["scale"], pair=r["pair"], arm=r["arm"], lost_at=r["lost_at"], umax=r["umax"], density_min=r["density_min"]) for r in lost]
print("\n%d tests, %d failed   %s" % (*tests, time.strftime("%Y-%m-%d %H:%M:%S"))); json.dump(rep, open(os.path.join(HERE, "check_rows.json"), "w", encoding="utf-8"), indent=1)
