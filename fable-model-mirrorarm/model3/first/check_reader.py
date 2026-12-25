# -*- coding: utf-8 -*-
"""My own second reader, written apart from ladder4.py and rows4.py (plain loops, exact sums), against result3_first.json.  It uses the row files and the plan's text only.  Written 24 December 2026.  usage: check_reader.py    writes check_reader.json"""
import cmath
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)); END = 1             # read end 42.864 is the second of the three


def rows(name):
    d = json.load(open(os.path.join(HERE, "rows", name), encoding="utf-8")); out = []
    for k, r in enumerate(d["rows"]):
        y = [None if a is None else complex(a, b) for a, b in zip(d["y_re"][k][END], d["y_im"][k][END])]; out.append((r, y))
    return out


def grouped(rs, **want):
    """{group: [(levels, y) of arm 0, arm 1, ...]}"""
    g = {}
    for r, y in rs:
        if all(r[k] == v for k, v in want.items()):
            g.setdefault(r["group"], {})[r["arm_number"]] = (r["levels"], y)
    return {k: [v[a] for a in sorted(v)] for k, v in g.items()}


def cut(gr):
    n = len(next(iter(gr.values()))); one = {0: [], 1: []}
    for arms in gr.values():
        for lev, y in arms:
            for s in range(1, 17):
                one[int(lev[s])].append(y[s])
    best = None
    for i in range(720):
        e = cmath.exp(-1j * math.pi * i / 360); v = {b: [(z * e).real for z in one[b]] for b in (0, 1)}; a0, A0, a1, A1 = min(v[0]), max(v[0]), min(v[1]), max(v[1])
        lo = [j * a1 + (n - j) * a0 for j in range(n + 1)]; up = [j * A1 + (n - j) * A0 for j in range(n + 1)]; m = [(lo[j] - up[j - 1]) / 2 for j in range(1, n + 1)]
        if best is None or min(m) > best[0]:
            best = (min(m), i * 0.5, e, [(lo[j] + up[j - 1]) / 2 for j in range(1, n + 1)], m, lo, up)
    return best[1:]


def count(c, gr, free, n):
    th, e, c_, m, lo, up = c; wl = 0; wrong = {}; dv = []; low = math.inf; inside = True; slots = 0
    f = {2: dict(SUM=lambda k: k == 1, CARRY=lambda k: k == 2, OR=lambda k: k > 0), 3: dict(MAJ=lambda k: k > 1, SUM=lambda k: k % 2 == 1, CARRY=lambda k: k > 1), 7: {"bit%d" % b: (lambda k, b=b: (k // 2 ** b) % 2 == 1) for b in range(3)}}[n]
    wrong = {k: 0 for k in f}
    for g in gr:
        for s in range(1, 17):
            y = [a[1][s] for a in gr[g]]
            if any(x is None for x in y):
                continue
            true = sum(int(a[0][s]) for a in gr[g]); assert [a[0] for a in gr[g]] == [a[0] for a in free[g]]
            v, v0 = (sum(y) * e).real, (sum(a[1][s] for a in free[g]) * e).real; dv.append(v - v0); slots += 1; got = sum(1 for x in c_ if v > x); inside &= lo[true] - 1e-12 <= v0 <= up[true] + 1e-12
            if got != true:
                wl += 1
            else:
                k = min(range(n), key=lambda i: abs(v - c_[i])); low = min(low, abs(v - c_[k]) / m[k])
            for k in f:
                wrong[k] += f[k](got) != f[k](true)
    sp = math.sqrt(math.fsum(x * x for x in dv) / len(dv)); return dict(slots=slots, wrong_level=wl, wrong=wrong, spread=sp, F=[x / sp for x in m], lowest_right=low, twins_inside=inside)


if __name__ == "__main__":
    out = []; worst = 0.0; same = True
    for S in json.load(open(os.path.join(HERE, "result3_first.json"), encoding="utf-8"))["sets"]:
        if S["name"].startswith("C0"):
            continue
        n = len(S["arms"]); t = rows("tune_%s.json" % S["name"]); nf = grouped(t, clock=S["clock"], noise_scale=0); c = cut(nf); d = [abs(a - b) for a, b in zip(c[2], S["thresholds"])] + [abs(a - b) for a, b in zip(c[3], S["margins"])] + [abs(c[0] - S["theta_deg"])]
        q = count(c, grouped(t, clock=S["clock"], noise_scale=1), nf, n); d += [abs(q["spread"] - S["spread"])] + [abs(a / b - 1) for a, b in zip(q["F"], S["F"])]; same &= q["wrong_level"] == S["wrong_tuning"]["level"] and S["occurred_levels_inside_bounds"] is True
        for T in S["tests"]:
            f = {"random": "random%d", "program_mode_1": "mode1_%d", "program_mode_2": "mode2_%d"}[T["kind"]] % T["noise_scale"]; r = rows("%s_%s.json" % (f, S["name"])); q = count(c, grouped(r, noise_scale=T["noise_scale"]), grouped(r, noise_scale=0), n)
            d += [abs(q["spread"] / T["spread"] - 1), abs(q["lowest_right"] / T["lowest_right"] - 1)]; ok = q["slots"] == T["slots_read"] and q["wrong_level"] == T["wrong_level"] and q["wrong"] == T["wrong"] and q["twins_inside"] == T["twins_without_noise"]["inside_the_bounds_of_the_tuning_rows"]; same &= ok
            out.append(dict(set=S["name"], rows=f, slots=q["slots"], wrong_level=q["wrong_level"], wrong=q["wrong"], smallest_F=min(q["F"]), lowest_right=q["lowest_right"], counts_as_the_driver=ok)); print(json.dumps(out[-1]), flush=True)
        worst = max([worst] + d); print("%s: largest difference of any number from the driver's %.1e" % (S["name"], max(d)), flush=True)
    print("all counts as the driver's:", same, "; largest difference of a number %.1e" % worst); json.dump(dict(rows=out, all_counts_the_same=same, largest_difference=worst), open(os.path.join(HERE, "check_reader.json"), "w"), indent=1)
