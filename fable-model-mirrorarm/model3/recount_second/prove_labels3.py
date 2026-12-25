# -*- coding: utf-8 -*-
"""Step 4, what the outputs prove about the labels.
A. For every row with noise: distance of its 17 outputs from the noise-free outputs that belong to each possible label (arm type, width, friction time, clock) at the levels of the row.  Is its own label the nearest?
B. Per batch: strength of the noise (root mean square of output minus noise-free output, per quadrature) for every width and noise scale, against scale x sqrt(W0/W).
Noise-free outputs: whole bits: mean over the stored noise-free rows by (bit now, bit before); levels between: the held table, y(lambda) by a smooth monotone-free curve through the 41 complex numbers."""
import collections, json, math, os, time

import numpy as np
from scipy.interpolate import CubicSpline

import reader3 as R

J = R.MAIN
rows, _ = R.load("*_[0-9][0-9].json")
print(time.strftime("%Y-%m-%d %H:%M:%S"), len(rows), "rows")
lab = lambda r: (r["arm_type"], r["W_over_W0"], r["friction_ps"], r["clock"])
short = lambda k: "%s W%.4f %.2fps %.3f" % k

# ---- noise-free outputs by label
held = collections.defaultdict(list)
for r in rows:
    if r["set"] == "table":
        held[lab(r)].append((r["lam"][0], r["y"][2, J]))
curve = {}
for k, v in held.items():
    v.sort(); curve[k] = CubicSpline([a for a, _ in v], np.array([[b.real, b.imag] for _, b in v]))
free = collections.defaultdict(list)
for r in rows:
    if r["noise_scale"] == 0 and r["set"] not in ("table", "zero") and r["kind"] != "analogue":
        for k in range(1, len(r["lam"])):
            free[lab(r), int(r["lam"][k]), int(r["lam"][k - 1])].append(r["y"][k, J])
two = {k: (np.mean(v), np.abs(np.array(v) - np.mean(v)).max()) for k, v in free.items()}
labels_bits = sorted({k[0] for k in two})
print("labels with noise-free whole-bit rows:", [short(k) for k in labels_bits], "; largest deviation of one slot from the mean of its (bit now, bit before): %.5f" % max(v[1] for v in two.values()))
print("labels with a table:", [short(k) for k in curve])


def expect(k, lam):
    """noise-free outputs of label k at the levels lam (slots 1 ...); None if this label has no numbers for them"""
    if all(v in (0.0, 1.0) for v in lam) and any((k, a, b) in two for a in (0, 1) for b in (0, 1)):
        try:
            return np.array([two[k, int(lam[i]), int(lam[i - 1])][0] for i in range(1, len(lam))])
        except KeyError:
            pass
    if k in curve:
        c = curve[k](np.array(lam[1:])); return c[:, 0] + 1j * c[:, 1]
    return None


ALL = sorted(set(labels_bits) | set(curve))
# how well the noise-free analogue rows (levels change in every slot) follow the held curve
w = 0.0
for r in rows:
    if r["noise_scale"] == 0 and r["kind"] == "analogue":
        w = max(w, float(np.abs(r["y"][1:, J] - expect(lab(r), r["lam"])).max()))
print("noise-free analogue rows (levels change in every slot) against the held curve of their label: largest difference %.5f" % w)

# ---- the same question for the noise-free rows: which label is nearest?  (here the answer must be sharp)
n = collections.Counter(); smallest = collections.defaultdict(lambda: (9e9, None))
for r in rows:
    if r["noise_scale"] == 0 and r["set"] not in ("table",) and len(r["lam"]) > 3:
        d = {k: float(np.sqrt(np.mean(np.abs(r["y"][1:, J] - e) ** 2))) for k in ALL for e in [expect(k, r["lam"])] if e is not None}
        own = lab(r); o = sorted((v, k) for k, v in d.items() if k != own)
        n["rows"] += 1; n["own label is the nearest"] += d[own] < o[0][0]
        q = o[0][0] / max(d[own], 1e-12)
        if q < smallest[r["set"].split("-")[0]][0]:
            smallest[r["set"].split("-")[0]] = (q, short(o[0][1]), d[own], o[0][0])
