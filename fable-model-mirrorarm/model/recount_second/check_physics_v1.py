# -*- coding: utf-8 -*-
"""Step 4, second part: which cell did every row really run?  The row files say it only by the name of the set.  Proof from the waves themselves:
 A  noise-free pair, arm A, slot 2 (bits 0, 0, 0: the third slot of a held bit 0) and slot 13 (third slot of a held bit 1) against the held states of rows\\held_01.json: the nearest one and the next ones;
 B  the same waves against programs of others (contact test's reference; lane C's mir3.py, 100 cells per half);
 C  every row with noise against the noise-free pairs of ALL sets and clocks: its own must be the nearest;
 D  the mean of all rows of a batch against its own noise-free pair and against the nearest other cell.
Writes check_physics.json."""
import collections, json, os

import numpy as np

import rowsio as IO

H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, ".."); C = os.path.join(M, "..", "contact"); T, REC = [], {}
js = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=str(detail))); print(("ok      " if ok else "FAILED  ") + name + ": " + str(detail), flush=True)


ROWS = IO.load_all(); FREE = {(r["set"], r["clock"], r["arm"]): IO.arm_output(r) for r in ROWS if r["scale"] == 0}
z5 = lambda a: np.array([complex(*e) if e[0] is not None else np.nan for e in a])
rms = lambda d: float(np.sqrt(np.mean(np.abs(d) ** 2)))
NAME = dict(QB0="quarter 0 P density", QB0p="quarter 0 P pressure", QB150="quarter 150 P density", QB150p="quarter 150 P pressure", QV150="quarter 150 V density", QV150p="quarter 150 V pressure", M50="M0 c50 V", M220="M0 c220 V")

# ---------------------------------------------------------------- A
print("A. arm A of the noise-free pairs against the held states (third slot); distance = root mean square over the five read ends")
HELD = {(r["set"], r["clock"], r["bit"]): z5(r["Z"]) for r in js(M, "second", "rows", "held_01.json")["rows"]}
A = []
for (s, c, a) in sorted(FREE):
    if a != "A" or s not in NAME:
        continue
    for bit, k in ((0, 2), (1, 13)):
        z = FREE[(s, c, "A")][k]; geo = NAME[s].split()[0]; d = sorted((rms(z - h), n) for (n, cc, b), h in HELD.items() if cc == c and b == bit and n.split()[0] == geo)
        A.append(dict(set=s, clock=c, bit=bit, slot=k, nearest=d[0][1], distance=d[0][0], next=d[1][1], next_distance=d[1][0], right=d[0][1] == NAME[s], size=rms(z)))
        print("   %-7s %.3f bit %d: nearest '%s' %.2e, next '%s' %.2e, size %.3f %s" % (s, c, bit, d[0][1], d[0][0], d[1][1], d[1][0], rms(z), "" if d[0][1] == NAME[s] else "<-- NOT ITS OWN"))
REC["A"] = A
test("noise-free pairs against the held states: contact, form and source end", all(x["right"] for x in A), "%d states (bit 0 and bit 1 at every clock of the 8 sets of the plan): the nearest held state is always the set's own; distance for bit 0 at most %.1e, for bit 1 at most %.1e; the next one is at least %.1e away (smallest ratio next / own %.0f)" % (
    len(A), max(x["distance"] for x in A if x["bit"] == 0), max(x["distance"] for x in A if x["bit"] == 1), min(x["next_distance"] for x in A), min(x["next_distance"] / max(x["distance"], 1e-15) for x in A)))

# ---------------------------------------------------------------- B
print("B. against other programs")
B = []
hs = [r for r in js(C, "ref2", "held_swing_N.json")["rows"] if r["R"] == 150 and r["law"] == 0 and r["clock"] == 0.4]
ref0 = [r for r in js(C, "ref", "held_0120.json") if r["R"] == 0]
print("   reference, no contact, clock 0.120:", [(r["form"], r["cells"], [round(x, 5) for x in r["size0"]], [round(x, 5) for x in r["size1"]], [round(x, 5) for x in r["unequal"]], round(r["speed"], 4)) for r in ref0])
j = 1                                                                       # read end 42.864
for s, what in (("QB150", "uniform"), ("QV150", "voltage")):
    r = next(r for r in hs if r["swing"] == what); z0, z1 = FREE[(s, 0.4, "A")][2][j], FREE[(s, 0.4, "A")][13][j]; o = next(r for r in hs if r["swing"] != what)
    B.append(dict(set=s, against="third program of the contact test's reference, 150 ohm um, clock 0.400, swing '%s'" % what, size0=(abs(z0), r["size0"]), size1=(abs(z1), r["size1"]), unequal=(abs(z1 - z0), r["unequal"]), unequal_other_form=o["unequal"]))
