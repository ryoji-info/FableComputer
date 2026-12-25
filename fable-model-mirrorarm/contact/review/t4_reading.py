# -*- coding: utf-8 -*-
"""Review, test 4: the reading of both drivers against my own reading, written from the words of Part VI's Appendix C (rules 1 to 9), not from recount.py.
Made-up phasors (no cell is run) go through the layouts of both drivers: 5 clocks, 8 tuning pairs, test pairs, with special cases:
  the clock with the largest F is too fast in its THERMAL rows only (its noise-free pair is slow enough);
  a set in which the last clock of the list is chosen; a set in which no clock is admissible; a set in which a row failed.
Numpy only."""
import io, json, os, shutil, sys, contextlib
import numpy as np
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review")
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import rows_first as R1, drive_rows as R2
V = R1.V
A = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]; B = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]


# ---------------------------------------------------------------- my own reading, rules 2 to 9
def axes(DZ, SZ):
    """DZ, SZ: difference and sum port, slots 1 ... 16"""
    pairs = list(zip(A[1:], B[1:]))
    one0 = [k for k, p in enumerate(pairs) if p == (1, 0)]; ne = [k for k, p in enumerate(pairs) if p[0] != p[1]]; eq = [k for k, p in enumerate(pairs) if p[0] == p[1]]
    th = np.angle(sum(DZ[k] for k in one0) / len(one0)); v = [(z * np.exp(-1j * th)).real for z in DZ]
    lo, hi = max(abs(v[k]) for k in eq), min(abs(v[k]) for k in ne); out = dict(S=(th, (lo + hi) / 2, (hi - lo) / 2))
    for name, up in (("C", [k for k, p in enumerate(pairs) if p == (1, 1)]), ("O", [k for k, p in enumerate(pairs) if p != (0, 0)])):
        dn = [k for k in range(16) if k not in up]; best = None
        for i in range(720):
            t = np.deg2rad(0.5 * i); w = [(z * np.exp(-1j * t)).real for z in SZ]; h, l = min(w[k] for k in up), max(w[k] for k in dn)
            if best is None or h - l > best[0]:
                best = (h - l, t, (h + l) / 2)
        out[name] = (best[1], best[2], best[0] / 2)
    return out


def decide(ax, DZ, SZ):
    pairs = list(zip(A[1:], B[1:])); truth = dict(S=[a != b for a, b in pairs], C=[a == b == 1 for a, b in pairs], O=[a + b > 0 for a, b in pairs]); r = {}
    for q in "SCO":
        th, c, m = ax[q]; v = np.array([(z * np.exp(-1j * th)).real for z in (DZ if q == "S" else SZ)])
        x = np.abs(v) if q == "S" else v; dec = x > c
        r[q] = (v, [k + 1 for k in range(16) if dec[k] != truth[q][k]], [abs(x[k] - c) / m for k in range(16) if dec[k] == truth[q][k]])
    return r


def judge(ax, nf, rows):
    """nf, rows: (ZA, ZB) at one read end, slots 0 ... 16"""
    p = lambda z: ((z[0] - z[1])[1:], (z[0] + z[1])[1:]); r0 = decide(ax, *p(nf)); all_ = [decide(ax, *p(z)) for z in rows]; o = {}
    for q in "SCO":
        d = np.concatenate([r[q][0] - r0[q][0] for r in all_]); sp = np.sqrt(np.mean(d ** 2))
        o[q] = dict(wrong=sum(len(r[q][1]) for r in all_), F=ax[q][2] / sp, lowest=min(x for r in all_ for x in r[q][2]))
    return o


def tuning(nf, tune):
    best = None
    for j in range(5):
        ax = axes((nf[0][j] - nf[1][j])[1:], (nf[0][j] + nf[1][j])[1:]); o = judge(ax, (nf[0][j], nf[1][j]), [(a[j], b[j]) for a, b in tune]); f = min(o["S"]["F"], o["C"]["F"])
        if best is None or f > best[0]:
            best = (f, j, ax, o)
    return best


# ---------------------------------------------------------------- made-up phasors
rng = np.random.default_rng(5)
CL = [0.14, 0.2, 0.26, 0.32, 0.4]
SETS = {57.2: dict(slow=[.15, .21, .27, .33, .41], extra=[.01, .01, .01, .07, .01], note="F grows with the clock; 0.32 is too fast only with noise, 0.40 always"),
        100.0: dict(slow=[.1, .15, .2, .24, .28], extra=[.02] * 5, note="last clock of the list"),
        150.0: dict(slow=[.40, .41, .42, .43, .44], extra=[.02] * 5, note="none admissible"),
        20.0: dict(slow=[.15, .21, .27, .30, .33], extra=[.02] * 5, note="a row of the clock 0.40 failed")}
