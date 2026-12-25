# -*- coding: utf-8 -*-
"""Tables and shares from the raw files of this folder and of this morning's folders (numpy only).  Subagent "gap", 23 December 2026.
Held states without a contact, third slot, read end 38.864, no noise.   usage: analyse.py [json]     (json: write gap.json as well)

Causes:  P place of the density in the second code;  N number of conditions while fluid flows out (both codes);  D place of the drain condition in the second code;
         T state at x = 0 at the middle of the time step (second code, only defined when P is corrected);  Z stress at x = 0 exactly zero whenever it is set, in the first code
         (its odd mirror only keeps it small);  M mirror of the current in the first code.
Share of a cause: how much of the published gap goes away when it is corrected, averaged over all orders in which the causes can be corrected (24 orders in the second code, 6 in
the first).  Beside it the smallest and the largest value over the orders."""
import cmath, itertools, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MORNING = os.path.join(HERE, "..")
CON = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
DESIGNS = ("N 0.140", "N 0.120", "D 0.060")
LONG = {"no drift, 0.140, bit 0": "N 0.140 bit 0", "no drift, 0.140, bit 1": "N 0.140 bit 1", "no drift, 0.120, bit 0": "N 0.120 bit 0", "no drift, 0.120, bit 1": "N 0.120 bit 1", "final design, bit 0": "D 0.060 bit 0", "final design, bit 1": "D 0.060 bit 1"}
QUANT = ("size 0", "size 1", "phase 0", "phase 1", "angle", "unequal", "speed 0", "speed 1")


def quantities(a, b):
    """a, b = (Z, largest speed) of bit 0 and bit 1"""
    d = lambda z: math.degrees(cmath.phase(z))
    return {"size 0": abs(a[0]), "size 1": abs(b[0]), "phase 0": d(a[0]), "phase 1": d(b[0]), "angle": d(b[0] / a[0]), "unequal": abs(b[0] - a[0]), "speed 0": a[1], "speed 1": b[1]}


# ------------------------------------------------------------------ the second code: variant (place, number, drain, time) -> state -> (Z, umax)
def second(cells):
    S, src = {}, {}

    def add(key, state, z, u, where):
        old = S.setdefault(key, {}).get(state)
        if old is not None:
            DOUBLE.append((cells, key, state, abs(old[0] - z), abs(old[1] - u), src[key, state], where)); return
        S[key][state] = (z, u); src[key, state] = where
    for what in ("ghost", "x0", "ghostp"):
        fn = "raw_second_%s_%d.json" % (what, cells)
        if os.path.exists(os.path.join(HERE, fn)):
            d = load(HERE, fn); e = d["read_ends"].index(38.864)
            for r in d["rows"]:
                assert not r["bad"], (what, r)
                key = (r["place"], r["number"], r["drain"], r["time"]) if r["place"] == "x0" else (r["place"] + ("/waves" if r["ghostq"] == "waves" else ""), r["number"], r["drain"], "-")
                add(key, r["state"], complex(*r["Z"][2][e]), r["umax"], "gap/" + fn)
    NUM, DR = {"density": "one", "pressure": "pressure", "both_end": "two"}, {"published": "outside", "end": "end"}
    fn = "t2_%d.json" % cells
    if os.path.exists(os.path.join(MORNING, "second", "raw", fn)):
        d = load(MORNING, "second", "raw", fn); e = d["read_ends"].index(38.864)
        for r in d["rows"]:
            add(("x0", NUM[r["form"]], DR[r["drain"]], r["face"]), LONG[r["case"]], complex(*r["Z"][2][e]), r["umax_all"], "second/raw/" + fn)
    if cells == 240:
        d = load(MORNING, "second", "raw", "t1_held.json"); e = d["read_ends"].index(38.864)
        for r in d["rows"]:
            add(("outside", "two", "outside", "-"), LONG[r["case"]], complex(*r["Z"][2][e]), r["umax_all"], "second/raw/t1_held.json")
    return S