r = next(r for r in ref0 if r["form"] == "density" and r["cells"] == 400); z0, z1 = FREE[("QB0", 0.12, "A")][2][j], FREE[("QB0", 0.12, "A")][13][j]
B.append(dict(set="QB0", against="reference, no contact, density form, 400 cells", size0=(abs(z0), r["size0"][0]), size1=(abs(z1), r["size1"][0]), unequal=(abs(z1 - z0), r["unequal"][0]), unequal_other_form=None))
for x in B:
    print("   %-6s size0 %.5f (%.5f), size1 %.5f (%.5f), wave for unequal bits %.5f (%.5f), the other form there %s   | %s" % (x["set"], *x["size0"], *x["size1"], *x["unequal"], x["unequal_other_form"], x["against"]))
test("quarter-cell sets against the contact test's reference", all(abs(x[k][0] / x[k][1] - 1) < 0.02 for x in B for k in ("size0", "size1", "unequal")), "largest relative difference %.2f %% in sizes, %.2f %% in the wave for unequal bits" % (100 * max(abs(x[k][0] / x[k][1] - 1) for x in B for k in ("size0", "size1")), 100 * max(abs(x["unequal"][0] / x["unequal"][1] - 1) for x in B)))
LC = {}
for f in ("nr_M", "nr_C"):
    n = np.load(os.path.join(M, "mirror", f + ".npz")); inp = {x["name"]: x for x in js(M, "mirror", f + "_in.json")}
    for s, x in inp.items():
        Z = n[s + "_Z"]; per = Z.shape[0] // len(x["clocks"])
        for i, c in enumerate(x["clocks"]):
            LC[(s, c)] = Z[i * per:(i + 1) * per]                            # rows: noise-free A, B, then pairs with thermal noise, A and B in turn
print("   lane C's own program (mir3.py, 100 cells per half): sets and clocks", sorted(LC))
B2 = []
for (s, c), Z in sorted(LC.items()):
    if (s, c, "A") not in FREE:
        continue
    for arm, k in (("A", 0), ("B", 1)):
        z = FREE[(s, c, arm)][1:]; cand = sorted((rms(z - Zo[k][1:]), so, co) for (so, co), Zo in LC.items())
        B2.append(dict(set=s, clock=c, arm=arm, nearest=cand[0][1:], distance=cand[0][0], next=cand[1][1:], next_distance=cand[1][0], size=rms(z), right=cand[0][1:] == (s, c), own=rms(z - Z[k][1:]), turned=rms(z + Z[k][1:])))
for x in B2:
    if x["arm"] == "A":
        print("   %-5s %.3f: distance to lane C's own row %.4f of size %.3f (%.1f %%), turned by 180 degrees %.3f; nearest of all %s, next %s %.4f" % (x["set"], x["clock"], x["own"], x["size"], 100 * x["own"] / x["size"], x["turned"], x["nearest"], x["next"], x["next_distance"]))
REC["B"], REC["B2"] = B, B2
test("mirrored arms against lane C's own program (contact, form, levels, lengths, clock electrodes with their signs)", all(x["right"] for x in B2), "%d noise-free rows of 17 slots: nearest among lane C's 20 rows per arm is always the same set at the same clock; distance %.1f to %.1f %% of the wave (100 against 240 cells per half); with the clock's sign turned it would be 200 %%" % (len(B2), 100 * min(x["own"] / x["size"] for x in B2), 100 * max(x["own"] / x["size"] for x in B2)))

