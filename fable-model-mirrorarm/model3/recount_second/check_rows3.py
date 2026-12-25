# -*- coding: utf-8 -*-
"""Step 4, by the books: every stored arm row of round 3 (second code) against the plan: numbers of rows, names, seeds, bits, inputs, levels, widths, friction time, clock, noise width, the stage, the loops.
The formulas of the seeds are written from the text of second\\notes.md, everything else from PLAN3.md.  No function of the driver is used."""
import collections, glob, json, math, os, time

import numpy as np

import reader3 as R

T0 = time.time()
res = []


def test(what, ok, note=""):
    res.append((bool(ok), what, note))
    print("%s  %s%s" % ("ok    " if ok else "FAILED", what, "" if note == "" else "   [%s]" % note))


rows, files = R.load("*_[0-9][0-9].json")
print(time.strftime("%Y-%m-%d %H:%M:%S"), len(rows), "arm rows in", len(files), "files")
MAIN = R.MAIN
by = collections.defaultdict(list)
for r in rows:
    r["fam"] = "replay" if r["file"].startswith("c2_replay") else "plain" if r["file"].startswith("c2_plain") else "loop" if r["file"].startswith("c2_loop") else "ref" if r["file"].startswith("ref") else "table" if r["file"].startswith("c2_table") else "zero" if r["file"].startswith("c2_zero") else "set"
    by[r["fam"]].append(r)
print("   families:", {k: len(v) for k, v in by.items()})
SET = by["set"]

# ------------------------------------------------------------------------------------------------ numbers of rows
want = collections.Counter()
for f in ("85", "40"):
    for s, arms in (("G3-", 3), ("G7-", 7)):
        for sc in (0, 1):
            want[s + f, "tune", sc, None] = 8 * arms
        for sc in (1, 2):
            want[s + f, "random", sc, None] = 64 * arms
            if arms == 3:
                want[s + f, "program_mode_1", sc, None] = want[s + f, "program_mode_2", sc, None] = 32 * 3
    for sc in (0, 1):
        want["HS-" + f, "tune", sc, None] = 8 * 2 * 3
        want["ACC-" + f, "tune", sc, None], want["SER-" + f, "tune", sc, None] = 16, 24
    for sc in (1, 2):
        want["HS-" + f, "random", sc, None] = 64 * 2
        for ss in (0, 1):
            want["ACC-" + f, "toggle", sc, ss], want["ACC-" + f, "hold", sc, ss], want["SER-" + f, "words", sc, ss] = 32 * 2, 16 * 2, 64 * 3
        want["ACC-" + f, "hold_96", sc, 1] = 4 * 2
got = collections.Counter((r["set"], r["kind"], r["noise_scale"], r.get("s_stage")) for r in SET if r["kind"] != "analogue")
extra = {k: v for k, v in got.items() if k not in want}
test("rows of the sets 2.1 to 2.3: exactly the numbers of the plan, in %d batches" % len(want), all(got[k] == v for k, v in want.items()))
test("the only rows beyond the plan there: 2 groups of the 96-slot hold without noise per set", extra == {("ACC-85", "hold_96", 0, 0): 4, ("ACC-40", "hold_96", 0, 0): 4}, str(extra))
A = [r for r in SET if r["kind"] == "analogue"]
reads = collections.Counter()
points = collections.defaultdict(collections.Counter)
G = collections.defaultdict(dict)
for r in A:
    G[r["set"], r["case_index"], r["variant"], r["noise_scale"], r["group"]][r["arm"]] = r
for (s, c, v, sc, g), d in G.items():
    a = d["A"]
    for k in range(17):
        if a["counted"][k]:
            points[s, c, v, sc][(round(a["x"][k], 6),) if s.startswith("Q1") else (round(a["x"][k], 6), round(d["B"]["x"][k], 6))] += 1
