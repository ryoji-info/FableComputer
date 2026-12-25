# -*- coding: utf-8 -*-
"""Step 4: the stored rows against my own program of the arm (own_model3.py; own3_*.json): noise-free outputs of held levels, thermal noise at rest and under the clock for every width, and the spread of every set.
Also: is the noise of the arms of a group independent, is it normal, does the spread of a set follow from single arms."""
import collections, json, math, os, time

import numpy as np

import reader3 as R

J = R.MAIN
own = {}
for k in ("A85", "A85S"):
    for f in (0.85, 0.40):
        p = os.path.join(R.HERE, "own3_%s_%.2f_2.json" % (k, f))
        if os.path.exists(p):
            for q in json.load(open(p, encoding="utf-8"))["rows"]:
                own[k, f, q["W"], q["clock"], q["lam"]] = q
print("own program: %d held states" % len(own))
cl = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
rows, _ = R.load("*_[0-9][0-9].json")
out = dict(states=[], rest=[], clock=[], spreads=[])

print("\n1. noise-free outputs of held arms (third slot of the table rows; my program: one slot from rest on cells of 2.98 nm)")
tab = {(r["arm_type"], r["friction_ps"], r["W_over_W0"], round(r["lam"][0], 3)): r for r in rows if r["set"] == "table"}
for (k, f, W, c, l), q in sorted(own.items(), key=str):
    r = tab.get((k, f, W, l)) if c == cl[k, f] else None
    if r is None:
        if c == 0.0:
            continue
        z = [x["y"][s, J] for x in rows if x["set"].startswith("HS") and x["kind"] == "tune" and x["noise_scale"] == 0 and x["clock"] == c and x["friction_ps"] == f for s in range(1, 17) if x["lam"][s] == l and x["lam"][s - 1] == l] if k == "A85S" and W == 1.0 and l in (0.0, 1.0) else []
        if not z:
            continue
        y, u, h = complex(np.mean(z)), None, None
    else:
        y, u, h = complex(r["y"][2, J]), r["umax"], r["density_min"]
    m = complex(*q["y"])
    out["states"].append((k, f, W, c, l, abs(y), abs(m)))
    print("  %-4s %.2f ps W %.4f clock %.3f lambda %.1f: stored %.4f, %.2f deg; mine %.4f, %.2f deg; size %+.2f %%, phase %+.2f deg%s" % (k, f, W, c, l, abs(y), math.degrees(np.angle(y)), abs(m), math.degrees(np.angle(m)), 100 * (abs(m) / abs(y) - 1), math.degrees(np.angle(m / y)), "" if u is None else "; speed %.4f, %.4f; density %.4f, %.4f" % (u, q["umax"], h, q["density_min"])))
print("  what the width does (output of a width minus output of the standard arm, relative to the standard arm's size): stored against mine")
for k in ("A85", "A85S"):
    for f in (0.85, 0.40):
        for W in (1.2088, 0.7912):
            for l in (0.0, 0.5, 1.0):
                a, b = own.get((k, f, W, cl[k, f], l)), own.get((k, f, 1.0, cl[k, f], l))
                r, s = tab.get((k, f, W, l)), tab.get((k, f, 1.0, l))
                if k == "A85S":
                    z = [x["y"][q, J] for x in rows if x["set"] == "ref" and x["arm_type"] == "A85S" and x["friction_ps"] == f for q in range(2, 17) if x["lam"][q] == l and x["lam"][q - 1] == l and x["lam"][q - 2] == l]
                    s0 = complex(np.mean(z)) if z else None
                else:
                    s0 = complex(s["y"][2, J])
                if a and b and r and s0:
                    d, e = (complex(r["y"][2, J]) - s0) / abs(s0), (complex(*a["y"]) - complex(*b["y"])) / abs(complex(*b["y"]))
                    print("    %-4s %.2f ps W %.4f lambda %.1f: stored %+.4f %+.4fi, mine %+.4f %+.4fi" % (k, f, W, l, d.real, d.imag, e.real, e.imag))

