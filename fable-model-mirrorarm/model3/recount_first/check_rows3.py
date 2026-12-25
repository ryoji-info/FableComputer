# -*- coding: utf-8 -*-
"""check_rows3.py - step 4: the rows themselves against the plan (no new run). Every value looked at is counted.
Plan's values are typed here from PLAN3.md / plan3_values.json / PLAN2.md, not taken from the row files."""
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
looked, wrong = Counter(), Counter()
messages = []


def want(kind, got, expected, where="", tol=0.0):
    looked[kind] += 1
    if isinstance(expected, float) and isinstance(got, (int, float)):
        ok = abs(got - expected) <= tol
    else:
        ok = got == expected
    if not ok:
        wrong[kind] += 1
        if wrong[kind] <= 5:
            messages.append("WRONG %s: %s, expected %s  (%s)" % (kind, str(got)[:120], str(expected)[:120], where))


CLOCK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
TUNING = {"HS-85": (0.236, 0.260, 0.267), "HS-40": (0.338, 0.375, 0.380)}
LV0, LV1 = {"Si": -0.2, "SoL": 1.0, "SoR": 1.0}, {"Si": 1.0, "SoL": 0.2, "SoR": 0.2}
JOB = dict(code="first", law="G", read_ends=[38.864, 42.864, 46.864], slot=58.58, Tset=150.0, lengths_nm=[240.0, 60.0, 85.0], stack_nm=[5.0, 5.0, 5.0], k_edge_nm=10.0, noise_sigma_nm=15.0)
seeds, yhash = {}, {}
all_rows = Counter()
listed = {}
for md in ("ROWS3.md", "c2_ROWS3.md"):
    for line in open(os.path.join(FIRST, md), encoding="utf-8"):
        m = re.match(r"\| `((?:rows|c2_rows)\\[^`]+|c2_held[^`]+)` \|.*\| ([0-9a-f]{64}) \|", line)
        if m:
            listed[m.group(1)] = m.group(2)
files = [("rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "rows")))] + [("c2_rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "c2_rows")))]
want("every row file is in the lists", sorted("%s\\%s" % f for f in files), sorted(k for k in listed if "held" not in k))
D = {}
for folder, f in files:
    p = os.path.join(FIRST, folder, f)
    want("SHA-256 of the file as listed", R.sha(p), listed.get("%s\\%s" % (folder, f)), f)
    rows = R.Rows(p)
    D[f] = rows
    job = rows.job
    strip = "HS" in f or "Q3S" in f
    for k, v in JOB.items():
        want("job: " + k, job[k], v, f)
    want("job: arm", job["arm"], "A85S" if strip else "A85", f)
    want("job: strip and slit", (job["strip_nm"], job["slit_nm"]), (60.0, 10.0) if strip else (0.0, 0.0), f)
    want("job: cells", job["cells"], 214, f)
    want("job: dx", job["dx_nm"], 2 * 385.0 / 214, f, 1e-9)
    want("job: dt", job["dt"], 1 / 0.247350 / 800, f, 1e-12)
    want("job: slots", job["slots"], 97 if "96" in f else 25 if re.search("(loop|twin)_ACC", f) else 17, f)
    fr = 0.85 if re.search(r"[-_]85", f) else 0.40
    for k, r in enumerate(rows.desc):
        where = r["tag"]
        want("row: friction time", (r["friction_ps"], r["tau"]), (fr, 3.4359 if fr == 0.85 else 1.6169), where)
        c = r["clock"]
        want("row: clock", c in TUNING.get(r["set"], (CLOCK["A85S" if strip else "A85", fr],)), True, where)
        want("row: electrodes of the clock", r["fast"], {"TL": -c, "TR": c}, where)
        want("row: form, contact length, exchange", (r["form"], r["lc"], r["kappa"]), ("V", 160.0, 0.45), where)
        want("row: levels of the bits", (r["lv0"], r["lv1"]), (LV0, LV1), where)
        w = r["W_over_W0"]
        if f.startswith("c2_Q") and not f.startswith("c2_Q1"):
            ww = {"0.7": (1.2088, 0.7912), "0.5": (1.0, 1.0)}[re.search(r"w(0\.\d)", f).group(1)][r["arm_number"]]
        else:
            ww = 1.0
        want("row: width over W0", w, ww, where)
        want("row: width in um", r["W"], 0.686 * ww, where, 1e-12)
        want("row: contact g_c = 0.5279 W0/W", r["gc"], 0.5279 / ww, where, 1e-4)
        want("row: number of levels", len(r["levels"]), job["slots"], where)
        lam = np.array(r["levels"])
        want("row: levels between 0 and 1", bool((lam >= 0).all() and (lam <= 1).all()), True, where)
        want("row: every slot read at the three read ends", bool(rows.ok[k].all()), True, where)
        want("row: not lost", rows.lost[k], False, where)
        all_rows["with noise" if r["noise_scale"] else "without noise"] += 1
        h = hashlib.sha256(rows.y[k].tobytes()).hexdigest()
        if r["noise_scale"]:
            want("seed used once", r["seed"] in seeds, False, "%s and %s" % (where, seeds.get(r["seed"])))
            seeds[r["seed"]] = where
            want("outputs of a row with noise appear once", h in yhash, False, "%s and %s" % (where, yhash.get(h)))
            yhash[h] = where
        else:
            want("seed 0 without noise", r["seed"], 0, where)