print("noise-free rows: %d, own label nearest in %d" % (n["rows"], n["own label is the nearest"]))
for k, v in sorted(smallest.items()):
    print("   %-5s closest call: next label %s is %.1f times as far (%.5f against %.5f)" % (k, v[1], v[0], v[3], v[2]))

# ---- A. rows with noise
print("\nA. rows with noise: difference of the squared distances, in units of the noise (log-likelihood ratio), own label against each other label")
S0 = 0.0059                                                                    # one quadrature, standard arm, scale 1 (round 2's rows); used as a unit only
T = collections.defaultdict(lambda: dict(rows=0, nearest=0, sum=collections.defaultdict(float), exp=collections.defaultdict(float), low=(9e9, None)))
E = collections.defaultdict(list)
row_rms = []
for r in rows:
    if not r["noise_scale"] or r["file"].startswith("c2_replay"):
        continue
    own = lab(r); s = S0 * r["noise_scale"] / math.sqrt(r["W_over_W0"]); y = r["y"][1:, J]
    e0 = y - expect(own, r["lam"]); chi0 = float(np.sum(np.abs(e0) ** 2)) / s ** 2
    b = (r["set"], r["noise_scale"], own)
    t = T[b]; t["rows"] += 1; best = True
    for k in ALL:
        if k == own:
            continue
        x = expect(k, r["lam"])
        if x is None:
            continue
        q = (float(np.sum(np.abs(y - x) ** 2)) / s ** 2 - chi0) / 2                # > 0: own label is the more likely one
        t["sum"][k] += q; t["exp"][k] += float(np.sum(np.abs(x - expect(own, r["lam"])) ** 2)) / s ** 2 / 2; best &= q > 0
        if q < t["low"][0]:
            t["low"] = (q, k)
    t["nearest"] += best
    E[own, r["noise_scale"], "analogue" if r["kind"] == "analogue" else "bits"].append((np.array(r["lam"][1:]), e0, r["set"]))
    row_rms.append((float(np.sqrt(np.mean(np.abs(e0) ** 2) / 2)) / s, r["set"], r["kind"], r["group"], r["arm"], r["noise_scale"], r["density_min"], len(y)))
for (st, sc, own), t in sorted(T.items(), key=lambda z: (z[0][0], z[0][1], str(z[0][2]))):
    k = min(t["sum"], key=t["sum"].get)
    print("  %-7s x%d %-28s rows %4d, own label nearest in %4d; weakest rival over the whole batch: %-28s sum of the log ratios %9.0f (expected %9.0f)" % (st, sc, short(own), t["rows"], t["nearest"], short(k), t["sum"][k], t["exp"][k]))
print("  total: %d rows, own label nearest in %d" % (sum(t["rows"] for t in T.values()), sum(t["nearest"] for t in T.values())))
low = min(t["sum"][min(t["sum"], key=t["sum"].get)] for t in T.values())
print("  smallest batch sum of log ratios against any rival: %.0f" % low)

# ---- B. strength of the noise
print("\nB. noise per quadrature (root mean square of output - noise-free output), unit 1e-3")
print("  whole bits, by the bit held")
base = {}
for (own, sc, kind), v in sorted(E.items(), key=lambda z: str(z[0])):
    if kind != "bits":
        continue
    l, e = np.concatenate([a for a, _, _ in v]), np.concatenate([b for _, b, _ in v]); q = []
    for b in (0, 1):
        z = e[l == b]; m = z.mean(); s = math.sqrt(np.mean(np.abs(z - m) ** 2) / 2); base[own, sc, b] = s; q.append("bit %d: %.3f +- %.3f (%d outputs, mean shift %.2f)" % (b, 1e3 * s, 1e3 * s / math.sqrt(4 * len(z)) * math.sqrt(1), len(z), 1e3 * abs(m)))
    print("   %-28s x%d  %s" % (short(own), sc, "; ".join(q)))
