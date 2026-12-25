# -*- coding: utf-8 -*-
"""How strong the noise of rule B is at the drain while the clock is on (point 8 of the added plan), taken from my own tuning and test rows.  No new run; not asked for in the brief.

Rule B sets the source noise A_n(R) so that at rest, without a clock, the drain phasor has the thermal noise of the cell: A_n k(R) = thermal noise, k(R) = rms of one quadrature of the drain phasor
per unit of source noise at rest (common/noise_sizes.json, k_lin, mean square over both bits; Part VI's size at contact 0 defines the width of the cell).
factor = rms of one quadrature of (drain phasor of a noisy row - drain phasor of the noise-free row of the same arm and clock) / (A_n k(R)), read end of the set, slots 1 to 16, both arms.
The factor is 1 if the noise of the source reaches the drain with the clock as at rest.  For design D k(R) is the value without drift (that is what rule B uses), so there the drift is in the factor.
usage: noise_factor.py       (numpy only; reads choice.json, rows/)"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
NS = json.load(open(os.path.join(HERE, "..", "common", "noise_sizes.json"), encoding="utf-8"))["sets"]


def k_rest(s):
    n = NS["%g" % s["R"] if not s["law"] else "%g law %.2f" % (s["R"], s["law"])]; return n["k_lin"], n["k_bit0"], n["k_bit1"]


def factor(nf, noisy, j, An, k):
    """nf = (A, B) noise-free; noisy = list of (row, arm index).  Returns factor of both bits together, of bit 0, of bit 1, and its chance (one standard deviation from the number of values)"""
    d = {0: [], 1: []}
    for x, arm in noisy:
        z = (x["Z"][j] - nf[arm]["Z"][j])[1:]; b = np.array(x["row"]["bits"][1:])
        for bit in (0, 1):
            d[bit] += [v for q in z[b == bit] for v in (q.real, q.imag)]
    r = lambda v: math.sqrt(float(np.mean(np.square(v)))); both = math.sqrt(0.5 * (r(d[0]) ** 2 + r(d[1]) ** 2)); n = len(d[0]) + len(d[1])
    return both / (An * k[0]), r(d[0]) / (An * k[1]), r(d[1]) / (An * k[2]), 1 / math.sqrt(2 * n)


def table(kind="tune"):
    ch = json.load(open(os.path.join(HERE, "choice.json"), encoding="utf-8"))["sets"]; Dt = F.results("tune"); D = F.results(kind) if kind != "tune" else None
    o = ["| design | contact | rule | clock | noise | factor, both bits | bit 0 | bit 1 | chance (one standard deviation) | largest fluid speed |", "|---|---|---|---|---|---|---|---|---|---|"]; out = []
    for c in ch:
        s = [x for x in F.SETS if x.name == c["name"]][0]; k = k_rest(c)
        for x in c["clocks"]:
            g = s.group(x["clock"]); nf = (Dt[g + "_A_nf"], Dt[g + "_B_nf"]); j = x["more"]["j"]; what = []
            if kind == "tune":
                what = [(1, [(Dt["%s_%s_t%d" % (g, a, i)], "AB".index(a)) for a in "AB" for i in range(F.NT)], x["speed_thermal"])]
            elif x["clock"] == c["chosen_clock"] and kind == "quarter":
                what = [(m, [(D["%s_%s_w%d_%d" % (g, a, w, i)], "AB".index(a)) for a in "AB" for i in range(F.NQ)], None) for m, w in sorted(F.WQ.items(), reverse=True)] if "%s_A_w1_0" % g in D else []
            elif x["clock"] == c["chosen_clock"] and not s.tuning_only:
                what = [(m, [(D["%s_%s_n%d_%d" % (g, a, m, i)], "AB".index(a)) for a in "AB" for i in range(F.NP[m])], None) for m in s.multiples]
            for m, noisy, u in what:
                f = factor(nf, noisy, j, m * s.An, k); u = max(y["u"] for y, _ in noisy) if u is None else u; out.append((c["name"], x["clock"], m, f))
                o.append("| %s | %s | %s | %.3f%s | %g x | %.3f | %.3f | %.3f | %.1f %% | %.3f |" % (c["design"], "%g" % c["R"] + (", law %g" % c["law"] if c["law"] else ""), c["noise_rule"], x["clock"], " *" if x["clock"] == c["chosen_clock"] and kind == "tune" else "", m, f[0], f[1], f[2], 100 * f[3], u))
    return "\n".join(o), out


if __name__ == "__main__":
    print("from the tuning rows (8 pairs; * = chosen clock)\n"); print(table("tune")[0])
    if os.path.exists(os.path.join(HERE, "rows", "test_0.json")):
        print("\nfrom the test rows\n"); print(table("test")[0])
