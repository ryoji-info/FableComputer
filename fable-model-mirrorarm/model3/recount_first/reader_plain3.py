# -*- coding: utf-8 -*-
"""reader_plain3.py - a second reader of mine in plain Python (no numpy, nothing from reader3.py), for all counts of round 3.
It reads the same row files, does the rules again in another form, and compares with a recount file given as argument.
Rules used in another form: the margins of amendment A2 as
    2 m_j = a1_min - a0_max - (j-1)(a1_max - a1_min) - (n-j)(a0_max - a0_min)
and decoding by stepping through the thresholds. The tables of the analogue unit: P0, P1 and the gains with cmath."""
import cmath
import json
import math
import os
import sys

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
ROUND2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "first", "rows")
REC = json.load(open(sys.argv[1], encoding="utf-8"))
SETS = {s["name"]: s for s in REC["sets"]}
worst = {"float": 0.0, "where": ""}
ndiff = [0]
nint = [0]
nfloat = [0]


def same(where, mine, theirs):
    """compare: integers and words must be equal, floats close"""
    if isinstance(mine, float):
        nfloat[0] += 1
        d = abs(mine - theirs) / max(1e-30, abs(mine), 1e-3)
        if d > worst["float"]:
            worst["float"], worst["where"] = d, where
        if d > 1e-9:
            ndiff[0] += 1
            print("DIFFERS", where, mine, theirs)
    else:
        nint[0] += 1
        if mine != theirs:
            ndiff[0] += 1
            print("DIFFERS", where, mine, theirs)


def read(path, key="y"):
    d = json.load(open(path, encoding="utf-8"))
    desc = d["rows"] if "rows" in d else d["job"]["rows"]
    re, im = d[key + "_re"], d[key + "_im"]

    def y(row, slot, end=1):
        a, b = re[row][end][slot], im[row][end][slot]
        return None if a is None or b is None else complex(a, b)
    return d, desc, y


def freeze(y, desc, tune_rows, n, slots=range(1, 17)):
    """amendment A2 from the noise-free arm rows"""
    zero, one = [], []
    for k in tune_rows:
        for s in slots:
            (one if desc[k]["levels"][s] == 1.0 else zero).append(y(k, s))
    best = None
    for step in range(720):
        deg = step / 2.0
        c, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        p0 = [z.real * c + z.imag * si for z in zero]
        p1 = [z.real * c + z.imag * si for z in one]
        a0m, a0x, a1m, a1x = min(p0), max(p0), min(p1), max(p1)
        m = [(a1m - a0x - (j - 1) * (a1x - a1m) - (n - j) * (a0x - a0m)) / 2 for j in range(1, n + 1)]
        if best is None or min(m) > best[0]:
            th = [((j - 1) * a1x + (n - j + 1) * a0x + j * a1m + (n - j) * a0m) / 2 for j in range(1, n + 1)]
            best = (min(m), deg, th, m)
    return best[1], best[2], best[3]


def proj(z, deg):
    return z.real * math.cos(math.radians(deg)) + z.imag * math.sin(math.radians(deg))


def decode(v, th):
    lev = 0
    while lev < len(th) and v > th[lev]:
        lev += 1
    return lev


def group_rows(desc, pred, n):
    g = {}
    for k, r in enumerate(desc):
        if pred(r):
            g.setdefault(r["group"], []).append((r["arm_number"], k))
    out = []
    for name in sorted(g):
        m = sorted(g[name])
        assert [a for a, _ in m] == list(range(n))
        out.append([k for _, k in m])
    return out


def names_of(n):
    if n == 2:
        return {"SUM": lambda q: q == 1, "CARRY": lambda q: q == 2, "OR": lambda q: q > 0}
    if n == 3:
        return {"MAJ": lambda q: q > 1, "SUM": lambda q: q % 2 == 1, "CARRY": lambda q: q > 1}
    return {"bit%d" % b: (lambda q, b=b: (q >> b) % 2 == 1) for b in range(3)}


