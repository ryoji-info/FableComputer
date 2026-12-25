# -*- coding: utf-8 -*-
"""Held states behind line 397 and Figure 4 of Part VI (final design's bias and clock, levels at the ends of the range, unshifted cell, drain-side gate) and of the alternative design,
as published and with every end right (density or pressure kept), both codes.  Same runs as gap_table2.py, other states.  No file of the package is changed.
Subagent "gap", 23 December 2026.
usage: gap_fig4.py second [cells] | first [cells] | tables        -> raw_fig4_second_<cells>.json, raw_fig4_first_<cells>.json"""
import cmath, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gap_table2 as T
NEW = [(0.5, 0.060, (-0.30, 0.0)), (0.5, 0.060, (0.0, 0.0)), (0.5, 0.060, (0.50, 0.0)), (0.5, 0.060, (0.0, -0.20)), (0.5, 0.060, (0.0, 0.40)), (0.6, 0.075, (-0.05, 0.0)), (0.6, 0.075, (0.40, 0.0))]
put0 = T.put


def states(code, cells, end):
    """{(ends, bias, clock, level): (phasor of the third slot at the read end, largest speed)} from the runs of this file and of gap_table2.py"""
    out = {}
    for n in ("raw_table2_%s_%d.json", "raw_fig4_%s_%d.json"):
        fn = os.path.join(HERE, n % (code, cells))
        if os.path.exists(fn):
            d = json.load(open(fn)); e = d["read_ends"].index(end)
            for r in d["rows"]:
                assert not r["bad"], r
                out[r["ends"], r["bias"], r["clock"], tuple(r["level"])] = (complex(*r["Z"][2][e]), r["umax"])
    return out


def tables(end=42.864):
    """line 397: size, phase against the unshifted cell and size in dB against it, for the levels; and the alternative design"""
    D = {"first": states("first", 99, end), "second": states("second", 240, end)}; J = {}; deg = lambda z: math.degrees(cmath.phase(z))
    out = ["| code | ends | unshifted cell | phase against it at -0.30; -0.20; -0.10; +0.20; +0.40; +0.50 | size against it in dB, the same levels | drain-side gate at -0.20; +0.40: phase |", "|---|---|---|---|---|---|"]
    for code in ("first", "second"):
        for ends in ("published", "density", "pressure"):
            d = D[code]; g = lambda s, r=0.0: d[ends, 0.5, 0.060, (s, r)][0]
            try:
                z = g(0.0); L = (-0.30, -0.20, -0.10, 0.20, 0.40, 0.50); p = [deg(g(s) / z) for s in L]; b = [20 * math.log10(abs(g(s) / z)) for s in L]; w = [deg(g(0.0, r) / z) for r in (-0.20, 0.40)]
            except KeyError:
                continue
            J["%s | %s" % (code, ends)] = dict(unshifted=abs(z), levels=L, phase=p, dB=b, drain_side=w); f = lambda v, k: "; ".join(k % x for x in v)
            out.append("| %s | %s | %.4f | %s | %s | %s |" % (code, "as published" if ends == "published" else "every end right, %s kept" % ends, abs(z), f(p, "%.1f"), f(b, "%.2f"), f(w, "%.1f")))
    alt = ["| alternative design (0.6 of the threshold, -0.05 / +0.40, clock 0.075) | ends | sizes of bit 0 and bit 1 | angle | half the wave for unequal bits | largest speed without noise |", "|---|---|---|---|---|---|"]
    for code in ("first", "second"):
        for ends in ("published", "density", "pressure"):
            try:
                (x, u), (y, v) = [D[code][ends, 0.6, 0.075, (s, 0.0)] for s in (-0.05, 0.40)]
            except KeyError:
                continue
            J["alternative | %s | %s" % (code, ends)] = dict(sizes=[abs(x), abs(y)], angle=deg(y / x), half_wave=abs(y - x) / 2, speed=max(u, v))
            alt.append("| %s | %s | %.4f, %.4f | %.1f | %.4f | %.4f |" % (code, "as published" if ends == "published" else "every end right, %s kept" % ends, abs(x), abs(y), deg(y / x), abs(y - x) / 2, max(u, v)))
    return out, alt, J


