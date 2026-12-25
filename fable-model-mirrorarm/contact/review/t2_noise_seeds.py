# -*- coding: utf-8 -*-
"""Review, test 2: noise size, band, tones and generators of both codes; seeds and sizes of all rows that the two frozen drivers build.
Processor only, no cell is run."""
import json, os, sys, math, glob
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review")
PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
V = json.load(open(os.path.join(CON, "common", "plan_values.json"), encoding="utf-8"))

# ---- 1. what "noise size" means
sys.path.insert(0, os.path.join(PACK, "gain", "code", "ha"))
import g3_row, g2_row, ha_engine as E
import contact_second as S, contact_fast as SF
print("1. noise size: rms of n(t) over the size, over 17 slots; smallest and largest tone in units of the carrier")
t = np.arange(0, 17 * 58.58, 0.02)
for seed in (7950000, 7950001, 7950500):
    ph = g2_row.tone_phases(seed)
    x = sum(np.sin(2 * np.pi * f * t + p) for f, p in zip(g3_row.NF, ph)) / 16.0
    print("   first code, seed %d: rms %.4f, tones %d, from %.4f to %.4f f0" % (seed, np.sqrt((x ** 2).mean()), len(g3_row.NF), g3_row.NF.min() / E.F0, g3_row.NF.max() / E.F0))
rows = [S.row(0, 0.14, 0.0, levels=[-0.2, 0.4], noise=1.0, seed=s, R=57.2) for s in (9950010, 9950011, 9950020)]
e = SF.FastEngine(rows, dev="cpu", m=1751)
A, W, P = e.nzA.numpy(), e.nzW.numpy(), e.nzP.numpy()
for i, r in enumerate(rows):
    x = sum(a * np.sin(w * t + p) for a, w, p in zip(A[i], W[i], P[i]))
    print("   second code, seed %d: rms %.4f, tones %d, amplitude per tone %.4f, from %.4f to %.4f f0" % (r["noise"]["seed"], np.sqrt((x ** 2).mean()), len(A[i]), A[i][0], W[i].min() / (2 * math.pi * S.F0), W[i].max() / (2 * math.pi * S.F0)))

# ---- 2. rows of the first driver
import rows_first as R1
tab = dict(A_n={k: V["added_2026_12_23"]["noise_sizes_rule_B"][k]["first"] for k in ("0", "20", "57.2", "100", "150", "200")}, test_pairs={"1": 64, "2": 64})
f = os.path.join(REV, "table_first.json"); json.dump(tab, open(f, "w"))
T1 = R1.Table(f); tune = R1.tuning_rows(T1)
print("\n2. first driver: sets", T1.sets)
choice = [dict(design=d, contact=R, rule=r, clock=T1.clocks(d, R)[0]) for d, R, r in T1.sets]
test = R1.test_rows(T1, choice)
want = lambda R, rule: 0.0038 if rule == "A" or R == 0 else tab["A_n"]["%g" % R]
bad = 0
for r in tune:
    d, R, rule = r["tag"].split("_")[:3]; w = 0.0 if r["tag"].endswith("nf") else want(float(R[1:]), rule)
    bad += abs(r["noiseA"] - w) > 1e-12 or r["R"] != float(R[1:])
for r in test:
    p = r["tag"].split("_"); m = int(p[5][1:]); bad += abs(r["noiseA"] - m * want(float(p[1][1:]), p[2])) > 1e-12 or r["R"] != float(p[1][1:])
s = [r["seed"] for r in tune + test if r["noiseA"] > 0 and r["R"] > 0]; s0 = [r["seed"] for r in tune + test if r["noiseA"] > 0 and r["R"] == 0]
print("   tuning rows %d, test rows %d; rows with a wrong noise size or contact: %d; seeds with a contact %d, different %d; without a contact %d, different %d; common to both %d" % (len(tune), len(test), bad, len(s), len(set(s)), len(s0), len(set(s0)), len(set(s) & set(s0))))
names = [r["tag"] for r in tune + test]; print("   names %d, different %d" % (len(names), len(set(names))))