print("\n2. noise at rest (no clock, scale 1), per quadrature: the driver's test rows TC4 (raw\\tc4_noise.npz, 34 rows x 35 reads per value; the five cases of one bit and friction time share their seeds) read again, against my program")
z = np.load(os.path.join(R.SECOND, "raw", "tc4_noise.npz"), allow_pickle=False); Z = z["Z"]; # tests4.py, line 23: cases 0 = W 1, 1 = W 0.7912, 2 = W 1.2088 with their own contacts; 3 = W 0.7912, 4 = W 1.2088 with the contact of the standard arm
g = lambda f, b, c, i: math.sqrt(np.mean(np.abs(Z[:, (z["friction"] == f) & (z["bit"] == b) & (z["case"] == c), i]) ** 2) / 2)
for f in (0.85, 0.40):
    for b in (0.0, 1.0):
        for i, rd in ((0, "wall read"), (1, "strip read")):
            s = [g(f, b, c, i) for c in range(5)]; t = []
            for c, W in ((0, 1.0), (2, 1.2088), (1, 0.7912)):
                o = own.get(("A85" if i == 0 else "A85S", f, W, 0.0, b)); t.append(o["per_quadrature_scale_1"] if o else float("nan"))
            out["rest"].append((f, b, rd, s, t))
            print("  %.2f ps bit %d %-10s rows %.6f, %.6f, %.6f (own contacts); over the standard arm %.4f, %.4f (sqrt(W0/W): 0.9095, 1.1242); with the standard contact %.4f, %.4f; mine %.6f, %.6f, %.6f; rows over mine %.3f, %.3f, %.3f; mine over my standard arm %.4f, %.4f" % (f, b, rd, s[0], s[2], s[1], s[2] / s[0], s[1] / s[0], s[4] / s[0], s[3] / s[0], *t, s[0] / t[0], s[2] / t[1], s[1] / t[2], t[1] / t[0], t[2] / t[0]))
print("  chance error of one value: %.1f %%" % (100 / math.sqrt(4 * 34 * 35)))

print("\n3. noise under the clock at scale 1, per quadrature: rows with whole bits and with levels between, against my program at the levels 0, 1/2, 1")
E = json.load(open(os.path.join(R.HERE, "prove_labels3.json")))
TW = R.Twins()
for r in rows:
    if r["noise_scale"] == 0 and r["set"] not in ("table", "zero") and r["kind"] != "analogue":
        TW.add(r)
res = collections.defaultdict(list)
for r in rows:
    if r["noise_scale"] and r["kind"] != "analogue" and not r["file"].startswith("c2_replay"):
        e = r["y"] - TW.of(r)
        for s in range(1, len(r["lam"])):
            res[r["arm_type"], r["friction_ps"], r["clock"], r["noise_scale"], int(r["lam"][s])].append(e[s, J])
rat = []
for (k, f, c, sc, b), v in sorted(res.items(), key=str):
    v = np.array(v); s = math.sqrt(np.mean(np.abs(v - v.mean()) ** 2) / 2); q = own.get((k, f, 1.0, c, float(b))); er = s / math.sqrt(4 * len(v))
    C = np.cov(np.stack([v.real, v.imag])); w = np.sqrt(np.linalg.eigvalsh(C))
    if q:
        m = q["per_quadrature_scale_1"] * sc; mw = np.sqrt(np.linalg.eigvalsh(np.array(q["cov_scale_1"]))) * sc; rat.append((s / m, er / m, (k, f, c, sc, b)))
        print("  %-4s %.2f ps clock %.3f x%d bit %d: rows %.6f +- %.6f (%d outputs), mine %.6f, ratio %.3f +- %.3f; smallest and largest direction %.6f, %.6f; mine %.6f, %.6f" % (k, f, c, sc, b, s, er, len(v), m, s / m, er / m, *w, *mw))
if rat:
    a = np.array([x[0] for x in rat]); e = np.array([x[1] for x in rat]); print("  rows over my program: %d values, mean %.4f, weighted mean %.4f, smallest %.3f (%s), largest %.3f (%s)" % (len(a), a.mean(), (a / e ** 2).sum() / (1 / e ** 2).sum(), a.min(), rat[int(a.argmin())][2], a.max(), rat[int(a.argmax())][2]))
    out["clock"] = [(x[0], x[1]) + x[2] for x in rat]