print("rows: %s, seeds %d, smallest %d, largest %d" % (dict(all_rows), len(seeds), min(seeds), max(seeds)))

# ---------------------------------------------------------------------------- rows per set, kind and noise scale (part 1)
SETNO = {"G3-85": 1, "G3-40": 2, "G7-85": 3, "G7-40": 4, "HS-85": 5, "HS-40": 6}
for name, n, kinds in (("G3-85", 3, ("random", "mode1", "mode2")), ("G3-40", 3, ("random", "mode1", "mode2")), ("G7-85", 7, ("random",)), ("G7-40", 7, ("random",)), ("HS-85", 2, ("random",)),
                       ("HS-40", 2, ("random",))):
    t = D["tune_%s.json" % name]
    clocks = TUNING.get(name, (CLOCK["A85", 0.85 if "85" in name else 0.40],))
    c = Counter((r["clock"], r["noise_scale"], r["arm_number"]) for r in t.desc)
    want("tuning: rows per clock, noise scale and arm", dict(c), {(q, s, a): 8 for q in clocks for s in (0, 1) for a in range(n)}, name)
    seqs = []
    for q in clocks:
        g0, g1 = R.groups(t, t.find(noise_scale=0, clock=q), n), R.groups(t, t.find(noise_scale=1, clock=q), n)
        for a, b in zip(g0, g1):
            want("tuning: with and without noise carry the same bits", [t.desc[k]["levels"] for k in a], [t.desc[k]["levels"] for k in b], name)
        seqs.append([t.desc[k]["levels"] for g in g0 for k in g])
    want("tuning: the clocks carry the same bits", all(s == seqs[0] for s in seqs), True, name)
    bits_seen = {tuple(x) for x in seqs[0]}
    for kd in kinds:
        for s in (1, 2):
            fn = "%s%s%d_%s.json" % (kd, "_" if kd != "random" else "", s, name)
            d = D[fn]
            G = 64 if kd == "random" else 32
            c = Counter((r["noise_scale"], r["twin_of_scale"], r["arm_number"], r["clock"]) for r in d.desc)
            nom = CLOCK["A85S" if name[:2] == "HS" else "A85", 0.85 if "85" in name else 0.40]
            want("test: rows per noise scale and arm, at the nominal clock", dict(c), {(z, w, a, nom): G for z, w in ((s, None), (0, s)) for a in range(n)}, fn)
            no, nf = R.groups(d, d.find(noise_scale=s), n), R.groups(d, d.find(noise_scale=0), n)
            B = np.array([[R.bits_of(d, k) for k in g] for g in no])                                # group, arm, slot
            for a, b in zip(no, nf):
                want("test: twin carries the same bits", [d.desc[k]["levels"] for k in a], [d.desc[k]["levels"] for k in b], fn)
            for k in [k for g in no for k in g]:
                r = d.desc[k]
                kn = {"random": 1, "mode1": 2, "mode2": 3}[kd]
                ck = clocks.index(r["clock"])
                want("seed as the rule in ROWS3.md says", r["seed"], 5000000000 + 100000000 * SETNO[name] + 10000000 * kn + 1000000 * ck + 100000 * (s - 1) + 100 * r["group"] + r["arm_number"], r["tag"])
            if kd == "random":
                b = B[:, :, :]
                f1 = b.mean()
                z = (f1 - 0.5) * 2 * math.sqrt(b.size)
                pm = 2 * b - 1
                neigh = (pm[:, :, 1:] * pm[:, :, :-1]).mean() * math.sqrt(pm[:, :, 1:].size)
                arms = max(abs((pm[:, i] * pm[:, j]).mean()) * math.sqrt(pm[:, 0].size) for i in range(n) for j in range(i))
                want("random bits: share of ones, neighbouring slots, pairs of arms within 4 standard errors", bool(max(abs(z), abs(neigh), arms) < 4), True, "%s: %.2f %.2f %.2f" % (fn, z, neigh, arms))
                print("%-22s ones %.4f (%.2f standard errors), neighbouring slots %.2f, pairs of arms at most %.2f" % (fn, f1, z, neigh, arms))
            else:
                p, ab = B[:, 2], B[:, :2]
                if kd == "mode1":
                    want("mode 1: p changes every slot", bool((p[:, 1:] != p[:, :-1]).all()), True, fn)
                    ch = (ab[:, :, 1:] != ab[:, :, :-1]).any(axis=1)                               # at the start of slot k+1 a or b changes
                    places = [k + 1 for k in range(16) if ch[:, k].any()]
                    want("mode 1: a and b are held for two slots", places, [k for k in range(1, 17) if k % 2 == places[0] % 2], fn)
                    print("%-22s a, b change at the start of the slots %s; p of slot 1: %s" % (fn, places, dict(Counter(p[:, 1].tolist()))))
                else:
                    ch = [k + 1 for k in range(16) if (p[:, k + 1] != p[:, k]).any()]
                    al = [k + 1 for k in range(16) if (p[:, k + 1] != p[:, k]).all()]
                    want("mode 2: p changes every 4 slots, in every group", (ch, al), ([1, 5, 9, 13], [1, 5, 9, 13]), fn)
                    c1 = (ab[:, :, 1:] != ab[:, :, :-1]).any(axis=1).mean()
                    print("%-22s p changes at the start of the slots %s; a new pair (a, b) that differs from the last one in %.3f of the slots (new random bits every slot: 0.75 expected)" % (fn, ch, c1))
                combos = Counter(zip(ab[:, 0, 1:].ravel().tolist(), ab[:, 1, 1:].ravel().tolist(), p[:, 1:].ravel().tolist()))
                want("program modes: all 8 combinations of a, b, p occur", len(combos), 8, fn)
            tup = [tuple(x) for g in B for x in [tuple(map(tuple, g))]]
            want("test: no group has the bits of another group", len(set(tup)), len(tup), fn)

