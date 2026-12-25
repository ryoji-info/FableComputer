# -*- coding: utf-8 -*-
"""Step 4: the rows themselves against the plan.  The expected rows are built here from common/plan_values.json (and, without a contact, from the rows that Part VI's package stores),
not with the driver's functions.  Every test prints "passed" or "FAILED" with its numbers.
usage: python -B -X utf8 check_rows.py"""
import collections
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

import reader as R
import recount as Q

HERE = os.path.dirname(os.path.abspath(__file__)); CONTACT = os.path.dirname(HERE); S2 = os.path.join(CONTACT, "second2"); ROWS = os.path.join(S2, "rows")
PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
PLAN = Q.PLAN; ADD = Q.ADD; bad = 0; RES = []


def tell(name, ok, text):
    global bad
    bad += not ok; RES.append(dict(name=name, passed=bool(ok), detail=text)); print("%-7s %s: %s" % ("passed" if ok else "FAILED", name, text), flush=True)


load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
rows, seen = Q.read_files()
MINE = load(HERE, "recount_second.json"); chosen = {(s["design"], s["R"], s["law"], s["noise_rule"]): s["chosen_clock"] for s in MINE["sets"]}
thermal_wrong = {(s["design"], s["R"], s["law"], s["noise_rule"]): any(t["wrong"][o] for t in s["test"] if t["noise_scale"] == 1 for o in R.OUTPUTS) for s in MINE["sets"]}

# ================================================================ 1  files
table = dict(re.findall(r"\| `rows/((?:less|test|tune)_\d\d\.json)` \|[^|]*\|[^|]*\|[^|]*\| ([0-9a-f]{64}) \|", open(os.path.join(S2, "ROWS.md"), encoding="utf-8").read()))
tell("hashes of the row files", table == seen, "%d files, SHA-256 as in ROWS.md" % len(seen))
diff = 0; times = {}
for f in seen:
    d = load(ROWS, f); j = load(ROWS, f.replace(".json", ".job.json")); times[f] = d["finished"]; assert len(j["rows"]) == len(d["rows"])
    diff += sum(any(q[k] != r[k] for k in q) for q, r in zip(j["rows"], d["rows"]))
    assert (d["cells"], d["m"], d["m"] >= d["m_need"]) == (240, 1751, True) and abs(d["slot"] - 14.49 / (576.62e-9 / 2.3312e6 * 1e12)) < 1e-12, f      # the slot of Part VI's own rows of this code
tell("rows as asked for", diff == 0, "%d rows; every stored row carries the values of the job file, %d differ; all batches 240 cells, 1751 steps per half period, step short enough" % (len(rows), diff))
ch = load(ROWS, "choice.json"); order = max(v for k, v in times.items() if k.startswith("tune")) < ch["written"] < min(v for k, v in times.items() if k.startswith("test")) and max(v for k, v in times.items() if k.startswith("test")) < min(v for k, v in times.items() if k.startswith("less"))
tell("order in time", order, "last tuning file finished %s, choice.json written %s, first test file finished %s, last one %s, first file of step 4b %s" % (
    max(v for k, v in times.items() if k.startswith("tune")), ch["written"], min(v for k, v in times.items() if k.startswith("test")), max(v for k, v in times.items() if k.startswith("test")), min(v for k, v in times.items() if k.startswith("less"))))

# ================================================================ 2  the expected rows
stored = {}                                                         # rows without a contact, as the package stores them (form "density")
where = dict(D_tune=("D", 0.06, "tune"), D_test=("D", 0.06, "test"), C_tune=("N", 0.14, "tune"), C_test=("N", 0.14, "test"), N_tune=("N", 0.12, "tune"), N_test=("N", 0.12, "test")); PK = {}
for f in ("second.json", "second_next.json"):
    for r in load(PKG, "control", "source_rows", f)["rows"]:
        g = where[r["group"]]; stored[g + (r["mult"], r["row"], r["arm"])] = r["seed"] if r["mult"] else None
        z = np.array(r["Z"], float); PK[g + (r["mult"], r["row"], r["arm"])] = (z[..., 0] + 1j * z[..., 1], r["umax"], r["noise"], r["bits"], r["s0"], r["s1"], r["J"])
