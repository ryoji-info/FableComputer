# -*- coding: utf-8 -*-
"""reader_plain.py - the same recount once more, in plain Python with loops and math only (no numpy, nothing shared with
reader2.py but the texts it was written from).  The output of an arm is formed here from the two stored ends:
odd part (Zright - Zleft)/2 for a mirrored arm, the drain end for a quarter cell.
Compares with recount_first.json and prints the largest differences."""
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
ORDER = "00 00 01 00 10 00 11 01 01 10 01 11 10 10 11 11 00".split()
ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]


def out_phasor(d, k, e, s, mirror):
    r = (d["Zright_re"][k][e][s], d["Zright_im"][k][e][s])
    if r[0] is None or r[1] is None:
        return None
    if not mirror:
        return complex(*r)
    l = (d["Zleft_re"][k][e][s], d["Zleft_im"][k][e][s])
    if l[0] is None or l[1] is None:
        return None
    return (complex(*r) - complex(*l)) / 2


def along(z, deg):
    t = deg * math.pi / 180
    return z.real * math.cos(t) + z.imag * math.sin(t)


def axes(ZA, ZB):
    """ZA, ZB: lists of 17 phasors of the noise-free rows"""
    S = range(1, 17)
    tot = 0j
    for s in S:
        if ORDER[s] == "10":
            tot += ZA[s] - ZB[s]
    thS = math.degrees(math.atan2(tot.imag, tot.real))
    ne = [abs(along(ZA[s] - ZB[s], thS)) for s in S if ORDER[s][0] != ORDER[s][1]]
    eq = [abs(along(ZA[s] - ZB[s], thS)) for s in S if ORDER[s][0] == ORDER[s][1]]
    res = {"SUM": (thS, (min(ne) + max(eq)) / 2, (min(ne) - max(eq)) / 2)}
    for name, high in (("CARRY", ("11",)), ("OR", ("01", "10", "11"))):
        best = None
        for half in range(0, 720):
            deg = half / 2
            up, dn = 1e99, -1e99
            for s in S:
                v = along(ZA[s] + ZB[s], deg)
                if ORDER[s] in high:
                    up = min(up, v)
                else:
                    dn = max(dn, v)
            if best is None or up - dn > best[0]:
                best = (up - dn, deg, (up + dn) / 2)
        res[name] = (best[1], best[2], best[0] / 2)
    return res


def levels(za, zb, ax):
    return {"SUM": along(za - zb, ax["SUM"][0]), "CARRY": along(za + zb, ax["CARRY"][0]), "OR": along(za + zb, ax["OR"][0])}


def answer(v, ax):
    return {"SUM": abs(v["SUM"]) > ax["SUM"][1], "CARRY": v["CARRY"] > ax["CARRY"][1], "OR": v["OR"] > ax["OR"][1]}


def truth(p):
    return {"SUM": p in ("01", "10"), "CARRY": p == "11", "OR": p != "00"}


def batch(rowsA, rowsB, e, ax, nfA, nfB):
    """rowsA[pair], rowsB[pair]: (phasors [e][s], end of life) ; returns wrong, lowest, F, slots"""
    wrong = dict.fromkeys(ax, 0)
    low = dict.fromkeys(ax, None)
    sq = dict.fromkeys(ax, 0.0)
    n = 0
    for p in sorted(rowsA):
        for s in range(1, 17):
            t_end = 150 + 58.58 * s + ENDS[e]
            za, zb = rowsA[p][0][e][s], rowsB[p][0][e][s]
            if t_end > rowsA[p][1] or t_end > rowsB[p][1] or za is None or zb is None:
                continue
            n += 1
            v, v0 = levels(za, zb, ax), levels(nfA[e][s], nfB[e][s], ax)
            d, t = answer(v, ax), truth(ORDER[s])
            for o in ax:
                sq[o] += (v[o] - v0[o]) ** 2
                if d[o] != t[o]:
                    wrong[o] += 1
                else:
                    x = abs((abs(v[o]) if o == "SUM" else v[o]) - ax[o][1]) / ax[o][2]
                    low[o] = x if low[o] is None else min(low[o], x)
    return dict(wrong=wrong, lowest=low, F={o: ax[o][2] / math.sqrt(sq[o] / n) for o in ax}, slots=n)


def read(path):
    d = json.load(open(path, encoding="utf-8"))
    mirror = d["job"].get("geometry") != "quarter"
    rows = []
    for k, r in enumerate(d["job"]["rows"]):
        z = [[out_phasor(d, k, e, s, mirror) for s in range(17)] for e in range(5)]
        life = d["lost_at"][k] if d["lost"][k] else 1e99
        want = [int(p[0 if r["arm"] == "A" else 1]) for p in ORDER]
        assert r["bits"] == want
        rows.append((r, z, life, d["umax"][k], d["hmin"][k]))
    return rows


def group(rows, clock, scale, marks=None):
    A, B = {}, {}
    for r, z, life, um, hm in rows:
        if abs(r["clock"] - clock) > 1e-12 or r["noise_scale"] != scale:
            continue
        if marks and not any(m in r["tag"] for m in marks):
            continue
        (A if r["arm"] == "A" else B)[r["pair"]] = (z, life, um, hm)
    assert sorted(A) == sorted(B)
    return A, B


worst = {}


def cmp(what, x, y, where):
    if x is None or y is None:
        d = 0.0 if x is y else 9e9
    else:
        d = abs(x - y)
    if d > worst.get(what, (-1, ""))[0]:
        worst[what] = (d, where)