# ------------------------------------------------------------------------------------------------------- analogue rows
grid = lambda n: [round(-1 + 2 * i / (n - 1), 6) for i in range(n)]
for ft, fr in (("85", 0.85), ("40", 0.40)):
    base = 50000000 if ft == "40" else 0
    d = D["c2_Q1_%s.json" % ft]
    want("Q1: rows per noise scale", dict(Counter((r["noise_scale"], r["twin_of_scale"]) for r in d.desc)), {(1, None): 128, (2, None): 64, (0, 1): 128, (0, 2): 64}, ft)
    x = np.array([r["x_of_slot"] for r in d.desc if r["noise_scale"]])
    want("Q1: x is one of the 21 values", sorted(set(np.round(x, 6).ravel().tolist())), grid(21), ft)
    want("Q1: slots 1 to 16 are counted", all(r["counted"] == [0] + [1] * 16 for r in d.desc), True, ft)
    ch = (x[:, 1:] != x[:, :-1]).mean()
    cnt = np.array(list(Counter(np.round(x[:, 1:], 6).ravel().tolist()).values()))
    print("Q1 %s: x differs from the slot before in %.4f of the slots; reads per value of x: %d to %d (chi square %.1f for 20 degrees of freedom)" % (ft, ch, cnt.min(), cnt.max(), ((cnt - cnt.mean()) ** 2 / cnt.mean()).sum()))
    want("Q1: x changes in every slot", float(ch), 1.0, ft)
    for s in (1, 2):
        a, b = d.find(noise_scale=s), d.find(noise_scale=0, twin_of_scale=s)
        want("Q1: twins carry the same inputs", [d.desc[k]["levels"] for k in a], [d.desc[k]["levels"] for k in b], ft)
    cases = {"Q2": (("w0.7p_cor", "w0.7p_unc", "w0.7m_cor", "w0.7m_unc", "w0.5p_cor", "w0.5p_unc"), 11, {0: 1, 1: 8, 2: 8}), "Q3": (("w0.7_cor", "w0.7_unc", "w0.5_cor", "w0.5_unc"), 5, {0: 1, 1: 40, 2: 8}),
             "Q3n": (("w0.7_cor",), 9, {0: 1, 1: 4}), "Q3S": (("w0.7_cor",), 5, {0: 1, 1: 40, 2: 8})}
    for q, (names, m, per) in cases.items():
        for ci, cn in enumerate(names):
            fn = "c2_%s_%s_%s.json" % (q, ft, cn)
            d = D[fn]
            sg = -1 if "m_" in cn else 1
            vr = "corrected" if cn.endswith("cor") else "uncorrected"
            for r in d.desc:
                want("analogue: weight, sign, variant as the file's name", (r["w"], r["sign_B"], r["variant"]), (0.7 if "0.7" in cn else 0.5, sg, vr), r["tag"])
            want("analogue: noise scales", sorted({r["noise_scale"] for r in d.desc}), sorted(per), fn)
            for s, reads in per.items():
                g = R.groups(d, d.find(noise_scale=s), 2)
                pts = Counter()
                nums = []
                same_as_before = 0
                order = []
                for a, b in g:
                    ra, rb = d.desc[a], d.desc[b]
                    want("analogue: arms A and B are counted in the same slots", (ra["counted"], ra["read_number"]), (rb["counted"], rb["read_number"]), ra["tag"])
                    want("analogue: slot 0 is not counted", ra["counted"][0], 0, ra["tag"])
                    xa, xb = ra["x_of_slot"], rb["x_of_slot"]
                    for k in range(17):
                        if k:
                            same_as_before += (xa[k] == xa[k - 1]) + (xb[k] == xb[k - 1])
                        if ra["counted"][k]:
                            pts[round(xa[k], 6), round(xb[k], 6)] += 1
                            nums.append(ra["read_number"][k])
                            order.append((round(xa[k], 6), round(xb[k], 6)))
                    if s:
                        for r in (ra, rb):
                            part = {"Q2": 2, "Q3": 3, "Q3n": 4, "Q3S": 5}[q]
                            want("seed as the rule in c2_ROWS3.md says", r["seed"], 8000000000 + 100000000 * part + base + 1000000 * ci + 200000 * s + 10 * r["group"] + r["arm_number"], r["tag"])
                want("analogue: every point of the grid the planned number of times", dict(pts), {(p, z): reads for p in grid(m) for z in grid(m)}, "%s scale %d" % (fn, s))
                want("analogue: read numbers 0, 1, 2 ... in order", nums, list(range(m * m * reads)), fn)
                want("analogue: both inputs change from slot to slot", same_as_before, 0, "%s scale %d" % (fn, s))
                for rep in range(reads):
                    want("analogue: every repetition holds every point once", len(set(order[rep * m * m:(rep + 1) * m * m])), m * m, fn)
                want("analogue: the points do not come in the order of the grid", order[:m * m] != sorted(order[:m * m]), True, fn)

