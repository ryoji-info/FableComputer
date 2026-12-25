# -*- coding: utf-8 -*-
"""noise2.py - step 5: spread of the read in the stored rows with noise, beside my linear thermal noise at rest (noise_rest.py).

Deviation D = Z(row with noise) - Z(noise-free row of the same arm, clock and variant), slot by slot (the bits are the same), slots 1 to 16.
rms per quadrature = sqrt(mean |D - mean of the slots of the same bit and arm|^2 / 2); lost slots are left out.
Also: shift of the mean, scaling with the noise scale, correlation between the arms, between rows and between neighbouring slots."""
import json
import math
import os
import time

import numpy as np

import noise_rest as Q
import reader2 as R

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
RC = json.load(open(os.path.join(HERE, "recount_first.json"), encoding="utf-8"))
A, TAU = Q.arms()
print("noise2.py", time.strftime("%Y-%m-%d %H:%M:%S"))
S0 = 1 / math.sqrt(0.686)
rest_cache = {}


VAR = {"old": "noise of round 1", "kap1": "kappa 1", "fine": "twice the cells", "half": "half the time step", "finehalf": "twice the cells, half the time step of that grid"}


def rest(arm, tk, bit, kappa=0.45, sigma=15.0):
    """my linear value for 0.686 um, scale 1"""
    k = (arm, tk, bit, kappa, sigma)
    if k not in rest_cache:
        if arm == "quarter":
            r = Q.Rest("quarter", (136.056, 85.290, 136.056), {"S1": (-0.20, 0.40)[bit]}, tau=TAU[tk])
        else:
            a = A[arm]
            r = Q.Rest("mirror", [a["lengths_nm"][q] for q in ("inner_S", "gap", "outer_S")], a["levels"]["bit%d" % bit], a["contact"]["g_c"], a["contact"]["l_c_nm"], kappa, TAU[tk], N=600)
        v = Q.rms_read(r, sigma)
        rest_cache[k] = (v[0] * S0, v[1])
    return rest_cache[k]


SETS = [("M220-M-85", "M220", "85"), ("MC2-M-85", "MC2", "85"), ("M220-G-85", "M220", "85"), ("MC2-G-85", "MC2", "85"), ("A85-G-85", "A85", "85"), ("A40-G-40", "A85", "40"), ("MC2-G-40", "MC2", "40"),
        ("P6N-M", "quarter", "85"), ("P6N-G", "quarter", "85"), ("P6D-M", "quarter", "85"), ("P6D-G", "quarter", "85")]
FILES = {"M220-M-85": ["rows/tune_%s", "rows/test_%s_c0.140", "rows/old_%s"], "MC2-M-85": ["rows/tune_%s", "rows/test_%s_c0.130", "rows/test_%s_c0.150", "rows/old_%s"], "M220-G-85": ["rows/tune_%s", "rows/test_%s_c0.140"],
         "MC2-G-85": ["rows/tune_%s", "rows/test_%s_c0.190"], "A85-G-85": ["rows/tune_%s", "rows/test_%s_c0.185", "rows/kap1_%s", "rows/fine_%s"], "A40-G-40": ["rows/tune_%s", "rows/test_%s_c0.255", "rows/kap1_%s"],
         "MC2-G-40": ["rows/tune_%s", "rows/test_%s_c0.270"], "P6N-M": ["b_rows/tune_%s", "b_rows/test_%s_c0.120", "b_rows/fine_%s"], "P6N-G": ["b_rows/tune_%s", "b_rows/test_%s_c0.120", "b_rows/half_%s", "b_rows/fine_%s", "b_rows/finehalf_%s"],
         "P6D-M": ["b_rows/tune_%s", "b_rows/test_%s_c0.060", "b_rows/fine_%s"], "P6D-G": ["b_rows/tune_%s", "b_rows/test_%s_c0.060", "b_rows/fine_%s"]}