def batch(desc, y, noisy, quiet, deg, th, m, n, y_q=None, number=None):
    f = names_of(n)
    r = dict(slots=0, wrong_level=0, wrong={k: 0 for k in f}, sq=0.0, lowest=None)
    y_q = y_q or y
    for i, (g, q) in enumerate(zip(noisy, quiet)):
        for s in range(1, len(desc[g[0]]["levels"])):
            zs = [y(k, s) for k in g]
            if any(z is None for z in zs):
                continue
            v = sum(proj(z, deg) for z in zs)
            v0 = sum(proj(y_q(k, s), deg) for k in q)
            true = sum(1 for k in g if desc[k]["levels"][s] == 1.0)
            x = v + (number[i][s] if number else 0.0)
            d = decode(x, th)
            r["slots"] += 1
            r["wrong_level"] += d != true
            for k in f:
                r["wrong"][k] += f[k](d) != f[k](true)
            r["sq"] += (v - v0) ** 2
            if d == true:
                a, b = min((abs(x - c), j) for j, c in enumerate(th))
                w = a / m[b]
                r["lowest"] = w if r["lowest"] is None or w < r["lowest"] else r["lowest"]
    r["spread"] = math.sqrt(r["sq"] / r["slots"])
    return r


def check_batch(where, r, t):
    same(where + " slots", r["slots"], t["slots_read"])
    same(where + " wrong level", r["wrong_level"], t["wrong_level"])
    for k, v in r["wrong"].items():
        same(where + " wrong " + k, v, t["wrong"][k])
    same(where + " lowest right", float(r["lowest"]), t["lowest_right"])
    if t.get("spread"):
        same(where + " spread", r["spread"], t["spread"])


def check_cal(where, s, deg, th, m):
    same(where + " theta", float(deg), s["theta_deg"])
    for j in range(len(th)):
        same(where + " c%d" % (j + 1), th[j], s["thresholds"][j])
        same(where + " m%d" % (j + 1), m[j], s["margins"][j])


# ---------------------------------------------------------------------------------------------------- sets of part 1
for name, n, clock, files in (("HS-85", 2, 0.260, ("random",)), ("HS-40", 2, 0.375, ("random",)), ("G3-85", 3, 0.185, ("random", "mode1", "mode2")),
                              ("G3-40", 3, 0.255, ("random", "mode1", "mode2")), ("G7-85", 7, 0.185, ("random",)), ("G7-40", 7, 0.255, ("random",))):
    S = SETS[name]
    d, desc, y = read(os.path.join(FIRST, "rows", "tune_%s.json" % name))
    todo = [clock] if "clocks" not in S else [c["clock"] for c in S["clocks"]]
    frozen = None
    for c in todo:
        nf = group_rows(desc, lambda r: r["noise_scale"] == 0 and r["clock"] == c, n)
        no = group_rows(desc, lambda r: r["noise_scale"] == 1 and r["clock"] == c, n)
        deg, th, m = freeze(y, desc, [k for g in nf for k in g], n)
        r = batch(desc, y, no, nf, deg, th, m, n)
        s = S if "clocks" not in S else [q for q in S["clocks"] if q["clock"] == c][0]
        check_cal("%s %.3f" % (name, c), s, deg, th, m)
        same("%s %.3f tuning spread" % (name, c), r["spread"], s["spread"])
        same("%s %.3f F_min" % (name, c), min(m) / r["spread"], s["F_min"])
        same("%s %.3f tuning wrong level" % (name, c), r["wrong_level"], s["wrong_level_tuning"] if "clocks" in S else s["tuning_with_noise"]["wrong_level"])
        if c == clock:
            frozen = (deg, th, m)
    deg, th, m = frozen
    kinds = {"random": "random", "mode1": "program_mode_1", "mode2": "program_mode_2"}
    for f in files:
        for scale in (1, 2):
            fn = "%s%s%d_%s.json" % (f, "_" if f != "random" else "", scale, name)
            d, desc, y = read(os.path.join(FIRST, "rows", fn))
            no = group_rows(desc, lambda r: r["noise_scale"] == scale, n)
            nf = group_rows(desc, lambda r: r["noise_scale"] == 0, n)
            r = batch(desc, y, no, nf, deg, th, m, n)
            t = [q for q in S["tests"] if q["kind"] == kinds[f] and q["noise_scale"] == scale][0]
            check_batch(fn, r, t)
            if f != "random":
                w = {0: 0, 1: 0}
                first = [0, 0]
                for g in no:
                    p = desc[g[2]]["levels"]
                    for s in range(1, 17):
                        v = sum(proj(y(k, s), deg) for k in g)
                        out = decode(v, th) >= 2
                        a, b = desc[g[0]]["levels"][s], desc[g[1]]["levels"][s]
                        gate = (a + b > 0) if p[s] == 1.0 else (a + b == 2)
                        w[int(p[s])] += out != gate
                        if p[s] != p[s - 1]:
                            first[0] += 1
                            first[1] += out != gate
                same(fn + " wrong AND", w[0], t["wrong_AND"])
                same(fn + " wrong OR", w[1], t["wrong_OR"])
                same(fn + " first slots", first, [t["first_slots_after_a_change"]["slots"], t["first_slots_after_a_change"]["wrong"]])

