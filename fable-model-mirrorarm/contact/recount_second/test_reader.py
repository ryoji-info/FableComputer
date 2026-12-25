# -*- coding: utf-8 -*-
"""Tests of reader.py on made-up phasors whose answer is known, and against a second, slot-by-slot version of the same rules.
Run before the real rows are read.  Prints one line per test: passed or FAILED, with the numbers."""
import cmath
import math
import random
import sys

import numpy as np

import reader as R

bad = 0


def tell(name, ok, text):
    global bad
    bad += not ok
    print("%-8s %s: %s" % ("passed" if ok else "FAILED", name, text))


# 1. the bit order
A = [int(c) for c in "0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0".split()]; B = [int(c) for c in "0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0".split()]      # as ROWS.md and briefs/BRIEF4.md write them
tell("bit order", [p[0] for p in R.PAIRS] == A and [p[1] for p in R.PAIRS] == B, "pairs of Section 6.1 against the two bit rows of ROWS.md")
ch = [(R.PAIRS[k - 1], R.PAIRS[k]) for k in R.COUNTED]
tell("16 changes", len(set(ch)) == 16, "%d different changes of the input pair in the 16 counted slots" % len(set(ch)))
tell("truth", (R.TRUTH["SUM"].sum(), R.TRUTH["CARRY"].sum(), R.TRUTH["OR"].sum()) == (8, 4, 12), "ones among the 16 slots: SUM %d, CARRY %d, OR %d" % tuple(R.TRUTH[o].sum() for o in R.OUTPUTS))


def made(z0, z1):
    ZA = np.array([z1 if a else z0 for a, b in R.PAIRS]); ZB = np.array([z1 if b else z0 for a, b in R.PAIRS])
    return ZA, ZB


# 2. two exact bit states: SUM margin = |z1 - z0| / 2, threshold the same; CARRY and OR margins = |z1 - z0| / 2 at the best angle, which is the angle of z1 - z0
z0, z1 = 0.426 * cmath.exp(1j * math.radians(-19.7)), 0.352 * cmath.exp(1j * math.radians(40.7))
d = z1 - z0; ZA, ZB = made(z0, z1); ax = R.axes(ZA, ZB)
tell("axis of SUM", abs(ax["SUM"]["theta"] - cmath.phase(d)) < 1e-12 and abs(ax["SUM"]["m"] - abs(d) / 2) < 1e-12 and abs(ax["SUM"]["c"] - abs(d) / 2) < 1e-12,
     "angle %.4f deg (is %.4f), margin %.6f (is %.6f)" % (math.degrees(ax["SUM"]["theta"]), math.degrees(cmath.phase(d)), ax["SUM"]["m"], abs(d) / 2))
near = min(abs(cmath.phase(d * cmath.exp(-1j * math.radians(i * 0.5)))) for i in range(720))
for o in ("CARRY", "OR"):
    off = abs(cmath.phase(d * cmath.exp(-1j * ax[o]["theta"])))
    tell("axis of " + o, abs(off - near) < 1e-12 and abs(ax[o]["m"] - abs(d) * math.cos(off) / 2) < 1e-12, "%.3f deg from the direction of z1 - z0, margin %.6f, expected %.6f" % (math.degrees(off), ax[o]["m"], abs(d) * math.cos(off) / 2))
w = R.waves(ZA, ZB)
tell("sizes", abs(w["size0"] - 0.426) < 1e-12 and abs(w["size1"] - 0.352) < 1e-12 and abs(w["angle_deg"] - 60.4) < 1e-9 and abs(w["wave_unequal"] - abs(d)) < 1e-12, str({k: round(v, 6) for k, v in w.items() if k != "other"}))
tell("no wrong", R.wrong_without_noise(ax, ZA, ZB) == dict(SUM=0, CARRY=0, OR=0), "exact states, no noise")

# 3. one slot pushed over the threshold by a known amount
ZA2 = ZA.copy(); k = 4                                                      # slot 4 has the inputs (1,0)
ZA2[k] = z0 + 0.2 * d                                                       # difference port 0.2 d: |v_S| = 0.2 |d| < 0.5 |d|: SUM wrong, 0.3 |d| = 0.6 margins beyond the threshold
r = R.read_level(ax, (ZA, ZB), [(ZA, ZB), (ZA2, ZB)])
sw = [x for x in r["where"] if x["output"] == "SUM"]
tell("wrong SUM", r["wrong"]["SUM"] == 1 and sw[0]["row"] == 1 and sw[0]["slot"] == 4 and sw[0]["inputs"] == [1, 0] and abs(sw[0]["beyond"] - 0.6) < 1e-12, str(sw))
tell("wrong OR", r["wrong"]["OR"] == 1 and r["wrong"]["CARRY"] == 0, "sum port at 0.2 instead of 1 step above (0,0): OR wrong %d, CARRY wrong %d" % (r["wrong"]["OR"], r["wrong"]["CARRY"]))
tell("spread", abs(r["spread"]["SUM"] - math.sqrt((0.8 * abs(d)) ** 2 / 32)) < 1e-12 and r["slots"] == 32, "one slot of 32 moved by 0.8 |d|: spread %.6f, expected %.6f" % (r["spread"]["SUM"], 0.8 * abs(d) / math.sqrt(32)))
tell("lowest", abs(r["lowest"]["SUM"] - 1) < 1e-12, "the wrong slot does not count for the lowest right level: %.6f" % r["lowest"]["SUM"])

