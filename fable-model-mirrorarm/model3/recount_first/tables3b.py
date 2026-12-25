# -*- coding: utf-8 -*-
"""tables3b.py - four more printed tables of the driver's REPORT_C2.md, worked out again from the rows: the closest point (5.1), the 25 reads without noise (5.1),
the shift and width of Q1 by parts of x (5.4), the noise of the single arms (5.5); and the misses as they are printed (5.1, 5.2)."""
import contextlib
import io
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    import tables3 as T  # noqa: E402  (its functions; its own output is not shown again)
T.ok_n.clear(), T.bad_n.clear()
FIRST = T.FIRST
W_OF = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}
zero = {(r["arm"], r["friction_ps"], r["W_over_W0"], "uncorrected" if r["x"] is None else "corrected"): complex(*r["y"]) for r in T.hx if r["x"] in (None, 0.0)}


def reads(arm, fr, w, sign, grid, var):
    ft, vc = "85" if fr == 0.85 else "40", "cor" if var == "corrected" else "unc"
    fn = ("c2_Q2_%s_w%.1f%s_%s.json" % (ft, w, "p" if sign == 1 else "m", vc)) if grid == "11x11" else "c2_%s_%s_w%.1f_%s.json" % ("Q3S" if arm == "A85S" else "Q3n" if grid == "9x9" else "Q3", ft, w, vc)
    d = R.Rows(os.path.join(FIRST, "c2_rows", fn))
    WA, WB = W_OF[w]
    tA, tB = R.make_table(T.held[arm], fr, WA), R.make_table(T.held[arm], fr, WB)
    U = R.unit(w, tA, tB)
    e = np.exp(-1j * U["theta"])
    v0 = ((WA * zero[arm, fr, WA, var] + WB * zero[arm, fr, WB, var]) * e).real
    out = {}
    for sc in sorted({r["noise_scale"] for r in d.desc}):
        for a, b in R.groups(d, d.find(noise_scale=sc), 2):
            for s in range(17):
                if d.desc[a]["counted"][s]:
                    xa, xb = d.desc[a]["x_of_slot"][s], d.desc[b]["x_of_slot"][s]
                    v = (((WA * d.y[a, 1, s] + WB * d.y[b, 1, s]) * e).real - v0) / U["v_unit"]
                    out.setdefault(sc, []).append((round(xa, 6), round(xb, 6), U["a"][0] * xa + sign * U["a"][1] * xb, v))
    return out, U, d


cache = {}


def case(*k):
    if k not in cache:
        cache[k] = reads(*k)
    return cache[k]


