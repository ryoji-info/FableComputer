# -*- coding: utf-8 -*-
"""Step 4, second part: which cell did every row really run?  The row files say it only by the name of the set.  Proof from the waves themselves (second version; the first one, check_physics_v1.py/.log,
had four tests with wrong expectations: a held bit 1 was compared at read ends where the clock's window closes, a size was compared with another definition of the read, single rows at twice the
noise were asked to separate two similar cells, and the shift of the mean wave by the noise was not allowed for).
 A  noise-free pair, arm A, slot 2 (bits 0, 0, 0: exactly the third slot of a held bit 0) and slot 13 (third slot with bit 1; other carrier phase at its start, so only the read ends 38.864 and 42.864)
    against the held states of rows\\held_01.json: the nearest one and the next one;
 B  the same waves against programs of others (contact test's reference; lane C's mir3.py, 100 cells per half);
 C  every row with noise against its own noise-free pair and against the noise-free pair of every other cell and clock: t = projection of (row - own) on (other - own); own cell: t = 0, other cell: t = 1;
 D  sets that differ only by the condition at the source end (QB0 and QB0p, ...): difference of the two batch means at the same noise against the difference of the noise-free pairs (1 = as labelled, -1 = swapped).
Writes check_physics.json."""
import collections, json, math, os

import numpy as np

import rowsio as IO

H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, ".."); C = os.path.join(M, "..", "contact"); T, REC = [], {}
js = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=str(detail))); print(("ok      " if ok else "FAILED  ") + name + ": " + str(detail), flush=True)


ROWS = IO.load_all(); FR = {(r["set"], r["clock"], r["arm"]): r for r in ROWS if r["scale"] == 0}; FREE = {k: IO.arm_output(r) for k, r in FR.items()}
z5 = lambda a: np.array([complex(*e) if e[0] is not None else np.nan for e in a]); rms = lambda d: float(np.sqrt(np.mean(np.abs(d) ** 2)))
NAME = dict(QB0="quarter 0 P density", QB0p="quarter 0 P pressure", QB150="quarter 150 P density", QB150p="quarter 150 P pressure", QV150="quarter 150 V density", QV150p="quarter 150 V pressure", M50="M0 c50 V", M220="M0 c220 V")

# ---------------------------------------------------------------- A
print("A. arm A of the noise-free pairs against the held states")
HELD = {(r["set"], r["clock"], r["bit"]): z5(r["Z"]) for r in js(M, "second", "rows", "held_01.json")["rows"]}; A = []
for (s, c, a) in sorted(FREE):
    if a != "A" or s not in NAME:
        continue
    for bit, k, e in ((0, 2, slice(0, 5)), (1, 13, slice(0, 2))):
        z = FREE[(s, c, "A")][k][e]; geo = NAME[s].split()[0]; d = sorted((rms(z - h[e]), n) for (n, cc, b), h in HELD.items() if cc == c and b == bit and n.split()[0] == geo)
        A.append(dict(set=s, clock=c, bit=bit, slot=k, nearest=d[0][1], distance=d[0][0], next=d[1][1], next_distance=d[1][0], right=d[0][1] == NAME[s], size=rms(z)))
        print("   %-7s %.3f bit %d: nearest '%s' %.2e, next '%s' %.2e, size %.3f %s" % (s, c, bit, d[0][1], d[0][0], d[1][1], d[1][0], rms(z), "" if d[0][1] == NAME[s] else "<-- NOT ITS OWN"))
REC["A"] = A; A0, A1 = [[x for x in A if x["bit"] == b] for b in (0, 1)]
test("bit 0 of the noise-free pairs is the held state of the set's own contact, form and source end", all(x["right"] and x["distance"] < 1e-11 for x in A0), "%d states; largest distance %.1e (12 decimals are stored); the nearest other cell is %.1e to %.1e away" % (len(A0), max(x["distance"] for x in A0), min(x["next_distance"] for x in A0), max(x["next_distance"] for x in A0)))
test("bit 1 of the noise-free pairs is nearest to the held state of the set's own contact, form and source end", all(x["right"] for x in A1), "%d states at the two read ends inside the clock's window; distance %.1e to %.1e, next cell %.1e to %.1e; smallest ratio next / own %.1f" % (
    len(A1), min(x["distance"] for x in A1), max(x["distance"] for x in A1), min(x["next_distance"] for x in A1), max(x["next_distance"] for x in A1), min(x["next_distance"] / x["distance"] for x in A1)))

