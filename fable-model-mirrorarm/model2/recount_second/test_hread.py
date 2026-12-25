# -*- coding: utf-8 -*-
"""Tests of hread.py before it reads a row of round 2.
 1 random phasors with many wrong decisions and unread slots: hread's functions against its own second, plain version
 2 hand-made pair whose answers are known without a program
 3 Part VI's stored rows of the second code (package, read only) against numbers PRINTED in Part VI: Tables 2, 4, 5, B4, B5, B8 and Section 6.4
 4 round 1's rows of the second code (frozen) against round 1's blind recount (recount_second.json), counts and F of every tuning clock and test batch without lost rows"""
import json, math, os, sys
import numpy as np
import hread as H

n = bad = 0


def ok(cond, what, show=""):
    global n, bad
    n += 1
    if not cond:
        bad += 1; print("FAILED ", what, show)


# ---------------------------------------------------------------- 1
rng = np.random.default_rng(20261224); wrongs = 0; big = 0.0
for trial in range(120):
    z0, z1 = 0.3 * np.exp(1j * rng.uniform(0, 6.28)), 0.3 * np.exp(1j * rng.uniform(0, 6.28)); mk = lambda b: np.where(b == 1, z1, z0) + 0.01 * (rng.normal(size=17) + 1j * rng.normal(size=17)); a, b = mk(H.BIT_A), mk(H.BIT_B); s = rng.uniform(0.01, 0.3)
    NA, NB = (x + s * (rng.normal(size=(6, 17)) + 1j * rng.normal(size=(6, 17))) for x in (a, b)); read = rng.random((6, 16)) > 0.2; fr, v0 = H.frozen(a, b)
    if min(fr[k]["margin"] for k in H.NAMES) <= 0:
        continue
    q = H.with_noise(NA, NB, read, fr, v0); p = H.plain(list(a), list(b), [list(x) for x in NA], [list(x) for x in NB], read.tolist())
    for k in H.NAMES:
        t, c, m, w, sp, F, low = p[k]; e = [math.remainder(t - fr[k]["axis"], 360), c - fr[k]["threshold"], m - fr[k]["margin"], sp - q[k]["spread"], F - q[k]["F"], low - q[k]["lowest_right"]]; big = max([big] + [abs(x) for x in e]); wrongs += w
        ok(w == q[k]["wrong"] and max(abs(x) for x in e) < 1e-9, "1 random %d %s" % (trial, k), e)
print("1  random pairs: %d wrong decisions in all, both versions equal, largest difference of a number %.1e" % (wrongs, big))
# ---------------------------------------------------------------- 2  bit 0 = 1 exp(i 30), bit 1 = 1 exp(i 90): Z1 - Z0 = 1 exp(i 150)
z = np.exp(1j * np.radians([30.0, 90.0])); a, b = z[H.BIT_A], z[H.BIT_B]; fr, v0 = H.frozen(a, b)
ok(abs(fr["SUM"]["axis"] - 150) < 1e-9 and abs(fr["SUM"]["threshold"] - 0.5) < 1e-12 and abs(fr["SUM"]["margin"] - 0.5) < 1e-12, "2 SUM", fr["SUM"])
ok(fr["CARRY"]["axis"] == 150 and abs(fr["CARRY"]["margin"] - 0.5) < 1e-12 and abs(fr["CARRY"]["threshold"] - 0.5) < 1e-12, "2 CARRY", fr["CARRY"])         # sum port on 150 deg: 2 cos 120 = -1, 0, 2 cos 60 = +1
ok(fr["OR"]["axis"] == 150 and abs(fr["OR"]["margin"] - 0.5) < 1e-12 and abs(fr["OR"]["threshold"] + 0.5) < 1e-12, "2 OR", fr["OR"])
ok(not any(H.wrong_without_noise(v0, fr).values()), "2 free"); sz = H.sizes(a, b)[0]; ok(abs(sz["angle_deg"] - 60) < 1e-9 and abs(sz["wave_unequal"] - 1) < 1e-12, "2 sizes", sz)
N = np.zeros((1, 17), complex); N[0, 4] = 0.6 * np.exp(1j * math.radians(330)); q = H.with_noise(a + N, b + 0 * N, np.ones((1, 16), bool), fr, v0)      # slot 4 = (1,0): arm A gets -0.6 along the axis
ok(q["SUM"]["wrong"] == 1 and q["SUM"]["where"] == [[0, 4]] and abs(q["SUM"]["spread"] - 0.6 / 4) < 1e-12 and q["CARRY"]["wrong"] == 0 and q["OR"]["wrong"] == 1, "2 one wrong slot", q)
print("2  hand-made pair: done")