# ---------------------------------------------------------------------------------------------------------- loop rows
SEQ = [int(c) for c in "001011000101001101000010"]                              # Part V, Appendix A.9, looked up in part5.md
units = []
for name, n, setno in (("ACC-85", 2, 6), ("ACC-40", 2, 6), ("SER-85", 3, 7), ("SER-40", 3, 7)):
    base = 50000000 if "40" in name else 0
    t = D["c2_tune_%s.json" % name]
    want("loop tuning: rows per noise scale and arm", dict(Counter((r["noise_scale"], r["arm_number"]) for r in t.desc)), {(s, a): 8 for s in (0, 1) for a in range(n)}, name)
    for a, b in zip(R.groups(t, t.find(noise_scale=0), n), R.groups(t, t.find(noise_scale=1), n)):
        want("loop tuning: the same bits with and without noise", [t.desc[k]["levels"] for k in a], [t.desc[k]["levels"] for k in b], name)
    plan = Counter()
    if n == 2:
        for s in (1, 2):
            for q in (0, 1):
                plan["toggle", s, q], plan["hold", s, q] = 32, 16
            plan["hold_96", s, 1] = 4
    else:
        for s in (1, 2):
            for q in (0, 1):
                plan["words", s, q] = 64
    have = Counter()
    wordset = []
    for fn in ["c2_loop_%s.json" % name] + (["c2_loop96_%s.json" % name] if n == 2 else []):
        d = D[fn]
        for i, g in enumerate(d.groups_info):
            m = [n * i + a for a in range(n)]
            B = [R.bits_of(d, k) for k in m]
            if g["noise_scale"]:
                have[g["kind"], g["noise_scale"], g["s_stage"]] += 1
            S = d.slots
            want("loop: the register is set by the stage, the others by the input", [d.desc[k]["level_set_by"] for k in m], (["stage", "input"] if n == 2 else ["input", "input", "stage"]), d.desc[m[0]]["tag"])
            if n == 2:
                want("ACC: a of slot 0 is the start value", B[0][0], g["start"], d.desc[m[0]]["tag"])
                want("ACC: b follows the plan", B[1], [0] + SEQ if g["kind"] == "toggle" else [0] * S, d.desc[m[1]]["tag"])
                want("ACC: start values alternate or are half and half", g["start"] in (0, 1), True)
            else:
                want("SER: slot 0 is a = b = c = 0", [B[0][0], B[1][0], B[2][0]], [0, 0, 0], d.desc[m[0]]["tag"])
                want("SER: c = 0 in the slots 1 and 9", [B[2][1], B[2][9]], [0, 0], d.desc[m[2]]["tag"])
                want("SER: a and b are the two words", [B[0][1:9], B[1][1:9], B[0][9:17], B[1][9:17]], [g["words"][0][0], g["words"][0][1], g["words"][1][0], g["words"][1][1]], d.desc[m[0]]["tag"])
                if g["noise_scale"]:
                    wordset += [sum(b << j for j, b in enumerate(w)) for pair in g["words"] for w in pair]
            if g["noise_scale"]:
                units.append(g["stage_unit_normal"])
                kn = {"toggle": 1, "words": 1, "hold": 3, "hold_96": 5}[g["kind"]] + (g["s_stage"] if g["kind"] != "hold_96" else 0)
                for a, k in enumerate(m):
                    want("seed as the rule in c2_ROWS3.md says", d.desc[k]["seed"], 8000000000 + 100000000 * setno + base + 1000000 * kn + 200000 * g["noise_scale"] + 10 * g["number"] + a, d.desc[k]["tag"])
    want("loop: groups per kind, noise scale and s_stage", dict(have), dict(plan), name)
    if n == 2:
        st = Counter((g["kind"], g["noise_scale"], g["s_stage"], g["start"]) for fn in ("c2_loop_%s.json" % name, "c2_loop96_%s.json" % name) for g in D[fn].groups_info if g["noise_scale"])
        want("ACC: half of the rows start with a = 1", all(st[k[:3] + (0,)] == st[k[:3] + (1,)] for k in st), True, name)
    else:
        w = np.array(wordset)
        print("%s: %d words, mean %.1f (127.5 expected, standard error %.1f), different values %d of 256" % (name, len(w), w.mean(), 73.9 / math.sqrt(len(w)), len(set(wordset))))