HELD = {d: PLAN["designs"][d]["held_clocks"] for d in "ND"}
want = {}
for s in ADD["sets_with_noise"]:
    d, R0, law, rule = s["design"], s["R"], s["law"], s["rule"]; key = (d, R0, law, rule); c0 = chosen[key]
    A = ADD["noise_size_rule_A"]["second"] if rule == "A" else ADD["noise_sizes_rule_B"]["%g" % R0 + (" law %g" % law if law else "")]["second"]
    J = 0.0 if d == "N" else PLAN["designs"]["D"]["J_second"]
    dd, a, r, e = "ND".index(d), "BA".index(rule), ADD["contact_index"]["%g" % R0], ADD["law_index_e"]["%g" % law]

    def put(clock, what, scale, pair, seedA):
        for i, arm in enumerate("AB"):
            k = key + (clock, what, scale, pair, arm); assert k not in want
            want[k] = (None if seedA is None else seedA + i, scale * A, J)
    if R0 == 0:                                                     # stored rows with their stored seeds
        lists = {}
        for (dz, c, what, m, p, arm), q in stored.items():
            if dz == d and arm == "A":
                lists.setdefault((c, what, m), []).append((p, q))
        for c in s["clocks"]:
            put(c, "tune", 0, 0, None)
            for p, q in sorted(lists[c, "tune", 1]):
                put(c, "tune", 1, p, q)
        for m in s["test_multiples"]:
            v = sorted(lists[c0, "test", m]); assert len(v) == {1: 64, 2: 64, 3: 32, 4: 32}[m]
            for p, q in v:
                put(c0, "test", m, p, q)
        continue
    for c in s["clocks"]:
        put(c, "tune", 0, 0, None)
        for p in range(1, ADD["tuning_pairs"]["thermal"] + 1):
            put(c, "tune", 1, p, 9000000 + 100000 * (2 * dd + a) + 10000 * r + 1000 * HELD[d].index(c) + 40000000 * e + 10 * p)
    if s.get("tuning_rows_only"):
        continue
    base = 10000000 + 100000 * dd + 10000 * r + 40000000 * e
    for m in PLAN["test_pairs"]["noise_multiples_with_a_contact"]:
        for p in range(1, ADD["test_pairs_both_codes"][str(m)] + 1):
            put(c0, "test", m, p, base + 2000 * m + 10 * p)
    if thermal_wrong[key]:                                          # step 4b: only where the thermal test rows show a wrong output
        for x in ADD["step_4b"]["noise_scales"]:
            for p in range(1, ADD["step_4b"]["pairs"] + 1):
                put(c0, "less", x, p, base + 2000 + 6000000 * ADD["step_4b"]["index_w"]["%g" % x] + 10 * p)