# ---------------------------------------------------------------- 3
PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); D = json.load(open(os.path.join(PKG, "phase", "r3", "runs", "arm_A.json"), encoding="utf-8"))["rows"]
z = lambda r: np.array([[complex(*e) for e in s] for s in r["Z"]]); n3 = n


def printed(got, text, what):
    d = len(text.split(".")[1]) if "." in text else 0; ok(abs(round(got, d) - float(text)) < 1e-9, "3 " + what, "mine %.6f, printed %s" % (got, text))


def rows(rr, group, kind):
    s = {}
    for r in rr:
        if r["group"] == group and r["kind"] == kind:
            assert r["bits"] == list(map(int, H.BIT_A if r["arm"] == "A" else H.BIT_B)); s.setdefault(r["row"], {})[r["arm"]] = r
    k = sorted(s); return k, np.array([z(s[i]["A"]) for i in k]), np.array([z(s[i]["B"]) for i in k]), max(s[i][a]["umax"] for i in k for a in "AB")


def tuned(rr, group):
    _, fa, fb, _ = rows(rr, group, "nf"); _, na, nb, u = rows(rr, group, "th"); best = None
    for j in range(5):
        fr, v0 = H.frozen(fa[0][:, j], fb[0][:, j]); q = H.with_noise(na[:, :, j], nb[:, :, j], np.ones((len(na), 16), bool), fr, v0)
        if best is None or H.smaller(q) > H.smaller(best[3]):
            best = (j, fr, v0, q)
    return best + (u, fa[0], fb[0])


T2 = [("3.44", "3.20", "0.284"), ("5.37", "5.72", "0.352"), ("4.86", "4.96", "0.293"), ("10.83", "9.14", "0.363"), ("9.19", "8.56", "0.337"), ("8.16", "9.22", "0.316"), ("5.12", "5.40", "0.273"), ("9.11", "9.12", "0.356"), ("12.22", "10.97", "0.355"), ("10.93", "11.49", "0.331")]
for i, (s, c, u) in enumerate(T2, 1):
    t = tuned(D, "G%02d" % i); printed(t[3]["SUM"]["F"], s, "Table 2 point %d F SUM" % i); printed(t[3]["CARRY"]["F"], c, "Table 2 point %d F CARRY" % i); printed(t[4], u, "Table 2 point %d speed" % i)
f1 = tuned(D, "G09"); f2 = tuned(D, "D2"); ok(H.ENDS[f1[0]] == 42.864 and H.ENDS[f2[0]] == 38.864, "3 read ends of the final and the alternative design")
for o, k, p in (("SUM", "axis", "-4.45"), ("SUM", "threshold", "0.1861"), ("SUM", "margin", "0.1861"), ("CARRY", "axis", "355.5"), ("CARRY", "threshold", "0.0476"), ("CARRY", "margin", "0.1861"), ("OR", "axis", "355.5"), ("OR", "threshold", "-0.3246"), ("OR", "margin", "0.1858")):
    printed(f1[1][o][k], p, "Section 6.4 %s %s" % (o, k))
sz = H.sizes(f1[5][:, f1[0]], f1[6][:, f1[0]])[0]                               # Table 5, last row, second code: 0.415, 0.347; 58; 0.372
for k, p in (("size0", "0.415"), ("size1", "0.347"), ("angle_deg", "58"), ("wave_unequal", "0.372")):
    printed(sz[k], p, "Table 5, final design, " + k)
B4 = {"th": (("0.72", "0.77", "0.75"), ("11.82", "12.06", "12.04"), "0.357", (0, 0, 0), 1024), "th2": (("0.44", "0.47", "0.44"), ("5.57", "6.16", "6.15"), "0.375", (0, 0, 0), 1024), "th3": (("0.20", "0.24", "0.11"), ("3.87", "3.65", "3.65"), "0.383", (1, 0, 0), 512),
      "th4": (("0.01", "0.24", "0.09"), ("2.99", "2.93", "2.93"), "0.402", (2, 0, 3), 512)}
