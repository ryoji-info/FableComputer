# -*- coding: utf-8 -*-
"""Every stored arm row of part 2 against the plan and c2_ROWS3.md: names (each once), number of rows, arm, clock, friction, width, contact, noise strength, seed (formula in notes.md, all different, none used before),
levels, order of the points, start values, words.  Written from the plan and c2_ROWS3.md; reads the JSON files only.   -> logs\\c2_rows_check.txt
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import collections
import glob
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROWS = os.path.join(HERE, "rows"); LOG = []; BAD = []


def say(t):
    LOG.append(t); print(t, flush=True)


def need(ok, what):
    if not ok:
        BAD.append(what)


def rows(p):
    out = []
    for f in sorted(glob.glob(os.path.join(ROWS, p))):
        def no(x):
            raise ValueError(f + ": " + x)
        d = json.load(open(f, encoding="utf-8"), parse_constant=no); need(d["read_ends"] == [38.864, 42.864, 46.864] and d["code"] == "second", f + " head"); out += [dict(r, file=os.path.basename(f)) for r in d["rows"]]
    return out


CLOCK = {("A85", 0.85): 0.185, ("A85", 0.4): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.4): 0.375}; S = {"ACC-85": 6, "ACC-40": 7, "SER-85": 8, "SER-40": 9, "Q1-85": 10, "Q1-40": 11, "Q2-85": 12, "Q2-40": 13, "Q3-85": 14, "Q3-40": 15, "Q3G-85": 16, "Q3G-40": 17, "Q3S-85": 18, "Q3S-40": 19}
seeds = collections.Counter(); names = collections.Counter(); total = 0; lost = []


def common(r, slots):
    f = r["friction_ps"]; w = r["W_over_W0"]; sc = r["noise_scale"]; e = r["file"] + " " + str((r["set"], r["kind"], sc, r.get("group"), r.get("arm")))
    need(abs(r["clock"] - CLOCK[r["arm_type"], f]) < 1e-12, e + " clock"); need(abs(r["g_c"] - 0.5279 / w) < 1e-12, e + " contact"); need((sc == 0) == (r["seed"] is None), e + " seed without noise"); need(sc == 0 or abs(r["W_um_noise"] - 0.686 * w / sc ** 2) < 1e-12, e + " noise strength"); need(len(r["lam"]) == slots == len(r["y"]) and all(len(y) == 3 for y in r["y"]), e + " slots"); need(min(r["lam"]) >= 0 and max(r["lam"]) <= 1, e + " levels")
    need(r["lost"] == (r["lost_at"] is not None), e + " lost")
    if r["lost"]:
        lost.append(e + " lost at %.1f" % r["lost_at"])


# ---- the analogue sets
W = {0.7: {"A": 1.2088, "B": 0.7912}, 0.5: {"A": 1.0, "B": 1.0}}; CASES = dict(Q2=[(0.7, 1), (0.7, -1), (0.5, 1)], Q3=[(0.7, 1), (0.5, 1)], Q3G=[(0.7, 1)], Q3S=[(0.7, 1)]); VAR = dict(Q2=2, Q3=2, Q3G=1, Q3S=1); READS = dict(Q2=(1, 8, 8), Q3=(1, 40, 8), Q3G=(1, 4, None), Q3S=(1, 40, 8)); GR = dict(Q2=11, Q3=5, Q3G=9, Q3S=5)
for name in ("Q3-85", "Q3-40", "Q3G-85", "Q3G-40", "Q3S-85", "Q3S-40", "Q2-85", "Q2-40"):
    R = rows("c2_%s_[0-9]*.json" % name); q = name.split("-")[0]; f = {"85": 0.85, "40": 0.4}[name.split("-")[1]]; total += len(R); by = collections.defaultdict(dict); done = 0; plan = 0
    for r in R:
        common(r, 17); need(r["set"] == name and r["friction_ps"] == f and r["arm_type"] == ("A85S" if q == "Q3S" else "A85"), name + " set, friction, arm"); need((r["w"], r["sign_B"]) == CASES[q][r["case_index"]] and r["W_over_W0"] == W[r["w"]][r["arm"]], name + " case or width"); k = (name, r["case_index"], r["variant"], r["noise_scale"], r["group"], r["arm"]); names[k] += 1; by[r["case_index"], r["variant"], r["noise_scale"]][r["group"], r["arm"]] = r
        if r["seed"] is not None:
            seeds[r["seed"]] += 1; need(r["seed"] == 7000000000 + 10000000 * S[name] + 1000000 * r["noise_scale"] + 100000 * (2 * r["case_index"] + (r["variant"] == "uncorrected")) + 10 * r["group"] + (r["arm"] == "B"), name + " seed formula")
    X = np.linspace(-1, 1, GR[q])
    for ci in range(len(CASES[q])):
        for v in ("corrected", "uncorrected")[:VAR[q]]:
            for sc in (0, 1, 2):
                if READS[q][sc] is None:
                    continue
                n = GR[q] ** 2 * READS[q][sc]; ng = math.ceil(n / 16); plan += 2 * ng; G = by.get((ci, v, sc), {}); done += len(G)
                if len(G) != 2 * ng:
                    need(not G, "%s case %d %s scale %d: %d of %d arm rows" % (name, ci, v, sc, len(G), 2 * ng)); continue
                pts = collections.Counter(); num = collections.defaultdict(list); last = None
                for g in range(ng):
                    a, b = G[g, "A"], G[g, "B"]; need(a["counted"] == b["counted"] and a["read_no"] == b["read_no"] and not a["counted"][0], name + " counted")
                    for j in range(17):
                        need(np.abs(X - a["x"][j]).min() < 1e-9 and np.abs(X - b["x"][j]).min() < 1e-9, name + " input not on the grid"); need(j == 0 or (a["x"][j] != a["x"][j - 1] and b["x"][j] != b["x"][j - 1]), name + " an input does not change")
                        if a["counted"][j]:
                            p = (round(a["x"][j], 6), round(b["x"][j], 6)); num[p].append(a["read_no"][j]); pts[p] += 1
                need(len(pts) == GR[q] ** 2 and set(pts.values()) == {READS[q][sc]} and all(v_ == list(range(READS[q][sc])) for v_ in num.values()), "%s case %d %s scale %d: reads per point" % (name, ci, v, sc))
    say("%s: %d of %d arm rows" % (name, done, plan))
for name in ("Q1-85", "Q1-40"):
    R = rows("c2_%s_[0-9]*.json" % name); total += len(R); n = collections.Counter(r["noise_scale"] for r in R); X = np.linspace(-1, 1, 21)
    for r in R:
        common(r, 17); names[name, r["noise_scale"], r["group"]] += 1; need(r["W_over_W0"] == 1.0 and r["arm_type"] == "A85" and all(np.abs(X - x).min() < 1e-9 for x in r["x"]) and all(a != b for a, b in zip(r["x"], r["x"][1:])) and r["counted"] == [False] + [True] * 16, name + " inputs")
        if r["seed"] is not None:
            seeds[r["seed"]] += 1; need(r["seed"] == 7000000000 + 10000000 * S[name] + 1000000 * r["noise_scale"] + 10 * r["group"], name + " seed formula")
    say("%s: %d, %d, %d arm rows without noise, at scale 1, at scale 2 (planned 8 as an addition, 128, 64)" % (name, n[0], n[1], n[2])); need(not R or (n[1], n[2]) in ((128, 64), (128, 0)), name + " number of rows")
# ---- the sets with stored state
seq = [int(c) for c in "001011000101001101000010"]
for name in ("ACC-85", "ACC-40", "SER-85", "SER-40"):
    arms = "ab" if name.startswith("ACC") else "abc"; T = rows("c2_tune_%s_*.json" % name); R = rows("c2_%s_[0-9]*.json" % name); total += len(T) + len(R); by = collections.defaultdict(dict); words = []
    for r in T + R:
        sc, st, kind, g, i = r["noise_scale"], r["s_stage"], r["kind"], r["group"], arms.index(r["arm"]); common(r, dict(tune=17, words=17, toggle=25, hold=25, hold_96=97)[kind]); names[name, kind, sc, st, g, r["arm"]] += 1; by[kind, sc, st][g, r["arm"]] = r; need(r["W_over_W0"] == 1.0 and r["arm_type"] == "A85" and r["lam"] == [float(b) for b in r["bits"]], name + " width or levels")
        if r["seed"] is not None:
            seeds[r["seed"]] += 1; k = 1 + 2 * (sc - 1) + (st or 0); K, C = {"tune": (0, 0), "toggle": (k, 0), "words": (k, 0), "hold": (k + 4, 0), "hold_96": (9, sc - 1)}[kind]; need(r["seed"] == 7000000000 + 10000000 * S[name] + 1000000 * K + 100000 * C + 10 * g + i, name + " seed formula")
    t0, t1 = by["tune", 0, None], by["tune", 1, None]; need(len(t0) == len(t1) == 8 * len(arms) and all(t0[k]["bits"] == t1[k]["bits"] for k in t0), name + " tuning rows")
    for k, G in sorted(((k, v) for k, v in by.items() if k[0] != "tune"), key=str):
        kind, sc, st = k; ng = len(G) // len(arms); want = {"toggle": 32, "hold": 16, "hold_96": 4 if sc else 2, "words": 64}[kind]; say("%s %s, scale %d, s_stage %d: %d groups of %d%s" % (name, kind, sc, st, ng, want, "" if ng == want else "  NOT COMPLETE")); starts = 0
        for g in range(ng):
            q = [G[g, a] for a in arms]; n = len(q[0]["lam"])
            for key in ("stage_v", "stage_random", "stage_level", "stage_written"):
                need(all(x[key] == q[0][key] for x in q) and len(q[0][key]) == n, name + " record of the stage")
            if arms == "ab":
                starts += q[0]["bits"][0]; need(q[1]["bits"] == [0] + (seq if kind == "toggle" else [0] * (n - 1)), name + " b sequence"); need(q[0]["bits"][0] == q[0]["start_a"] == 1 - g % 2, name + " start of a")
            else:
                need([x["bits"][0] for x in q] == [0, 0, 0] and q[2]["bits"][1] == q[2]["bits"][9] == 0, name + " slot 0 or the first carry of a word"); words += [tuple(q[i]["bits"][s:s + 8]) for i in (0, 1) for s in (1, 9)]
        need(arms != "ab" or 2 * starts == ng, name + " starts")
    if words:
        w = np.array(words); say("%s: %d words, share of ones %.3f, bit by bit %s, different words %d of 256" % (name, len(words), w.mean(), np.round(w.mean(0), 2).tolist(), len(set(words))))
# ---- seeds against everything older
old = set()
for f in glob.glob(os.path.join(ROWS, "*.json")):
    if not os.path.basename(f).startswith("c2_"):
        old |= {r["seed"] for r in json.load(open(f, encoding="utf-8")).get("rows", []) if r.get("seed") is not None}
need(max(seeds.values(), default=1) == 1, "a noise seed is used twice"); need(not old & set(seeds), "a noise seed of part 1 is used again"); need(max(names.values(), default=1) == 1, "a row name occurs twice")
say("%d arm rows in the counted sets, %d noise seeds, all different: %s; none of the %d seeds of part 1's rows among them: %s; every row name once: %s" % (total, len(seeds), max(seeds.values(), default=1) == 1, len(old), not old & set(seeds), max(names.values(), default=1) == 1)); say("rows lost: %s" % (lost or "none")); say("points that do not agree with the plan or c2_ROWS3.md: %s" % (sorted(set(BAD))[:20] or "none"))
open(os.path.join(HERE, "logs", "c2_rows_check.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
