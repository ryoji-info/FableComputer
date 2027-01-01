# -*- coding: utf-8 -*-
"""Arithmetic on the counts: the pair's noise as a current at the strip, F for one arm's read, wrong reads, and the chain.
usage: python3 -I table.py <out folder>"""
import glob, json, math, os, sys
from statistics import NormalDist
N = NormalDist()
out = sys.argv[1]
def sig(path):
    r = json.load(open(path))
    m = float(r.get("m", r["args"].get("m", 1)))
    res = []
    for row in r["rows"]:
        w = row["wrong"][-1]
        n = row["nruns"]
        if 0 < w < 0.4:
            z = -N.inv_cdf(w)
            res.append((row["amp_uA"], w, n, z, row["amp_uA"] * math.sqrt(m) / z))
    return m, res
print("noise of the pair as a current at the strip, for m = 1 (uA): margin, wrong fraction, runs, sigmas, sigma_1")
allv = {}
for f in sorted(glob.glob(os.path.join(out, "*.json"))):
    b = os.path.basename(f)
    if not (b.startswith(("a1", "a2", "a3", "b1", "b2", "c1", "c2", "second", "e1", "s1_d0", "f1", "f2"))):
        continue
    try:
        m, res = sig(f)
    except Exception as e:
        continue
    for a, w, n, z, s1 in res:
        print("  %-28s m=%g margin %5.1f uA wrong %.4f of %d -> %.2f sigma, sigma_1 = %.1f uA" % (b, m, a, w, n, z, s1))
        allv.setdefault(b.split("_")[0] if not b.startswith("second") else "second", []).append(s1)
lo, hi = 15.3, 17.7
print("\nrange used: sigma_1 = %.1f to %.1f uA (two programs, pump 25 and 35 %%)" % (lo, hi))
print("\n m | friction | margin uA | F (low..high) | wrong per read | stage noise in units of the arm's own (F_arm/F) | wrong slots after 7 stages")
for tau, marg, farm in (("0.85 ps", 40.2, 34.4), ("0.40 ps", 27.1, 22.1)):
    for m in (1, 2, 3, 4, 6, 8, 12, 16):
        f1, f2 = marg * math.sqrt(m) / hi, marg * math.sqrt(m) / lo
        p1, p2 = 1 - N.cdf(f1), 1 - N.cdf(f2)
        c1, c2 = 1 - (1 - p1) ** 7, 1 - (1 - p2) ** 7
        print(" %2d | %s | %.1f | %.2f .. %.2f | %.1e .. %.1e | %.1f .. %.1f | %.1e .. %.1e" % (m, tau, marg, f1, f2, p1, p2, farm / f1, farm / f2, c1, c2))
print("\nm needed: for a stage noise of s times the arm's own: m = (s_1 / s)^2")
for tau, marg, farm, ss in (("0.85 ps", 40.2, 34.4, (9, 5)), ("0.40 ps", 27.1, 22.1, (7, 3.5))):
    for s in ss:
        print("  %s, s = %g: m = %.1f .. %.1f" % (tau, s, (farm * lo / marg / s) ** 2, (farm * hi / marg / s) ** 2))
    for F in (6.0, 8.0):
        print("  %s, F = %g: m = %.1f .. %.1f" % (tau, F, (F * lo / marg) ** 2, (F * hi / marg) ** 2))
