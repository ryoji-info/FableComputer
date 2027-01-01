# -*- coding: utf-8 -*-
"""A second count of set U (c) with plain loops, written from PLAN8.md 1.3 and 2.3 alone; imports no module of this folder.  Compares with u8.json.  -> scratch\\recheck_u8.json, printed text.
Checks every counted row against the plan (names, trits, zeros, inputs, clock factors, seeds, length errors, levels), and the trims: v of the trimmed zero cell worked out again from the stored rows."""
import cmath, glob, json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); ROWS = os.path.join(TOP, "rows"); RAW = os.path.join(TOP, "raw"); SETS = {"U-85": (4, 0.85, 0.260, "R-SG-85"), "U-40": (5, 0.40, 0.375, "R-SG-40")}; EPS = [-0.02, -0.01, 0.0, 0.01, 0.02]; P = [1 / 16, 4 / 16, 6 / 16, 4 / 16, 1 / 16]
J = json.load(open(os.path.join(TOP, "u8.json"), encoding="utf-8")); res = {q["name"]: q for q in J["counted"]}; cplx = lambda v: None if v[0] is None else complex(v[0], v[1]); faults = []; nrows = 0; diff = compared = 0; worst = 0.0; lines = []
table = {}
for f in glob.glob(os.path.join(RAW, "u_table_*.json")):
    for r in json.load(open(f, encoding="utf-8"))["rows"]:
        table[r["friction_ps"], r["eps"], r["kind"], r["states"][3], r["g"][3]] = cplx(r["y"][3][1]); assert len(set(r["states"])) == 1 and len(set(r["g"])) == 1 and r["noise_scale"] == 0 and "inner" not in r