# ------------------------------------------------------------------------------------------------------------- C0
for stored, clock in (("A85-G-85", 0.185), ("A40-G-40", 0.255)):
    S = SETS["C0 " + stored]
    d, desc, y = read(os.path.join(ROUND2, "tune_%s.json" % stored), "Z")
    d2, desc2, y2 = read(os.path.join(ROUND2, "test_%s_c%.3f.json" % (stored, clock)), "Z")
    for dd in (desc, desc2):
        for r in dd:
            r["group"], r["arm_number"], r["levels"] = r["pair"], "AB".index(r["arm"]), [float(b) for b in r["bits"]]
    nf = group_rows(desc, lambda r: r["noise_scale"] == 0 and r["clock"] == clock, 2)
    no = group_rows(desc, lambda r: r["noise_scale"] == 1 and r["clock"] == clock, 2)
    deg, th, m = freeze(y, desc, nf[0], 2)
    check_cal("C0 " + stored, S, deg, th, m)
    r = batch(desc, y, no, nf * 8, deg, th, m, 2)
    same("C0 %s tuning spread" % stored, r["spread"], S["spread"])
    for scale in (1, 2):
        g = group_rows(desc2, lambda r: r["noise_scale"] == scale, 2)
        r = batch(desc2, y2, g, nf * 64, deg, th, m, 2, y_q=y)
        check_batch("C0 %s scale %d" % (stored, scale), r, [q for q in S["tests"] if q["noise_scale"] == scale][0])

# --------------------------------------------------------------------------------------------------------- stored state
for name, n in (("ACC-85", 2), ("ACC-40", 2), ("SER-85", 3), ("SER-40", 3)):
    S = SETS[name]
    d, desc, y = read(os.path.join(FIRST, "c2_rows", "c2_tune_%s.json" % name))
    nf = group_rows(desc, lambda r: r["noise_scale"] == 0, n)
    no = group_rows(desc, lambda r: r["noise_scale"] == 1, n)
    deg, th, m = freeze(y, desc, [k for g in nf for k in g], n)
    check_cal(name, S, deg, th, m)
    spread = batch(desc, y, no, nf, deg, th, m, n)["spread"]
    same(name + " spread", spread, S["spread"])
    for f, tw in ([("c2_loop_", "c2_twin_"), ("c2_loop96_", "c2_twin96_")] if n == 2 else [("c2_loop_", "c2_twin_")]):
        d, desc, y = read(os.path.join(FIRST, "c2_rows", f + name + ".json"))
        dt, desct, yt = read(os.path.join(FIRST, "c2_rows", tw + name + ".json"))
        twin = {json.dumps(r["levels"]): k for k, r in enumerate(desct)}
        info = d["groups"]
        kinds = []
        for g in info:
            if (g["kind"], g["noise_scale"], g["s_stage"]) not in kinds:
                kinds.append((g["kind"], g["noise_scale"], g["s_stage"]))
        for kind, scale, ss in kinds:
            idx = [i for i, g in enumerate(info) if (g["kind"], g["noise_scale"], g["s_stage"]) == (kind, scale, ss)]
            mem = [[n * i + a for a in range(n)] for i in idx]
            qu = [[twin[json.dumps(desc[k]["levels"])] for k in g] for g in mem]
            num = [[ss * spread * z for z in info[i]["stage_unit_normal"]] for i in idx]      # my own number, from my own spread
            t = [q for q in S["tests"] if (q["kind"], q["noise_scale"], q["s_stage"]) == (kind, scale, ss)][0]
            r = batch(desc, y, mem, qu, deg, th, m, n, y_q=yt, number=num)
            check_batch("%s %s n%d s%d" % (name, kind, scale, ss), r, t)
            c = dict(upd=0, upd_bad=0, ideal_bad=0, reg_bad=0, sum_bits=0, sum_bad=0, car=0, car_bad=0, words=0, word_bad=0)
            for g, i, nu in zip(mem, idx, num):
                lev = [[int(q) for q in desc[k]["levels"]] for k in g]
                S_ = len(lev[0])
                dec = [decode(sum(proj(y(k, s), deg) for k in g) + nu[s], th) for s in range(S_)]
                if n == 2:
                    want = lev[0][0]
                    for s in range(S_):
                        new = 1 if dec[s] == 1 else 0
                        want = (want + lev[1][s]) % 2
                        if s:
                            c["upd"] += 1
                            c["upd_bad"] += new != (lev[0][s] + lev[1][s]) % 2
                            c["ideal_bad"] += new != want
                        if s + 1 < S_:
                            c["reg_bad"] += lev[0][s + 1] != new
                else:
                    for first in (1, 9):
                        A = sum(lev[0][first + q] * 2 ** q for q in range(8))
                        B = sum(lev[1][first + q] * 2 ** q for q in range(8))
                        got = sum((dec[first + q] % 2) * 2 ** q for q in range(8)) + (256 if dec[first + 7] >= 2 else 0)
                        c["words"] += 1
                        c["word_bad"] += got != A + B
                        for q in range(8):
                            s = first + q
                            c["sum_bits"] += 1
                            c["sum_bad"] += dec[s] % 2 != ((A + B) >> q) % 2
                            c["car"] += 1
                            c["car_bad"] += (dec[s] >= 2) != (lev[0][s] + lev[1][s] + lev[2][s] >= 2)
                    for s in range(S_ - 1):
                        c["reg_bad"] += lev[2][s + 1] != (0 if s + 1 in (1, 9) else int(dec[s] >= 2))
            w = "%s %s n%d s%d " % (name, kind, scale, ss)
            same(w + "register", c["reg_bad"], t["check_register_levels_that_are_not_the_decision"])
            if n == 2:
                same(w + "updates", [c["upd"], c["upd_bad"], c["ideal_bad"]], [t["updates"], t["wrong_updates"], t["reads_against_ideal_sequence"]["wrong"]])
            else:
                same(w + "words", [c["sum_bits"], c["sum_bad"], c["car"], c["car_bad"], c["words"], c["word_bad"]],
                     [t["sum_bits"], t["wrong_sum_bits"], t["carries_decided"], t["wrong_carries"], t["words"], t["wrong_words"]])