plan = {}
for f in ("85", "40"):
    for sc, n in ((1, 128), (2, 64)):
        plan["Q1-" + f, 0, "corrected", sc] = (21, None, n * 16)
    for c in (0, 1, 2):
        for v in ("corrected", "uncorrected"):
            for sc, n in ((0, 1), (1, 8), (2, 8)):
                plan["Q2-" + f, c, v, sc] = (121, n, 121 * n)
    for c in (0, 1):
        for v in ("corrected", "uncorrected"):
            for sc, n in ((0, 1), (1, 40), (2, 8)):
                plan["Q3-" + f, c, v, sc] = (25, n, 25 * n)
    for sc, n in ((0, 1), (1, 4)):
        plan["Q3G-" + f, 0, "corrected", sc] = (81, n, 81 * n)
    for sc, n in ((0, 1), (1, 40), (2, 8)):
        plan["Q3S-" + f, 0, "corrected", sc] = (25, n, 25 * n)
ok = all(len(points[k]) == p and sum(points[k].values()) == t and (n is None or set(points[k].values()) == {n}) for k, (p, n, t) in plan.items())
test("analogue sets: every point of every grid is read as often as the plan says, in %d batches; Q1 128 and 64 rows" % len(plan), ok)
test("the only analogue batches beyond the plan: 8 rows of Q1 without noise per friction time", sorted(set(points) - set(plan)) == [("Q1-40", 0, "corrected", 0), ("Q1-85", 0, "corrected", 0)])
grids = {"Q1": np.round(np.arange(-10, 11) * 0.1, 6), "Q2": np.round(np.arange(-5, 6) * 0.2, 6), "Q3": np.array([-1, -0.5, 0, 0.5, 1]), "Q3S": np.array([-1, -0.5, 0, 0.5, 1]), "Q3G": np.arange(-4, 5) * 0.25}
test("the inputs x are those of the plan's grids", all(np.isin(np.round(r["x"], 6), np.round(grids[r["set"].split("-")[0]], 6)).all() for r in A))
CASE = {("Q2", 0): (0.7, 1), ("Q2", 1): (0.7, -1), ("Q2", 2): (0.5, 1), ("Q3", 0): (0.7, 1), ("Q3", 1): (0.5, 1), ("Q3G", 0): (0.7, 1), ("Q3S", 0): (0.7, 1)}
test("weight and sign of every case", all((r["w"], r["sign_B"]) == CASE[r["set"].split("-")[0], r["case_index"]] for r in A if not r["set"].startswith("Q1")))

# ------------------------------------------------------------------------------------------------ names, seeds, double use
name = lambda r: (r["set"], r["kind"], r["arm_type"], r["W_over_W0"], r["friction_ps"], r["clock"], r["noise_scale"], r.get("s_stage"), r.get("case_index"), r.get("variant"), r.get("group"), r.get("arm"), r.get("level_index"), r["fam"])
test("every arm row has a name of its own", len({name(r) for r in rows}) == len(rows))
N = [r for r in rows if r["noise_scale"]]
sd = collections.Counter(r["seed"] for r in N if r["fam"] != "replay")
test("every seed of a row with noise is used once (replay rows apart)", max(sd.values()) == 1, "%d seeds from %d to %d" % (len(sd), min(sd), max(sd)))
test("rows without noise have no seed, rows with noise have one", all((r["seed"] is None) == (r["noise_scale"] == 0) for r in rows))
rp = [r["seed"] for r in by["replay"]]
test("the replay rows use seeds of loop rows of the same set, each once (they are meant to)", len(set(rp)) == len(rp) == 62 and set(rp) <= set(sd))
S = {"G3-85": 0, "G3-40": 1, "G7-85": 2, "G7-40": 3, "HS-85": 4, "HS-40": 5, "ACC-85": 6, "ACC-40": 7, "SER-85": 8, "SER-40": 9, "Q1-85": 10, "Q1-40": 11, "Q2-85": 12, "Q2-40": 13, "Q3-85": 14, "Q3-40": 15, "Q3G-85": 16, "Q3G-40": 17, "Q3S-85": 18, "Q3S-40": 19}
HSC = {0.85: [0.236, 0.26, 0.267], 0.4: [0.338, 0.375, 0.38]}