for name, (S, fr, clk, of) in SETS.items():
    if name not in res:
        continue
    D = {}; dev = set()
    for f in sorted(glob.glob(os.path.join(ROWS, name + "_test1_*.json"))):
        d = json.load(open(f, encoding="utf-8")); dev.add(d["engine"]["engine"])
        for r in d["rows"]:
            k = (r["group"], r["cell"], r["kind"]); assert k not in D; D[k] = r
    G = sorted({k[0] for k in D}); assert len(D) == 32 * len(G)
    # step and axis of the R-SG set, from its noise-free tuning rows
    acc = {}
    for f in glob.glob(os.path.join(ROWS, of + "_tune0_g*.json")):
        for r in json.load(open(f, encoding="utf-8"))["rows"]:
            for s in range(1, 17):
                acc.setdefault(r["kind"] + r["states"][s], []).append(cplx(r["y"][s][1]) / r["g"][s])
    a = {k: sum(v) / len(v) for k, v in acc.items()}; Z = (a["PH"] + a["NL"] - a["PL"] - a["NH"]) / 2; th, st = cmath.phase(Z), abs(Z); turn = lambda z: (z * cmath.exp(-1j * th)).real / st; w = res[name]; worst = max(worst, abs(st - w["step"]), abs(math.degrees(th) - w["theta_deg"]))
    for g in G:
        base = 8000000000 + 100000000 * S + 10000000 + 1000 * g; q = np.random.default_rng([base, 8]); t = q.integers(-1, 2, 16); b = q.integers(0, 2, (16, 17)); b[:, 0] = 1; e = q.choice(5, size=(16, 2), p=P); zeros = 0
        for c in range(1, 17):
            hi = None
            if t[c - 1] == 0:
                hi = zeros % 2 == 0; zeros += 1
            for i, k in enumerate("PN"):
                r = D[g, c, k]; nrows += 1; s = {1: "HL", -1: "LH"}[int(t[c - 1])][i] if t[c - 1] else ("H" if hi else "L"); gg = [2 * int(x) - 1 for x in b[c - 1]]
                if not (r["set"] == name and r["part"] == "test1" and r["friction_ps"] == fr and r["clock"] == clk and r["noise_scale"] == 1 and r["seed"] == base + 2 * (c - 1) + i and r["states"] == s * 17 and r["trit"] == [int(t[c - 1])] * 17 and r["g"] == [float(x) for x in gg] and r["q"] == gg and r["eps"] == EPS[e[c - 1, i]] and "inner" not in r and len(r["y"]) == 17):
                    faults.append((name, g, c, k))
    Y = lambda g, c, k, s: cplx(D[g, c, k]["y"][s][1]); Y0 = lambda g, c, k, s: table[fr, D[g, c, k]["eps"], k, D[g, c, k]["states"][s], D[g, c, k]["g"][s]]
    for e in w["per_K"]:
        K = e["K"]; m = max(1, K // 16); cells = [[(g, c) for c in range(x, x + K)] for g in G for x in range(1, 17, K)] if K <= 16 else [[(g, c) for g in G[i:i + m] for c in range(1, 17)] for i in range(0, len(G) // m * m, m)]
        for get, t in ((Y, e["tests"][0]), (Y0, e["noise_free"])):
            n = 0; bad = [0, 0]; low = [9.0, 9.0]; ev = []
            for x in cells:
                for s in range(1, 17):
                    z = [get(g, c, k, s) for g, c in x for k in "PN"]
                    if any(v is None for v in z):
                        continue
                    v = turn(sum(z)); cc = sum(D[g, c, "P"]["trit"][s] * D[g, c, "P"]["q"][s] for g, c in x); nz = sum(D[g, c, "P"]["trit"][s] != 0 for g, c in x); n += 1; ev.append(v - cc); p = math.floor(v + 0.5); near = min(range(int(p) - 3, int(p) + 4), key=lambda j: (abs(j - v) if (j - nz) % 2 == 0 else 99.0)); bad[0] += p != cc; bad[1] += near != cc
                    if p == cc:
                        low[0] = min(low[0], (0.5 - abs(v - cc)) / 0.5)
                    if near == cc:
                        low[1] = min(low[1], 1.0 - abs(v - cc))
            x = (n, bad[0], bad[1]); y = (t["reads"], t["wrong_plain"], t["wrong_parity"]); compared += 3; diff += sum(p != q for p, q in zip(x, y)); worst = max(worst, abs(low[0] - t["lowest_right_plain"]), abs(low[1] - t["lowest_right_parity"]), abs(math.sqrt(sum(q * q for q in ev) / len(ev)) - t["rms_v_minus_c"]), abs(sum(ev) / len(ev) - t["mean_v_minus_c"]), abs(max(map(abs, ev)) - t["largest_abs_v_minus_c"])); lines.append("%s K %d %s: %d reads, wrong plain %d, parity %d" % (name, K, "with noise" if get is Y else "from the table", *x))
    # trims
    for q in J["trim"]:
        if q["friction_ps"] == fr and q["d"] is not None:
            s = "H" if q["zero"] == "zero-high" else "L"; r = [r for f in glob.glob(os.path.join(RAW, "u_trim3_*.json")) for r in json.load(open(f, encoding="utf-8"))["rows"] if (r["friction_ps"], r["eps"], r["states"][0], r["g"][0]) == (fr, q["eps_P"], s, 1.0)]; assert len(r) == 1; r = r[0]; assert abs(r["inner"][0] - ({"H": 1.0, "L": -0.2}[s] + q["d"])) < 1e-12 and abs(q["d"]) <= 0.25 and r["kind"] == "P"
            z = (cplx(r["y"][3][1]) + table[fr, 0.0, "N", s, 1.0]) * cmath.exp(-1j * th) / st; compared += 1; diff += abs(z.real) > 1e-3; worst = max(worst, abs(z.real - q["v_left"]), abs(z.imag - q["w_left"]))
    print(name, "made by", sorted(dev), "groups", len(G))
print("\n".join(lines)); print("differences in whole numbers:", diff, "of", compared, "; largest difference of any other number: %.1e" % worst, "; rows checked:", nrows, "faults:", len(faults), faults[:5])
json.dump([dict(name="set U: own second count (plain loops, scratch\\own_check_u8.py) against u8.json", passed=diff == 0 and worst < 1e-9, detail="%d whole numbers compared (counts of U-85 and U-40 with noise and from the table; trims), %d differ; largest difference of any other number %.1e" % (compared, diff, worst)), dict(name="every counted row of set U against the plan and the seed formula (trits, zeros, inputs, clock factors, length errors, levels, seeds)", passed=not faults and nrows > 0, detail="%d arm rows, %d faults" % (nrows, len(faults)))], open(os.path.join(HERE, "recheck_u8.json"), "w"), indent=1)