u = np.concatenate([np.array(x) for x in units])
print("stage's random numbers: %d, mean %+.4f (standard error %.4f), standard deviation %.4f (standard error %.4f), fourth moment %.3f (3 expected), different rows %d of %d" % (
    len(u), u.mean(), 1 / math.sqrt(len(u)), u.std(), 1 / math.sqrt(2 * len(u)), (u ** 4).mean() / u.var() ** 2, len({tuple(x) for x in units}), len(units)))
want("stage's random numbers look like standard normal ones", bool(abs(u.mean()) < 4 / math.sqrt(len(u)) and abs(u.std() - 1) < 4 / math.sqrt(2 * len(u))), True)
want("stage: no row of random numbers is used twice", len({tuple(x) for x in units}), len(units))

# ----------------------------------------------------------------------------------------------- tables, times, hashes
tabs = {f: json.load(open(os.path.join(FIRST, f), encoding="utf-8")) for f in ("c2_tables.json", "c2_tables_strip.json")}
sh = {f: R.sha(os.path.join(FIRST, f)) for f in ("c2_tables.json", "c2_tables_strip.json", "c2_cases.json")}
import datetime  # noqa: E402

mt = lambda p: datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")
print("times: c2_held_raw.json %s, c2_tables.json %s, strip tables %s, held x %s, cases %s" % tuple(mt(os.path.join(FIRST, f)) for f in ("c2_held_raw.json", "c2_tables.json", "c2_tables_strip.json", "c2_held_x.json", "c2_cases.json")))
first_end = min((d.raw["time"], d.raw["seconds_on_the_card"], f) for f, d in D.items() if f.startswith("c2_Q"))
print("first analogue row file written %s after %.0f s on the card (%s)" % first_end)
for f, d in D.items():
    if f.startswith("c2_Q"):
        want("analogue files name the hash of the frozen tables", d.job["tables_sha256"], sh["c2_tables_strip.json" if "Q3S" in f else "c2_tables.json"], f)
        want("analogue files name the hash of the frozen cases", d.job["cases_sha256"], sh["c2_cases.json"], f)
        start = datetime.datetime.strptime(d.raw["time"], "%Y-%m-%d %H:%M:%S") - datetime.timedelta(seconds=d.raw["seconds_on_the_card"])
        want("analogue rows were started after the tables and cases were written", start > datetime.datetime.fromtimestamp(max(os.path.getmtime(os.path.join(FIRST, x)) for x in ("c2_tables.json", "c2_tables_strip.json", "c2_cases.json"))), True, f)