def formula(r, scale):
    s, k = r["set"], r["kind"].replace("replay_", "").replace("plain_", "")
    q = s.split("-")[0]
    C = 0
    if q in ("G3", "G7", "HS"):
        K = {"tune": 0, "random": scale, "program_mode_1": 2 + scale, "program_mode_2": 4 + scale}[k]
        C = HSC[r["friction_ps"]].index(r["clock"]) if q == "HS" else 0
    elif q == "ACC":
        K = 0 if k == "tune" else 9 if k == "hold_96" else 1 + 2 * (scale - 1) + r["s_stage"] + (4 if k == "hold" else 0)
        C = scale - 1 if k == "hold_96" else 0
    elif q == "SER":
        K = 0 if k == "tune" else 1 + 2 * (scale - 1) + r["s_stage"]
    else:
        K = scale
        C = 2 * r["case_index"] + (r["variant"] == "uncorrected") if q in ("Q2", "Q3") else 0
    return 7000000000 + 10000000 * S[s] + 1000000 * K + 100000 * C + 10 * r["group"] + r["arm_index"]


test("every seed is the one of the formula written down before the rows were run", all(r["seed"] == formula(r, r["noise_scale"]) for r in N))
old = set()
for p in glob.glob(os.path.join(R.ROWS2, "*.json")) + glob.glob(os.path.join(os.path.dirname(R.ROWS2), "b_rows", "*.json")):
    if "choice" not in os.path.basename(p):
        old |= {r["seed"] for r in json.load(open(p, encoding="utf-8"))["rows"] if r.get("seed") is not None}
test("no seed is one of round 2's stored rows of this code", not (set(sd) & old), "%d seeds of round 2, up to %d" % (len(old), max(old)))
h = collections.Counter(r["y"].tobytes() for r in N if r["fam"] != "replay")
test("no two rows with noise have the same outputs (no arm row stands twice under two names)", max(h.values()) == 1)
arm_order = {"G3": "abp", "G7": "abcdefg", "HS": "ab", "ACC": "ab", "SER": "abc"}
test("arm names and numbers", all(r["arm"] == (arm_order.get(r["set"].split("-")[0]) or "AB")[r["arm_index"]] for r in SET + by["loop"] + by["plain"] + by["replay"]))

# ------------------------------------------------------------------------------------------------ labels: width, friction time, clock, contact, noise width
FRI = {"85": 0.85, "40": 0.40}
CLK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
labelled = [r for r in rows if r["fam"] in ("set", "loop", "plain", "replay")]
strip = lambda r: r["set"].split("-")[0] in ("HS", "Q3S")
test("friction time and arm type of every row are those of its set", all(r["friction_ps"] == FRI[r["set"].split("-")[1]] and r["arm_type"] == ("A85S" if strip(r) else "A85") for r in labelled))
test("clock of every row: the nominal one (HS tuning rows: the three clocks of A3)", all(r["clock"] == CLK[r["arm_type"], r["friction_ps"]] or (r["set"].startswith("HS") and r["kind"] == "tune" and r["clock"] in HSC[r["friction_ps"]]) for r in labelled))
wid = lambda r: 1.0 if r["kind"] != "analogue" or r["set"].startswith("Q1") or r["w"] == 0.5 else (1.2088, 0.7912)[r["arm_index"]]
test("width of every arm", all(r["W_over_W0"] == wid(r) for r in labelled))
test("conductance of the contact g_c = 0.5279 W0/W in every row", all(abs(r["g_c"] - 0.5279 / r["W_over_W0"]) < 1e-15 for r in rows))
test("width of the noise: 0.686 um x W/W0 / scale^2, so the random terms carry scale x sqrt(W0/W)", all(abs(r["W_um_noise"] - 0.686 * r["W_over_W0"] / r["noise_scale"] ** 2) < 1e-15 for r in N) and all(r["W_um_noise"] is None for r in rows if not r["noise_scale"]))
test("cells and time step are the same in every run", len({(q["cells"], q["dt"]) for f in files.values() for q in f["runs"]}) == 1, str({(q["cells"], round(q["dt"], 9)) for f in files.values() for q in f["runs"]}))
c = math.sqrt(0.7) + math.sqrt(0.3)
print("        widths by the plan's rule: %.6f, %.6f; used 1.2088, 0.7912" % (2 * math.sqrt(0.7) / c, 2 * math.sqrt(0.3) / c))