def first(N):
    d = load(HERE, "raw_first_%d.json" % N); e = d["read_ends"].index(38.864); F = {}
    for r in d["rows"]:
        assert not r["dead"], r
        F.setdefault((r["number"], r["zero"], r["mirror"]), {})[r["state"]] = (complex(*r["Z"][2][e]), r["umax"])
    return F


def third(N):
    T = {}
    fn = os.path.join(HERE, "raw_third_%d.json" % N)
    rows = load(fn)["rows"] if os.path.exists(fn) else [r for r in load(CON, "source_third.json") if r["cells"] == N]
    for r in rows:
        T.setdefault(r["form"], {})[LONG[r["case"]]] = (complex(*r["Z"]), r["umax"])
    return T


DOUBLE = []


def Q(v, des):
    return quantities(v[des + " bit 0"], v[des + " bit 1"]) if v and des + " bit 0" in v and des + " bit 1" in v else None


def key2(S, num):
    return ("x0", num if "N" in S else "two", "end" if "D" in S else "outside", "mid" if "T" in S else "start") if "P" in S else ("outside", num if "N" in S else "two", "end" if "D" in S else "outside", "-")


def key1(S, num):
    return (num if "N" in S else "two", "Z" in S, "mass" if "M" in S else "even")


def shares(F, S, des, q, num, C1="NZM", C2="PNDT"):
    """the published gap first - second in the quantity q, and what every cause explains of it"""
    x1 = lambda s: Q(F[key1(s, num)], des)[q]; x2 = lambda s: Q(S[key2(s, num)], des)[q]
    allc = sorted(set(C1) | set(C2), key="PNDTZM".index); part = {c: [] for c in allc}
    if any(key2(set(s), num) not in S or Q(S[key2(set(s), num)], des) is None for k in range(len(C2) + 1) for s in itertools.combinations(C2, k)):
        return None
    c2 = {c: [] for c in C2}; c1 = {c: [] for c in C1}
    for o in itertools.permutations(C2):
        s = set()
        for c in o:
            a = x2(s); s = s | {c}; c2[c].append(x2(s) - a)
    for o in itertools.permutations(C1):
        s = set()
        for c in o:
            a = x1(s); s = s | {c}; c1[c].append(x1(s) - a)
    g0 = x1(set()) - x2(set()); g1 = x1(set(C1)) - x2(set(C2)); mean = lambda v: sum(v) / len(v); ex = {}
    for c in allc:
        lo = min(c2[c]) - max(c1[c]) if c in c1 and c in c2 else min(c2[c]) if c in c2 else -max(c1[c])
        hi = max(c2[c]) - min(c1[c]) if c in c1 and c in c2 else max(c2[c]) if c in c2 else -min(c1[c])
        ex[c] = dict(mean=(mean(c2[c]) if c in c2 else 0) - (mean(c1[c]) if c in c1 else 0), low=lo, high=hi)
    first_alone = {c: -((x1({c}) - x1(set())) if c in C1 else 0) + ((x2({c}) - x2(set())) if c in C2 else 0) for c in allc}
    return dict(first=x1(set()), second=x2(set()), first_all=x1(set(C1)), second_all=x2(set(C2)), gap=g0, rest=g1, explained=ex, alone=first_alone)


def table_steps(F, S, T, cells, des, num="one"):
    n1, n2, n3 = cells; f = lambda v: "%.4f, %.4f | %.1f, %.1f | %.2f | %.4f | %.4f, %.4f" % tuple(v[q] for q in ("size 0", "size 1", "phase 0", "phase 1", "angle", "unequal", "speed 0", "speed 1"))
    out = ["| code; cells | ends | sizes, bit 0 and 1 | phases | angle | unequal bits | largest speeds |", "|---|---|---|---|---|---|---|"]
    A = [("published", ("two", False, "even")), ("mirror by the mass balance alone", ("two", False, "mass")), ("stress exactly zero alone", ("two", True, "even")), ("number alone", (num, False, "even")), ("number, stress exactly zero", (num, True, "even")),
         ("number, stress exactly zero, mirror", (num, True, "mass")), ("the form of this morning", (num, True, "wave"))]
    B = [("published", ("outside", "two", "outside", "-")), ("place alone", ("x0", "two", "outside", "start")), ("number alone", ("outside", num, "outside", "-")), ("drain alone", ("outside", "two", "end", "-")),
         ("place and number", ("x0", num, "outside", "start")), ("place, number, drain", ("x0", num, "end", "start")), ("all, state at mid-step", ("x0", num, "end", "mid"))]
    for t, k in A:
        v = Q(F.get(k), des); out += ["| first; %d | %s | %s |" % (n1, t, f(v))] if v else []
    for t, k in B:
        v = Q(S.get(k), des); out += ["| second; %d | %s | %s |" % (n2, t, f(v))] if v else []
    for t in ("both", {"one": "density", "pressure": "pressure"}[num]):
        v = Q(T.get(t), des); out += ["| third; %d | %s | %s |" % (n3, "two conditions at all times, at x = 0" if t == "both" else "right number (%s kept)" % t, f(v))] if v else []
    return out


