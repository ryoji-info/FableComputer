# -*- coding: utf-8 -*-
"""A second count of the sets with plain loops, written from PLAN8.md 1.3 alone; imports no module of this folder.  Compares with result8_second.json.  -> scratch\\recheck8.json, printed text.
Also checks every row file against the plan: names, trits, zeros, inputs, clock factors, seeds, levels."""
import cmath, glob, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); ROWS = os.path.join(TOP, "rows"); SETS = {"R-SG-85": (0, 0.85, 0.260, "sign"), "R-SG-40": (1, 0.40, 0.375, "sign"), "R-OO-85": (2, 0.85, 0.260, "on"), "R-OO-40": (3, 0.40, 0.375, "on")}; PART = {"tune0": (0, 0), "tune1": (0, 1), "test1": (1, 1), "test2": (2, 2)}


def load(name, part):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROWS, "%s_%s_g*.json" % (name, part)))):
        for r in json.load(open(f, encoding="utf-8"))["rows"]:
            k = (r["group"], r["cell"], r["kind"]); assert k not in out; out[k] = r
    return out


faults = []; nrows = 0


def rows_ok(name, part, D):
    global nrows
    S, fr, clk, inp = SETS[name]; P, sc = PART[part]
    for g in sorted({k[0] for k in D}):
        base = 8000000000 + 100000000 * S + 10000000 * P + 1000 * g; q = np.random.default_rng([base, 8]); t = q.integers(-1, 2, 16); b = q.integers(0, 2, (16, 17)); b[:, 0] = 1; zeros = 0
        for c in range(1, 17):
            hi = None
            if t[c - 1] == 0:
                hi = zeros % 2 == 0; zeros += 1
            for i, k in enumerate("PN"):
                r = D[g, c, k]; nrows += 1; s = {1: "HL", -1: "LH"}[int(t[c - 1])][i] if t[c - 1] else ("H" if hi else "L"); gg = [2 * x - 1 if inp == "sign" else x for x in b[c - 1]]
                ok = r["set"] == name and r["part"] == part and r["friction_ps"] == fr and r["clock"] == clk and r["noise_scale"] == sc and r["seed"] == (base + 2 * (c - 1) + i if sc else None) and r["states"] == s * 17 and r["trit"] == [int(t[c - 1])] * 17 and list(r["g"]) == [float(x) for x in gg] and r["q"] == [int(x) for x in gg] and r["eps"] == 0 and "inner" not in r and "outer" not in r and len(r["y"]) == 17
                if not ok:
                    faults.append((name, part, g, c, k))


def Y(r, s):
    v = r["y"][s][1]; return None if v[0] is None else complex(v[0], v[1])


def reads(D, K):
    """[(sum of y, count, n, key)] of the counted reads; None where an arm row was lost before"""
    G = sorted({k[0] for k in D}); out = []
    if K <= 16:
        cells = [[(g, c) for c in range(a, a + K)] for g in G for a in range(1, 17, K)]
    else:
        m = K // 16; cells = [[(g, c) for g in G[i:i + m] for c in range(1, 17)] for i in range(0, len(G) // m * m, m)]
    for x in cells:
        for s in range(1, 17):
            z = 0j; cc = 0; n = 0; lost = False
            for g, c in x:
                p, q = D[g, c, "P"], D[g, c, "N"]; a, b = Y(p, s), Y(q, s)
                if a is None or b is None:
                    lost = True; break
                z += a + b; cc += p["trit"][s] * p["q"][s]; n += p["trit"][s] != 0
            out.append(None if lost else (z, cc, n))
    return out


def main():
    res = {s["name"]: s for s in json.load(open(os.path.join(TOP, "result8_second.json"), encoding="utf-8"))["sets"]}; diff = 0; worst = 0.0; lines = []; compared = 0
    for name in SETS:
        T0, T1 = load(name, "tune0"), load(name, "tune1")
        if len(T0) < 128 or len(T1) < 128 or name not in res:
            continue
        for p in PART:
            rows_ok(name, p, load(name, p))
        acc = {}
        for (g, c, k), r in T0.items():
            for s in range(1, 17):
                if abs(r["g"][s]) == 1:
                    acc.setdefault(k + r["states"][s], []).append(Y(r, s) / r["g"][s])
        a = {k: sum(v) / len(v) for k, v in acc.items()}; S = (a["PH"] + a["NL"] - a["PL"] - a["NH"]) / 2; th = cmath.phase(S); st = abs(S); turn = lambda z: (z * cmath.exp(-1j * th)).real / st; w = res[name]; worst = max(worst, abs(st - w["step"]), abs(math.degrees(th) - w["theta_deg"])); text = "%s: s %.6f theta %.4f" % (name, st, math.degrees(th)); par = SETS[name][3] == "sign"
        for e in w["per_K"]:
            K = e["K"]; A, B = reads(T0, K), reads(T1, K); d = [turn(y[0]) - turn(x[0]) for x, y in zip(A, B) if x and y]; sp = math.sqrt(sum(x * x for x in d) / len(d)); worst = max(worst, abs(sp - e["spread"])); diff += len(d) != e["tuning_reads"]; compared += 2; text += "; K %d F %.2f" % (K, 0.5 / sp)
            for t in e["tests"]:
                R = [x for x in reads(load(name, "test%d" % t["noise_scale"]), K) if x]; bad = [0, 0]; low = [9.0, 9.0]; ev = []
                for z, c, n in R:
                    v = turn(z); ev.append(v - c); m = math.floor(v + 0.5); near = min(range(int(m) - 3, int(m) + 4), key=lambda j: (abs(j - v) if (j - n) % 2 == 0 else 99.0)); bad[0] += m != c; bad[1] += near != c
                    if m == c:
                        low[0] = min(low[0], (0.5 - abs(v - c)) / 0.5)
                    if near == c:
                        low[1] = min(low[1], 1.0 - abs(v - c))
                x = (len(R), bad[0], bad[1] if par else 0); y = (t["reads"], t["wrong_plain"], t["wrong_parity"] if par else 0); compared += 3 if par else 2; diff += sum(p != q for p, q in zip(x, y)); worst = max(worst, abs(low[0] - t["lowest_right_plain"]), abs(low[1] - t["lowest_right_parity"]) if par else 0.0, abs(math.sqrt(sum(q * q for q in ev) / len(ev)) - t["rms_v_minus_c"]), abs(max(map(abs, ev)) - t["largest_abs_v_minus_c"]))
                if K in (16, 32, 64):
                    lines.append("%s K %d scale %d: %d reads, wrong plain %d%s" % (name, K, t["noise_scale"], x[0], x[1], ", parity %d" % x[2] if par else ""))
        print(text)
    print("\n".join(lines)); print("differences in whole numbers:", diff, "of", compared, "; largest difference of any other number: %.1e" % worst, "; rows checked:", nrows, "faults:", len(faults), faults[:5])
    json.dump([dict(name="own second count (plain loops, scratch\\own_check8.py) against the result file", passed=diff == 0 and worst < 1e-9, detail="%d whole numbers compared, %d differ; largest difference of steps, angles, spreads, margins %.1e" % (compared, diff, worst)), dict(name="every stored row of the sets against the plan and the seed formula (trits, zeros, inputs, clock factors, levels, seeds)", passed=not faults, detail="%d arm rows, %d faults" % (nrows, len(faults)))], open(os.path.join(HERE, "recheck8.json"), "w"), indent=1)


main()