# ------------------------------------------------------------------------------------------------ bits
bad = 0
for r in SET:
    q = r["set"].split("-")[0]
    if "bit_seed" not in r:
        continue
    sd1 = formula(r, r["noise_scale"] or 1)
    bad += r["bit_seed"] != sd1
    g = np.random.default_rng([sd1, 3])
    if r["kind"] == "program_mode_1":
        if r["arm"] == "p":
            s0 = int(g.integers(0, 2)); b = [(s0 + k) % 2 for k in range(17)]
        else:
            z = [int(v) for v in g.integers(0, 2, 9)]; b = [z[0]] + [z[1 + (k - 1) // 2] for k in range(1, 17)]
    elif r["kind"] == "program_mode_2" and r["arm"] == "p":
        s0 = int(g.integers(0, 2)); b = [1 - s0] + [s0 if (k - 1) // 4 % 2 == 0 else 1 - s0 for k in range(1, 17)]
    else:
        b = [int(v) for v in g.integers(0, 2, 17)]
    bad += b != r["bits"] or [float(v) for v in b] != r["lam"]
test("bits of every tuning, random and program row are those of the generator that was written down, and are the levels", bad == 0)
one = np.array([r["bits"] for r in SET if r["kind"] == "random"])[:, 1:]
test("random rows: share of ones", abs(one.mean() - 0.5) < 4 * 0.5 / math.sqrt(one.size), "%.4f of %d" % (one.mean(), one.size))
P = [r for r in SET if r["kind"].startswith("program") and r["arm"] == "p"]
ch = {k: {sum(r["bits"][i] != r["bits"][i - 1] for i in range(1, 17)) for r in P if r["kind"] == k} for k in ("program_mode_1", "program_mode_2")}
test("the program bit changes at 16 slots of a row in mode 1 and at 4 in mode 2", ch == {"program_mode_1": {16}, "program_mode_2": {4}}, str(ch))
pair = lambda rr: {(r["set"], r["group"], r["arm"], r["clock"]): r["bits"] for r in rr}
t0, t1 = (pair([r for r in SET if r["kind"] == "tune" and r["noise_scale"] == s]) for s in (0, 1))
test("the noise-free and the noisy tuning row of a group and arm have the same bits", t0 == t1 and len(t0) > 0, "%d pairs" % len(t0))

# ------------------------------------------------------------------------------------------------ analogue rows: levels from the frozen tables
tab = {}
for r in by["table"]:
    tab.setdefault((r["arm_type"], r["W_over_W0"], r["friction_ps"]), []).append(r)
tab = {k: R.Table(v) for k, v in tab.items()}
froz = {}
for f in ("c2_tables.json", "c2_tables_A85S.json"):
    x = json.load(open(os.path.join(R.SECOND, f), encoding="utf-8"))
    for t in x["tables"]:
        froz[t["arm_type"], t["W_over_W0"], t["friction_ps"]] = t
d = max(max(np.abs(np.array(froz[k]["u"]) - t.u).max(), np.abs(np.array(froz[k]["lambda"]) - t.lam).max(), abs(froz[k]["M"] - t.M), abs(froz[k]["theta_deg"] - t.theta)) for k, t in tab.items())
test("the frozen tables are the tables that the stored held rows give", set(froz) == set(tab) and d < 1e-12, "%d tables, largest difference %.1e" % (len(tab), d))
W = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}
worst = collections.defaultdict(float)
lin = 0.0
for r in A:
    q = r["set"].split("-")[0]
    x = np.array(r["x"], float)
    t = tab[r["arm_type"], r["W_over_W0"], r["friction_ps"]]
    if q == "Q1":
        want_l = t.inverse_smooth(x)
        l2 = t.inverse_linear(x)
    else:
        sgn = 1 if r["arm"] == "A" else r["sign_B"]
        if r["variant"] == "corrected":
            tt = [tab[r["arm_type"], v, r["friction_ps"]] for v in W[r["w"]]]
            a = (math.sqrt(r["w"]), math.sqrt(1 - r["w"]))
            D = sum(z.W * (z.P1 - z.P0) for z in tt); th = math.degrees(math.atan2(D.imag, D.real))
            GG = [z.W * z.M * math.cos(math.radians(z.theta - th)) / b for z, b in zip(tt, a)]
            gi = min(GG) / GG[r["arm_index"]]
            want_l, l2 = t.inverse_smooth(gi * sgn * x), t.inverse_linear(gi * sgn * x)
        else:
            want_l = l2 = (sgn * x + 1) / 2
    worst[q, r["variant"]] = max(worst[q, r["variant"]], float(np.abs(want_l - np.array(r["lam"])).max()))
    if r["variant"] == "corrected":
        lin = max(lin, float(np.abs(l2 - np.array(r["lam"])).max()))
test("lambda of every slot of every analogue row is Lambda_i(g_i s_i x), or (s_i x + 1)/2 if uncorrected", max(worst.values()) < 1e-12, "largest difference %.1e; %d rows, %d slots" % (max(worst.values()), len(A), sum(len(r["lam"]) for r in A)))
print("        by set:", {" ".join(k): "%.1e" % v for k, v in worst.items()}, "; with straight lines between the 41 levels in place of the smooth monotone curve lambda would differ by up to %.1e" % lin)
test("the levels lie between 0 and 1", all(min(r["lam"]) >= 0 and max(r["lam"]) <= 1 for r in rows))
clock = lambda s: time.mktime(time.strptime(s, "%Y-%m-%d %H:%M:%S"))
begun = {n: clock(f["finished"]) - sum(q["seconds"] for q in f["runs"]) for n, f in files.items()}
ft = {n: json.load(open(os.path.join(R.SECOND, n), encoding="utf-8"))["frozen_at"] for n in ("c2_tables.json", "c2_tables_A85S.json", "c2_cases.json")}
first = min(((begun[n], n) for n in files if n.startswith("c2_Q")))
test("tables and cases were frozen before the first analogue row was begun", all(clock(v) <= first[0] + 1 for v in ft.values()), "%s; first analogue rows (%s) begun not before %s" % (ft, first[1], time.strftime("%H:%M:%S", time.localtime(first[0]))))
print("        SHA-256: c2_tables.json %s, c2_tables_A85S.json %s, c2_cases.json %s" % tuple(R.sha(os.path.join(R.SECOND, n)) for n in ("c2_tables.json", "c2_tables_A85S.json", "c2_cases.json")))
fmt = lambda p: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))
test("the frozen files were not written again later (time of the file = time written inside)", all(abs(clock(fmt(os.path.join(R.SECOND, n))) - clock(v)) <= 2 for n, v in ft.items()))
nb = [np.array(d["A"]["x"]) for k, d in G.items() if not k[0].startswith("Q1")], [np.array(d["B"]["x"]) for k, d in G.items() if not k[0].startswith("Q1")]
same = sum(int(((a[1:] == a[:-1]) | (b[1:] == b[:-1])).sum()) for a, b in zip(*nb))
q1 = sum(int((np.array(r["x"])[1:] == np.array(r["x"])[:-1]).sum()) for r in A if r["set"].startswith("Q1"))
test("the inputs change from slot to slot: both inputs of the pairs, and x of Q1, in every slot", same == 0 and q1 == 0, "slots with an unchanged input: %d and %d" % (same, q1))
no = True
for key in {k[:4] for k in G if not k[0].startswith("Q1")}:
    seen = collections.Counter()
    for g in sorted(k[4] for k in G if k[:4] == key):
        a, b = G[key + (g,)]["A"], G[key + (g,)]["B"]
        for k in range(17):
            if a["counted"][k]:
                p = (a["x"][k], b["x"][k]); no &= a["read_no"][k] == seen[p] == b["read_no"][k]; seen[p] += 1