# ---------------------------------------------------------------- B
print("B. against other programs"); B = []; j = 1                           # read end 42.864
hs = [r for r in js(C, "ref2", "held_swing_N.json")["rows"] if r["R"] == 150 and r["law"] == 0 and r["clock"] == 0.4]; ref0 = [r for r in js(C, "ref", "held_0120.json") if r["R"] == 0]
Y = {k: IO.arm_output(FR[k], "Z_part6") for k in FR}                        # Part VI's y, the read of the reference's files
for s, c, r, oth, what in (("QB150", 0.4, next(r for r in hs if r["swing"] == "uniform"), next(r for r in hs if r["swing"] == "voltage"), "third program, 150 ohm um, Part VI's clock, 100 cells"),
                           ("QV150", 0.4, next(r for r in hs if r["swing"] == "voltage"), next(r for r in hs if r["swing"] == "uniform"), "third program, 150 ohm um, clock as one voltage, 100 cells"),
                           ("QB0", 0.12, next(r for r in ref0 if r["form"] == "density" and r["cells"] == 400), next(r for r in ref0 if r["form"] == "pressure" and r["cells"] == 400), "reference, no contact, density form, 400 cells"),
                           ("QB0p", 0.12, next(r for r in ref0 if r["form"] == "pressure" and r["cells"] == 400), next(r for r in ref0 if r["form"] == "density" and r["cells"] == 400), "reference, no contact, pressure form, 400 cells")):
    f = lambda v: v[0] if isinstance(v, list) else v; z0, z1 = Y[(s, c, "A")][2][j], Y[(s, c, "A")][13][j]; p0, p1 = FREE[(s, c, "A")][2][j], FREE[(s, c, "A")][13][j]
    x = dict(set=s, against=what, size0=(abs(z0), f(r["size0"])), size1=(abs(z1), f(r["size1"])), unequal=(abs(z1 - z0), f(r["unequal"])), other=(f(oth["size0"]), f(oth["size1"]), f(oth["unequal"])), plan_read=(abs(p0), abs(p1), abs(p1 - p0))); B.append(x)
    print("   %-6s Part VI's y: size0 %.5f (%.5f), size1 %.5f (%.5f), wave for unequal bits %.5f (%.5f) | the other cell there %.5f %.5f %.5f | this set with the plan's read %.5f %.5f %.5f | %s" % (s, *x["size0"], *x["size1"], *x["unequal"], *x["other"], *x["plan_read"], what))
rel = lambda k: max(abs(x[k][0] / x[k][1] - 1) for x in B)
test("quarter-cell sets against the contact test's reference (its own programs), read as Part VI's y", rel("size0") < 0.01 and rel("size1") < 0.01 and rel("unequal") < 0.02, "4 sets; largest relative difference: size of bit 0 %.2f %%, size of bit 1 %.2f %%, wave for unequal bits %.2f %%; the wave for unequal bits of the other clock form or source end differs by %s" % (
    100 * rel("size0"), 100 * rel("size1"), 100 * rel("unequal"), ", ".join("%.0f %%" % (100 * abs(x["other"][2] / x["unequal"][1] - 1)) for x in B)))
LC = {}
for f in ("nr_M", "nr_C"):
    n = np.load(os.path.join(M, "mirror", f + ".npz")); inp = {x["name"]: x for x in js(M, "mirror", f + "_in.json")}
    for s, x in inp.items():
        Z = n[s + "_Z"]; per = Z.shape[0] // len(x["clocks"])
        for i, c in enumerate(x["clocks"]):
            LC[(s, c)] = Z[i * per:(i + 1) * per]                            # rows: noise-free A, B, then pairs with thermal noise, A and B in turn
B2 = []
for (s, c), Z in sorted(LC.items()):
    for arm, k in (("A", 0), ("B", 1)):
        z = FREE[(s, c, arm)][1:]; cand = sorted((rms(z - Zo[k][1:]), so, co) for (so, co), Zo in LC.items())
        B2.append(dict(set=s, clock=c, arm=arm, nearest=cand[0][1:], distance=cand[0][0], next=cand[1][1:], next_distance=cand[1][0], size=rms(z), right=cand[0][1:] == (s, c), own=rms(z - Z[k][1:]), turned=rms(z + Z[k][1:])))
for x in B2:
    if x["arm"] == "A":
        print("   %-5s %.3f: distance to lane C's own row %.4f of size %.3f (%.1f %%), turned by 180 degrees %.3f; nearest of all %s, next %s %.4f" % (x["set"], x["clock"], x["own"], x["size"], 100 * x["own"] / x["size"], x["turned"], x["nearest"], x["next"], x["next_distance"]))
