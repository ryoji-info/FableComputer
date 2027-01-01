# -*- coding: utf-8 -*-
"""Second reader for the sets A8 (PLAN8, 2.6) and for the factors of the B2 sets (2.5): the rows against the plan, and every number of A8 once more with plain loops; it imports check8.py (the second reader) and nothing of the driver.
The inverse G of the table of clock sizes is made anew here from the 21 points of table8.json (monotone cubic interpolation after Fritsch and Carlson, weighted harmonic mean of the slopes, as scipy's PchipInterpolator does it), and so are g_1 and g_2.
usage: check_a8.py       compares with sets_first.json and table8.json, writes check_a8.json.   Written 27 December 2026 (second sitting)."""
import json
import math
import os
import sys
import time

import check8 as C

say, worst = [], [0.0]


def note(cond, text):
    if not cond:
        say.append(text)


def same(a, b, text, tol=1e-9):
    d = abs(a - b); worst[0] = max(worst[0], d); note(d < tol, "%s: %r and %r" % (text, a, b))


def curve(x, y):
    """monotone cubic through (x_k, y_k), returned as a function"""
    n = len(x); h = [x[k + 1] - x[k] for k in range(n - 1)]; s = [(y[k + 1] - y[k]) / h[k] for k in range(n - 1)]; d = [0.0] * n

    def end(h0, h1, s0, s1):
        v = ((2 * h0 + h1) * s0 - h0 * s1) / (h0 + h1)
        return 0.0 if v * s0 <= 0 else 3 * s0 if s0 * s1 <= 0 and abs(v) > 3 * abs(s0) else v
    for k in range(1, n - 1):
        if s[k - 1] * s[k] > 0:
            a, b = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]; d[k] = (a + b) / (a / s[k - 1] + b / s[k])
    d[0], d[-1] = end(h[0], h[1], s[0], s[1]), end(h[-1], h[-2], s[-1], s[-2])

    def f(v):
        k = max(i for i in range(n - 1) if x[i] <= v or i == 0); t = (v - x[k]) / h[k]
        return y[k] * (1 + 2 * t) * (1 - t) ** 2 + h[k] * d[k] * t * (1 - t) ** 2 + y[k + 1] * t * t * (3 - 2 * t) + h[k] * d[k + 1] * t * t * (t - 1)
    return f


def main(file="sets_first.json"):
    T = C.load(os.path.join(C.HERE, "table8.json"))["tables"]; F = C.load(os.path.join(C.HERE, file))["sets"]; reads, rows_seen, names = 0, 0, []
    G = {k: curve(v["u"], v["g"]) for k, v in T.items()}
    for k, v in T.items():
        same(G[k](1 / 3), v["g_1"], k + " g_1", 1e-12); same(G[k](2 / 3), v["g_2"], k + " g_2", 1e-12)
    for e in F:
        name = e["name"]
        if not name.startswith("A8"):
            continue
        names.append(name); fr = {"85": "0.85", "40": "0.40"}[name[-2:]]; th, s = C.axis(C.read_rows("R-SG" + name[-3:])); rows = C.read_rows(name); rows_seen += len(rows); same(math.degrees(th), e["theta_deg"], name + " theta"); same(s, e["step"], name + " step"); groups = {w: max(k[1] for k in rows if k[0] == w) for w in ("test_n1", "twin_nf")}; note(groups["test_n1"] == groups["twin_nf"], name + ": twins")
        for (what, g, c, kind), r in rows.items():
            w = "%s %s group %d cell %d %s" % (name, what, g, c, kind); t, lv, f, x = r["trit"], r["levels"], r["g"], r["input"]; before = sum(1 for d in range(1, c) if rows[what, g, d, kind]["trit"][1] == 0)
            note(len(set(t)) == 1 and set(lv) == {C.levels(kind, t[1], before % 2 == 0)} and f[0] == 1.0 and x[0] is None and len(t) == len(lv) == len(f) == len(x) == 17 and not r["lost"] and r["eps"] == 0.0 and r["noise_scale"] == {"test_n1": 1, "twin_nf": 0}[what], w + ": weight, slot 0, noise or lost")
            for k in range(1, 17):
                note(isinstance(x[k], int) and 0 <= x[k] <= 255, w + ": input"); q = (2 * x[k] - 255) / 255; same(f[k], math.copysign(G[fr](abs(q)), q), w + " factor in slot %d" % k, 1e-12)
            o, z = rows[what, g, c, "N" if kind == "P" else "P"], rows["twin_nf" if what == "test_n1" else "test_n1", g, c, kind]; note(o["g"] == f and o["trit"] == t and z["g"] == f and z["trit"] == t and z["levels"] == lv, w + ": the other arm or the twin")
        for p in e["per_K"]:
            K = p["K"]; res = {}
            for what in ("test_n1", "twin_nf"):
                d, m = [], []
                for a in range(0, 16 * groups[what] // K):
                    for k in range(1, 17):
                        Z, want = 0j, 0.0
                        for j in range(a * K, a * K + K):
                            u, v = rows[what, j // 16 + 1, j % 16 + 1, "P"], rows[what, j // 16 + 1, j % 16 + 1, "N"]; Z += C.y_of(u, k) + C.y_of(v, k); want += u["trit"][k] * (2 * u["input"][k] - 255) / 255
                        d.append((Z.real * math.cos(th) + Z.imag * math.sin(th)) / s - want); m.append(want)
                res[what] = (math.sqrt(math.fsum(x * x for x in d) / len(d)), 10 * math.log10(math.fsum(x * x for x in m) / math.fsum(x * x for x in d)), math.fsum(d) / len(d), max(abs(x) for x in d), len(d)); reads += len(d)
            a, b = res["test_n1"], res["twin_nf"]; w = "%s K %d" % (name, K); note(a[4] == p["reads"], w + " reads")
            for x, y, q in ((a[0], p["rms_e_with_noise"], "rms with noise"), (b[0], p["rms_e_noise_free"], "rms without"), (a[1], p["ratio_dB_with_noise"], "ratio with noise"), (b[1], p["ratio_dB_noise_free"], "ratio without"), (a[2], p["mean_e_with_noise"], "mean with noise"), (a[3], p["largest_e_with_noise"], "largest with noise")):
                same(x, y, w + " " + q, 1e-7)
        print(name, len(rows), "rows; complaints so far", len(say), flush=True)
    note(len(set(C.seeds)) == len(C.seeds), "seeds are not all different"); note(not C.bad, "check8: %s" % C.bad[:3])
    text = "%s (%d rows): %d reads worked out again with plain loops, factors made anew from the table's 21 points; largest difference of a number %.1e; %d complaints; g_1 and g_2 made anew the same" % (", ".join(names), rows_seen, reads, worst[0], len(say)); json.dump(dict(passed=not say, detail=text, complaints=say[:50], time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(C.HERE, "check_a8.json" if file == "sets_first.json" else "check_a8_base.json"), "w", encoding="utf-8"), indent=1); print(text, say[:5])


if __name__ == "__main__":
    main(*sys.argv[1:2])