test("read_no counts the reads of a point in the order of the rows, so the first 8 per point are the first 8 that were run", no)

# ------------------------------------------------------------------------------------------------ stored state: the stage and the loops
B_SEQ = [int(ch_) for ch_ in "001011000101001101000010"]
L = [r for r in rows if r["fam"] in ("set", "loop") and r["set"][:3] in ("ACC", "SER") and r["kind"] != "tune"]
gr = collections.defaultdict(dict)
for r in L:
    gr[r["fam"], r["set"], r["kind"], r["noise_scale"], r["s_stage"], r["group"]][r["arm"]] = r
mine = {s["name"]: s for s in json.load(open(os.path.join(R.HERE, "recount3_second.json"), encoding="utf-8"))["sets"]}
e = collections.defaultdict(float)
cnt = collections.Counter()
starts = collections.Counter()
for (fam, s, kind, sc, ss, g), d in gr.items():
    arms = arm_order[s[:3]]
    rr = [d[a] for a in arms]
    n = len(rr[0]["lam"])
    for k in ("stage_v", "stage_random", "stage_level", "stage_written", "stage_seed"):
        cnt["the stage's record is not the same in all arm rows of a group"] += any(r[k] != rr[0][k] for r in rr)
    m = mine[s]
    v = R.along(sum(r["y"][:, MAIN] for r in rr), m["theta_deg"])
    sv, sr = np.array(rr[0]["stage_v"], float), np.array(rr[0]["stage_random"], float)
    e["stored v against my v from the stored outputs"] = max(e["stored v against my v from the stored outputs"], float(np.abs(v - sv).max()))
    seed0 = formula(rr[0], sc or 1)
    want_r = np.random.default_rng([seed0, 5]).standard_normal(n) * m["spread"] if ss else np.zeros(n)
    e["stored random number against the generator x my spread of the tuning rows"] = max(e["stored random number against the generator x my spread of the tuning rows"], float(np.abs(want_r - sr).max()))
    cnt["seed of the stage is not the written one"] += rr[0]["stage_seed"] != (seed0 if ss else None)
    lev = R.decode(v + sr, m["thresholds"])
    cnt["stored level is not the decision that the stored read gives"] += int((lev != np.array(rr[0]["stage_level"])).sum())
    w = [int(x == 1) for x in lev] if s.startswith("ACC") else [0 if k in (0, 8) else int(x >= 2) for k, x in enumerate(lev)]
    cnt["level written is not what the plan writes for that decision"] += int(w[:-1] != rr[0]["stage_written"][:-1]) + (rr[0]["stage_written"][-1] is not None)
    writ = rr[0] if s.startswith("ACC") else rr[2]
    cnt["level of the next slot is not the level written"] += int([float(x) for x in w[:-1]] != writ["lam"][1:])
    cnt["decisions looked at"] += n
    cnt["bits are not the levels"] += any([float(b) for b in r["bits"]] != r["lam"] for r in rr)
    if s.startswith("ACC"):
        b = rr[1]["bits"]
        nn = {"toggle": 25, "hold": 25, "hold_96": 97}[kind]
        cnt["b does not follow the plan"] += b != ([0] + (B_SEQ if kind == "toggle" else [0] * (nn - 1))) or n != nn
        cnt["start value"] += rr[0]["start_a"] != rr[0]["bits"][0]
        starts[s, kind, sc, ss, fam, rr[0]["bits"][0]] += 1
        a = [rr[0]["bits"][0]]
        for x in b[:-1]:
            a.append(a[-1] ^ x)
        cnt["ideal course"] += a != rr[0]["ideal_bits"] or b != rr[1]["ideal_bits"]
    else:
        for i in (0, 1):
            cnt["words are not those of the generator"] += rr[i]["bits"] != [0] + [int(x) for x in np.random.default_rng([formula(rr[i], sc or 1), 3]).integers(0, 2, 16)]
        cc = rr[2]["bits"]
        cnt["c is not 0 in the slots 0, 1 and 9"] += cc[0] != 0 or cc[1] != 0 or cc[9] != 0
        c = [0]
        for k in range(16):
            c.append(0 if k in (0, 8) else int(rr[0]["bits"][k] + rr[1]["bits"][k] + c[k] >= 2))
        cnt["ideal course"] += c != rr[2]["ideal_bits"] or n != 17