# ------------------------------------------------------------------------------------------------------- analogue unit
A = REC["analogue"]
P = {}
for arm, fn in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json")):
    for r in json.load(open(os.path.join(FIRST, fn), encoding="utf-8"))["rows"]:
        if r["lam"] in (0.0, 1.0):
            P[arm, r["friction_ps"], r["W_over_W0"], int(r["lam"])] = complex(*r["y"][1])
Z0 = {}
for r in json.load(open(os.path.join(FIRST, "c2_held_x.json"), encoding="utf-8"))["rows"]:
    if r["x"] in (None, 0, 0.0):
        Z0[r["arm"], r["friction_ps"], r["W_over_W0"], "uncorrected" if r["x"] is None else "corrected"] = complex(*r["y"])


def unit(arm, fr, w, variant):
    WA, WB = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}[w]
    dA, dB = P[arm, fr, WA, 1] - P[arm, fr, WA, 0], P[arm, fr, WB, 1] - P[arm, fr, WB, 0]
    tot = WA * dA + WB * dB
    e = tot.conjugate() / abs(tot)
    GA, GB = WA * (dA * e).real / 2 / math.sqrt(w), WB * (dB * e).real / 2 / math.sqrt(1 - w)     # w_i M_i cos(theta_i - theta) / a_i
    z = WA * Z0[arm, fr, WA, variant] + WB * Z0[arm, fr, WB, variant]
    return WA, WB, e, min(GA, GB), (z * e).real


def pair_reads(fn, arm, fr, w, sign, variant):
    d, desc, y = read(os.path.join(FIRST, "c2_rows", fn))
    WA, WB, e, vu, v0 = unit(arm, fr, w, variant)
    pair = {}
    for k, r in enumerate(desc):
        pair.setdefault((r["noise_scale"], r["group"]), {})[r["arm"]] = k
    out = []
    for (scale, g), m in sorted(pair.items()):
        a, b = desc[m["A"]], desc[m["B"]]
        for s in range(17):
            if a["counted"][s]:
                v = ((WA * y(m["A"], s) + WB * y(m["B"], s)) * e).real - v0
                out.append((scale, a["read_number"][s], a["x_of_slot"][s], b["x_of_slot"][s],
                            math.sqrt(w) * a["x_of_slot"][s] + sign * math.sqrt(1 - w) * b["x_of_slot"][s], v / vu))
    return out, vu