BITS = {"A": np.array(R.A_BITS), "B": np.array(R.B_BITS)}


def ends_of(name):
    """read end of every clock and variant from my own recount"""
    s = [q for q in RC["sets"] if q["name"] == name][0]
    out = {round(c["clock"], 6): c["read_end"] for c in s["clocks"]}
    var = {}
    for t in s["tests"]:
        var[(round(t["clock"], 6), t.get("variant") or "")] = t["read_end"]
    return out, var


ALL = {}
summary = []
for name, arm, tk in SETS:
    print("\n== %s" % name)
    ends, var = ends_of(name)
    nf0 = {}
    for path in FILES[name]:
        p = os.path.join(F, (path % name).replace("/", os.sep) + ".json")
        job, rows = R.load(p)
        kind = os.path.basename(p).split("_")[0]
        nf = {(round(r["desc"]["clock"], 6), r["desc"]["arm"]): r["Z"] for r in rows if r["desc"]["noise_scale"] == 0}
        if kind == "tune":
            nf0 = nf
        groups = {}
        for r in rows:
            d = r["desc"]
            if d["noise_scale"]:
                groups.setdefault((round(d["clock"], 6), d["noise_scale"]), []).append(r)
        for (clock, scale), rr in sorted(groups.items()):
            base = nf if (clock, "A") in nf else nf0
            je = R.READ_ENDS.index(var[(clock, VAR[kind])] if kind in VAR else ends[clock])
            sig = 0.0 if kind == "old" else 15.0
            kap = 1.0 if kind == "kap1" else 0.45
            res = {}
            D = []                                                                # rows x 5 read ends x 16 slots
            for r in rr:
                q = r["Z"][:, 1:] - base[(clock, r["desc"]["arm"])][:, 1:]
                D.append(np.where(np.isfinite(r["Z"][:, 1:]), q, np.nan))
            D = np.array(D)
            arms_ = np.array([r["desc"]["arm"] for r in rr])
            bits = np.array([BITS[a][1:] for a in arms_])
            line = []
            mean_shift = 0.0
            for b in (0, 1):
                v = []
                for je2 in range(5):
                    dev = []
                    for a in "AB":
                        x = D[arms_ == a][:, je2][bits[arms_ == a] == b]
                        x = x[np.isfinite(x)]
                        if len(x) > 1:
                            dev.append((x - x.mean()) * math.sqrt(len(x) / (len(x) - 1)))
                            if je2 == je:
                                mean_shift = max(mean_shift, abs(x.mean()))
                    dev = np.concatenate(dev)
                    v.append((math.sqrt((np.abs(dev) ** 2).mean() / 2), len(dev), (dev ** 2).mean() / (np.abs(dev) ** 2).mean()))
                line.append(v)
            r0, r1 = rest(arm, tk, 0, kap, sig), rest(arm, tk, 1, kap, sig)
            assert all(r["desc"]["W"] == 0.686 and r["desc"]["noise"] == scale for r in rr)              # scale 2 = twice the strength at 0.686 um, which is a cell 0.1715 um wide
            eff = scale
            m0, m1 = line[0][je], line[1][je]
            dn = "old" if kind == "old" else kind
            if len(rr) > 20 or kind == "tune":
                print("  %-5s clock %.3f scale %g (%3d rows, read end %.3f): rms per quadrature bit 0 %.5f, bit 1 %.5f | at rest x %g: %.5f, %.5f | ratio %.3f, %.3f (chance %.3f) | mean moved by %.5f"
                      % (dn, clock, scale, len(rr), R.READ_ENDS[je], m0[0], m1[0], eff, r0[0] * eff, r1[0] * eff, m0[0] / r0[0] / eff, m1[0] / r1[0] / eff, 0.5 / math.sqrt(m0[1]), mean_shift))
            if kind != "tune":
                late = [(line[b][3][0] / (r0, r1)[b][0] / eff, line[b][4][0] / (r0, r1)[b][0] / eff) for b in (0, 1)]
                ear = [[line[b][q][0] / (r0, r1)[b][0] / eff for q in range(5)] for b in (0, 1)]
                print("        ratio to the noise at rest at the five read ends: bit 0 %s, bit 1 %s; largest |<DD>|/<|D|^2>: %.2f" % (" ".join("%.3f" % q for q in ear[0]), " ".join("%.3f" % q for q in ear[1]), max(abs(m0[2]), abs(m1[2]))))
                ALL[(name, dn, clock, scale)] = (line, je, D, arms_, bits, [r["desc"] for r in rr])
                summary.append((name, dn, clock, scale, eff, m0[0], m1[0], r0[0], r1[0], m0[1], m1[1], ear))
    # scaling
    for clock in sorted({k[2] for k in ALL if k[0] == name and k[1] == "test"}):
        if (name, "test", clock, 2) in ALL and (name, "test", clock, 1) in ALL:
            a, b = ALL[(name, "test", clock, 1)], ALL[(name, "test", clock, 2)]
            je = a[1]
            q = [b[0][k][je][0] / a[0][k][je][0] for k in (0, 1)]
            print("  scale 2 over scale 1 at clock %.3f: bit 0 %.3f, bit 1 %.3f (2 expected; chance %.3f)" % (clock, q[0], q[1], 2 * math.sqrt(0.25 / a[0][0][je][1] + 0.25 / b[0][0][je][1])))

