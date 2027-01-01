# -*- coding: utf-8 -*-
"""Recount of the first code: my reader against a second, slow one (plain Python loops, cmath, its own loading of the files; it takes
nothing from rows_in.py or recount8.py).  Compares step, axis, spreads, counts and extremes of every set with recount8_first.json."""
import cmath
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "first", "rows")
rec = json.load(open(os.path.join(HERE, "recount8_first.json"), encoding="utf-8"))
sets = {s["name"]: s for s in rec["sets"]}
sets.update({s["name"]: s for s in rec["U"]["counted"]})


def load(name):
    D = {}
    for p in glob.glob(os.path.join(ROWS, name, "*.json")):
        for r in json.load(open(p, encoding="utf-8"))["rows"]:
            if r["group"] is None:
                continue
            k = (r["what"], r["group"], r["cell"], r["kind"])
            assert k not in D
            D[k] = r
    return D


def out(r, s):
    return complex(r["y_re"][1][s], r["y_im"][1][s])


def frame(D, what="tune_nf"):
    acc = {"PH": [], "PL": [], "NH": [], "NL": []}
    for (w, g, c, k), r in D.items():
        if w == what:
            for s in range(1, 17):
                if abs(r["g"][s]) == 1:
                    acc[k + r["levels"][s]].append(out(r, s) / r["g"][s])
    a = {x: sum(v) / len(v) for x, v in acc.items()}
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    return cmath.phase(S), abs(S)


def nearest_int_halves_up(x):
    return math.floor(x + 0.5)


def nearest_of_parity(x, n):
    """search by hand: the integer m with m - n even that is nearest to x"""
    b = math.floor(x)
    cand = [m for m in range(b - 3, b + 5) if (m - n) % 2 == 0]
    return min(cand, key=lambda m: abs(m - x))


def reads(D, what, K, th, s, inp, unit, groups):
    cells = [(g, c) for g in range(1, groups + 1) for c in range(1, 17)]
    for m in range(len(cells) // K):
        run = cells[m * K:(m + 1) * K]
        for slot in range(1, 17):
            Z, cnt, n = 0j, 0.0, 0
            for (g, c) in run:
                p, q = D[(what, g, c, "P")], D[(what, g, c, "N")]
                Z += out(p, slot) + out(q, slot)
                t, b = p["trit"][slot], p["input"][slot]
                assert t == q["trit"][slot] and b == q["input"][slot]
                val = {"sign": 2 * b - 1, "on_off": b, "digit": b, "number": (2 * b - 255) / 255}[inp]
                cnt += t * val
                n += t != 0
            yield (Z * cmath.exp(-1j * th)).real / s * unit, cnt, n


worst, checked, bad = 0.0, 0, []


def same(what, a, b, tol=1e-9):
    global worst, checked
    checked += 1
    d = abs(a - b)
    worst = max(worst, d)
    if d > tol:
        bad.append((what, a, b))


fr = {}
for name in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "U-85", "U-40", "A8-85", "A8-40"):
    D = load(name)
    S = sets[name]
    fam, f = name.rsplit("-", 1)
    if fam in ("R-SG", "R-OO", "S-SG"):
        fr[name] = frame(D)
    th, s = fr[{"B2-SG": "R-SG-", "B2-OO": "R-OO-", "U": "R-SG-", "A8": "R-SG-"}.get(fam, fam + "-") + f]
    if "step" in S:
        same(name + " step", s, S["step"])
        same(name + " theta", math.degrees(th), S["theta_deg"])
    unit = 3 if fam.startswith("B2") else 1
    inp = S["input"]
    G = {}
    for (w, g, c, k) in D:
        G[w] = max(G.get(w, 0), g)
    for e in S["per_K"]:
        K = e["K"]
        if fam == "A8":
            for nm, w in (("noise_free", "twin_nf"), ("with_noise", "test_n1")):
                q = [(v, c) for v, c, n in reads(D, w, K, th, s, inp, unit, G[w])]
                ms = sum((v - c) ** 2 for v, c in q) / len(q)
                same("%s K%d rms %s" % (name, K, nm), math.sqrt(ms), e["rms_e_" + nm])
                same("%s K%d dB %s" % (name, K, nm), 10 * math.log10(sum(c * c for v, c in q) / len(q) / ms), e["ratio_dB_" + nm])
            continue
        if e.get("spread"):
            a = [v for v, c, n in reads(D, "tune_nf", K, th, s, inp, unit, G["tune_nf"])]
            b = [v for v, c, n in reads(D, "tune_n1", K, th, s, inp, unit, G["tune_n1"])]
            same("%s K%d spread" % (name, K), math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)), e["spread"])
        for o in e["tests"]:
            w = "test_n%d" % o["noise_scale"]
            q = list(reads(D, w, K, th, s, inp, unit, G[w]))
            same("%s K%d n%d reads" % (name, K, o["noise_scale"]), len(q), o["reads"])
            same("%s K%d n%d wrong plain" % (name, K, o["noise_scale"]), sum(nearest_int_halves_up(v) != c for v, c, n in q), o["wrong_plain"])
            if "wrong_parity" in o:
                same("%s K%d n%d wrong parity" % (name, K, o["noise_scale"]), sum(nearest_of_parity(v, n) != c for v, c, n in q), o["wrong_parity"])
                same("%s K%d n%d lowest parity" % (name, K, o["noise_scale"]), min(1 - abs(v - c) for v, c, n in q if nearest_of_parity(v, n) == c), o["lowest_right_parity"])
            same("%s K%d n%d lowest plain" % (name, K, o["noise_scale"]), min((0.5 - abs(v - c)) / 0.5 for v, c, n in q if nearest_int_halves_up(v) == c), o["lowest_right_plain"])
            same("%s K%d n%d rms" % (name, K, o["noise_scale"]), math.sqrt(sum((v - c) ** 2 for v, c, n in q) / len(q)), o["rms_v_minus_c"])
            same("%s K%d n%d mean" % (name, K, o["noise_scale"]), sum(v - c for v, c, n in q) / len(q), o["mean_v_minus_c"])
            same("%s K%d n%d largest" % (name, K, o["noise_scale"]), max(abs(v - c) for v, c, n in q), o["largest_abs_v_minus_c"])
print("slow reader against recount8.py: %d numbers compared, largest difference %.2e, above 1e-9: %d" % (checked, worst, len(bad)))
for b in bad[:40]:
    print("  ", b)