for q in A["Q2"]:
    ft = "85" if q["friction_ps"] == 0.85 else "40"
    code = "w%.1f%s_%s" % (q["w"], "p" if q["sign_B"] == 1 else "m", "cor" if q["variant"] == "corrected" else "unc")
    out, vu = pair_reads("c2_Q2_%s_%s.json" % (ft, code), "A85", q["friction_ps"], q["w"], q["sign_B"], q["variant"])
    c = [0, 0, 0, 0, 0, 0]
    for scale, num, xa, xb, yy, v in out:
        if scale != q["noise_scale"] or abs(yy) < 1e-9:
            continue
        ok = v * yy > 0
        near = abs(yy) < 0.02
        c[0] += 1
        c[1] += ok
        c[2 if near else 4] += 1
        c[3 if near else 5] += ok
    w = "Q2 %s %s n%d" % (ft, code, q["noise_scale"])
    same(w, c, [q["reads"], q["right"], q["near_zero"]["reads"], q["near_zero"]["right"], q["others"]["reads"], q["others"]["right"]])
    same(w + " v_unit", vu, q["v_unit"])
for q in A["Q3"]:
    ft = "85" if q["friction_ps"] == 0.85 else "40"
    code = "w%.1f_%s" % (q["w"], "cor" if q["variant"] == "corrected" else "unc")
    fn = "c2_%s_%s_%s.json" % ("Q3S" if q["arm"] == "A85S" else "Q3n" if q["grid"] == "9x9" else "Q3", ft, code)
    out, vu = pair_reads(fn, q["arm"], q["friction_ps"], q["w"], 1, q["variant"])
    T = (math.sqrt(q["w"]) + math.sqrt(1 - q["w"])) / 3
    pts = 81 if q["grid"] == "9x9" else 25
    c = [0, 0, 0, 0]
    for scale, num, xa, xb, yy, v in out:
        if scale != q["noise_scale"]:
            continue
        sym = lambda z: 0 if z < -T else 2 if z > T else 1
        bad = sym(v) != sym(yy)
        c[0] += 1
        c[1] += bad
        if num < 8 * pts:
            c[2] += 1
            c[3] += bad
    f8 = q["first_8_per_point"] or dict(reads=c[2], wrong=c[3])
    same("%s n%d" % (fn, q["noise_scale"]), c, [q["reads"], q["wrong"], f8["reads"], f8["wrong"]])
    same("%s v_unit" % fn, vu, q["v_unit"])
for q in A["Q1"]:
    ft = "85" if q["friction_ps"] == 0.85 else "40"
    d, desc, y = read(os.path.join(FIRST, "c2_rows", "c2_Q1_%s.json" % ft))
    p0, p1 = P["A85", q["friction_ps"], 1.0, 0], P["A85", q["friction_ps"], 1.0, 1]
    e = (p1 - p0).conjugate() / abs(p1 - p0)
    M = abs(p1 - p0) / 2
    zero = (Z0["A85", q["friction_ps"], 1.0, "corrected"] * e).real
    dev = []
    above = {r: [0] * 21 for r in (-2, -1, 0, 1, 2)}
    for k, r in enumerate(desc):
        if r["noise_scale"] == q["noise_scale"]:
            for s in range(1, 17):
                z = y(k, s)
                dev.append(((z - (p0 + p1) / 2) * e).real / M - r["x_of_slot"][s])
                i = round((r["x_of_slot"][s] + 1) * 10)
                for c in above:
                    above[c][i] += (z * e).real - zero > c / 3 * M
    mean = sum(dev) / len(dev)
    w = "Q1 %s n%d" % (ft, q["noise_scale"])
    same(w + " reads", len(dev), q["reads"])
    same(w + " shift", mean, q["shift_mean_u_minus_x"])
    same(w + " width", math.sqrt(sum((x - mean) ** 2 for x in dev) / len(dev)), q["width_std_u_minus_x"])
    for t in q["thresholds"]:
        same(w + " above %+.2f" % t["r"], above[round(3 * t["r"])], t["reads_above"])
print("compared: %d counts or lists of counts, %d other numbers; differences: %d; largest relative difference of a number %.2e (%s)" % (
    nint[0], nfloat[0], ndiff[0], worst["float"], worst["where"]))