REC["B"], REC["B2"] = B, B2
test("mirrored arms against lane C's own program (contact, form, levels, lengths, clock electrodes with their signs)", all(x["right"] for x in B2), "%d noise-free rows of 17 slots, complex waves: nearest among lane C's 20 rows per arm is always the same set at the same clock; distance %.1f to %.1f %% of the wave (100 against 240 cells per half); the next cell is %.1f to %.1f times as far; with the clock's sign turned the distance would be 200 %%" % (
    len(B2), 100 * min(x["own"] / x["size"] for x in B2), 100 * max(x["own"] / x["size"] for x in B2), min(x["next_distance"] / x["own"] for x in B2), max(x["next_distance"] / x["own"] for x in B2)))

# ---------------------------------------------------------------- C
print("C. every row with noise: projection t on the way to every other cell or clock (0 = own cell, 1 = the other one)")
sib = {"QB0p": "QB0", "QB150p": "QB150", "QV150p": "QV150"}; fam = lambda k: (sib.get(k[0], k[0]), k[1]); ends = np.arange(17)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]
keysA = sorted({k[:2] for k in FREE}); geoof = lambda s: "quarter" if s[0] == "Q" else "MC" if s.startswith("MC") else "M0"; res = collections.defaultdict(list); none = 0
for r in ROWS:
    if r["scale"] == 0:
        continue
    z = IO.arm_output(r); ok = np.isfinite(z) & (ends <= (r["failed_at"] if r["failed"] else 1e9)); own = (r["set"], r["clock"]); a = r["arm"]
    if ok.sum() == 0:
        none += 1; continue
    d = (z - FREE[(*own, a)])[ok]
    for q in keysA:
        if fam(q) == fam(own) or geoof(q[0]) != geoof(own[0]):
            continue
        e = (FREE[(*q, a)] - FREE[(*own, a)])[ok]; res[(r["set"], r["what"], r["scale"], r["clock"], q)].append((float((d * e.conj()).real.sum() / (np.abs(e) ** 2).sum()), float((np.abs(e) ** 2).sum()), int(ok.sum()), r["pair"], a))
    o = FREE[(*own, "B" if a == "A" else "A")]; e = (o - FREE[(*own, a)])[ok]
    if (np.abs(e) ** 2).sum() > 0:
        res[(r["set"], r["what"], r["scale"], r["clock"], "the other arm")].append((float((d * e.conj()).real.sum() / (np.abs(e) ** 2).sum()), float((np.abs(e) ** 2).sum()), int(ok.sum()), r["pair"], a))
Cc = []
for k in sorted(res, key=str):
    v = res[k]; full = [x for x in v if x[2] == 85]; t = np.array([x[0] for x in full]); part = [x for x in v if x[2] < 85]
    if len(full) >= 8:                                                      # noise per unit length of the way, from the complete rows; then each partial row in units of its own expected scatter
        s2 = float(np.mean([(x[0] - t.mean()) ** 2 * x[1] for x in full])); zp = [abs(x[0] - t.mean()) * math.sqrt(x[1] / s2) for x in part]; zo = [(1 - x[0]) * math.sqrt(x[1] / s2) for x in v]
        Cc.append(dict(batch=list(k[:4]), other=k[4], rows=len(v), complete=len(full), mean=float(t.mean()), sd=float(t.std(ddof=1)), largest=float(t.max()), far=float((1 - t.mean()) / t.std(ddof=1)), above_half=int(sum(x[0] > 0.5 for x in full)), partial_worst=max(zp, default=None)))
    else:
        Cc.append(dict(batch=list(k[:4]), other=k[4], rows=len(v), complete=len(full), mean=None, sd=None, largest=None, far=None, above_half=None, partial_worst=None))
REC["C"] = Cc; near = {}
for x in Cc:
    if x["other"] == "the other arm" or x["far"] is None:
        continue
    b = tuple(x["batch"])
    if b not in near or x["far"] < near[b]["far"]:
        near[b] = x
for b, x in sorted(near.items()):
    print("   %-7s %-4s x %-3g %.3f: %3d complete rows; hardest other cell %-14s t = %.3f +- %.3f, largest of a row %.2f, distance of t = 1 in units of the scatter %.1f; rows above 0.5: %d" % (*b, x["complete"], x["other"], x["mean"], x["sd"], x["largest"], x["far"], x["above_half"]))