# ---- 3. rows of the second driver
import drive_rows as R2
nb = V["added_2026_12_23"]["noise_sizes_rule_B"]
tab2 = dict(noise_size=dict(B={k: nb[k]["second"] for k in ("0", "20", "57.2", "100", "150")}, A={"57.2": 0.00384, "100": 0.00384}))
f2 = os.path.join(REV, "table_second.json"); json.dump(tab2, open(f2, "w"))
T2 = R2.table(f2); tu = R2.tuning_rows(T2)
clocks = {(k, r): T2["clocks"][k][R2.ck(r)][0] for k, r, a in R2.cases(T2) if a == "B"}
te = R2.test_rows(T2, clocks)
bad = 0
for r in tu + te:
    w = r["mult"] * (0.00384 if r["rule"] == "A" or r["contact"] == 0 else nb["%g" % r["contact"]]["second"]); bad += abs(r["noise"] - w) > 1e-12
s2 = [r["seed"] for r in tu + te if r["seed"] is not None]
print("\n3. second driver: sets", R2.cases(T2)); print("   tuning rows %d, test rows %d; rows with a wrong noise size %d; noisy rows %d, different seeds %d" % (len(tu), len(te), bad, len(s2), len(set(s2))))
nm = [R2.key(r)[:8] for r in tu + te]; print("   names %d, different %d" % (len(nm), len(set(nm))))

# ---- 4. seeds of the whole plan, by its formulas, with the added sets, against each other and against the package
ad = V["added_2026_12_23"]; CI = ad["contact_index"]; LI = ad["law_index_e"]
first, second = {}, {}
def put(d, s, what):
    d.setdefault(s, []).append(what)
for x in ad["sets_with_noise"]:
    if x["R"] == 0:
        continue
    d = "ND".index(x["design"]); a = "BA".index(x["rule"]); r = CI["%g" % x["R"]]; e_ = LI["%g" % x["law"]]; hc = V["designs"][x["design"]]["held_clocks"]
    nm = "%s R%g law%g %s" % (x["design"], x["R"], x["law"], x["rule"])
    for clk in x["clocks"]:
        c = hc.index(clk)
        for k_ in range(8):
            for off in (0, 500):
                put(first, 7000000 + 100000 * (2 * d + a) + 10000 * r + 1000 * c + 40000000 * e_ + off + k_, nm + " tune %g" % clk)
            for i in (0, 1):
                put(second, 9000000 + 100000 * (2 * d + a) + 10000 * r + 1000 * c + 40000000 * e_ + 10 * (k_ + 1) + i, nm + " tune %g" % clk)
    if x.get("tuning_rows_only"):
        continue
    for m, w in ((1, 0), (2, 0), (1, 1), (1, 2)):
        for k_ in range(64):
            for off in (0, 500):
                put(first, 8000000 + 100000 * d + 10000 * r + 1000 * m + 40000000 * e_ + 6000000 * w + off + k_, nm + " test m%d w%d" % (m, w))
            for i in (0, 1):
                put(second, 10000000 + 100000 * d + 10000 * r + 2000 * m + 40000000 * e_ + 6000000 * w + 10 * (k_ + 1) + i, nm + " test m%d w%d" % (m, w))
for n_, d_ in (("first", first), ("second", second)):
    tw = [v for v in d_.values() if len(v) > 1]
    print("\n4. %s code, all sets of the plan with a contact (steps 3, 4 and 4b): %d noisy rows, %d different seeds, used twice %d %s" % (n_, sum(len(v) for v in d_.values()), len(d_), len(tw), tw[:3]))
rest1 = {7900000 + 10000 * r + 1000 * l + k_ for r in range(9) for l in (0, 1) for k_ in range(8)}
rest2 = {9900000 + 10000 * r + 1000 * l + k_ for r in range(9) for l in (0, 1) for k_ in range(0, 100)}
print("   common with step 2: first %d, second %d; common to the two codes %d" % (len(rest1 & set(first)), len(rest2 & set(second)), len(set(first) & set(second))))
# seeds in the package's stored job files
used = set()
def walk(o):
    if isinstance(o, dict):
        for k_, v in o.items():
            if k_ in ("seed", "seedbase") and isinstance(v, (int, float)):
                used.add(int(v)); used.add(int(v) + 1)
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
n = 0
for g in glob.glob(os.path.join(PACK, "**", "*.json"), recursive=True):
    try:
        walk(json.load(open(g, encoding="utf-8"))); n += 1
    except Exception as ex:
        print("   not read:", g, ex)
print("   seeds in %d json files of the package: %d; common with the plan's new seeds: first %d, second %d" % (n, len(used), len(used & set(first)), len(used & set(second))))