B5 = {("D1_test", "th3"): {(216, 4, "SUM")}, ("D1_test", "th4"): {(309, 5, "SUM"), (314, 2, "SUM"), (304, 1, "OR"), (317, 1, "OR"), (331, 16, "OR")}, ("D2_test", "th3"): {(230, 3, "SUM")}, ("D2_test", "th4"): {(313, 10, "SUM"), (302, 7, "CARRY"), (304, 3, "OR")}}
for g, t in (("D1_test", f1), ("D2_test", f2)):
    for kind in B4:
        k, na, nb, u = rows(D, g, kind); j = t[0]; q = H.with_noise(na[:, :, j], nb[:, :, j], np.ones((len(k), 16), bool), t[1], t[2]); ok(16 * len(k) == B4[kind][4], "3 slots %s %s" % (g, kind)); ok({(k[p], s, o) for o in H.NAMES for p, s in q[o]["where"]} == B5.get((g, kind), set()), "3 Table B5 %s %s" % (g, kind))
        if g == "D1_test":
            for i, o in enumerate(H.NAMES):
                ok(q[o]["wrong"] == B4[kind][3][i], "3 Table 4 %s %s" % (kind, o)); printed(q[o]["lowest_right"], B4[kind][0][i], "Table B4 %s lowest right %s" % (kind, o)); printed(q[o]["F"], B4[kind][1][i], "Table B4 %s F %s" % (kind, o))
            printed(u, B4[kind][2], "Table B4 %s speed" % kind)
print("3  Part VI's printed numbers: %d compared" % (n - n3))

# ---------------------------------------------------------------- 4
R1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model"); old = json.load(open(os.path.join(R1, "recount_second", "recount_second.json"), encoding="utf-8")); n4 = n; big = 0.0; idx = {}
for f in ("tune_01", "tune_02_MC2", "tune_03", "test_01", "test_02", "test_03", "test_04_MC2", "test_05", "test_06", "test_07", "less_01", "less_02"):
    for r in json.load(open(os.path.join(R1, "second", "rows", f + ".json"), encoding="utf-8"))["rows"]:
        idx.setdefault((r["set"], r["what"], r["scale"], r["clock"]), {}).setdefault(r["pair"], {})[r["arm"]] = r


def block(k):
    g = idx[k]; ps = sorted(g); y = lambda r: np.array([[[np.nan if v is None else v for v in e] for e in s] for s in r["Z"]], float) @ np.array([1, 1j]); return np.array([y(g[p]["A"]) for p in ps]), np.array([y(g[p]["B"]) for p in ps]), sum(g[p][a]["failed"] for p in ps for a in "AB")


for s in old["sets"]:
    keep = {}
    for c in s["clocks"]:
        fa, fb, _ = block((s["name"], "tune", 0, c["clock"])); na, nb, lost = block((s["name"], "tune", 1, c["clock"])); best = None
        if lost:
            continue
        for j in range(5):
            fr, v0 = H.frozen(fa[0][:, j], fb[0][:, j]); q = H.with_noise(na[:, :, j], nb[:, :, j], np.ones((len(na), 16), bool), fr, v0)
            if best is None or H.smaller(q) > H.smaller(best[3]):
                best = (j, fr, v0, q)
        j, fr, v0, q = best; keep[c["clock"]] = best; ok(H.ENDS[j] == c["read_end"], "4 read end %s %s" % (s["name"], c["clock"])); m = H.sizes(fa[0][:, j], fb[0][:, j])[0]
        e = [abs(m[k] - c[k]) for k in m] + [abs(fr[o]["margin"] - c["margin"][o]) for o in H.NAMES] + [abs(q[o]["F"] - c["F"][o]) for o in H.NAMES]; big = max([big] + e); ok(max(e) < 1e-6 and all(q[o]["wrong"] == c["wrong_tuning"][o] for o in H.NAMES), "4 tuning %s %s" % (s["name"], c["clock"]), e)
    for t in s["test"]:
        if t["rows_failed"]:
            continue
        j, fr, v0, _ = keep[s["chosen_clock"]]; k = [k for k in idx if k[0] == s["name"] and k[1] != "tune" and k[2] == t["noise_scale"]]; assert len(k) == 1; na, nb, _ = block(k[0]); q = H.with_noise(na[:, :, j], nb[:, :, j], np.ones((len(na), 16), bool), fr, v0)
        e = [abs(q[o]["F"] - t["F"][o]) for o in H.NAMES] + [abs(q[o]["lowest_right"] - t["lowest_right"][o]) for o in H.NAMES]; big = max([big] + e); ok(max(e) < 1e-6 and all(q[o]["wrong"] == t["wrong"][o] for o in H.NAMES), "4 test %s x%s" % (s["name"], t["noise_scale"]), e)
print("4  round 1's rows, second code: %d comparisons, largest difference of a number %.1e" % (n - n4, big))
print("%d tests, %d failed" % (n, bad))