def frozen(rows, clock, marks=None):
    A0, B0 = group(rows, clock, 0)
    A1, B1 = group(rows, clock, 1, marks)
    nfA, nfB = A0[0][0], B0[0][0]
    best = None
    for e in range(5):
        ax = axes(nfA[e], nfB[e])
        c = batch(A1, B1, e, ax, nfA, nfB)
        f = min(c["F"]["SUM"], c["F"]["CARRY"])
        if best is None or f > best[0]:
            best = (f, e, ax, c)
    return best, nfA, nfB, A0, B0


def compare_batch(c, t, where):
    for o in ("SUM", "CARRY", "OR"):
        cmp("wrong", c["wrong"][o], t["wrong"][o], where)
        cmp("lowest right level", c["lowest"][o], t["lowest_right"][o], where)
        cmp("F", c["F"][o], t["F"][o], where)
    cmp("slots read", c["slots"], t["slots_read"], where)


rec = json.load(open(os.path.join(HERE, "recount_first.json"), encoding="utf-8"))
n = 0
for s in rec["sets"]:
    if s.get("same_rows_as"):
        continue
    folder = "b_rows" if s["name"].startswith("P6") else "rows"
    path = lambda pre: os.path.join(FIRST, folder, pre)
    tu = read(path("tune_%s.json" % s["name"]))
    fz = {}
    for c in s["clocks"]:
        (f, e, ax, cnt), nfA, nfB, A0, B0 = frozen(tu, c["clock"])
        fz[c["clock"]] = (e, ax, nfA, nfB)
        w = "%s %.3f" % (s["name"], c["clock"])
        cmp("read end", ENDS[e], c["read_end"], w)
        for o in ax:
            cmp("margin", ax[o][2], c["margin"][o], w)
            cmp("threshold", ax[o][1], c["threshold"][o], w)
            cmp("axis (degrees)", ax[o][0], c["axis_deg"][o], w)
            cmp("wrong", cnt["wrong"][o], c["wrong_tuning"][o], w)
            cmp("F", cnt["F"][o], c["F"][o], w)
        S = range(1, 17)
        z0 = [nfA[e][k] for k in S if ORDER[k][0] == "0"] + [nfB[e][k] for k in S if ORDER[k][1] == "0"]
        z1 = [nfA[e][k] for k in S if ORDER[k][0] == "1"] + [nfB[e][k] for k in S if ORDER[k][1] == "1"]
        cmp("sizes", sum(map(abs, z0)) / len(z0), c["size0"], w)
        cmp("sizes", sum(map(abs, z1)) / len(z1), c["size1"], w)
        ne = [abs(nfA[e][k] - nfB[e][k]) for k in S if ORDER[k] in ("01", "10")]
        cmp("wave", sum(ne) / len(ne), c["wave_unequal"], w)
        um = max(A0[0][2], B0[0][2])
        hm = min(A0[0][3], B0[0][3])
        ok = um <= 0.36 and hm >= 0.45 and all(ax[o][2] > 0 for o in ax)
        cmp("admissible", int(ok), int(c["admissible"]), w)
        n += 1
    files = [("test_", p) for p in sorted(glob.glob(path("test_%s_c*.json" % s["name"])))] + [("old_", p) for p in glob.glob(path("old_%s.json" % s["name"]))]
    used = 0
    for pre, p in files:
        rows = read(p)
        for clock in sorted({r[0]["clock"] for r in rows}):
            for scale in sorted({r[0]["noise_scale"] for r in rows}):
                e, ax, nfA, nfB = fz[clock]
                c = batch(*group(rows, clock, scale), e, ax, nfA, nfB)
                t = [t for t in s["tests"] if t["clock"] == clock and t["noise_scale"] == scale and t["variant"] == ("noise of round 1" if pre == "old_" else "")]
                assert len(t) == 1
                compare_batch(c, t[0], "%s %.3f x%g %s" % (s["name"], clock, scale, pre))
                used += 1
    for pre, label in (("fine_", "twice the cells"), ("half_", "half the time step"), ("finehalf_", "twice the cells, half the time step of that grid")):
        if os.path.exists(path("%s%s.json" % (pre, s["name"]))):
            rows = read(path("%s%s.json" % (pre, s["name"])))
            clock = rows[0][0]["clock"]
            (f, e, ax, cnt), nfA, nfB, _, _ = frozen(rows, clock, ("_ft1_", "_t1_"))
            c = batch(*group(rows, clock, 1, ("_fn1_", "_n1_")), e, ax, nfA, nfB)
            t = [t for t in s["tests"] if t["variant"] == label][0]
            cmp("read end", ENDS[e], t["read_end"], s["name"] + " " + pre)
            compare_batch(c, t, s["name"] + " " + pre)
            used += 1
    if os.path.exists(path("kap1_%s.json" % s["name"])) and folder == "rows":
        rows = read(path("kap1_%s.json" % s["name"]))
        clock = rows[0][0]["clock"]
        e = fz[clock][0]
        A0, B0 = group(rows, clock, 0)
        ax = axes(A0[0][0][e], B0[0][0][e])
        c = batch(*group(rows, clock, 1), e, ax, A0[0][0], B0[0][0])
        compare_batch(c, [t for t in s["tests"] if t["variant"] == "kappa 1"][0], s["name"] + " kap1")
        used += 1
    assert used == len(s["tests"]), (s["name"], used, len(s["tests"]))
    n += used
print("clocks and test batches compared:", n)
for k, v in worst.items():
    print("largest difference, %-20s %.3g  (%s)" % (k, v[0], v[1]))