for name in ("ACC-85", "ACC-40", "SER-85", "SER-40"):
    cut = os.path.join(FIRST, "c2_cut_%s.json" % name)
    for f in [f for f in D if f.startswith("c2_loop") and name in f]:
        want("loop files name the hash of the cut file", D[f].job["cut_sha256"], R.sha(cut), f)
        start = datetime.datetime.strptime(D[f].raw["time"], "%Y-%m-%d %H:%M:%S") - datetime.timedelta(seconds=D[f].raw["seconds_on_the_card"])
        want("loop rows were started after the cut file was written", start >= datetime.datetime.fromtimestamp(int(os.path.getmtime(cut))), True, "%s %s %s" % (f, start, mt(cut)))
    print("cut file %s written %s, tuning rows %s, loop rows %s" % (name, mt(cut), D["c2_tune_%s.json" % name].raw["time"], D["c2_loop_%s.json" % name].raw["time"]))
for name in SETNO:
    cut = os.path.join(FIRST, "cut_%s.json" % name)
    cj = json.load(open(cut, encoding="utf-8"))
    for f in [f for f in D if f.endswith("_%s.json" % name) and not f.startswith(("tune", "c2_"))]:
        start = datetime.datetime.strptime(D[f].raw["time"], "%Y-%m-%d %H:%M:%S") - datetime.timedelta(seconds=D[f].raw["seconds_on_the_card"])
        want("test rows of part 1 were started after the cut file was written", start >= datetime.datetime.fromtimestamp(int(os.path.getmtime(cut)) - 1), True, "%s %s %s" % (f, start, mt(cut)))
print()
for x in messages:
    print(x)
print("\n%-95s %9s %9s" % ("looked at", "values", "wrong"))
for k in looked:
    print("%-95s %9d %9d" % (k, looked[k], wrong[k]))
print("%-95s %9d %9d" % ("together", sum(looked.values()), sum(wrong.values())))