print("\n4. spread of every set along its axis, scale 1: rows against my program (sum of the variances of the arms, by the bits held)")
me = json.load(open(os.path.join(R.HERE, "recount3_second.json"), encoding="utf-8")); LS = np.load(os.path.join(R.HERE, "part_ladder_slots.npz"))
for s in me["sets"]:
    n = len(s["arms"]); k = s["arm"]; f = s["friction_ps"]; c = s["clock"]; q = [own.get((k, f, 1.0, c, float(b))) for b in (0, 1)]
    if not all(q):
        continue
    t = math.radians(s["theta_deg"]); u = np.array([math.cos(t), math.sin(t)]); var = [float(u @ np.array(x["cov_scale_1"]) @ u) for x in q]
    pred = lambda P: math.sqrt(sum(p * (j * var[1] + (n - j) * var[0]) for j, p in enumerate(P)) / sum(P))
    P = [o["slots"] for o in s["levels_noise_free"]]; line = ["tuning rows %.6f, mine %.6f (ratio %.3f +- %.3f)" % (s["spread"], pred(P), s["spread"] / pred(P), 1 / math.sqrt(2 * s["slots_tuning"]))]
    for x in s["tests"]:
        v = pred(x["levels_seen"]) * x["noise_scale"]; line.append("%s x%d%s %.3f +- %.3f" % (x["kind"], x["noise_scale"], "" if x["s_stage"] is None else " s%d" % x["s_stage"], x["spread"] / v, 1 / math.sqrt(2 * x["slots_read"]))); out["spreads"].append((s["name"], x["kind"], x["noise_scale"], x["s_stage"], x["spread"] / v))
    print("  %-7s F_min in the tuning rows %.2f, from my linear noise %.2f; %s; test rows over mine: %s" % (s["name"], s["F_min"], min(s["margins"]) / pred(P), line[0], ", ".join(line[1:])))

# the same with my noise averaged over an early, a middle and a late slot (1, 8, 16), because the clock starts every slot with another phase: one expected F per set, without chance errors
CB = {}
for k, fn in (("A85", "own3b.json"), ("A85S", "own3b_A85S.json")):
    p = os.path.join(R.HERE, fn)
    if os.path.exists(p):
        v = collections.defaultdict(list)
        for q in json.load(open(p, encoding="utf-8"))["rows"]:
            if q["slot"] in (1, 8, 16):
                v[k, q["friction_ps"], int(q["lam"])].append(np.array(q["cov_scale_1"]))
        CB.update({a: np.mean(b, 0) for a, b in v.items() if len(b) == 3})
if len(CB) == 8:
    print("\n4b. F of every set: tuning rows; all test rows x 1; twice that of all test rows x 2; from my linear noise (mean of the slots 1, 8, 16; half of the arms at bit 1)")
    out["F_table"] = []
    for s in me["sets"]:
        n = len(s["arms"]); t = math.radians(s["theta_deg"]); u = np.array([math.cos(t), math.sin(t)]); v = n * 0.5 * sum(float(u @ CB[s["arm"], s["friction_ps"], b] @ u) for b in (0, 1)); m = min(s["margins"])
        pool = [math.sqrt(sum(x["spread"] ** 2 * x["slots_read"] for x in s["tests"] if x["noise_scale"] == sc) / sum(x["slots_read"] for x in s["tests"] if x["noise_scale"] == sc)) for sc in (1, 2)]; N = [sum(x["slots_read"] for x in s["tests"] if x["noise_scale"] == sc) for sc in (1, 2)]
        row = (s["name"], m, s["F_min"], m / pool[0], 2 * m / pool[1], m / math.sqrt(v), N[0], N[1]); out["F_table"].append(row)
        print("  %-7s margin %.4f: %.2f; %.2f; %.2f; mine %.2f   (rows over mine, spread: %.3f +- %.3f, %.3f +- %.3f)" % (*row[:6], pool[0] / math.sqrt(v), 1 / math.sqrt(2 * N[0]), pool[1] / 2 / math.sqrt(v), 1 / math.sqrt(2 * N[1])))
    r_ = np.array([(a[5] / a[3], 1 / math.sqrt(2 * a[6])) for a in out["F_table"]] + [(a[5] / a[4], 1 / math.sqrt(2 * a[7])) for a in out["F_table"]]); print("  24 spreads over mine: mean %.4f, weighted mean %.4f +- %.4f, chi-square %.1f" % (r_[:, 0].mean(), (r_[:, 0] / r_[:, 1] ** 2).sum() / (1 / r_[:, 1] ** 2).sum(), 1 / math.sqrt((1 / r_[:, 1] ** 2).sum()), (((r_[:, 0] - 1) / r_[:, 1]) ** 2).sum()))
    out["F_summary"] = [float(r_[:, 0].min()), float(r_[:, 0].max()), float((r_[:, 0] / r_[:, 1] ** 2).sum() / (1 / r_[:, 1] ** 2).sum()), float(1 / math.sqrt((1 / r_[:, 1] ** 2).sum())), float((((r_[:, 0] - 1) / r_[:, 1]) ** 2).sum())]