full = lambda r: (r["design"], r["R"], r["law"], r["rule"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"])
have = {full(r): r for r in rows}
tell("no row twice", len(have) == len(rows), "%d rows, %d different names" % (len(rows), len(have)))
miss, extra = [k for k in want if k not in have], [k for k in have if k not in want]
tell("rows of the plan", not miss and not extra, "%d rows expected (tuning %d, test %d, step 4b %d), %d stored; missing %d, not in the plan %d; the test rows stand at the clock that my own reading chooses, step 4b at exactly the %d sets with a wrong output at the plain noise size"
     % (len(want), *[sum(k[5] == w for k in want) for w in ("tune", "test", "less")], len(have), len(miss), len(extra), sum(thermal_wrong.values())))
ds = [k for k in want if k in have and have[k]["seed"] != want[k][0]]; dn = [k for k in want if k in have and abs(have[k]["noise"] - want[k][1]) > 1e-15]; dj = [k for k in want if k in have and have[k]["J"] != want[k][2]]
tell("seed of every row", not ds, "%d noisy rows against the formulas of the plan or the package's stored seeds, %d differ" % (sum(v[0] is not None for v in want.values()), len(ds)))
tell("noise size of every row", not dn, "%d rows against scale x A_n of plan_values.json, %d differ" % (len(want), len(dn)))
tell("drift of every row", not dj, "J = 0 or 0.059611, %d differ" % len(dj))
cnt = collections.Counter(k[:7] for k in have); per = collections.Counter((k[5], k[6], n) for k, n in cnt.items())
tell("rows per set, clock and noise scale", set(per) == {("tune", 0, 2), ("tune", 1, 16), ("test", 1, 128), ("test", 2, 128), ("test", 3, 64), ("test", 4, 64), ("less", 0.5, 128), ("less", 0.25, 128)}, "; ".join("%s %g x: %d rows in each of %d groups" % (w, x, n, k) for (w, x, n), k in sorted(per.items(), key=str)))

# ================================================================ 3  seeds
s = [r["seed"] for r in rows if r["scale"]]
tell("every seed once", len(s) == len(set(s)) and all((r["seed"] is None) == (r["scale"] == 0) for r in rows), "%d noisy rows, %d different seeds; the %d rows without noise have none" % (len(s), len(set(s)), len(rows) - len(s)))
tune, test = {r["seed"] for r in rows if r["what"] == "tune" and r["scale"]}, {r["seed"] for r in rows if r["what"] != "tune"}
tell("tuning and test seeds apart", not tune & test, "%d tuning seeds, %d seeds of test rows and step 4b, common: %d" % (len(tune), len(test), len(tune & test)))
big, nf = set(), 0


def walk(x):
    if isinstance(x, dict):
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)
    elif isinstance(x, int) and not isinstance(x, bool) and x >= 100000:
        big.add(x)


for dp, _, fs in os.walk(PKG):
    for f in fs:
        if f.endswith(".json"):
            walk(load(dp, f)); nf += 1
big |= {x + 1 for x in big}                                       # a stored seed base stands for arm A and, one higher, arm B
new = {r["seed"] for r in rows if r["scale"] and r["R"] != 0}; rest = set()
for x in load(CONTACT, "second", "raw", "rest.json")["rows"]:
    rest |= {v for k, v in x.items() if "seed" in k and isinstance(v, int)}
tell("new seeds are new", not new & big and not new & rest, "%d seeds of rows with a contact against every whole number of 100,000 or more in the %d .json files of the package (%d numbers): %d common; against the %d seeds of step 2: %d common" % (len(new), nf, len(big), len(new & big), len(rest), len(new & rest)))

# ================================================================ 4  failed rows
fin = all(np.isfinite(r["Z"]).all() and all(math.isfinite(r[k]) for k in ("umax", "umax_x0", "umax_run", "density_min")) and all(math.isfinite(v) for v in r["umax_slot"]) for r in rows)
low = min(rows, key=lambda r: r["density_min"]); n = sum(bool(r["failed"]) for r in rows)
tell("failed rows", n == 0 and fin and low["density_min"] > 1e-6, "%d rows marked as failed; all numbers finite: %s; smallest density of any row %.4f (%s, clock %.3f, noise %g x)" % (n, fin, low["density_min"], low["set"], low["clock"], low["scale"]))
e1 = max(abs(max(r["umax_slot"]) - r["umax"]) for r in rows); e2 = [r for r in rows if r["umax_run"] != r["umax"]]
tell("largest fluid speed of a row", e1 == 0, "equals the largest of its 17 slots in all rows (largest difference %.1e); the short piece after slot 16 raises it in %d rows" % (e1, len(e2)))

# ================================================================ 5  bits and arms, from the waves
NF = {full(r)[:5] + (r["arm"],): r["Z"] for r in rows if r["scale"] == 0}; bits = dict(A=np.array([p[0] for p in R.PAIRS]), B=np.array([p[1] for p in R.PAIRS])); worst = 0.0
for k, Z in NF.items():
    b = bits[k[5]][1:]
    for j in range(2):
        z = Z[1:, j]; m0, m1 = z[b == 0].mean(), z[b == 1].mean(); worst = max(worst, max(np.abs(z[b == 0] - m0).max(), np.abs(z[b == 1] - m1).max()) / abs(m1 - m0))
tell("bits of the noise-free rows", worst < 0.5, "%d rows: the wave of every counted slot lies at the mean wave of its own bit; largest distance %.3f of the distance between the two bit states (read ends 38.864 and 42.864)" % (len(NF), worst))
dev = {}; swap = 0; order_ = []
for r in rows:
    if r["scale"]:
        k = full(r)[:5]; own, oth = NF[k + (r["arm"],)], NF[k + ("B" if r["arm"] == "A" else "A",)]
        dev[full(r)] = r["Z"] - own
        a, b = (np.abs(r["Z"] - own)[1:, :2] ** 2).sum(), (np.abs(r["Z"] - oth)[1:, :2] ** 2).sum(); u = (np.abs(own - oth)[1:, :2] ** 2).sum()
        swap += b < a; order_.append((b - a) / u)
tell("arms of the noisy rows", swap <= 5, "%d of %d noisy rows lie nearer to the noise-free wave of the other arm; mean of (distance to the other arm - to the own arm) over the distance between the arms %.3f (expected 1), smallest %.2f" % (swap, len(dev), np.mean(order_), min(order_)))

# ================================================================ 6  the contact value, from the waves: held states of the same code without noise
H = {}
for f, one in ((os.path.join(CONTACT, "second", "held_second.json"), True), (os.path.join(S2, "held2_second.json"), False)):
    for r in load(f)["rows"]:
        lw = r.get("law", 0) or 0; c = r.get("cells", 240)
        if c == 240 and r.get("variant", "main") == "main":                                      # not the other forms of the source end that the morning ran at 0 and 57.2 ohm um
            H[r["design"], r.get("R", r.get("contact")), lw, round(r["clock"], 3), r.get("bit")] = np.array(r["Z"], float)[:, 0] + 1j * np.array(r["Z"], float)[:, 1]
far = near_ = 0; worst = (0, None); nearest = {}
for k, Z in NF.items():
    d, R0, law, rule, c, arm = k; b = bits[arm][1:]; z = [Z[1:, 1][b == i].mean() for i in (0, 1)]
    own = [H.get((d, R0, law, round(c, 3), i)) for i in (0, 1)]
    if own[0] is None:
        far += 1; continue
    e = max(abs(z[i] - own[i][1]) for i in (0, 1)) / abs(own[0][1]); near_ += 1; worst = max(worst, (e, k), key=lambda t: t[0])
    cand = {(q[1], q[2]): max(abs(z[i] - H[q[0], q[1], q[2], q[3], i][1]) for i in (0, 1)) for q in H if q[0] == d and q[3] == round(c, 3) and q[4] == 0}
    s_ = sorted(cand.items(), key=lambda t: t[1]); nearest[k] = (s_[0][0] == (R0, law), s_[1][1] / max(s_[0][1], 1e-12), len(cand), s_[0], s_[1])
tell("contact of the noise-free rows", all(v[0] for v in nearest.values()) and near_ > 0, "%d rows compared with the held states of the same code (%d without a held state at the clock): the held state with the nearest waves among %s contacts and laws is the row's own in %d; largest distance to it %.4f of the wave (%s); the second nearest is at least %.1f times as far"
     % (near_, far, "/".join(map(str, sorted({v[2] for v in nearest.values()}))), sum(v[0] for v in nearest.values()), worst[0], worst[1], min(v[1] for v in nearest.values())))
# the noisy rows: mean deviation from the noise-free wave of the same contact, bit by bit, in units of its chance
sp = {}
for k, v in dev.items():
    sp.setdefault(k[:7], []).append(v)
sig = {k: math.sqrt(np.mean([np.abs(v[1:, 1]) ** 2 for v in q])) for k, q in sp.items()}; t = []; amp = []
for k, v in dev.items():
    b = bits[k[8]][1:]; q = sig[k[:7]]
    t.append(max(abs(v[1:, 1][b == i].mean()) / (q / math.sqrt((b == i).sum())) for i in (0, 1))); amp.append((math.sqrt(np.mean(np.abs(v[1:, 1]) ** 2)) / q, k))
exp_ = math.sqrt(math.log(2 * len(t)))
tell("contact of the noisy rows", max(t) < exp_ + 1.0, "%d noisy rows: largest mean deviation of a bit state from the noise-free pair of the same set and clock is %.2f times its chance (about %.2f expected as the largest of so many)" % (len(t), max(t), exp_))
tell("noise of the single rows", 0.4 < min(amp)[0] and max(amp)[0] < 1.8, "size of the noise in the wave, row by row, over that of its group: %.2f to %.2f" % (min(amp)[0], max(amp)[0]))

# ================================================================ 7  the noise size, from the waves
lin = []; g = collections.defaultdict(dict)
for k, v in sig.items():
    An = [r["noise"] for r in rows if full(r)[:7] == k][0]; g[k[:4]][k[4:]] = v / An
for k, v in g.items():
    x = [q for (c, w, m), q in v.items() if c == chosen[k]]; lin.append((max(x) / min(x), k, len(x)))
tell("noise in the wave against the noise size", max(lin)[0] < 1.35, "wave noise per unit of source noise at the chosen clock, over all noise scales of a set: largest over smallest at most %.3f (%s)" % (max(lin)[0], max(lin)[1]))
kk = {}
for k, v in g.items():
    if k[3] == "A":
        a = np.sqrt(np.mean([q ** 2 for (c, w, m), q in v.items()])); b = np.sqrt(np.mean([q ** 2 for (c, w, m), q in g[k[:3] + ("B",)].items() if w == "tune"])); kk[k] = a / b
tell("noise rule A against rule B", all(abs(x - 1) < 0.1 for x in kk.values()), "wave noise per unit of source noise on the tuning rows, rule A over rule B: " + ", ".join("%g ohm um %.3f" % (k[1], x) for k, x in kk.items()))
same = max(np.abs(NF[k] - NF[k[:3] + ("B",) + k[4:]]).max() for k in NF if k[3] == "A")
tell("noise-free pairs of rule A and rule B", same < 1e-12, "the same contact and clock run twice: largest difference of a phasor %.1e" % same)

# ================================================================ 8  no two rows with the same noise; rows without a contact repeat the package's noise
K = list(dev); V = np.array([dev[k][:, :].ravel() for k in K]); V = V / np.linalg.norm(V, axis=1)[:, None]; top = 0.0; pair = None
for i in range(0, len(K), 500):
    C = np.abs(V[i:i + 500].conj() @ V.T); C[np.arange(C.shape[0]), i + np.arange(C.shape[0])] = 0; m = np.unravel_index(C.argmax(), C.shape)
    if C[m] > top:
        top, pair = float(C[m]), (K[i + m[0]], K[m[1]])
ab = [abs(np.vdot(V[i], V[i + 1])) for i in range(0, len(K) - 1) if K[i][:8] == K[i + 1][:8]]
tell("no noise used twice", top < 0.9, "%d noisy rows, every two compared (%d pairs): largest overlap of their noise in the wave %.3f (1 = the same noise); arm A against arm B of one pair: mean %.3f, largest %.3f in %d pairs" % (len(K), len(K) * (len(K) - 1) // 2, top, np.mean(ab), max(ab), len(ab)))
ov = []; du = []; dz = []
for k in K:
    if k[1] == 0:
        q = PK[k[0], k[4], k[5], k[6], k[7], k[8]]; n0 = PK[k[0], k[4], "tune", 0, 0, k[8]][0]; w = (q[0] - n0).ravel(); ov.append(abs(np.vdot(w, dev[k].ravel())) / np.linalg.norm(w) / np.linalg.norm(dev[k]))
        assert abs(q[2] - have[k]["noise"]) < 1e-15 and list(q[3]) == list(bits[k[8]]) and (q[4], q[5]) == Q.LEVELS and q[6] == have[k]["J"], k
        du.append(have[k]["umax"] / q[1] - 1); dz.append(np.abs(have[k]["Z"] - q[0])[1:, 1].max())
tell("rows without a contact", min(ov) > 0.95, "%d noisy rows against the package's rows with the same seed (source_rows, density kept): overlap of the noise in the wave %.4f to %.4f; same noise size, bits, levels and drift; largest fluid speed %+.2f to %+.2f %%; largest difference of a phasor %.4f" % (len(ov), min(ov), max(ov), 100 * min(du), 100 * max(du), max(dz)))

# ================================================================ 9  the test rows and the frozen axes: only the frozen read end gives the driver's numbers
D = load(S2, "result_second.json"); hit = other = tot = 0
for sd in D["sets"]:
    k0 = (sd["design"], sd["R"], sd["law"], sd["noise_rule"]); c = sd["chosen_clock"]; A0, B0 = NF[k0 + (c, "A")], NF[k0 + (c, "B")]
    cd = [x for x in sd["clocks"] if x["clock"] == c][0]; jf = R.READ_ENDS.index(cd["read_end"])
    for td in sd["test"]:
        P = Q.pairs_in([have[k] for k in have if k[:4] == k0 and k[4] == c and k[5] != "tune" and k[6] == td["noise_scale"]])
        for j in range(5):
            ax = R.axes(A0[:, j], B0[:, j]); x = R.read_level(ax, (A0[:, j], B0[:, j]), [(a["Z"][:, j], b["Z"][:, j]) for a, b in P.values()])
            eq = all(abs(x["F"][o] - td["F"][o]) < 1e-9 and x["wrong"][o] == td["wrong"][o] and abs(x["lowest"][o] - td["lowest_right"][o]) < 1e-9 for o in R.OUTPUTS)
            if j == jf:
                hit += eq; tot += 1
            else:
                other += eq
tell("test rows read with the frozen axes", hit == tot and other == 0, "%d batches of test rows: the driver's wrong outputs, F and lowest right levels come out with the axes, thresholds and read end of the tuning rows in %d, with those of another read end in %d of %d tries" % (tot, hit, other, 4 * tot))
# axes derived anew from the test rows themselves would give other numbers: shown on the mean wave of the test rows
json.dump(dict(tests=RES, failed=bad), open(os.path.join(HERE, "check_rows.json"), "w", encoding="utf-8"), indent=1)
print("tests: %d, failed: %d" % (len(RES), bad)); sys.exit(bad > 0)