print("  ratio scale 2 / scale 1 (2 expected):", {short(o) + " bit %d" % b: round(base[o, 2, b] / base[o, 1, b], 3) for (o, sc, b) in base if sc == 1 and (o, 2, b) in base})
print("  analogue rows, by the level (five classes of lambda), and the ratio to the standard arm at scale 1")
cl = [(0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0001)]
tab = {}
for (own, sc, kind), v in E.items():
    if kind == "analogue":
        l, e = np.concatenate([a for a, _, _ in v]), np.concatenate([b for _, b, _ in v])
        tab[own, sc] = [(math.sqrt(np.mean(np.abs(z - z.mean()) ** 2) / 2), len(z)) for a, b in cl for z in [e[(l >= a) & (l < b)]]]
out = []
for f, ck in ((0.85, 0.185), (0.40, 0.255)):
    ref = tab[("A85", 1.0, f, ck), 1]
    for W in (1.0, 1.2088, 0.7912):
        for sc in (1, 2):
            v = tab[("A85", W, f, ck), sc]; ra = np.array([a[0] / b[0] for a, b in zip(v, ref)]); wt = np.array([1 / (1 / a[1] + 1 / b[1]) for a, b in zip(v, ref)]); m = float((ra * wt).sum() / wt.sum()); er = m * math.sqrt(1 / (4 * wt.sum())) if not (W == 1.0 and sc == 1) else 0.0; x = sc / math.sqrt(W)
            print("   A85 W%.4f %.2f ps x%d  %s | over the standard arm: %.4f +- %.4f, expected %.4f, %.2f deviations" % (W, f, sc, " ".join("%.3f" % (1e3 * a[0]) for a in v), m, er, x, (m - x) / er if er else 0.0)); out.append((W, f, sc, m, er, x))
for f, ck in ((0.85, 0.26), (0.40, 0.375)):
    a, b = (tab[("A85S", W, f, ck), 1] for W in (1.2088, 0.7912)); ra = np.array([p[0] / q[0] for p, q in zip(a, b)]); wt = np.array([1 / (1 / p[1] + 1 / q[1]) for p, q in zip(a, b)]); m = float((ra * wt).sum() / wt.sum()); er = m * math.sqrt(1 / (4 * wt.sum())); x = math.sqrt(0.7912 / 1.2088)
    print("   A85S %.2f ps x1: wide arm %s, narrow arm %s | wide over narrow %.4f +- %.4f, expected %.4f, %.2f deviations" % (f, " ".join("%.3f" % (1e3 * p[0]) for p in a), " ".join("%.3f" % (1e3 * p[0]) for p in b), m, er, x, (m - x) / er))
    for W in (1.2088, 0.7912):
        a, b = tab[("A85S", W, f, ck), 2], tab[("A85S", W, f, ck), 1]; ra = np.array([p[0] / q[0] for p, q in zip(a, b)]); wt = np.array([1 / (1 / p[1] + 1 / q[1]) for p, q in zip(a, b)]); m = float((ra * wt).sum() / wt.sum()); er = m * math.sqrt(1 / (4 * wt.sum())); print("       W%.4f: scale 2 over scale 1 %.4f +- %.4f" % (W, m, er))
row_rms.sort()
print("  noise of single rows over its expected strength (unit of the standard arm, 32 to 192 numbers per row): smallest %s" % (row_rms[0],)); print("     largest five:", row_rms[-5:])
sc1 = [q[0] for q in row_rms if q[5] == 1]; sc2 = [q[0] for q in row_rms if q[5] == 2]
print("     a row of scale 1 that had scale 2 would show 2, a row of scale 2 that had scale 1 would show 0.5: scale 1 rows %.2f to %.2f, scale 2 rows %.2f to %.2f" % (min(sc1), max(sc1), min(sc2), max(sc2)))
print(time.strftime("%Y-%m-%d %H:%M:%S"))
json.dump(dict(total=sum(t["rows"] for t in T.values()), nearest=sum(t["nearest"] for t in T.values()), smallest_batch_sum=low, width_ratios=out, scale1=[min(sc1), max(sc1)], scale2=[min(sc2), max(sc2)]), open(os.path.join(R.HERE, "prove_labels3.json"), "w"), indent=1)