def table_shares(F, S, num):
    out = ["| design | quantity | first / second, published | published gap | place P | number N | drain D | mid-step T | zero stress Z | mirror M | rest |", "|---|---|---|---|---|---|---|---|---|---|---|"]; data = {}
    for des in DESIGNS:
        for q in QUANT:
            r = shares(F, S, des, q, num)
            if r is None:
                continue
            data[des + " | " + q] = r; deg = "phase" in q or q == "angle"; b = 1.0 if deg else abs(r["second"]) / 100; u = "°" if deg else " %"
            c = lambda k: "%+.2f (%+.2f to %+.2f)" % tuple(r["explained"][k][m] / b for m in ("mean", "low", "high"))
            out.append("| %s | %s | %s | %+.2f%s | %s | %s | %s | %s | %s | %s | %+.2f |" % (des, q, ("%.2f / %.2f" if deg else "%.4f / %.4f") % (r["first"], r["second"]), r["gap"] / b, u, c("P"), c("N"), c("D"), c("T"), c("Z"), c("M"), r["rest"] / b))
    return out, data


def table_percent(data, qs=("size 0", "size 1", "angle", "unequal", "speed 0", "speed 1")):
    """the same shares in per cent of the published gap: mean over all orders (smallest to largest), and what each cause does when it is corrected alone, first"""
    out = ["| design | quantity | published gap | P | N | D | T | Z | M | rest | P + Z + N + M + T (source end) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for des in DESIGNS:
        for q in qs:
            r = data.get(des + " | " + q)
            if r:
                g = r["gap"]; ex = r["explained"]; f = lambda c: "%.0f (%.0f to %.0f)" % ((100 * ex[c]["mean"] / g,) + tuple(sorted((100 * ex[c]["low"] / g, 100 * ex[c]["high"] / g)))) if c != "T" else "%.0f" % (100 * ex[c]["mean"] / g)
                gap = "%+.2f°" % g if q == "angle" else "%+.1f %%" % (100 * g / r["second"])
                out.append("| %s | %s | %s | %s | %.0f | %.0f |" % (des, q, gap, " | ".join(f(c) for c in "PNDTZM"), 100 * r["rest"] / g, 100 * sum(ex[c]["mean"] for c in "PNZMT") / g))
    return out


STEPS = [("published", (), ()), ("place of the density alone (second code)", (), ("P",)), ("stress exactly zero alone (first code)", ("Z",), ()), ("these two: the same two conditions at x = 0 in both codes", ("Z",), ("P",)),
         ("all but the number", ("Z", "M"), ("P", "D", "T")), ("number alone (both codes)", ("N",), ("N",)), ("number and place", ("N",), ("P", "N")), ("number, stress exactly zero", ("N", "Z"), ("N",)), ("drain place alone (second code)", (), ("D",)), ("mirror alone (first code)", ("M",), ()),
         ("all but the place", ("N", "Z", "M"), ("N", "D")), ("all", ("N", "Z", "M"), ("P", "N", "D", "T"))]


def table_left(F, S, T, num):
    """the gap between the codes that is left after a correction: first minus second code, per cent of the second code's value of the same step (angle in degrees)"""
    qs = ("size 0", "size 1", "angle", "unequal", "speed 0", "speed 1"); data = {}
    out = ["| design | ends corrected | " + " | ".join("gap, " + q for q in qs) + " |", "|---|---|" + "---|" * len(qs)]
    for des in DESIGNS:
        for name, a, b in STEPS:
            v1, v2 = Q(F.get(key1(set(a), num)), des), Q(S.get(key2(set(b), num)), des)
            if v1 and v2:
                g = {q: (v1[q] - v2[q]) if q == "angle" else 100 * (v1[q] / v2[q] - 1) for q in qs}; data[des + " | " + name] = dict(first=v1, second=v2, gap=g)
                out.append("| %s | %s | %s |" % (des, name, " | ".join("%+.2f%s" % (g[q], "°" if q == "angle" else " %") for q in qs)))
    form = {"one": "density", "pressure": "pressure"}[num]
    out += ["", "Distance to the third program (its right number of conditions, %s kept, 400 cells): code minus third program, per cent (angle in degrees)" % form, "", "| design | code, ends | " + " | ".join(qs) + " |", "|---|---|" + "---|" * len(qs)]
    for des in DESIGNS:
        t = Q(T.get(form), des)
        for name, v in ([] if t is None else [("first, published", Q(F.get(key1(set(), num)), des)), ("first, all", Q(F.get(key1({"N", "Z", "M"}, num)), des)), ("first, form of this morning", Q(F.get((num, True, "wave")), des)),
                                              ("second, published", Q(S.get(key2(set(), num)), des)), ("second, place alone", Q(S.get(key2({"P"}, num)), des)), ("second, number alone", Q(S.get(key2({"N"}, num)), des)), ("second, all", Q(S.get(key2(set("PNDT"), num)), des))]):
            if v:
                g = {q: (v[q] - t[q]) if q == "angle" else 100 * (v[q] / t[q] - 1) for q in qs}; data[des + " | to third | " + name] = g
                out.append("| %s | %s | %s |" % (des, name, " | ".join("%+.2f%s" % (g[q], "°" if q == "angle" else " %") for q in qs)))
    return out, data


def table_valid(F, S):
    """what happens to the published numbers of each code when every end is put right: per cent (angle in degrees), with the density kept / with the pressure kept"""
    qs = ("size 0", "size 1", "angle", "unequal", "speed 0", "speed 1"); data = {}
    out = ["| design | code | " + " | ".join(qs) + " |", "|---|---|" + "---|" * len(qs)]
    for des in DESIGNS:
        for code, G, k0, k1 in (("first", F, key1(set(), "one"), lambda n: key1({"N", "Z", "M"}, n)), ("second", S, key2(set(), "one"), lambda n: key2(set("PNDT"), n))):
            a = Q(G.get(k0), des); b = [Q(G.get(k1(n)), des) for n in ("one", "pressure")]
            if a and all(b):
                ch = lambda v, q: (v[q] - a[q]) if q == "angle" else 100 * (v[q] / a[q] - 1); data[des + " | " + code] = {q: dict(published=a[q], density=b[0][q], pressure=b[1][q], change_density=ch(b[0], q), change_pressure=ch(b[1], q)) for q in qs}
                out.append("| %s | %s | %s |" % (des, code, " | ".join(("%.2f -> %.2f / %.2f (%+.1f° / %+.1f°)" if q == "angle" else "%.4f -> %.4f / %.4f (%+.1f %% / %+.1f %%)") % (a[q], b[0][q], b[1][q], ch(b[0], q), ch(b[1], q)) for q in qs)))
    return out, data


def table_b9(F, S, T):
    """Table B9 of Part VI again, first / second code: as published; both conditions set at x = 0 itself in both codes; every end right (first code: the switches; in brackets the form of this morning)"""
    out = ["| state | quantity | both, as published | both, at x = 0 in both codes | density kept | pressure kept | third program, density; pressure |", "|---|---|---|---|---|---|---|"]; data = {}
    for des, name in (("D 0.060", "final design"), ("N 0.140", "control, 0.140"), ("N 0.120", "control, 0.120")):
        for bit in (0, 1):
            s = "%s bit %d" % (des, bit)
            for i, q in enumerate(("wave", "speed")):
                g = lambda G, k: (abs(G[k][s][0]), G[k][s][1])[i]
                try:
                    a = [[g(F, k), g(S, m)] for k, m in ((("two", False, "even"), ("outside", "two", "outside", "-")), (("two", True, "even"), ("x0", "two", "outside", "start")), (("one", True, "mass"), ("x0", "one", "end", "mid")), (("pressure", True, "mass"), ("x0", "pressure", "end", "mid")))]
                    w = [g(F, (n, True, "wave")) for n in ("one", "pressure")]
                except KeyError:
                    continue
                t = [(abs(T[f][s][0]), T[f][s][1])[i] if s in T.get(f, {}) else None for f in ("density", "pressure")]; data[s + " " + q] = dict(published=a[0], both_at_x0=a[1], density=a[2], pressure=a[3], first_form_of_this_morning=w, third=t)
                out.append("| %s, bit %d | %s | %.3f / %.3f | %.3f / %.3f | %.3f (%.3f) / %.3f | %.3f (%.3f) / %.3f | %s |" % (name, bit, q, *a[0], *a[1], a[2][0], w[0], a[2][1], a[3][0], w[1], a[3][1], "; ".join("-" if x is None else "%.3f" % x for x in t)))
    return out, data


def main():
    J = {}
    for n1, n2, n3 in ((99, 240, 400), (199, 480, 400)):
        if not os.path.exists(os.path.join(HERE, "raw_first_%d.json" % n1)):
            continue
        F, S, T = first(n1), second(n2), third(n3)
        J["%d and %d cells" % (n1, n2)] = dict(first={"|".join(map(str, k)): {s: dict(Z=[z.real, z.imag], umax=u) for s, (z, u) in v.items()} for k, v in F.items()}, second={"|".join(map(str, k)): {s: dict(Z=[z.real, z.imag], umax=u) for s, (z, u) in v.items()} for k, v in S.items()})
        t, d = table_b9(F, S, T); J["%d and %d cells" % (n1, n2)]["Table B9 again"] = d
        print("\n### Table B9 again, %d and %d grid cells (first / second code)\n" % (n1, n2)); print("\n".join(t))
        t, d = table_valid(F, S); J["%d and %d cells" % (n1, n2)]["published numbers and all ends right"] = d
        print("\n### What becomes of the published numbers of each code when every end is put right, %d and %d grid cells (published -> density kept / pressure kept)\n" % (n1, n2)); print("\n".join(t))
        for num, name in (("one", "density kept while fluid flows out"), ("pressure", "pressure kept while fluid flows out")):
            for des in DESIGNS:
                print("\n### %s, %d and %d grid cells, %s\n" % (des, n1, n2, name)); print("\n".join(table_steps(F, S, T, (n1, n2, n3), des, num)))
            t, d = table_left(F, S, T, num); J["%d and %d cells" % (n1, n2)]["gap left, " + name] = d
            print("\n### What is left of the gap, %d and %d grid cells, %s\n" % (n1, n2, name)); print("\n".join(t))
            t, d = table_shares(F, S, num); J["%d and %d cells" % (n1, n2)]["shares, " + name] = d
            if d:
                print("\n### Shares in per cent of the published gap, %d and %d grid cells, %s\n" % (n1, n2, name)); print("\n".join(table_percent(d)))
            print("\n### Shares of the published gap, %d and %d grid cells, %s\n\nfirst minus second code, in %% of the second code's published value (phases in degrees); mean over all orders (smallest to largest)\n" % (n1, n2, name)); print("\n".join(t))
    if DOUBLE:
        print("\nrows run twice (cells, variant, state, difference of the phasor, of the speed, files)")
        for d in DOUBLE:
            print("  ", d)
    if "json" in sys.argv[1:]:
        json.dump(J, open(os.path.join(HERE, "analysis.json"), "w"), indent=0); print("stored analysis.json")


if __name__ == "__main__":
    main()