def all_states(end=38.864):
    """smallest and largest gap, first minus second code, over every held state that was run in both codes: this file, gap_table2.py, and the control at 0.140 and 0.120 (raw_first_99, raw_second_*_240)"""
    import analyse as A
    X, Y = states("first", 99, end), states("second", 240, end); S1, S2 = A.first(99), A.second(240); deg = lambda z: math.degrees(cmath.phase(z)); J = {}
    for e, n in (("published", None), ("density", "one"), ("pressure", "pressure")):
        k1, k2 = (A.key1(set(), "one"), A.key2(set(), "one")) if n is None else (A.key1({"N", "Z", "M"}, n), A.key2(set("PNDT"), n))
        for d, c in (("N 0.140", 0.140), ("N 0.120", 0.120)):
            for bit, l in ((0, -0.2), (1, 0.4)):
                X[e, 0.0, c, (l, 0.0)] = S1[k1]["%s bit %d" % (d, bit)]; Y[e, 0.0, c, (l, 0.0)] = S2[k2]["%s bit %d" % (d, bit)]
    keys = sorted({k[1:] for k in X if k in Y}); points = [(f, c, a, b) for f, c, a, b in T.POINTS.values()] + [(0.6, 0.075, (-0.05, 0.0), (0.40, 0.0)), (0.0, 0.140, (-0.20, 0.0), (0.40, 0.0)), (0.0, 0.120, (-0.20, 0.0), (0.40, 0.0))]
    out = ["| ends | size of a wave | phase of a wave | largest speed | wave for unequal bits | angle between the bits |", "|---|---|---|---|---|---|"]
    for e in ("published", "density", "pressure"):
        x, y = (lambda k: X[(e,) + k]), (lambda k: Y[(e,) + k]); un = lambda g, p: abs(g((p[0], p[1], p[3]))[0] - g((p[0], p[1], p[2]))[0]); an = lambda g, p: deg(g((p[0], p[1], p[3]))[0] / g((p[0], p[1], p[2]))[0])
        v = dict(size=[100 * (abs(x(k)[0]) / abs(y(k)[0]) - 1) for k in keys], phase=[deg(x(k)[0] / y(k)[0]) for k in keys], speed=[100 * (x(k)[1] / y(k)[1] - 1) for k in keys], unequal=[100 * (un(x, p) / un(y, p) - 1) for p in points], angle=[an(x, p) - an(y, p) for p in points])
        J[e] = dict(states=len(keys), working_points=len(points), **{q: dict(low=min(w), high=max(w), values=w) for q, w in v.items()}); f = lambda q, u: "%+.1f to %+.1f%s" % (min(v[q]), max(v[q]), u)
        out.append("| %s | %s | %s | %s | %s | %s |" % ("as published" if e == "published" else "every end right, %s kept" % e, f("size", " %"), f("phase", "°"), f("speed", " %"), f("unequal", " %"), f("angle", "°")))
    J["states"] = [list(k[:2]) + [list(k[2])] for k in keys]; J["points"] = [[p[0], p[1], list(p[2]), list(p[3])] for p in points]; return out, J


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("second", "first", "tables"):
        sys.exit(__doc__)
    if a[0] == "tables":
        x = tables(); print("\n".join(x[0])); print("\n".join(x[1])); y = all_states(); print("\n".join(y[0])); print(y[1]["published"]["states"], "states,", y[1]["published"]["working_points"], "working points")
    else:
        T.STATES = NEW; T.put = lambda name, obj: put0(name.replace("table2", "fig4"), obj)
        dict(second=T.second, first=T.first)[a[0]](*[int(x) for x in a[1:]])