for k, x in e.items():
    test("stage: " + k, x < 1e-11, "largest difference %.1e" % x)
for k in list(cnt):
    if k != "decisions looked at":
        test("stage and loops, cases where %s: 0" % k, cnt[k] == 0, "" if cnt[k] == 0 else str(cnt[k]))
print("        groups with a loop: %d, slots decided: %d" % (len(gr), cnt["decisions looked at"]))
half = all(starts[s, k, sc, ss, "set", 1] == starts[s, k, sc, ss, "set", 0] == n for s in ("ACC-85", "ACC-40") for k, n, st in (("toggle", 16, (0, 1)), ("hold", 8, (0, 1)), ("hold_96", 2, (1,))) for sc in (1, 2) for ss in st)
test("half of the toggle rows, of the hold rows and of the 96-slot rows start with a = 1", half)
ch_t = [json.load(open(os.path.join(R.ROWS, "c2_choice_%s.json" % s), encoding="utf-8"))["written"] for s in ("ACC-85", "ACC-40", "SER-85", "SER-40")]
fl = min((begun[n], n) for n in files if n.startswith(("c2_ACC", "c2_SER", "c2_loop")))
test("thresholds of the loops were frozen before the first loop row was begun", max(map(clock, ch_t)) <= fl[0] + 1, "%s; first loop rows (%s) begun not before %s" % (max(ch_t), fl[1], time.strftime("%H:%M:%S", time.localtime(fl[0]))))

