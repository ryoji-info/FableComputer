# Blind recount of the second code, Part VIII round 1: check of the stored arm rows against the plan (step 5 of the task).
# Written from PLAN8.md, plan8_values.json and ROWS8.md alone, before any reader or result of the driver was opened.
# Run: PY_VENV -B -X utf8 check_rows.py      writes checks8_rows.json
import json, math, os, time
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("MKL_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.stats import chi2
import rows_in as R
import recount8 as C

HERE = os.path.dirname(os.path.abspath(__file__))
CS = slice(1, 17)
S_NO = {"R-SG-85": 0, "R-SG-40": 1, "R-OO-85": 2, "R-OO-40": 3, "U-85": 4, "U-40": 5, "S-SG-85": 6, "S-SG-40": 7, "B2-SG-85": 8, "B2-SG-40": 9,
        "B2-OO-85": 10, "B2-OO-40": 11, "A8-85": 12, "A8-40": 13}
P_NO = {"tune0": 0, "tune1": 0, "test1": 1, "test2": 2, "twin1": 1}
SCALE = {"tune0": 0, "tune1": 1, "test1": 1, "test2": 2, "twin1": 0}
PLAN_GROUPS = {"R-": {"tune0": 4, "tune1": 4, "test1": 64, "test2": 32}, "U-": {"test1": 32}, "S-": {"tune0": 2, "tune1": 2, "test1": 32, "test2": 16, "twin1": 4},
               "B2-SG": {"tune0": 2, "tune1": 2, "test1": 32}, "B2-OO": {"tune0": 2, "tune1": 2, "test1": 16}, "A8": {"test1": 16, "twin1": 16}}
CLOCK = {0.85: 0.26, 0.40: 0.375}
tab = json.load(open(os.path.join(R.SEC, "table_sizes.json"), encoding="utf8"))["tables"]
D = R.load_all()
tests = []


def add(name, passed, detail):
    tests.append(dict(name=name, passed=bool(passed), detail=detail))
    print(("ok    " if passed else "FAILED"), name, "|", detail)


def kind_of_set(st):
    return [k for k in PLAN_GROUPS if st.startswith(k)][0]


# 1 names, numbers of groups
bad = []
for k in sorted({kk[0] for kk in D}):
    want = PLAN_GROUPS[kind_of_set(k)]
    have = {pt: D[(k, pt)].n for (s, pt) in D if s == k}
    if want != have:
        bad.append((k, want, have))
problems = [(k, p.problems) for k, p in D.items() if p.problems]
nrows = sum(p.n * 32 for p in D.values())
add("every name once, 32 rows and 17 slots per file, full number of groups of the plan", not bad and not problems,
    "%d files, %d arm rows; sets with another number of groups: %s; problems: %s" % (sum(p.n for p in D.values()), nrows, bad, problems))

# 2 friction, clock, noise scale, eps
b = 0
for (st, pt), p in D.items():
    f = 0.85 if st.endswith("85") else 0.40
    b += int((p.friction != f).sum() + (p.clock != CLOCK[f]).sum() + (p.scale != SCALE[pt]).sum())
    if not st.startswith("U-"):
        b += int((p.eps != 0).sum())
add("friction time, clock, noise scale and length error of every row are those of its set and part", b == 0, "%d wrong entries" % b)

# 3 levels against trits (1.2)
b = z = 0
for (st, pt), p in D.items():
    t = p.trit
    want_P = np.where(t == 1, "H", np.where(t == -1, "L", np.where(p.zero == "zero-high", "H", np.where(p.zero == "zero-low", "L", "?"))))
    want_N = np.where(t == 1, "L", np.where(t == -1, "H", np.where(p.zero == "zero-high", "H", np.where(p.zero == "zero-low", "L", "?"))))
    b += int((p.state[:, :, 0] != want_P[:, :, 0]).sum() + (p.state[:, :, 1] != want_N[:, :, 1]).sum())
    z += int(((t != 0) & (p.zero != "")).sum() + ((t == 0) & (p.zero == "")).sum())
    b += int((t[:, :, 0] != t[:, :, 1]).sum() + (p.q[:, :, 0] != p.q[:, :, 1]).sum() + (p.g[:, :, 0] != p.g[:, :, 1]).sum())
    b += int((~np.isin(t, (-1, 0, 1))).sum())
add("level set of every arm and slot follows from kind and trit; both arms of a cell have the same trit, input and clock factor", b == 0 and z == 0,
    "%d wrong entries, %d wrong zero words in %d arm slots" % (b, z, nrows * 17))

# 4 zero cells in turn (resident) or by cell number + slot number (swapped)
b = n0 = 0
start_low = 0
for (st, pt), p in D.items():
    if st.startswith("S-"):
        for gi in range(p.n):
            for c in range(16):
                for k in range(17):
                    if p.trit[gi, c, 0, k] == 0:
                        n0 += 1
                        kk = max(k, 1)               # slot 0 has the levels of slot 1
                        b += p.zero[gi, c, 0, k] != ("zero-high" if (c + 1 + kk) % 2 == 0 else "zero-low")
    else:
        for gi in range(p.n):
            j = 0
            for c in range(16):
                if p.trit[gi, c, 0, 1] == 0:
                    n0 += 1
                    b += bool((p.zero[gi, c] != ("zero-high" if j % 2 == 0 else "zero-low")).any())
                    j += 1
add("zero cells: in turn zero-high, zero-low in the order of the group (resident); by cell + slot number (swapped)", b == 0, "%d wrong of %d zero cells or cell slots" % (b, n0))

# 5 resident trits held; slot 0 has g = +1 and the levels of slot 1
b = c0 = 0
for (st, pt), p in D.items():
    if not st.startswith("S-"):
        b += int((p.trit != p.trit[..., :1]).sum() + (p.state != p.state[..., :1]).sum())
    c0 += int((p.g[..., 0] != 1.0).sum() + (p.state[..., 0] != p.state[..., 1]).sum())
add("resident weights never change; slot 0 has g = +1 and the levels of slot 1", b == 0 and c0 == 0, "%d changes, %d wrong slots 0" % (b, c0))

# 6 inputs and clock factors
b, g_err, detail = 0, 0.0, {}
for (st, pt), p in D.items():
    k = "0.85" if st.endswith("85") else "0.40"
    g1, g2 = tab[k]["g_1"], tab[k]["g_2"]
    d, g, q = p.drawn, p.g, p.q
    if st[:4] in ("R-SG", "S-SG") or st.startswith("U-"):
        b += int((~np.isin(d, (0, 1))).sum() + (q != 2 * d - 1).sum() + (g != 2 * d - 1).sum())
    elif st.startswith("R-OO"):
        b += int((~np.isin(d, (0, 1))).sum() + (q != d).sum() + (g != d).sum())
    elif st.startswith("B2-SG"):
        w = np.sign(d) * np.where(np.abs(d) == 1, g1, 1.0)
        b += int((~np.isin(d, (-3, -1, 1, 3))).sum() + (q != d).sum() + (np.abs(g - w) > 1e-15).sum())
    elif st.startswith("B2-OO"):
        w = np.select([d == 0, d == 1, d == 2, d == 3], [0.0, g1, g2, 1.0], np.nan)
        b += int((~np.isin(d, (0, 1, 2, 3))).sum() + (q != d).sum() + (~(np.abs(g - w) <= 1e-15)).sum())
    else:
        x = (2 * d - 255) / 255
        b += int(((d < 0) | (d > 255) | (d != np.round(d))).sum() + (np.abs(q - x) > 1e-15).sum())
        G = PchipInterpolator(tab[k]["u"], tab[k]["g"])
        umax = tab[k]["u"][-1]
        w = np.sign(x) * np.where(np.abs(x) >= umax, 1.0, G(np.minimum(np.abs(x), umax)))
        e = np.abs(g - w).max()
        g_err = max(g_err, float(e))
        b += int((np.abs(g - w) > 1e-12).sum())
        # the other way to invert a monotone table: PCHIP of u over g, inverted by halving
        U = PchipInterpolator(tab[k]["g"], tab[k]["u"])
        detail["largest |x - u(g)| with u over g, " + st] = float(np.abs(np.abs(x[..., 1:]) - U(np.abs(g[..., 1:]))).max())
add("inputs, their values q and the clock factors g follow the plan (R, U, S: 2b - 1 or b; B2: table sizes; A8: G from the table)", b == 0,
    "%d wrong entries; A8: largest difference from my own G %.1e; %s" % (b, g_err, detail))

# 7 draws again from the seeds as ROWS8.md section 5 says
b = 0
for (st, pt), p in D.items():
    for gi in range(p.n):
        s0 = 8_000_000_000 + 100_000_000 * S_NO[st] + 10_000_000 * P_NO[pt] + 1000 * (gi + 1)
        b += int(p.draw_seed[gi, 0] != s0) + int(p.draw_seed[gi, 1] != 8)
        g = np.random.default_rng([s0, 8])
        if st.startswith("S-"):
            t = g.integers(-1, 2, (16, 17)); t[:, 0] = t[:, 1]
        else:
            t = np.repeat(g.integers(-1, 2, 16)[:, None], 17, 1)
        if st[:2] in ("R-", "U-", "S-"):
            d = g.integers(0, 2, (16, 17)); d[:, 0] = 1
        elif st.startswith("B2-SG"):
            d = np.array((-3, -1, 1, 3))[g.integers(0, 4, (16, 17))]; d[:, 0] = 3
        elif st.startswith("B2-OO"):
            d = g.integers(0, 4, (16, 17)); d[:, 0] = 3
        else:
            d = g.integers(0, 256, (16, 17)); d[:, 0] = 255
        if st.startswith("U-"):
            e = np.array((-0.02, -0.01, 0, 0.01, 0.02))[g.choice(5, size=(16, 2), p=np.array((1, 4, 6, 4, 1)) / 16)]
            b += int((np.abs(e - p.eps[gi]) > 1e-15).sum())
        b += int((t != p.trit[gi, :, 0]).sum() + (d != p.drawn[gi, :, 0]).sum())
add("trits, inputs and length errors drawn again from the stored seeds are the stored ones", b == 0, "%d differences" % b)

# 8 seeds of the noise
allseeds, b = [], 0
for (st, pt), p in D.items():
    if SCALE[pt] == 0:
        b += int((p.seed != -1).sum())
        continue
    for gi in range(p.n):
        s0 = 8_000_000_000 + 100_000_000 * S_NO[st] + 10_000_000 * P_NO[pt] + 1000 * (gi + 1)
        b += int((p.seed[gi] != s0 + 2 * np.arange(16)[:, None] + np.arange(2)[None, :]).sum())
    allseeds.append(p.seed.ravel())
allseeds = np.concatenate(allseeds)
add("noise seeds follow the formula; no seed occurs twice in all sets together; rows without noise have none", b == 0 and len(np.unique(allseeds)) == len(allseeds),
    "%d noisy arm rows, %d different seeds, %d wrong" % (len(allseeds), len(np.unique(allseeds)), b))

# 9 twins: same trits, inputs, clock factors, levels
b, tw = 0, []
for st in S_NO:
    for a, c in (("tune0", "tune1"), ("twin1", "test1")):
        if (st, a) in D:
            x, y = D[(st, a)], D[(st, c)]
            n = min(x.n, y.n)
            b += int((x.g[:n] != y.g[:n]).sum() + (x.trit[:n] != y.trit[:n]).sum() + (x.state[:n] != y.state[:n]).sum() + (x.q[:n] != y.q[:n]).sum())
            tw.append("%s %s/%s %d groups" % (st, a, c, n))
add("noise-free groups and the groups with noise of the same number have the same trits, inputs and levels", b == 0, "%d differences; %s" % (b, "; ".join(tw)))

# 10 different groups are different draws; no two noisy arm rows have the same output
sig, dup = {}, 0
for (st, pt), p in D.items():
    if pt in ("tune0", "twin1"):
        continue
    for gi in range(p.n):
        k = (p.trit[gi].tobytes(), p.drawn[gi].tobytes())
        dup += k in sig
        sig[k] = (st, pt, gi)
ysig, ydup = {}, 0
for (st, pt), p in D.items():
    if SCALE[pt] == 0:
        continue
    for gi in range(p.n):
        for c in range(16):
            for kd in range(2):
                k = np.nan_to_num(p.y[gi, c, kd]).tobytes()
                ydup += k in ysig
                ysig[k] = 1
add("no two groups have the same draws and no two noisy arm rows have the same output", dup == 0 and ydup == 0, "%d equal draws, %d equal outputs among %d noisy arm rows" % (dup, ydup, len(ysig)))

# 11 no arm row twice in one read (my own index sets)
b = 0
for n in (2, 4, 16, 32, 64):
    for K in (1, 2, 4, 8, 16, 32, 64):
        used = [tuple(x) for g, c in C.index_sets(n, K) for x in zip(g.tolist(), c.tolist())]
        b += len(used) != len(set(used))
        b += len(used) != (n * 16 // K) * K if K <= 16 else len(used) != (n // (K // 16)) * K
add("no arm row is used twice in one read or in two reads of the same K", b == 0, "%d sets of indices with a repeat" % b)

# 12 the parity rule: the true count has the parity of n
b = tot = 0
for (st, pt), p in D.items():
    if "SG" not in st and not st.startswith("U-"):
        continue
    for K in (1, 2, 4, 8, 16, 32, 64):
        for g, c in C.index_sets(p.n, K):
            cc = (p.trit[g, c, 0, 1:] * p.q[g, c, 0, 1:]).sum(0); nn = (p.trit[g, c, 0, 1:] != 0).sum(0)
            b += int(((cc - nn) % 2 != 0).sum()); tot += cc.size
add("parity: every true count of the sign sets (R-SG, U, S-SG, B2-SG) has the parity of n", b == 0, "%d of %d reads" % (b, tot))

# 13 the count from the physical state alone (level sets and clock factors) equals the count from trit and q
b = tot = 0
ends = {}
for (st, pt), p in D.items():
    sP, sN = p.state[:, :, 0], p.state[:, :, 1]
    t = np.where((sP == "H") & (sN == "L"), 1, np.where((sP == "L") & (sN == "H"), -1, 0))
    if st.startswith("B2") or st.startswith("A8"):
        k = "0.85" if st.endswith("85") else "0.40"
        U = PchipInterpolator(tab[k]["g"], tab[k]["u"])
        q = np.sign(p.g[:, :, 0]) * U(np.abs(p.g[:, :, 0])) * (3 if st.startswith("B2") else 1)
        q = np.round(q) if st.startswith("B2") else q
        tol = 0 if st.startswith("B2") else 2e-4
    else:
        q, tol = p.g[:, :, 0], 0
    qs = p.q[:, :, 0]
    if st.startswith("A8"):
        ue = tab[k]["u"][-1]                                  # the table ends below 1: inputs beyond it get g = 1
        ends[st] = (int((np.abs(qs[..., 1:]) > ue).sum()), sorted({int(x) for x in p.drawn[:, :, 0, 1:][np.abs(qs[..., 1:]) > ue]}), 1 - ue)
        qs = np.sign(qs) * np.minimum(np.abs(qs), ue)
    b += int((np.abs(t * q - p.trit[:, :, 0] * qs)[..., 1:] > tol).sum()); tot += t[..., 1:].size
add("trit x input from the levels and the clock factors alone equals trit x q as stored (A8: within 2e-4 steps, inputs beyond the end of the table at its end)", b == 0,
    "%d of %d cell slots differ; A8 inputs beyond the end of the table (number, values of a, missing part of a step): %s" % (b, tot, ends))

# 14 the draws look like the plan's distributions
def chisq(obs, prob):
    obs = np.asarray(obs, float); e = obs.sum() * np.asarray(prob)
    x = float(((obs - e) ** 2 / e).sum())
    return x, float(chi2.sf(x, len(obs) - 1))
tr, bits, dg, do, a8, ep = np.zeros(3), np.zeros(2), np.zeros(4), np.zeros(4), np.zeros(16), np.zeros(5)
for (st, pt), p in D.items():
    if pt in ("tune0", "twin1"):
        continue
    t = p.trit[:, :, 0, 1:] if st.startswith("S-") else p.trit[:, :, 0, 1:2]
    tr += [(t == x).sum() for x in (-1, 0, 1)]
    d = p.drawn[:, :, 0, 1:]
    if st[:2] in ("R-", "U-", "S-"):
        bits += [(d == x).sum() for x in (0, 1)]
    elif st.startswith("B2-SG"):
        dg += [(d == x).sum() for x in (-3, -1, 1, 3)]
    elif st.startswith("B2-OO"):
        do += [(d == x).sum() for x in (0, 1, 2, 3)]
    else:
        a8 += np.histogram(d, bins=np.arange(0, 257, 16))[0]
    if st.startswith("U-"):
        ep += [(np.abs(p.eps - x) < 1e-9).sum() for x in (-0.02, -0.01, 0, 0.01, 0.02)]
r = {"trits": chisq(tr, [1 / 3] * 3), "bits": chisq(bits, [0.5] * 2), "B2-SG digits": chisq(dg, [0.25] * 4), "B2-OO digits": chisq(do, [0.25] * 4),
     "A8 a in 16 bins": chisq(a8, [1 / 16] * 16), "eps": chisq(ep, np.array([1, 4, 6, 4, 1]) / 16)}
add("the draws fit the plan's distributions (chi squared, probability above 0.001 each)", all(v[1] > 1e-3 for v in r.values()),
    "; ".join("%s %.2f (p %.3f)" % (k, *v) for k, v in r.items()) + "; trits %s; eps %s" % (tr.astype(int).tolist(), ep.astype(int).tolist()))

# 15 noise-free rows: N gives minus P, and resident held outputs agree with T0's held rows
mir = 0.0
for (st, pt), p in D.items():
    if SCALE[pt]:
        continue
    f = st.split("-")[-1]
    s = C.step_axis(D[("R-SG-" + f, "tune0")])["s"]
    for i in range(p.n):
        for c in range(16):
            m = p.state[i, c, 0] == p.state[i, c, 1]
            if m.all():
                mir = max(mir, float(np.abs(p.y[i, c, 0] + p.y[i, c, 1]).max() / s))
add("in noise-free rows of zero cells N gives minus P (all slots, three read ends)", mir < 1e-3, "largest |y_N + y_P| %.2e steps" % mir)

# 16 independence of the arms' noise: size of the sum over 16 cells against the cells one by one, by engine
ind, okall = {}, True
cor = {}
for (st, pt), p in D.items():
    if pt not in ("test1", "tune1", "test2") or st.startswith("U-"):
        continue
    d = C.SETS.get(st, dict(axis="R-SG-" + st.split("-")[-1], unit=1))
    ax = C.step_axis(D[(d["axis"], "tune0")]) if st[:2] in ("R-", "S-") or True else None
    z = (p.y[:, :, 0, CS, 1] + p.y[:, :, 1, CS, 1]) * ax["rot"]
    e = d["unit"] * z.real - (p.trit * p.q)[:, :, 0, CS]
    for lab in sorted(set(p.engine)):
        m = p.engine == lab
        x = e[m]
        ok = np.isfinite(x).all(axis=1)                       # (group, slot) with all 16 cells
        sm = (np.where(np.isfinite(x), x, 0).sum(1)[ok] ** 2)
        one = (np.where(np.isfinite(x), x, 0) ** 2).sum(1)[ok]
        q = cor.setdefault((lab, SCALE[pt]), [0.0, 0.0, 0])
        w = 1 / d["unit"] ** 2
        q[0] += float(sm.sum()) * w; q[1] += float(one.sum()) * w; q[2] += int(ok.sum())
for k, (a, b_, n) in cor.items():
    ratio = a / b_; err = math.sqrt(2 / n)
    ind["%s, scale %d" % k] = dict(ratio=ratio, chance_error=err, rows_of_16=n)
    okall &= abs(ratio - 1) < 4 * err
add("the noise of the arms is independent: mean square of the sum of 16 cells = sum of the 16 mean squares (within 4 chance errors)", okall,
    "; ".join("%s: %.3f +- %.3f (%d reads)" % (k, v["ratio"], v["chance_error"], v["rows_of_16"]) for k, v in ind.items()))

# 17 frozen before used: times of the files
def tm(s):
    return time.mktime(time.strptime(s, "%Y-%m-%d %H:%M:%S"))
lines, okt = [], True
tab_time = tm(json.load(open(os.path.join(R.SEC, "table_sizes.json"), encoding="utf8"))["written"])
for st in S_NO:
    ends = [(st, "tune0"), (st, "tune1")] if (st, "tune0") in D else []
    axis_set = "R-OO-" + st[-2:] if st.startswith("B2-OO") else ("R-SG-" + st[-2:] if not st[:2] in ("R-", "S-") else st)
    need = max(tm(h["finished"]) for x in ((axis_set, "tune0"), (axis_set, "tune1")) for h in D[x].head)
    own = max([tm(h["finished"]) for x in ends for h in D[x].head] or [0])
    begin = min(tm(h["finished"]) - sum(r["seconds"] for r in h["runs"][:1]) for pt in ("test1", "test2") if (st, pt) in D for h in D[(st, pt)].head)
    good = begin >= need - 1 and begin >= own - 1
    if st.startswith("B2") or st.startswith("A8"):
        good &= begin > tab_time
    okt &= good
    lines.append("%s axis rows done %s, own tuning done %s, first test batch started about %s" % (
        st, time.strftime("%H:%M:%S", time.localtime(need)), time.strftime("%H:%M:%S", time.localtime(own)) if own else "-", time.strftime("%H:%M:%S", time.localtime(begin))))
add("the tuning rows were finished before the first test rows of the set were started; the table of sizes before B2 and A8", okt, "; ".join(lines))

# 18 engines as ROWS8.md section 1 says, and whether every row names its engine, generator and seed (A1, item 5)
import re
want = {}
for line in open(os.path.join(R.SEC, "ROWS8.md"), encoding="utf8"):
    m = re.match(r"^\| ([A-Z0-9]+(?:-[A-Z]+)?-(?:85|40)) \| `(\w+)` \| (.*?) \| (.*?) \| (.*?) \|\s*$", line)
    if m:
        st, pt = m[1], m[2]
        for col, lab in ((m[3], "processor"), (m[4], "card f8"), (m[5], "card f4")):
            if col.strip() == "-":
                continue
            for a in re.finditer(r"(\d+)(?: to (\d+))?(?: \((\w+)\))?", col):
                l = lab if lab != "processor" else ("processor f8" if "double" in col else "processor f4")
                for g in range(int(a[1]), int(a[2] or a[1]) + 1):
                    want[(st, pt, g)] = l
have = {(st, pt, i + 1): str(e) for (st, pt), p in D.items() for i, e in enumerate(p.engine)}
add("engine of every file is the one of the table in ROWS8.md", want == have, "%d files compared, %d differ" % (len(have), sum(want.get(k) != v for k, v in have.items())))
un = {}
for (st, pt), p in D.items():
    for i, e in enumerate(p.row_engine):
        if not e:
            un[str(p.engine[i])] = un.get(str(p.engine[i]), 0) + 32
tot = {}
for (st, pt), p in D.items():
    for e in p.engine:
        tot[str(e)] = tot.get(str(e), 0) + 32
add("every stored ROW names its engine and generator (A1, item 5)", not un, "rows that do not (their file's head does): %s of %s" % (un, tot))
genbad = []
for (st, pt), p in D.items():
    for i, h in enumerate(p.head):
        if not all("noise" in r or SCALE[pt] == 0 for r in h["runs"]):
            genbad.append("%s %s group %d" % (st, pt, i + 1))
add("the head of every file with noise names the generator", not genbad, "files without: %s (ROWS8.md names it for them)" % genbad)

# 19 speed and density limits, lost rows
lost = []
for (st, pt), p in D.items():
    for gi, c, k in zip(*np.nonzero(p.lost)):
        lost.append((st, pt, int(gi) + 1, int(c) + 1, "PN"[k], str(p.engine[gi]), int(np.isnan(p.y[gi, c, k, 1:, 1].real).sum())))
nanrows = sum(int((np.isnan(p.y[..., 1].real).any(-1) & ~p.lost).sum()) for p in D.values())
add("no row is lost at noise scale 0 or 1; every row without a finite output is marked lost", all(x[1] == "test2" for x in lost) and nanrows == 0,
    "lost: %s; rows with a missing output that are not marked: %d" % (lost, nanrows))
lim = {}
for (st, pt), p in D.items():
    lim[st + " " + pt] = dict(speed=float(p.umax.max()), density=float(p.dmin.min()), rows_speed_above_036=int((p.umax > 0.36).sum()), rows_density_below_045=int((p.dmin < 0.45).sum()), rows=p.n * 32)

out = dict(code="second", made_by="recount", what="check of the stored arm rows against the plan", time=time.strftime("%Y-%m-%d %H:%M:%S"), tests=tests, independence=ind,
           limits_of_plan2_rule_1_6=lim, lost_rows=lost, arm_rows_by_engine=tot)
json.dump(C.clean(out), open(os.path.join(HERE, "checks8_rows.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
print(sum(t["passed"] for t in tests), "of", len(tests), "passed;", R.sha(os.path.join(HERE, "checks8_rows.json")))