print("\n== are the noise rows independent of each other?  correlation of the deviations D, all five read ends and 16 slots (80 complex numbers per row)")
for k, v in ALL.items():
    line, je, D, arms_, bits, desc = v
    X = D[:, [0, 2], :].reshape(len(D), -1)
    good = np.isfinite(X).all(1)
    X = X[good]
    X = X - X.mean(0, keepdims=True)
    n = np.sqrt((np.abs(X) ** 2).sum(1))
    C = np.abs(X.conj() @ X.T) / np.outer(n, n)
    np.fill_diagonal(C, 0)
    # neighbouring slots
    Y = D[good][:, je] - D[good][:, je].mean(0, keepdims=True)
    nb = np.abs((Y[:, 1:].conj() * Y[:, :-1]).mean()) / (np.abs(Y) ** 2).mean()
    # A and B of one pair
    ar = arms_[good]
    seeds = [d["seed"] for d, g in zip(desc, good) if g]
    par = {}
    for i, (d, g) in enumerate(zip([d for d, g in zip(desc, good) if g], [1] * good.sum())):
        par.setdefault((d.get("pair"), d.get("batch")), []).append(i)
    ab = [C[q[0], q[1]] for q in par.values() if len(q) == 2]
    print("  %-10s %-9s clock %.3f scale %g: %3d rows, largest correlation of two rows %.3f (chance for 32 numbers and %d pairs of rows: about %.2f); seeds different %s; pair A-B rms %.3f; neighbouring slots %.3f"
          % (k[0], k[1], k[2], k[3], len(X), C.max(), len(X) * (len(X) - 1) // 2, math.sqrt(math.log(len(X) * (len(X) - 1) / 2) / 32), len(set(seeds)) == len(seeds), math.sqrt(np.mean(np.square(ab))) if ab else float("nan"), nb))
json.dump([dict(set=s[0], batch=s[1], clock=s[2], scale=s[3], rms_bit0=s[5], rms_bit1=s[6], at_rest_bit0=s[7] * s[4], at_rest_bit1=s[8] * s[4], ratio_bit0=s[5] / s[7] / s[4], ratio_bit1=s[6] / s[8] / s[4], n0=s[9], n1=s[10], ratios_all_read_ends=s[11]) for s in summary],
          open(os.path.join(HERE, "noise2.json"), "w"), indent=1)
print("\nwritten noise2.json", time.strftime("%H:%M:%S"))