# ------------------------------------------------------------------------------------------------ the same rows run twice: loop against plain, loop against replay, tables against sets
K = {(r["set"], r["kind"], r["noise_scale"], r["s_stage"], r["group"], r["arm"], r["fam"]): r for r in rows if r["fam"] in ("loop", "plain", "replay") or (r["fam"] == "set" and r["set"][:3] in ("ACC", "SER"))}
dd, nn = 0.0, 0
for r in by["plain"]:
    x = K[r["set"], r["kind"][6:], 0, 0, r["group"], r["arm"], "loop"]
    dd = max(dd, float(np.abs(x["y"] - r["y"]).max())); nn += 1; assert x["lam"] == r["lam"]
test("loop rows without noise give the outputs of plain rows with the ideal bits", dd < 1e-11, "%d rows, largest difference %.1e" % (nn, dd))
dd, nn = 0.0, 0
for r in by["replay"]:
    x = K[r["set"], r["kind"][7:], 1, 1, r["group"], r["arm"], "set"]
    dd = max(dd, float(np.abs(x["y"] - r["y"]).max())); nn += 1; assert x["lam"] == r["lam"] and x["seed"] == r["seed"]
test("loop rows with noise give the outputs of plain rows with the levels that the stage wrote (so the arms really had these levels)", dd < 1e-11, "%d rows, largest difference %.1e" % (nn, dd))
dd = 0.0
for f in (0.85, 0.40):
    ref = [r for r in by["ref"] if r["arm_type"] == "A85" and r["friction_ps"] == f]
    for r in by["table"]:
        if r["arm_type"] == "A85" and r["friction_ps"] == f and r["W_over_W0"] == 1.0 and r["lam"][0] in (0.0, 1.0):
            x = [q for q in ref if q["bits"][:3] == [int(r["lam"][0])] * 3]
            dd = max(dd, float(np.abs(x[0]["y"][:3] - r["y"]).max())); assert x
test("held table rows of the standard arm at level 0 and 1 give the outputs of the reference rows with these bits", dd < 1e-11, "largest difference %.1e" % dd)

print("\n%s  tests %d, failed %d, %.0f s" % (time.strftime("%Y-%m-%d %H:%M:%S"), len(res), sum(not a for a, _, _ in res), time.time() - T0))
json.dump([dict(passed=a, what=b, note=c) for a, b, c in res], open(os.path.join(R.HERE, "check_rows3.json"), "w", encoding="utf-8"), indent=1)