print("\n5. independence and shape of the noise (rows with noise, scale 1 and 2, all sets with whole bits)")
G = collections.defaultdict(dict)
for r in rows:
    if r["noise_scale"] and r["kind"] != "analogue" and not r["file"].startswith("c2_replay"):
        G[r["set"], r["kind"], r["noise_scale"], r.get("s_stage"), r["clock"], r["group"]][r["arm_index"]] = (r["y"] - TW.of(r))[1:, J] / r["noise_scale"]
a, b, lag1, lag2 = [], [], [], []
for d in G.values():
    ks = sorted(d)
    for i in range(len(ks)):
        lag1.append(d[ks[i]][:-1]); lag2.append(d[ks[i]][1:])
        for j in range(i + 1, len(ks)):
            a.append(d[ks[i]]); b.append(d[ks[j]])
cor = lambda x, y: (np.mean((x - x.mean()) * np.conj(y - y.mean())) / np.sqrt(np.mean(np.abs(x - x.mean()) ** 2) * np.mean(np.abs(y - y.mean()) ** 2)))
x, y = np.concatenate(a), np.concatenate(b); c = cor(x, y); print("  two arms of a group: correlation %.4f %+.4fi, chance %.4f (%d pairs of outputs)" % (c.real, c.imag, 1 / math.sqrt(len(x)), len(x)))
x, y = np.concatenate(lag1), np.concatenate(lag2); c = cor(x, y); print("  one arm, a slot and the next: correlation %.4f %+.4fi, chance %.4f (%d pairs)" % (c.real, c.imag, 1 / math.sqrt(len(x)), len(x)))
al = np.concatenate([v for d in G.values() for v in d.values()]); al = np.concatenate([al.real - al.real.mean(), al.imag - al.imag.mean()]); print("  kurtosis of all deviations %.3f (3 for a normal distribution), largest deviation %.1f standard deviations of %d numbers" % (np.mean(al ** 4) / np.mean(al ** 2) ** 2, np.abs(al).max() / al.std(), al.size))
print("\n6. the ellipse of the noise by the number of the slot (standard arm A85, whole bits, scale 1 and 2 over their scale): size along the read axis over the mean of both directions")
bys = collections.defaultdict(list)
for r in rows:
    if r["noise_scale"] and r["kind"] != "analogue" and r["arm_type"] == "A85" and not r["file"].startswith("c2_replay"):
        e = (r["y"] - TW.of(r)) / r["noise_scale"]
        for s in range(1, len(r["lam"])):
            bys[r["friction_ps"], int(r["lam"][s]), s if s <= 24 else 99].append(e[s, J])
own_b = {}
p = os.path.join(R.HERE, "own3b.json")
if os.path.exists(p):
    for q in json.load(open(p, encoding="utf-8"))["rows"]:
        own_b[q["friction_ps"], int(q["lam"]), q["slot"]] = np.array(q["cov_scale_1"])
out["by_slot"] = []
for f, th in ((0.85, 326.0), (0.40, 318.5)):
    t = math.radians(th); u = np.array([math.cos(t), math.sin(t)]); w = np.array([-u[1], u[0]])
    for b in (0, 1):
        line = []
        for s in (1, 2, 4, 6, 8, 10, 12, 14, 16, 20, 24):
            v = np.array(bys[f, b, s]); v = v - v.mean(); a, c = np.mean((v.real * u[0] + v.imag * u[1]) ** 2), np.mean((v.real * w[0] + v.imag * w[1]) ** 2); g_ = math.sqrt(2 * a / (a + c)); m = own_b.get((f, b, s)); mm = math.sqrt(2 * (u @ m @ u) / np.trace(m)) if m is not None else None
            line.append("%d: %.3f +- %.3f%s" % (s, g_, 0.5 / math.sqrt(len(v)), "" if mm is None else " (mine %.3f)" % mm)); out["by_slot"].append((f, b, s, g_, 0.5 / math.sqrt(len(v)), mm))
        print("  %.2f ps bit %d, slot: %s" % (f, b, "; ".join(line)))
json.dump(out, open(os.path.join(R.HERE, "noise3.json"), "w"), indent=1, default=float); print(time.strftime("%Y-%m-%d %H:%M:%S"))