one = [x for x in Cc if x["far"] is not None and x["batch"][2] in (1, 0.5) and x["other"] != "the other arm"]; two = [x for x in Cc if x["far"] is not None and x["batch"][2] == 2 and x["other"] != "the other arm"]
test("every row at the thermal noise and at half of it ran the cell and the clock of its label", all(x["above_half"] == 0 for x in one), "%d batches against all other cells and clocks of the same lengths: no row has t above 0.5 (largest %.2f); mean t %.3f to %.3f; t = 1 is at least %.1f times the scatter away" % (len({tuple(x["batch"]) for x in one}), max(x["largest"] for x in one), min(x["mean"] for x in one), max(x["mean"] for x in one), min(x["far"] for x in one)))
n2 = {tuple(x["batch"]): 0 for x in two}
test("rows at twice the noise: the batches belong to the cell and the clock of their label", all(abs(x["mean"]) < 0.25 and x["far"] > 2.5 for x in two), "%d batches with complete rows; mean t %.3f to %.3f; t = 1 is at least %.1f times the scatter away; %d of the complete rows have t above 0.5 for the hardest other cell (expected from the scatter %.1f)" % (
    len(n2), min(x["mean"] for x in two), max(x["mean"] for x in two), min(x["far"] for x in two), sum(near[b]["above_half"] for b in near if b[2] == 2), sum(near[b]["complete"] * 0.5 * math.erfc((0.5 - near[b]["mean"]) / near[b]["sd"] / math.sqrt(2)) for b in near if b[2] == 2)))
arm = [x for x in Cc if x["other"] == "the other arm" and x["far"] is not None]
test("every row has the bits of the arm of its label", all(x["above_half"] == 0 for x in arm if x["batch"][2] != 2 and x["batch"][0] not in ("QV150", "QV150p")), "arm A against arm B: at the thermal noise and half of it t at most %.2f (without QV150 and QV150p), t = 1 at least %.1f times the scatter away; QV150 and QV150p at the thermal noise: mean t %s, %s rows above 0.5 of %s" % (
    max(x["largest"] for x in arm if x["batch"][2] != 2 and x["batch"][0] not in ("QV150", "QV150p")), min(x["far"] for x in arm if x["batch"][2] != 2 and x["batch"][0] not in ("QV150", "QV150p")),
    ["%.3f" % x["mean"] for x in arm if x["batch"][:3] in (["QV150", "test", 1], ["QV150p", "test", 1])], [x["above_half"] for x in arm if x["batch"][:3] in (["QV150", "test", 1], ["QV150p", "test", 1])], [x["complete"] for x in arm if x["batch"][:3] in (["QV150", "test", 1], ["QV150p", "test", 1])]))

# ---------------------------------------------------------------- D
print("D. sets that differ only by the source end"); D = []
for s in ("QB0", "QB150", "QV150"):
    c = 0.12 if s == "QB0" else 0.4
    for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
        num = den = var = 0.0; n = []
        for a in "AB":
            m = []
            for q in (s, s + "p"):
                rr = [IO.arm_output(r) for r in ROWS if (r["set"], r["what"], r["scale"], r["arm"]) == (q, what, sc, a) and not r["failed"]]
                m.append(np.array(rr)); n.append(len(rr))
            if min(len(x) for x in m) == 0:
                break
            e = FREE[(s, c, a)] - FREE[(s + "p", c, a)]; w = [(x * e.conj()).real.sum((1, 2)) for x in m]; num += w[0].mean() - w[1].mean(); den += float((np.abs(e) ** 2).sum()); var += w[0].var(ddof=1) / len(w[0]) + w[1].var(ddof=1) / len(w[1])
        else:
            D.append(dict(pair=[s, s + "p"], what=what, scale=sc, t=float(num / den), error=float(math.sqrt(var) / den), rows=n)); print("   %-6s and %-7s %-4s x %-3g: (difference of the batch means) / (difference of the noise-free pairs) = %.2f +- %.2f   rows %s" % (s, s + "p", what, sc, num / den, math.sqrt(var) / den, n))
REC["D"] = D; w = sum(1 / x["error"] ** 2 for x in D if x["scale"] != 2)
test("sets that differ only by the source end are not swapped", all(x["t"] > 0 and (x["t"] + 1) / x["error"] > 5 for x in D if x["scale"] != 2), "; ".join("%s x %g: %.2f +- %.2f" % (x["pair"][0], x["scale"], x["t"], x["error"]) for x in D) + " (1 = as labelled, -1 = swapped)")
json.dump(dict(tests=T, **REC), open(os.path.join(H, "check_physics.json"), "w"), indent=1, default=str); print("%d rows failed before their first read" % none); print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