data = {}
for R, s in SETS.items():
    for ic, c in enumerate(CL):
        rot = [0.8, 1.0, 0.9, 0.5, 0.3]; z0 = 2.0 * c * np.exp(1j * 0.3); z1 = 1.8 * c * np.exp(1j * (0.3 + 0.35))
        def arm(bits, size):
            z = np.array([[rot[j] * np.exp(0.4j * j) * (z1 if b else z0) * (1 + 0.004 * k) for k, b in enumerate(bits)] for j in range(5)])
            return z + size * (rng.normal(size=z.shape) + 1j * rng.normal(size=z.shape))
        sig = 0.035 * (1 + 0.2 * ic)
        nf = (arm(A, 0), arm(B, 0)); tn = [(arm(A, sig), arm(B, sig)) for _ in range(8)]; te = {m: [(arm(A, m * sig), arm(B, m * sig)) for _ in range(64)] for m in (1, 2)}
        un = s["slow"][ic]; ut = [(un + s["extra"][ic] * rng.uniform(0.2, 1), un + s["extra"][ic] * rng.uniform(0.2, 1)) for _ in range(8)]; ut[3] = (un + s["extra"][ic], ut[3][1])
        data[R, c] = dict(nf=nf, tn=tn, te=te, un=un, ut=ut, dead=(R == 20.0 and c == 0.4))

# ---- into the layout of the first driver
o1, o2 = os.path.join(REV, "t4_first"), os.path.join(REV, "t4_second")
for o in (o1, o2):
    shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
tab1 = dict(A_n={"%g" % R: 0.01 for R in SETS}, sets=[["N", R, "B"] for R in SETS], test_pairs={"1": 64, "2": 64}); json.dump(tab1, open(os.path.join(o1, "table.json"), "w")); T1 = R1.Table(os.path.join(o1, "table.json"))
get1 = lambda t: next(((R, c) for R in SETS for c in CL if t.startswith(R1.name("N", R, "B", c) + "_")), None)
def write1(rows, kind):
    Z, u, dead = [], [], []
    for r in rows:
        g = get1(r["tag"]); x = data[g]; p = r["tag"].split("_"); arm = "AB".index(p[4]); k = p[5]
        if k == "nf":
            Z.append(x["nf"][arm]); u.append(x["un"]); dead.append(False)
        elif k[0] == "t":
            Z.append(x["tn"][int(k[1:])][arm]); u.append(x["ut"][int(k[1:])][arm]); dead.append(x["dead"] and k == "t5" and arm == 1)
        else:
            Z.append(x["te"][int(k[1:])][int(p[6])][arm]); u.append(0.3); dead.append(False)
    Z = np.array(Z); json.dump(dict(job=dict(rows=rows), Zre=Z.real.tolist(), Zim=Z.imag.tolist(), umax=u, slow0=[0.6] * len(rows), slow1=[0.7] * len(rows), dead=dead), open(os.path.join(o1, kind + "_0.json"), "w"))
write1(R1.tuning_rows(T1), "tune")
with contextlib.redirect_stdout(io.StringIO()) as s1:
    ch1 = R1.choose(T1, o1); write1(R1.test_rows(T1, ch1), "test"); res1 = R1.count(T1, o1, ch1)
tun1 = {(x["contact"], x["clock"]): x for x in json.load(open(os.path.join(o1, "choice.json")))["tuning"]}

# ---- into the layout of the second driver
tab2 = dict(noise_size=dict(B={"%g" % R: 0.01 for R in SETS}), designs=dict(B=dict(N=[20, 57.2, 100, 150], D=[]), A={}), out=os.path.join("..", "review", "t4_second")); json.dump(tab2, open(os.path.join(o2, "table.json"), "w")); T2 = R2.table(os.path.join(o2, "table.json"))
def write2(rows, name):
    out = []
    for r in rows:
        x = data[float(r["contact"]), r["clock"]]; arm = "AB".index(r["arm"]); bad = False
        if r["kind"] == "nf":
            z, u = x["nf"][arm], x["un"]
        elif r["what"] == "tune":
            z, u, bad = x["tn"][r["pair"] - 1][arm], x["ut"][r["pair"] - 1][arm], x["dead"] and r["pair"] == 6 and arm == 1
        else:
            z, u = x["te"][r["mult"]][r["pair"] - 1][arm], 0.3
        out.append(dict(r, umax=u, umax_x0=u, bad=bad, Z=[[[z[j][k].real, z[j][k].imag] for j in range(5)] for k in range(17)]))
    json.dump(dict(rows=out), open(os.path.join(o2, name), "w"))