# ---------------------------------------------------------------- C
print("C. every row with noise against the noise-free pairs of all sets and clocks (same arm, slots that ended before a failure)")
sib = {"QB0p": "QB0", "QB150p": "QB150", "QV150p": "QV150"}; fam = lambda k: (sib.get(k[0], k[0]), k[1]); ends = np.arange(17)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]
keysA = sorted({k[:2] for k in FREE}); arr = {a: np.array([FREE[(s, c, a)] for s, c in keysA]) for a in "AB"}; wrong = []; none = 0; margin = []; swapped = 0; n = 0; ownd = collections.defaultdict(list)
for r in ROWS:
    if r["scale"] == 0:
        continue
    z = IO.arm_output(r); ok = np.isfinite(z) & (ends <= (r["failed_at"] if r["failed"] else 1e9)); own = (r["set"], r["clock"])
    if ok.sum() == 0:
        none += 1; continue
    d = np.array([rms((z - a)[ok]) for a in arr[r["arm"]]]); i = int(np.argmin(d)); me = keysA.index(own); oth = min(d[q] for q in range(len(keysA)) if fam(keysA[q]) != fam(own)); n += 1
    margin.append((oth / d[me], r["set"], r["clock"], r["scale"], r["pair"], r["arm"], int(ok.sum()), keysA[i])); ownd[(r["set"], r["what"], r["scale"], r["clock"])].append(d[me])
    if fam(keysA[i]) != fam(own):
        wrong.append((r["set"], r["clock"], r["scale"], r["pair"], r["arm"], int(ok.sum()), keysA[i], round(float(d[me]), 5), round(float(d[i]), 5)))
    o = {"A": "B", "B": "A"}[r["arm"]]; do = rms((z - FREE[(own[0], own[1], o)])[ok]); swapped += do < d[me]
print("   %d rows compared, %d failed before the first read; nearest is another cell in %d rows: %s" % (n, none, len(wrong), wrong[:20])); print("   five smallest ratios (nearest other cell / own):", sorted(margin)[:5]); print("   rows nearer to the other arm of their own pair:", swapped)
REC["C"] = dict(rows=n, none=none, wrong=wrong, smallest_ratio=sorted(margin)[:20], nearer_to_other_arm=swapped)
few = [w for w in wrong if w[5] < 20]
test("every row with noise ran the cell, the clock and the bits that its label says", len(wrong) == 0, "%d rows; for %d of them the noise-free pair of another cell or clock is nearer%s; a set and its copy with the pressure kept at the source end count as one here (they are told apart in D)" % (n, len(wrong), "" if not wrong else " (%d of these failed early and have fewer than 4 slots)" % len(few)))

# ---------------------------------------------------------------- D
print("D. mean of all rows of a batch minus a noise-free pair, root mean square over slots and read ends; expected from the noise alone in brackets")
D = []
for k in sorted({(r["set"], r["what"], r["scale"], r["clock"]) for r in ROWS if r["scale"] != 0}):
    rr = [r for r in ROWS if (r["set"], r["what"], r["scale"], r["clock"]) == k and not r["failed"]]
    if len(rr) < 8:
        continue
    res = {}
    for q in keysA:
        x = []
        for a in "AB":
            z = np.array([IO.arm_output(r) for r in rr if r["arm"] == a]) - FREE[(q[0], q[1], a)]
            x.append((np.mean(np.abs(z.mean(0)) ** 2), np.mean(np.var(z, axis=0, ddof=1)) / z.shape[0]))
        res[q] = (np.sqrt(np.mean([y[0] for y in x])), np.sqrt(np.mean([y[1] for y in x])))
    own = (k[0], k[3]); near = min((v[0], q) for q, v in res.items() if q != own)
    D.append(dict(batch=k, rows=len(rr), own=float(res[own][0]), expected=float(res[own][1]), next=near[1], next_distance=float(near[0]), right=bool(res[own][0] < near[0])))
    if k[1] != "tune" or k[3] == 0.4:
        print("   %-7s %-4s x %-3g %.3f (%3d rows): own %.5f (%.5f), nearest other %s %.5f %s" % (k[0], k[1], k[2], k[3], len(rr), res[own][0], res[own][1], near[1], near[0], "" if D[-1]["right"] else "<-- NOT ITS OWN"))
REC["D"] = [dict(x, batch=list(x["batch"])) for x in D]
big = [x for x in D if x["rows"] >= 100]
test("mean wave of the batches belongs to the set's own noise-free pair", all(x["right"] for x in big), "%d batches with at least 100 rows without failure: own pair the nearest in %d; own distance %.5f to %.5f" % (len(big), sum(x["right"] for x in big), min(x["own"] for x in big), max(x["own"] for x in big)))
json.dump(dict(tests=T, **REC), open(os.path.join(H, "check_physics.json"), "w"), indent=1, default=str)
print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