t25 = 0
for line, head, rows in T.tables(os.path.join(FIRST, "REPORT_C2.md")):
    h = " | ".join(head)
    if h.startswith("x_A, x_B | y | 0.85 ps, corrected"):
        w = 0.7 if t25 == 0 else 0.5
        t25 += 1
    for c in rows:
        if h.startswith("arm | friction (ps) | w | grid | table | T | noise in y"):
            fr, w, g = float(c[1]), float(c[2]), c[3].replace(" ", "")
            out, U, d = case(c[0], fr, w, 1, g, c[4])
            free = {(a, b): v for a, b, y, v in out[0]}
            sd = math.sqrt(np.mean([(v - free[a, b]) ** 2 for a, b, y, v in out[1]]))
            a, b, y, v = min(out[0], key=lambda z: min(abs(z[3] - U["T"]), abs(z[3] + U["T"])))
            dist = min(abs(v - U["T"]), abs(v + U["T"]))
            ex = min(min(abs(z[2] - U["T"]), abs(z[2] + U["T"])) for z in out[0])
            T.check("REPORT_C2 5.1 closest point", line, c[5:], [U["T"], sd, a, b, y, v, dist, dist / sd, ex])
        elif h.startswith("x_A, x_B | y | 0.85 ps, corrected"):
            xa, xb = [float(x) for x in c[0].split(",")]
            e = [math.sqrt(w) * xa + math.sqrt(1 - w) * xb]
            for fr in (0.85, 0.40):
                for var in ("corrected", "uncorrected"):
                    out, U, d = case("A85", fr, w, 1, "5x5", var)
                    v = [z[3] for z in out[0] if (z[0], z[1]) == (xa, xb)][0]
                    e.append(v)
                    sym = lambda z: 0 if z < -U["T"] else 2 if z > U["T"] else 1
                    col = 2 + [(0.85, "corrected"), (0.85, "uncorrected"), (0.40, "corrected"), (0.40, "uncorrected")].index((fr, var))
                    if (sym(v) != sym(e[0])) != ("wrong" in c[col]):
                        T.bad_n["REPORT_C2 5.1 the 25 reads"] += 1
                        print("DIFFERS the word wrong", line, c)
            T.check("REPORT_C2 5.1 the 25 reads", line, [x.replace("(wrong)", "") for x in c[1:]], e)
        elif h.startswith("friction (ps) | noise scale | x | reads | shift that the noise makes"):
            fr, sc = float(c[0]), int(c[1])
            d = R.Rows(os.path.join(FIRST, "c2_rows", "c2_Q1_%s.json" % ("85" if fr == 0.85 else "40")))
            t = R.make_table(T.held["A85"], fr, 1.0)
            u = lambda k: ((d.y[k, 1, 1:] - 0.5 * (t["P0"] + t["P1"])) * np.exp(-1j * t["theta"])).real / t["M"]
            a, b = d.find(noise_scale=sc), d.find(noise_scale=0, twin_of_scale=sc)
            x = np.array([d.desc[k]["x_of_slot"][1:] for k in a])
            un, u0 = np.array([u(k) for k in a]), np.array([u(k) for k in b])
            lo, hi = (-1.0, 1.0) if c[2] == "all" else [float(z) for z in c[2].split(" to ")]
            m = (x > lo - 1e-6) & (x < hi + 1e-6)
            dv = (un - u0)[m]
            # the driver's rule (c2_extra.py): per x the mean of u - x with noise less the mean over all noise-free rows, weights reads / variance at this x; width = pooled inside each x
            allfree = d.find(noise_scale=0)
            xf, uf = np.array([d.desc[k]["x_of_slot"][1:] for k in allfree]), np.array([u(k) for k in allfree])
            rows_x = []
            for g in sorted(set(np.round(x[m], 6))):
                a_, f_ = (un - x)[np.abs(x - g) < 1e-9], (uf - xf)[np.abs(xf - g) < 1e-9]
                rows_x.append((len(a_), a_.mean() - f_.mean(), a_.std()))
            n_, m_, s_ = (np.array(z) for z in zip(*rows_x))
            w_ = n_ / s_ ** 2
            T.check("REPORT_C2 5.4 Q1 by parts, driver's weights", line, [c[3], c[4].split("(")[0], c[4].split("(")[1].rstrip(")"), c[5]], [n_.sum(), (m_ * w_).sum() / w_.sum(), w_.sum() ** -0.5, math.sqrt((s_ ** 2 * n_).sum() / n_.sum())])
            print("Q1 %.2f ps scale %d x %-12s printed %s, %s; plain mean %+.4f (%.4f), plain standard deviation %.4f" % (fr, sc, c[2], c[4], c[5], dv.mean(), dv.std() / math.sqrt(m.sum()), dv.std()))
        elif h.startswith("arm | friction (ps) | noise scale | W / W0 | slots | rms along"):
            arm, fr, sc, W = c[0], float(c[1]), int(c[2]), float(c[3])
            cases = [("A85S", fr, 0.7, 1, "5x5", "corrected")] if arm == "A85S" else [(arm, fr, w, 1, "5x5", v) for w in (0.7, 0.5) for v in ("corrected", "uncorrected")] + [(arm, fr, 0.7, 1, "9x9", "corrected")] + [
                (arm, fr, w, s, "11x11", v) for w, s in ((0.7, 1), (0.7, -1), (0.5, 1)) for v in ("corrected", "uncorrected")]
            tot, n = 0.0, 0
            for k in cases:
                if W not in W_OF[k[2]]:
                    continue
                out, U, d = case(*k)
                e = np.exp(-1j * U["theta"])
                for j in (0, 1):
                    if W_OF[k[2]][j] != W:
                        continue
                    ref = {}
                    for r in d.find(noise_scale=0, arm_number=j):
                        for s in range(1, 17):
                            ref.setdefault(round(d.desc[r]["x_of_slot"][s], 6), []).append(d.y[r, 1, s])
                    ref = {x: np.mean(v) for x, v in ref.items()}
                    for r in d.find(noise_scale=sc, arm_number=j):
                        for s in range(1, 17):
                            z = ((d.y[r, 1, s] - ref[round(d.desc[r]["x_of_slot"][s], 6)]) * e).real
                            tot += z * z
                            n += 1
            rms = math.sqrt(tot / n)
            T.check("REPORT_C2 5.5 noise of the single arms", line, [c[4], c[5]], [n, rms])
            print("noise of an arm: %s %.2f scale %d W %.4f: mine %d slots, rms %.5f; printed %s, %s" % (arm, fr, sc, W, n, rms, c[4], c[5]))
print("\n%-48s %8s %8s" % ("table", "equal", "differ"))
for k in sorted(set(T.ok_n) | set(T.bad_n)):
    print("%-48s %8d %8d" % (k, T.ok_n[k], T.bad_n[k]))
# the misses as printed: point, y, count, symbol
A, n_ok, n_bad = T.A, 0, 0
for line, head, rows in T.tables(os.path.join(FIRST, "REPORT_C2.md")):
    if head[0] != "case" or not head[1].startswith("noise scale"):
        continue
    for c in rows:
        sc = int(c[1])
        q3 = "x" in c[0].split(",")[3] if len(c[0].split(",")) > 3 else False
        w = 0.5 if "w = 0.5" in c[0] else 0.7
        fr = 0.85 if "0.85 ps" in c[0] else 0.40
        var = "uncorrected" if "uncorrected" in c[0] else "corrected"
        if q3:
            q = T.q3("A85S" if c[0].startswith("A85S") else "A85", fr, w, "9x9" if "9 x 9" in c[0] else "5x5", var, sc)
        else:
            q = T.q2(fr, w, -1 if "B -" in c[0] else 1, var, sc)
        want = {(m["x_A"], m["x_B"]): m for m in q["misses"]}
        got = 0
        for part in c[2].split(";"):
            m = re.match(r"\s*\(([-\d.]+), ([-\d.]+)\) y = ([-+\d.]+): (\d+)(?: of (\d+), symbol (\d) read as ([\d/]+))?", part)
            x = want[float(m.group(1)), float(m.group(2))]
            ok = abs(x["y"] - float(m.group(3))) < 5.1e-5 and x["times"] == int(m.group(4))
            if m.group(5):
                ok &= int(m.group(6)) == x["true"] and [int(z) for z in m.group(7).split("/")] == x["read_as"] and int(m.group(5)) == q["reads_per_point"][0]
            n_ok, n_bad, got = n_ok + ok, n_bad + (not ok), got + 1
        if got != len(want):
            n_bad += 1
            print("number of points differs", c)
print("missed points as printed in 5.1 and 5.2: %d right, %d wrong" % (n_ok, n_bad))
