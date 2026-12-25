# -*- coding: utf-8 -*-
"""every_row3.py - step 4: tests that look at EVERY arm row (no new run).

A. Noise-free rows with bits: the output of a slot can only hang on the slot number (phase of the carrier in the slot), the bit of the slot and the bits just
   before it. So all noise-free rows of one arm, clock and friction time are laid on top of each other, slot by slot, for the same last four bits. If one row had
   been run with another clock, width, friction time or bit, it would stick out.
B. Noise-free rows with levels between the bits: the output against the table of held levels of its own arm (width, friction time), largest distance in M.
C. Rows with noise: each row against its reference without noise (the twin with the same levels, else the mean of A, else the table of held levels): mean deviation over its slots (is it the
   same clock, width, friction time, are these the levels?) and the rms per quadrature over the value expected for its noise scale and width (is it the noise scale of its label?).
Expected value per quadrature: from all rows of the same arm, clock, friction time, scaled with noise scale and sqrt(W0/W); the absolute strength is checked in noise3.py."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
files = [("rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "rows")))] + [("c2_rows", f) for f in sorted(os.listdir(os.path.join(FIRST, "c2_rows")))]
D = {f: R.Rows(os.path.join(FIRST, a, f)) for a, f in files}
arm_of = lambda f: "A85S" if ("HS" in f or "Q3S" in f) else "A85"
held = {a: json.load(open(os.path.join(FIRST, g), encoding="utf-8"))["rows"] for a, g in (("A85", "c2_held_raw.json"), ("A85S", "c2_held_raw_strip.json"))}

# ------------------------------------------------------------------------------------------------------------------ A
stack = {}
n_rows = 0
for f, d in D.items():
    for k in d.find(noise_scale=0):
        r = d.desc[k]
        lam = r["levels"]
        if set(lam) <= {0.0, 1.0} and not f.startswith("c2_Q"):
            n_rows += 1
            for s in range(d.slots):
                key = (arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"], s, tuple(int(x) for x in lam[max(0, s - 3):s + 1]))
                stack.setdefault(key, []).append((d.y[k][:, s], r["tag"], s))
worst = [(0.0, "")] * 3
sizes = []
for key, v in stack.items():
    y = np.array([x[0] for x in v])
    m = np.median(y.real, axis=0) + 1j * np.median(y.imag, axis=0)
    dv = np.abs(y - m)
    sizes.append(len(v))
    for e in range(3):
        j = int(dv[:, e].argmax())
        if dv[j, e] > worst[e][0]:
            worst[e] = (float(dv[j, e]), v[j][1] + " slot %d" % v[j][2])
print("A. %d noise-free rows with bits, %d outputs per read end, %d different (arm, clock, slot, last four bits), %d of them with one row only" % (n_rows, sum(sizes), len(stack), sum(x == 1 for x in sizes)))
for e in range(3):
    print("   read end %.3f: largest distance of an output from the others with the same last four bits: %.2e (%s)" % (R.ENDS[e], *worst[e]))
mean4 = {key: np.array([x[0] for x in v]).mean(axis=0) for key, v in stack.items()}

# ------------------------------------------------------------------------------------------------------------------ B
from scipy.interpolate import PchipInterpolator  # noqa: E402

tab = {}
for a in held:
    for fr in (0.85, 0.40):
        for W in sorted({r["W_over_W0"] for r in held[a]}):
            q = sorted((r for r in held[a] if (r["friction_ps"], r["W_over_W0"]) == (fr, W)), key=lambda r: r["lam"])
            lam = np.array([r["lam"] for r in q])
            y = np.array([[complex(*z) for z in r["y"]] for r in q])
            M = abs(y[-1, 1] - y[0, 1]) / 2
            tab[a, fr, W] = (PchipInterpolator(lam, y.real), PchipInterpolator(lam, y.imag), M, q[0]["clock"])
at = lambda a, fr, W, lam: tab[a, fr, W][0](lam) + 1j * tab[a, fr, W][1](lam)
big = {}
nb = 0
for f, d in D.items():
    if not f.startswith("c2_Q"):
        continue
    for k in d.find(noise_scale=0):
        r = d.desc[k]
        nb += 1
        key = (arm_of(f), r["friction_ps"], r["W_over_W0"])
        assert r["clock"] == tab[key][3]
        z = np.abs(d.y[k][1, 1:] - at(*key, np.array(r["levels"][1:]))[:, 1]) / tab[key][2]
        big.setdefault(key, []).append((float(z.max()), r["tag"]))
print("B. %d noise-free rows with levels between the bits; distance of an output at 42.864 from the table of held levels, in units of M:" % nb)
for key in sorted(big, key=str):
    v = max(big[key])
    # what a wrong table would give: the largest distance to the table of another width
    other = [W for (a, fr, W) in tab if (a, fr) == key[:2] and W != key[2]]
    o = min(np.abs(at(*key, np.linspace(0, 1, 101))[:, 1] - at(key[0], key[1], W, np.linspace(0, 1, 101))[:, 1]).max() / tab[key][2] for W in other)
    print("   %-28s %4d rows: largest %.4f M (%s); the tables of two different widths are at least %.4f M apart somewhere" % (key, len(big[key]), v[0], v[1], o))

# ------------------------------------------------------------------------------------------------------------------ C
free = {}
for f, d in D.items():
    for k in d.find(noise_scale=0):
        r = d.desc[k]
        free[arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"], tuple(r["levels"])] = d.y[k]
rec = []
kinds = {"twin with the same levels": 0, "same last four bits": 0, "table of held levels": 0}
for f, d in D.items():
    for k, r in enumerate(d.desc):
        if not r["noise_scale"]:
            continue
        key = (arm_of(f), r["friction_ps"], r["clock"], r["W_over_W0"])
        lv = r["levels"]
        if key + (tuple(lv),) in free:
            ref = free[key + (tuple(lv),)][1]
            kinds["twin with the same levels"] += 1
        elif set(lv) <= {0.0, 1.0} and all(key + (s, tuple(int(x) for x in lv[max(0, s - 3):s + 1])) in mean4 for s in range(d.slots)):
            ref = np.array([mean4[key + (s, tuple(int(x) for x in lv[max(0, s - 3):s + 1]))][1] for s in range(d.slots)])
            kinds["same last four bits"] += 1
        else:
            ref = at(key[0], key[1], key[3], np.array(lv))[:, 1]
            kinds["table of held levels"] += 1
        dv = (d.y[k][1] - ref)[1:]
        rec.append(dict(file=f, tag=r["tag"], key=key, scale=r["noise_scale"], W=r["W_over_W0"], n=len(dv), mean=dv.mean(), rms=math.sqrt((np.abs(dv) ** 2).mean() / 2), lam=float(np.mean(lv[1:]))))
print("C. %d rows with noise; references: %s" % (len(rec), kinds))
unit = {}
for r in rec:
    u = r["rms"] / r["scale"] * math.sqrt(r["W"])
    unit.setdefault(r["key"][:3], []).append((u ** 2 * r["n"], r["n"]))
unit = {k: math.sqrt(sum(a for a, _ in v) / sum(b for _, b in v)) for k, v in unit.items()}
print("   rms per quadrature / (scale sqrt(W0/W)), all rows of an arm and clock together:", {str(k): round(v, 6) for k, v in unit.items()})
q = np.array([r["rms"] / (unit[r["key"][:3]] * r["scale"] / math.sqrt(r["W"])) for r in rec])
n = np.array([r["n"] for r in rec])
m16 = n == 16
print("   rms of one row over the expected one: smallest %.3f (%s), largest %.3f (%s); rows with 16 slots: standard deviation %.3f" % (q.min(), rec[int(q.argmin())]["tag"], q.max(), rec[int(q.argmax())]["tag"], q[m16].std()))
alt = np.array([max(abs(math.log(q[i])), 0) < min(abs(math.log(q[i] * 2)), abs(math.log(q[i] / 2))) for i in range(len(q))])
print("   rows whose noise lies nearer to the scale of the label than to half or twice of it: %d of %d; exceptions %s" % (alt.sum(), len(q), [rec[i]["tag"] for i in np.nonzero(~alt)[0]][:10]))
z = np.array([abs(r["mean"]) / (unit[r["key"][:3]] * r["scale"] / math.sqrt(r["W"]) * math.sqrt(2 / r["n"])) for r in rec])
print("   mean deviation of a row in units of its standard error (size of the complex mean over sqrt(2 / n) x rms): median %.2f, largest %.2f (%s); above 3: %d (chance %.0f)" % (
    np.median(z), z.max(), rec[int(z.argmax())]["tag"], (z > 3).sum(), len(z) * math.exp(-4.5)))
big_mean = np.array([abs(r["mean"]) for r in rec])
print("   largest size of a mean deviation: %.4f (%s); one standard error of a row of 16 slots at scale 1 is about %.4f" % (big_mean.max(), rec[int(big_mean.argmax())]["tag"], 0.0062 * math.sqrt(2 / 16)))
# what another clock, bit or friction time would look like
for a, fr, W, c in (("A85", 0.85, 1.0, 0.185), ("A85S", 0.85, 1.2088, 0.260)):
    pass
by = {}
for i, r in enumerate(rec):
    by.setdefault((r["file"], r["scale"], r["W"]), []).append((r["rms"] ** 2 * r["n"], r["n"], q[i], r["mean"] * r["n"]))
print("   per file, noise scale and width: rms per quadrature over the expected one (chance about 1/sqrt(2 x 2 x slots) x 1.2); mean deviation along the real and imaginary axis over the rms:")
for key in sorted(by):
    v = by[key]
    s = sum(x[1] for x in v)
    rms = math.sqrt(sum(x[0] for x in v) / s)
    arm, fr = arm_of(key[0]), 0.85 if "85" in key[0].replace("A85", "") else 0.40
    un = [u for k, u in unit.items() if k[0] == arm and k[1] == fr]
    mean = sum(x[3] for x in v) / s
    ex = np.mean(un) * key[1] / math.sqrt(key[2])
    print("      %-30s scale %d W %.4f %5d slots: %.3f   %+.3f %+.3f   rows from %.2f to %.2f" % (key[0], key[1], key[2], s, rms / ex, mean.real / rms, mean.imag / rms, min(x[2] for x in v), max(x[2] for x in v)))
# rows for an exact repetition (rerun3.py list): the 20 lowest and 20 highest rms, every row at scale 2 with an rms ratio below 0.70, every row at scale 1 above 1.40, the 20 largest means
order = np.argsort(q)
pick = set(order[:20].tolist()) | set(order[-20:].tolist()) | {i for i in range(len(q)) if (rec[i]["scale"] == 2 and q[i] < 0.70) or (rec[i]["scale"] == 1 and q[i] > 1.40)} | set(np.argsort(-z)[:20].tolist())
lst = [dict(file=rec[i]["file"], tag=rec[i]["tag"], scale=rec[i]["scale"], rms_ratio=float(q[i]), mean_in_standard_errors=float(z[i])) for i in sorted(pick)]
print("   %d unusual rows written to every_row3.json for an exact repetition" % len(lst))
json.dump(dict(unit={str(k): v for k, v in unit.items()}, unusual=lst), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "every_row3.json"), "w"), indent=1)