# 4. a noise-free pair whose memory closes the gap: margin <= 0 must give a wrong output
ZA3, ZB3 = made(0.3 + 0j, 0.31 + 0j); ZA3[6] += 0.02                         # (1,1) slot with a residue larger than the wave for unequal bits
ax3 = R.axes(ZA3, ZB3); n3 = R.wrong_without_noise(ax3, ZA3, ZB3)
tell("margin below 0", ax3["SUM"]["m"] < 0 and n3["SUM"] > 0, "margin of SUM %.4f, wrong slots without noise %d" % (ax3["SUM"]["m"], n3["SUM"]))


# 5. the same rules once more, slot by slot in plain Python, on random rows
def plain(ZA0, ZB0, rows):
    out = {}
    D0 = [ZA0[k] - ZB0[k] for k in range(1, 17)]; P0 = [ZA0[k] + ZB0[k] for k in range(1, 17)]; inp = R.PAIRS[1:]
    th = cmath.phase(sum(z for z, p in zip(D0, inp) if p == (1, 0)) / sum(p == (1, 0) for p in inp))
    s = [abs((z * cmath.exp(-1j * th)).real) for z in D0]
    lo, hi = min(x for x, p in zip(s, inp) if p[0] != p[1]), max(x for x, p in zip(s, inp) if p[0] == p[1])
    out["SUM"] = (th, (lo + hi) / 2, (lo - hi) / 2)
    for o, f in (("CARRY", lambda p: p == (1, 1)), ("OR", lambda p: 1 in p)):
        g = []
        for i in range(720):
            t = math.radians(0.5 * i); v = [(z * cmath.exp(-1j * t)).real for z in P0]
            lo, hi = min(x for x, p in zip(v, inp) if f(p)), max(x for x, p in zip(v, inp) if not f(p)); g.append((lo - hi, -i, t, lo, hi))
        gap, _, t, lo, hi = max(g); out[o] = (t, (lo + hi) / 2, gap / 2)
    res = {}
    for o, f in (("SUM", lambda p: p[0] != p[1]), ("CARRY", lambda p: p == (1, 1)), ("OR", lambda p: 1 in p)):
        t, c, m = out[o]; wrong = 0; q = 0.0; n = 0; low = []
        for ZA, ZB in rows:
            for k, p in enumerate(inp, 1):
                z = ZA[k] - ZB[k] if o == "SUM" else ZA[k] + ZB[k]; zz = ZA0[k] - ZB0[k] if o == "SUM" else ZA0[k] + ZB0[k]
                v, vv = (z * cmath.exp(-1j * t)).real, (zz * cmath.exp(-1j * t)).real
                x = abs(v) if o == "SUM" else v; q += (v - vv) ** 2; n += 1
                if (x > c) == f(p):
                    low.append(abs(x - c) / m)
                else:
                    wrong += 1
        res[o] = (t, c, m, wrong, math.sqrt(q / n), min(low))
    return res


rng = np.random.default_rng(1); worst = 0.0; counts = []
for trial in range(20):
    a0, a1 = [rng.uniform(0.2, 0.5) * cmath.exp(1j * rng.uniform(-3, 3)) for _ in range(2)]
    ZA, ZB = made(a0, a1); cn = lambda s: s * (rng.standard_normal(17) + 1j * rng.standard_normal(17))
    ZA0, ZB0 = ZA + cn(0.002), ZB + cn(0.002); sp = rng.uniform(0.02, 0.12); rows = [(ZA0 + cn(sp), ZB0 + cn(sp)) for _ in range(12)]
    ax = R.axes(ZA0, ZB0)
    if min(ax[o]["m"] for o in R.OUTPUTS) <= 0:
        continue
    r = R.read_level(ax, (ZA0, ZB0), rows); p = plain(ZA0, ZB0, rows)
    for o in R.OUTPUTS:
        t, c, m, wr, sd, low = p[o]
        assert wr == r["wrong"][o], (trial, o, wr, r["wrong"][o]); counts.append(wr)
        worst = max(worst, abs(cmath.phase(cmath.exp(1j * (t - ax[o]["theta"])))), abs(c - ax[o]["c"]), abs(m - ax[o]["m"]), abs(sd - r["spread"][o]), abs(low - r["lowest"][o]))
tell("second version", worst < 1e-12 and len(counts) > 30, "%d readings of random rows, %d wrong decisions in all, counts equal, largest difference of any other number %.1e" % (len(counts), sum(counts), worst))

# 6. slowest wave against the values that Part VI's text gives for the second code (Section 6.4: 1.184 and 1.262 times the Fermi velocity; Section 3.2: 1.206 at 0.7 of the threshold without a gate shift)
v = [R.slowest_wave(s, 0.059611) / 0.429 for s in (-0.2, 0.4)]; u = R.slowest_wave(0.0, 0.7 * 0.119222) / 0.429
tell("slowest wave", abs(v[0] - 1.184) < 6e-4 and abs(v[1] - 1.262) < 6e-4 and abs(u - 1.206) < 6e-4, "%.4f and %.4f (text 1.184 and 1.262); at 0.7 of the threshold %.4f (text 1.206)" % (v[0], v[1], u))
print("failed tests:", bad)
sys.exit(bad > 0)