write2(R2.tuning_rows(T2), "tune_01.json"); D = R2.results(T2)
with contextlib.redirect_stdout(io.StringIO()) as s2:
    tc = R2.test_clocks(T2, D); write2(R2.test_rows(T2, tc), "test_01.json"); rec2 = R2.read(T2)
tun2 = {(float(x["contact"]), x["clock"]): x for x in rec2["tuning"]}; ch2 = {float(x["contact"]): x for x in rec2["choice"]}; te2 = {float(x["contact"]): x["rows"] for x in rec2["test"]}

# ---- compare
worst = 0.0; n = 0
def cmp(a, b, w):
    global worst, n
    d = abs(float(a) - float(b)); worst = max(worst, d); n += 1
    if d > 1e-9:
        print("   DIFFERENT", w, a, b)
for (R, c), x in data.items():
    f, j, ax, o = tuning(x["nf"], x["tn"]); sp = max(u for p in x["ut"] for u in p); ok = min(ax[q][2] for q in "SCO") > 0 and sp <= 0.386 and not x["dead"]; x["my"] = (f, j, ax, o, ok)
    for t in (tun1[R, c], tun2[R, c]):
        w = (R, c); cmp(t["j"], j, w); cmp(t["min_F"], f, w); cmp(t["admissible"], ok, w); cmp(t["umax_tune"], sp, w); cmp(t["n"], 128, w)
        for i, q in enumerate("SCO"):
            cmp(t["F"][i], o[q]["F"], w); cmp(t["wrong"][i], o[q]["wrong"], w); cmp(t["lowest"][i], o[q]["lowest"], w); cmp(t["axes"]["m_" + q], ax[q][2], w); cmp(t["axes"]["c_" + q], ax[q][1], w)
for R, s in SETS.items():
    ok = [c for c in CL if data[R, c]["my"][4]]; c = max(ok or CL, key=lambda x: data[R, x]["my"][0]); c1 = [x for x in ch1 if x["contact"] == R][0]; f, j, ax, o, _ = data[R, c]["my"]
    print("%5g ohm um (%s): min F per clock %s; admissible %s; I choose %.2f; first driver %.2f%s%s; second driver %.2f%s %s" % (R, s["note"], " ".join("%.2f" % data[R, x]["my"][0] for x in CL), ok, c, c1["clock"], ", end of the list" if c1["at_the_end_of_the_list"] else "", ", none admissible" if c1["none_admissible"] else "", ch2[R]["clock"], ", end of the list" if ch2[R]["end_of_list"] else "", ch2[R]["marked"]))
    cmp(c1["clock"], c, R); cmp(ch2[R]["clock"], c, R)
    for m in (1, 2):
        q = judge(ax, (data[R, c]["nf"][0][j], data[R, c]["nf"][1][j]), [(a[j], b[j]) for a, b in data[R, c]["te"][m]])
        for t in ([x for x in res1 if x["contact"] == R and x["noise_multiple"] == m][0], [x for x in te2[R] if x["noise"] == m][0]):
            cmp(t["n"], 1024, (R, m))
            for i, k in enumerate("SCO"):
                cmp(t["wrong"][i], q[k]["wrong"], (R, m, k)); cmp(t["F"][i], q[k]["F"], (R, m, k)); cmp(t["lowest"][i], q[k]["lowest"], (R, m, k))
        print("        test rows, %d x: wrong SUM/CARRY/OR %d/%d/%d of 1024, F %.2f/%.2f/%.2f, lowest right %.3f/%.3f/%.3f" % (m, *[q[k]["wrong"] for k in "SCO"], *[q[k]["F"] for k in "SCO"], *[q[k]["lowest"] for k in "SCO"]))
print("numbers compared %d, largest difference %.1e" % (n, worst))
for o in (o1, o2):
    shutil.rmtree(o, ignore_errors=True)
