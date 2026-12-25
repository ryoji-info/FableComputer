# -*- coding: utf-8 -*-
"""reader.py on the stored rows of Part VI's second code (package, phase/r3/runs/arm_A.json, read only) against the numbers PRINTED in Part VI
(Tables 2, 3, 4, B4, B5 and Section 6.4 of the text, second code)."""
import json, os
import numpy as np
import reader as R

F = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "phase", "r3", "runs", "arm_A.json")
D = json.load(open(F, encoding="utf-8"))["rows"]; n = bad = 0


def z(r):
    return np.array([[complex(*e) for e in s] for s in r["Z"]])


def ok(got, printed, what):
    """printed is the string in the paper: equal after rounding to its number of digits"""
    global n, bad
    n += 1; d = len(printed.split(".")[1]) if "." in printed else 0; good = abs(round(got, d) - float(printed)) < 1e-9
    if not good:
        bad += 1; print("DIFFERS  %-60s mine %.6f, printed %s" % (what, got, printed))


def rows(group, kind):
    s = {}
    for r in D:
        if r["group"] == group and r["kind"] == kind:
            assert r["bits"] == [int(v) for v in (R.A if r["arm"] == "A" else R.B)]; s.setdefault(r["row"], {})[r["arm"]] = r
    k = sorted(s); return k, np.array([z(s[i]["A"]) for i in k]), np.array([z(s[i]["B"]) for i in k]), max(s[i][a]["umax"] for i in k for a in "AB")


def tuned(group):
    _, fa, fb, _ = rows(group, "nf"); _, na, nb, u = rows(group, "th"); ends, j = R.tune(fa[0], fb[0], na, nb); return ends, j, u


# Table 2: F SUM / CARRY and fluid speed, second code, all ten grid points
T2 = [("3.44", "3.20", "0.284"), ("5.37", "5.72", "0.352"), ("4.86", "4.96", "0.293"), ("10.83", "9.14", "0.363"), ("9.19", "8.56", "0.337"), ("8.16", "9.22", "0.316"),
      ("5.12", "5.40", "0.273"), ("9.11", "9.12", "0.356"), ("12.22", "10.97", "0.355"), ("10.93", "11.49", "0.331")]
for i, (s, c, u) in enumerate(T2, 1):
    e, j, um = tuned("G%02d" % i); q = e[j]["noisy"]; ok(q["SUM"]["F"], s, "Table 2, point %d, F of SUM" % i); ok(q["CARRY"]["F"], c, "Table 2, point %d, F of CARRY" % i); ok(um, u, "Table 2, point %d, fluid speed" % i)
    ok(sum(q[o]["wrong"] for o in ("SUM", "CARRY")), "0", "Table 2, point %d, wrong tuning slots" % i)
# Section 6.4: axes and thresholds of the final design, second code; Table 3: read ends 10.60 ps (42.864) and 9.61 ps (38.864)
e, j, _ = tuned("G09"); a = e[j]["ax"]; ok(e[j]["read_end"], "42.864", "read end, final design")
for (o, i), p in {("SUM", 0): "-4.45", ("SUM", 1): "0.1861", ("SUM", 2): "0.1861", ("CARRY", 0): "355.5", ("CARRY", 1): "0.0476", ("CARRY", 2): "0.1861", ("OR", 0): "355.5", ("OR", 1): "-0.3246", ("OR", 2): "0.1858"}.items():
    ok(a[o][i], p, "Section 6.4, %s %s" % (o, ("axis", "threshold", "margin")[i]))
e2, j2, _ = tuned("D2"); ok(e2[j2]["read_end"], "38.864", "read end, alternative design")
for o, p in zip(R.OUT, ("13.18", "13.26", "13.23")):
    ok(e2[j2]["noisy"][o]["F"], p, "alternative design, tuning rows, F of " + o)
for o, p in zip(R.OUT, ("12.22", "10.97", "10.96")):
    ok(e[j]["noisy"][o]["F"], p, "final design, tuning rows, F of " + o)
# Table B4, Table 4 and Table B5: test rows
B4 = {"th": (("0.72", "0.77", "0.75"), ("11.82", "12.06", "12.04"), "0.357", (0, 0, 0), 1024), "th2": (("0.44", "0.47", "0.44"), ("5.57", "6.16", "6.15"), "0.375", (0, 0, 0), 1024),
      "th3": (("0.20", "0.24", "0.11"), ("3.87", "3.65", "3.65"), "0.383", (1, 0, 0), 512), "th4": (("0.01", "0.24", "0.09"), ("2.99", "2.93", "2.93"), "0.402", (2, 0, 3), 512)}
B5 = {("D1_test", "th3"): {(216, 4, "SUM")}, ("D1_test", "th4"): {(309, 5, "SUM"), (314, 2, "SUM"), (304, 1, "OR"), (317, 1, "OR"), (331, 16, "OR")}, ("D2_test", "th3"): {(230, 3, "SUM")},
      ("D2_test", "th4"): {(313, 10, "SUM"), (302, 7, "CARRY"), (304, 3, "OR")}}
W2 = {"th": (0, 0, 0), "th2": (0, 0, 0), "th3": (1, 0, 0), "th4": (1, 1, 1)}
for g, (ee, jj), wr in (("D1_test", (e, j), {k: v[3] for k, v in B4.items()}), ("D2_test", (e2, j2), W2)):
    for kind in ("th", "th2", "th3", "th4"):
        k, na, nb, u = rows(g, kind); q = R.batch(na[:, :, jj], nb[:, :, jj], ee[jj]["ax"], ee[jj]["free"]); ok(q["slots"], str(B4[kind][4]), "%s %s slots" % (g, kind))
        for i, o in enumerate(R.OUT):
            ok(q[o]["wrong"], str(wr[kind][i]), "Table 4, %s %s, wrong %s" % (g, kind, o))
            if g == "D1_test":
                ok(q[o]["lowest_right"], B4[kind][0][i], "Table B4, %s, lowest right %s" % (kind, o)); ok(q[o]["F"], B4[kind][1][i], "Table B4, %s, F of %s" % (kind, o))
        if g == "D1_test":
            ok(u, B4[kind][2], "Table B4, %s, fluid speed" % kind)
        n += 1; got = {(k[p], s, o) for o in R.OUT for p, s in q[o]["where"]}
        if got != B5.get((g, kind), set()):
            bad += 1; print("DIFFERS  Table B5", g, kind, got)
print("%d numbers printed in Part VI compared, %d differ" % (n, bad))
