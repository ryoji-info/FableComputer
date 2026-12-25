# -*- coding: utf-8 -*-
"""Stiffness K of the time step for rest densities outside 0.5 to 1.5 (second sitting, 23 December 2026, 19:22 JST).
The time step evaluates K(h_s) as a polynomial of degree 10 in h_s - 1.  Part VI's polynomial (p6core.Kpoly) was fitted on h_s from 0.5 to 1.5; at 2.0 it is 50 % too large (t_kpoly.py).
Lane C's design MC1 puts S gates at 2.0.  Here: the same polynomial where it is good, else a new fit of the same degree over the range that the rows really use.  Only the numbers in
geo.PC change; the time step, the kernel and the number of coefficients stay as they are."""
import os; import math
import numpy as np
import cell2 as M

LO, HI = 0.5, 1.5                                                           # range of Part VI's fit


def span(geo, levels):
    """smallest and largest rest density over the levels {S gate: level}; between two levels all S gates go together, so the way from one to the other stays inside"""
    h = [geo.rest(l)[0] for l in levels]; return min(float(x.min()) for x in h), max(float(x.max()) for x in h)


def fit(c, lo, hi, deg=10, n=400):
    """least squares on Chebyshev points; largest relative error on 2,001 points"""
    x = 0.5 * (lo + hi) + 0.5 * (hi - lo) * np.cos(math.pi * (np.arange(n) + 0.5) / n); k = np.array([M.P.Kclosed(h, c) for h in x]); s = 2 / (hi - lo); mid = 0.5 * (lo + hi)
    p = np.polynomial.polynomial.polyfit((x - mid) * s, k, deg, w=1 / k)     # in z = (h - mid) s, then written in powers of h - 1
    q = np.poly1d([0.0]); z = np.poly1d([s, (1 - mid) * s])
    for a in p[::-1]:
        q = q * z + a
    co = np.zeros(deg + 1); co[deg + 1 - len(q.c):] = q.c; t = np.linspace(lo, hi, 2001); e = np.abs(np.polyval(co, t - 1) / np.array([M.P.Kclosed(h, c) for h in t]) - 1); return co, float(e.max())


def widen(geo, levels, log=None):
    """sets geo.PC for these levels; returns (lowest, highest rest density, largest relative error of K over that range)"""
    lo, hi = span(geo, levels); t = np.linspace(lo, hi, 501); cs = sorted(set(geo.C))
    if lo < LO - 1e-9 or hi > HI + 1e-9:
        f = {c: fit(c, min(lo, LO), max(hi, HI)) for c in cs}; geo.PC = np.stack([f[c][0] for c in geo.C])
    pc = {c: geo.PC[list(geo.C).index(c)] for c in cs}; err = max(float(np.abs(np.polyval(pc[c], t - 1) / np.array([M.P.Kclosed(h, c) for h in t]) - 1).max()) for c in cs); assert err < 1e-4, "K of the time step is off by %.1e" % err
    if log:
        log("rest densities %.3f to %.3f, K of the time step right to %.1e%s" % (lo, hi, err, "" if hi <= HI + 1e-9 and lo >= LO - 1e-9 else " (new fit)"))
    return lo, hi, err


if __name__ == "__main__":
    import json, os
    import lin2 as L
    HERE = os.path.dirname(os.path.abspath(__file__)); DES = json.load(open(os.path.join(HERE, "designs_C.json"))); ch = {d["name"]: d["expected"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json")))["designs"]}; out = []
    st = [("M0 c220 bit %d" % b, M.MAIN, dict(Si=[v]), 0.7258, 220.0, None) for b, v in ((0, -0.2), (1, 0.4))] + [("%s bit %d" % (d["name"], b), tuple(d["lengths"]), {g: [v[b]] for g, v in d["bit"].items()}, d["gc"], d["lc"], ch[d["name"]]["noise_read_1um_bit%d" % b]) for d in DES for b in (0, 1)]
    print("| arm at rest, W = 1 um | rest densities | error of K, Part VI's polynomial | error of K now | linear noise of the read (part A): Part VI's polynomial | now | lane C | now over lane C |\n|---|---|---|---|---|---|---|---|")
    for name, lens, lev, gc, lc, ref in st:
        lv = [{g: v[0] for g, v in lev.items()}]; r = M.row(lev, gc=gc, lc=lc, W=1.0, seed=1); v = []
        g0, g1 = M.mirror(480, lens), M.mirror(480, lens); lo, hi, e1 = widen(g1, lv); t = np.linspace(lo, hi, 501); e0 = max(float(np.abs(np.polyval(g0.PC[list(g0.C).index(c)], t - 1) / np.array([M.P.Kclosed(h, c) for h in t]) - 1).max()) for c in set(g0.C))
        for g in (g0, g1):
            v.append(math.sqrt(L.LinStep(g, r).noise()[3, 2].sum()))
        out.append(dict(state=name, lowest=lo, highest=hi, error_old=e0, error_new=e1, old=v[0], new=v[1], lane_C=ref)); print("| %s | %.2f to %.2f | %.1e | %.1e | %.6f | %.6f | %s | %s |" % (name, lo, hi, e0, e1, v[0], v[1], "-" if ref is None else "%.6f" % ref, "-" if ref is None else "%.4f" % (v[1] / ref)), flush=True)
    M.save(os.path.join(HERE, "kwide.json"), out)
