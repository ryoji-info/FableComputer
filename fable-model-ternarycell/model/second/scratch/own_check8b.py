# -*- coding: utf-8 -*-
"""A second count of the sets S-SG, B2-SG, B2-OO and A8 with plain loops, written from PLAN8.md 1.2, 1.3, 2.4, 2.5, 2.6 and the seed formula of ROWS8.md alone; imports no module of this folder.
Compares with sets8b.json.  -> scratch\\recheck8b.json, printed text (logs\\own_check8b.txt).
Checks every row file of these sets against the plan: names, trits, kinds of zero, inputs, clock factors (its own inverse of the table of clock sizes), seeds, level sets.
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import bisect, cmath, glob, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); ROWS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TOP, "rows"); RES = sys.argv[2] if len(sys.argv) > 2 else os.path.join(TOP, "sets8b.json")
CLOCK = {0.85: 0.260, 0.40: 0.375}
#        number in the seed, friction, input, set whose tuning rows give step and axis, tuning groups
SETS = {"S-SG-85": (6, 0.85, "sign", None, 2), "S-SG-40": (7, 0.40, "sign", None, 2), "B2-SG-85": (8, 0.85, "signed digit", "R-SG-85", 2), "B2-SG-40": (9, 0.40, "signed digit", "R-SG-40", 2), "B2-OO-85": (10, 0.85, "digit", "R-OO-85", 2), "B2-OO-40": (11, 0.40, "digit", "R-OO-40", 2),
        "A8-85": (12, 0.85, "x", "R-SG-85", 0), "A8-40": (13, 0.40, "x", "R-SG-40", 0)}
PART = {"tune0": (0, 0), "tune1": (0, 1), "test1": (1, 1), "test2": (2, 2), "twin1": (1, 0)}
TAB = json.load(open(os.path.join(TOP, "table_sizes.json"), encoding="utf-8"))["tables"]


# ---------------------------------------------------------------- monotone interpolation written out (Fritsch and Carlson's weighted harmonic mean of the slopes)
class Mono:
    def __init__(self, x, y):
        self.x, self.y = list(map(float, x)), list(map(float, y)); n = len(x); h = [self.x[i + 1] - self.x[i] for i in range(n - 1)]; m = [(self.y[i + 1] - self.y[i]) / h[i] for i in range(n - 1)]; d = [0.0] * n
        for i in range(1, n - 1):
            if m[i - 1] * m[i] > 0:
                a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; d[i] = (a + b) / (a / m[i - 1] + b / m[i])

        def end(h0, h1, m0, m1):
            e = ((2 * h0 + h1) * m0 - h0 * m1) / (h0 + h1)
            return 0.0 if e * m0 <= 0 else 3 * m0 if m0 * m1 <= 0 and abs(e) > 3 * abs(m0) else e
        d[0], d[-1] = end(h[0], h[1], m[0], m[1]), end(h[-1], h[-2], m[-1], m[-2]); self.d = d

    def __call__(self, v):
        x, y, d = self.x, self.y, self.d; i = min(max(bisect.bisect_right(x, v) - 1, 0), len(x) - 2); h = x[i + 1] - x[i]; t = (v - x[i]) / h
        return (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h * d[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h * d[i + 1]


def other_way(U, x):
    """the clock size with u(g) = x from the interpolation of u over g, by halving"""
    a, b = 0.0, 1.0
    for _ in range(60):
        c = 0.5 * (a + b); a, b = (c, b) if U(c) < x else (a, c)
    return 0.5 * (a + b)


INV = {f: Mono(TAB["%.2f" % f]["u"], TAB["%.2f" % f]["g"]) for f in CLOCK}; UU = {f: Mono(TAB["%.2f" % f]["g"], TAB["%.2f" % f]["u"]) for f in CLOCK}
size = lambda f, x: 1.0 if x >= TAB["%.2f" % f]["u"][-1] else INV[f](x)                          # G
gap = 0.0                                                                                        # how far apart the two ways to invert the table are, in steps
for f in CLOCK:
    for a in range(256):
        x = abs(2 * a - 255) / 255
        if x < TAB["%.2f" % f]["u"][-1]:
            gap = max(gap, abs(UU[f](size(f, x)) - x))


# ---------------------------------------------------------------- rows
faults = []; nrows = 0; largest_g = 0.0


def load(name, part):
    out = {}
    for p in sorted(glob.glob(os.path.join(ROWS, "%s_%s_g*.json" % (name, part)))):
        for r in json.load(open(p, encoding="utf-8"))["rows"]:
            k = (r["group"], r["cell"], r["kind"]); assert k not in out; out[k] = r
    G = sorted({k[0] for k in out}); assert len(out) == 32 * len(G) and G == list(range(1, len(G) + 1)), (name, part, G); return out


def rows_ok(name, part, D):
    global nrows, largest_g
    S, fr, inp, _, _ = SETS[name]; P, sc = PART[part]
    for g in sorted({k[0] for k in D}):
        base = 8000000000 + 100000000 * S + 10000000 * P + 1000 * g; q = np.random.default_rng([base, 8]); zeros = 0
        if name.startswith("S-SG"):
            t = q.integers(-1, 2, (16, 17)); t[:, 0] = t[:, 1]
        else:
            t = np.repeat(q.integers(-1, 2, 16)[:, None], 17, axis=1)
        if inp == "sign":
            b = q.integers(0, 2, (16, 17)); b[:, 0] = 1; val = [[2 * int(x) - 1 for x in r] for r in b]; fac = [[float(x) for x in r] for r in val]; drawn = [[int(x) for x in r] for r in b]
        elif inp == "x":
            a = q.integers(0, 256, (16, 17)); a[:, 0] = 255; val = [[(2 * int(x) - 255) / 255 for x in r] for r in a]; fac = [[math.copysign(size(fr, abs(x)), x) for x in r] for r in val]; drawn = [[int(x) for x in r] for r in a]
        else:
            i = q.integers(0, 4, (16, 17)); i[:, 0] = 3; T = TAB["%.2f" % fr]
            if inp == "digit":
                val = [[int(x) for x in r] for r in i]; fac = [[[0.0, T["g_1"], T["g_2"], 1.0][x] for x in r] for r in val]
            else:
                val = [[(-3, -1, 1, 3)[x] for x in r] for r in i]; fac = [[{-3: -1.0, -1: -T["g_1"], 1: T["g_1"], 3: 1.0}[x] for x in r] for r in val]
            drawn = val
        for c in range(1, 17):
            tr = [int(x) for x in t[c - 1]]; hi = None
            if not name.startswith("S-SG") and tr[0] == 0:                                   # resident: zero cells alternate in the order in which they occur
                hi = zeros % 2 == 0; zeros += 1
            for i_, k in enumerate("PN"):
                r = D[g, c, k]; nrows += 1; s = ""
                for n in range(17):
                    up = hi if hi is not None else (c + max(n, 1)) % 2 == 0                      # swapped: zero-high if cell number + slot number is even; slot 0 has the levels of slot 1
                    s += {1: "HL", -1: "LH"}[tr[n]][i_] if tr[n] else ("H" if up else "L")
                dg = max(abs(x - y) for x, y in zip(r["g"], fac[c - 1])); largest_g = max(largest_g, dg)
                ok = r["set"] == name and r["part"] == part and r["friction_ps"] == fr and r["clock"] == CLOCK[fr] and r["noise_scale"] == sc and r["seed"] == (base + 2 * (c - 1) + i_ if sc else None) and r["states"] == s and r["trit"] == tr and dg < 1e-12 and r["g"][0] == 1.0 and len(r["q"]) == 17 and max(abs(x - y) for x, y in zip(r["q"], val[c - 1])) < 1e-15 and r["eps"] == 0 and "inner" not in r and "outer" not in r and len(r["y"]) == 17 and r["drawn"] == drawn[c - 1]
                ok = ok and r["zero"] == ["" if tr[n] else "zero-high" if (hi if hi is not None else (c + max(n, 1)) % 2 == 0) else "zero-low" for n in range(17)]
                if not ok:
                    faults.append((name, part, g, c, k))


def Y(r, s):
    v = r["y"][s][1]; return None if v[0] is None else complex(v[0], v[1])


def reads(D, K, val=None):
    """[(sum of y, count, n) or None]; val: another output of a cell in place of the stored one, a function of (row P, slot)"""
    G = sorted({k[0] for k in D}); m = max(1, K // 16); cells = [[(g, c) for c in range(a, a + K)] for g in G for a in range(1, 17, K)] if K <= 16 else [[(g, c) for g in G[i:i + m] for c in range(1, 17)] for i in range(0, len(G) // m * m, m)]; out = []
    for x in cells:
        for s in range(1, 17):
            z, cc, n = 0j, 0, 0
            for g, c in x:
                p, q = D[g, c, "P"], D[g, c, "N"]; a, b = (Y(p, s), Y(q, s)) if val is None else (val(p, s), 0j)
                if a is None or b is None:
                    z = None; break
                z += a + b; cc += p["trit"][s] * p["q"][s]; n += p["trit"][s] != 0
            out.append(None if z is None else (z, cc, n))
    return out


def axis(D):
    acc = {}
    for (g, c, k), r in D.items():
        for s in range(1, 17):
            if abs(r["g"][s]) == 1:
                acc.setdefault(k + r["states"][s], []).append(Y(r, s) / r["g"][s])
    a = {k: sum(v) / len(v) for k, v in acc.items()}; S = (a["PH"] + a["NL"] - a["PL"] - a["NH"]) / 2; return cmath.phase(S), abs(S)


def tally(R, turn):
    bad = [0, 0]; low = [9.0, 9.0]; ev = []
    for x in R:
        if x is None:
            continue
        z, c, n = x; v = turn(z); ev.append(v - c); m = math.floor(v + 0.5); near = min(range(m - 3, m + 4), key=lambda j: abs(j - v) if (j - n) % 2 == 0 else 99.0); bad[0] += m != c; bad[1] += near != c
        if m == c:
            low[0] = min(low[0], (0.5 - abs(v - c)) / 0.5)
        if near == c:
            low[1] = min(low[1], 1.0 - abs(v - c))
    return dict(reads=len(ev), plain=bad[0], parity=bad[1], low=low, rms=math.sqrt(sum(x * x for x in ev) / len(ev)), mean=sum(ev) / len(ev), big=max(map(abs, ev)))


res = {s["name"]: s for s in json.load(open(RES, encoding="utf-8"))["sets"]}; whole = [0, 0]; worst = 0.0; lines = []
def same(a, b):
    whole[0] += 1; whole[1] += a != b
def near_(a, b):
    global worst
    worst = max(worst, abs(a - b))


for name, (S, fr, inp, of, nt) in SETS.items():
    if name not in res:
        print(name, "is not in", os.path.basename(RES)); continue
    w = res[name]; D = {p: load(name, p) for p in PART}
    for p, d in D.items():
        rows_ok(name, p, d)
    th, st = axis(D["tune0"] if of is None else load(of, "tune0")); near_(st, w["step"]); near_(math.degrees(th), w["theta_deg"]); unit = 3 if name.startswith("B2") else 1; turn = lambda z: unit * (z * cmath.exp(-1j * th)).real / st; par = inp in ("sign", "signed digit"); same(sum(len(d) for d in D.values()), w["arm_rows"] + w.get("arm_rows_of_noise_free_twins", 0)); same(sum(r["lost"] for d in D.values() for r in d.values()), w["rows_lost"])
    if inp == "x":
        for e in w["per_K"]:
            K = e["K"]; A = {p: [x for x in reads(D[p], K)] for p in ("twin1", "test1")}; q = {}; both = [i for i, (x, y) in enumerate(zip(A["twin1"], A["test1"])) if x and y]
            for p, k in (("twin1", "noise_free"), ("test1", "with_noise")):
                ev = [turn(x[0]) - x[1] for x in A[p] if x]; q[k] = math.sqrt(sum(x * x for x in ev) / len(ev)); near_(q[k], e["rms_e_" + k])
            ms = sum(x[1] ** 2 for x in A["twin1"]) / len(A["twin1"]); near_(10 * math.log10(ms / q["noise_free"] ** 2), e["ratio_dB_noise_free"]); near_(10 * math.log10(ms / q["with_noise"] ** 2), e["ratio_dB_with_noise"]); same(len(A["twin1"]), e["reads"]); lines.append("%s K %d: %d reads, e %.4f without, %.4f with noise, %.2f and %.2f dB" % (name, K, len(both), q["noise_free"], q["with_noise"], 10 * math.log10(ms / q["noise_free"] ** 2), 10 * math.log10(ms / q["with_noise"] ** 2)))
        continue
    for e in w["per_K"]:
        K = e["K"]
        if e.get("tuning_reads"):
            A, B = reads(D["tune0"], K), reads(D["tune1"], K); d = [turn(y[0]) - turn(x[0]) for x, y in zip(A, B) if x and y]; near_(math.sqrt(sum(x * x for x in d) / len(d)), e["spread"]); same(len(d), e["tuning_reads"]); nf = tally(A, turn); same(nf["reads"], e["noise_free"]["reads"]); same(nf["plain"], e["noise_free"]["wrong_plain"]); near_(nf["big"], e["noise_free"]["largest_abs_v_minus_c"])
            if par:
                same(nf["parity"], e["noise_free"]["wrong_parity"])
        elif e["noise_free"]:                                                               # K = 64 of the S-SG sets: the noise-free read comes from the twins of the test groups 1 to 4
            nf = tally(reads(D["twin1"], K), turn); same(nf["reads"], e["noise_free"]["reads"]); same(nf["plain"], e["noise_free"]["wrong_plain"]); same(nf["parity"], e["noise_free"]["wrong_parity"]); near_(nf["big"], e["noise_free"]["largest_abs_v_minus_c"])
        for t in e["tests"]:
            R = reads(D["test%d" % t["noise_scale"]], K); x = tally(R, turn); same(x["reads"], t["reads"]); same(x["plain"], t["wrong_plain"]); near_(x["rms"], t["rms_v_minus_c"]); near_(x["mean"], t["mean_v_minus_c"]); near_(x["big"], t["largest_abs_v_minus_c"]); near_(x["low"][0], t["lowest_right_plain"])
            if par:
                same(x["parity"], t["wrong_parity"]); near_(x["low"][1], t["lowest_right_parity"])
            lines.append("%s K %d scale %d: %d reads, wrong plain %d%s, rms %.4f" % (name, K, t["noise_scale"], x["reads"], x["plain"], ", parity %d" % x["parity"] if par else "", x["rms"]))
        if "without_table" in e:                                                             # the same inputs with g = |d|/3, from the table: a cell gives t sign(d) 3 u(|d|/3) thirds
            u3 = {k: 3 * UU[fr](k / 3) if k < 3 else 3 * TAB["%.2f" % fr]["u"][-1] for k in range(4)}; val = lambda p, s: p["trit"][s] * math.copysign(u3[abs(p["q"][s])], p["q"][s]) * st / 3 * cmath.exp(1j * th); x = tally(reads(D["test1"], K, val), turn); y = e["without_table"]; same(x["plain"], y["wrong_noise_free_plain"])
            if par:
                same(x["parity"], y["wrong_noise_free_parity"])
            lines.append("   without the table: largest error %.4f (result file %.4f), wrong plain %d%s of %d" % (x["big"], y["largest_error_thirds"], x["plain"], ", parity %d" % x["parity"] if par else "", x["reads"])); near_(x["big"], y["largest_error_thirds"])
t = "\n".join(lines) + "\nwhole numbers compared %d, different %d; largest difference of any other number %.1e; rows checked %d, faults %d %s\nclock factors: largest difference from my own inverse of the table %.1e; the two ways to invert the table (g over u, u over g) lie at most %.1e steps apart" % (*whole, worst, nrows, len(faults), faults[:5], largest_g, gap)
print(t); open(os.path.join(TOP, "logs", "own_check8b.txt"), "w", encoding="utf-8").write(t + "\n") if len(sys.argv) < 2 else None
if len(sys.argv) < 2:
    json.dump([dict(name="sets S-SG, B2, A8: own second count (plain loops, scratch\\own_check8b.py) against sets8b.json", passed=whole[1] == 0 and worst < 1e-9, detail="%d whole numbers compared, %d differ; largest difference of steps, angles, spreads, margins, ratios %.1e" % (whole[0], whole[1], worst)),
               dict(name="every stored row of the sets S-SG, B2, A8 against the plan and the seed formula (trits, zeros, inputs, clock factors, levels, seeds)", passed=not faults and nrows > 0, detail="%d arm rows, %d faults; clock factors against an own inverse of the table: largest difference %.1e" % (nrows, len(faults), largest_g))], open(os.path.join(HERE, "recheck8b.json"), "w"), indent=1)
