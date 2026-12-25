# -*- coding: utf-8 -*-
"""Tests of reader3.py on made-up numbers: every rule once more in plain loops, straight from the words of the plan."""
import itertools, math, sys, time

import numpy as np

import reader3 as R

rng = np.random.default_rng(20261224)
bad, n_tests = [], 0


def check(name, ok, note=""):
    global n_tests
    n_tests += 1
    if not ok:
        bad.append((name, note))


def re(z, deg):
    return z.real * math.cos(math.pi * deg / 180) + z.imag * math.sin(math.pi * deg / 180)


# ---- 1. the single-arm rule (A2) against every combination of arms
for trial in range(40):
    n = int(rng.integers(1, 5)); N = int(rng.integers(5, 9)); bit = np.array([0, 1] + list(rng.integers(0, 2, N - 2)))
    P0, P1 = rng.normal(size=2) @ [1, 1j], rng.normal(size=2) @ [1, 1j]
    y = np.where(bit == 1, P1, P0) + 0.03 * (rng.normal(size=N) + 1j * rng.normal(size=N))
    q = R.rule_single_arms(y, bit, n)
    best = None
    for i in range(720):                                   # plain: worst smallest and largest sum over all ways to choose one slot per arm
        deg = i * 0.5
        lo, hi = [math.inf] * (n + 1), [-math.inf] * (n + 1)
        z = [re(v, deg) for v in y]
        m0, M0 = min(a for a, b in zip(z, bit) if b == 0), max(a for a, b in zip(z, bit) if b == 0)
        m1, M1 = min(a for a, b in zip(z, bit) if b == 1), max(a for a, b in zip(z, bit) if b == 1)
        for lev in range(n + 1):
            lo[lev] = min(sum(c) for c in [[m1] * lev + [m0] * (n - lev)]); hi[lev] = sum([M1] * lev + [M0] * (n - lev))
        g = min((lo[j] - hi[j - 1]) / 2 for j in range(1, n + 1))
        if best is None or g > best[0]:
            best = (g, deg, lo, hi)
    check("A2 angle", best[1] == q["theta"], (best[1], q["theta"]))
    check("A2 margins", np.allclose([(best[2][j] - best[3][j - 1]) / 2 for j in range(1, n + 1)], q["m"], atol=1e-13))
    check("A2 thresholds", np.allclose([(best[2][j] + best[3][j - 1]) / 2 for j in range(1, n + 1)], q["c"], atol=1e-13))
    if n <= 3:                                             # the bounds are reached by some combination, and none goes beyond
        z = np.array([re(v, q["theta"]) for v in y]); s = {}
        for c in itertools.product(range(N), repeat=n):
            s.setdefault(int(bit[list(c)].sum()), []).append(z[list(c)].sum())
        for lev in range(n + 1):
            check("A2 bounds", abs(min(s[lev]) - q["L"][lev]) < 1e-13 and abs(max(s[lev]) - q["U"][lev]) < 1e-13)

# ---- 2. the rule of 1.1
for trial in range(40):
    n = int(rng.integers(1, 5)); lev = np.concatenate([np.arange(n + 1), rng.integers(0, n + 1, 20)]); d = rng.normal(size=2) @ [1, 1j]
    Z = lev * d + 0.05 * (rng.normal(size=lev.size) + 1j * rng.normal(size=lev.size)); q = R.rule_levels(Z, lev, n); best = None
    for i in range(720):
        v = [re(z, i / 2) for z in Z]; g = [(min(a for a, l in zip(v, lev) if l == j) - max(a for a, l in zip(v, lev) if l == j - 1)) / 2 for j in range(1, n + 1)]
        if best is None or min(g) > best[0]:
            best = (min(g), i / 2, g, [(min(a for a, l in zip(v, lev) if l == j) + max(a for a, l in zip(v, lev) if l == j - 1)) / 2 for j in range(1, n + 1)])
    check("1.1 angle", best[1] == q["theta"]); check("1.1 margins", np.allclose(best[2], q["m"], atol=1e-13)); check("1.1 thresholds", np.allclose(best[3], q["c"], atol=1e-13))
    check("1.1 missing level", R.rule_levels(Z[lev > 0], lev[lev > 0], n) is None)

# ---- 3. decoding and lowest right
for trial in range(60):
    n = int(rng.integers(1, 8)); c = np.sort(rng.normal(size=n)); m = rng.random(n) + 0.05; v = rng.normal(size=50) * 1.5; true = np.array([sum(x > t for t in c) for x in v]); true[:7] = rng.integers(0, n + 1, 7)
    L = R.decode(v, c); plain = [sum(1 for t in c if t < x) for x in v]
    check("decode", list(L) == plain)
    low = None
    for x, l, t in zip(v, plain, true):
        if l == t:
            j = min(range(n), key=lambda j: abs(x - c[j])); q = abs(x - c[j]) / m[j]; low = q if low is None or q < low else low
    check("lowest right", abs(low - R.lowest_right(v, L, true, c, m)) < 1e-14)
check("lowest right, none", R.lowest_right([1.0], np.array([1]), np.array([0]), [0.0], [1.0]) is None)

# ---- 4. twins: an output that depends on slot and three bits is found again
f = lambda k, b: (0.3 + 0.1j) * k + sum(c * x for c, x in zip((1, 0.1j, 0.01), b))
def row(bits, noisy):
    y = np.array([[f(k, (bits[k], bits[k - 1] if k else 0, bits[k - 2] if k > 1 else 0))] * 3 for k in range(len(bits))]); return dict(arm_type="A85", W_over_W0=1.0, friction_ps=0.85, clock=0.185, noise_scale=noisy, lost=False, lam=[float(b) for b in bits], y=y + noisy * 0.0)
T = R.Twins(); D = [0, 0, 0, 1, 0, 1, 1, 1]
for s in range(8):
    T.add(row([D[(k + s) % 8] for k in range(17)], 0))
check("twins agree among themselves", T.worst < 1e-14 and T.n == 8 + 6 + 4 - 4 or T.worst < 1e-14, (T.worst, T.n))
for trial in range(10):
    b = list(rng.integers(0, 2, 17)); r = row(b, 1); check("twins", np.abs(T.of(r) - r["y"]).max() < 1e-14)
check("twins, unknown slot", np.isnan(T.of(row([0] * 20, 1))[18]).all())

# ---- 5. tables, gains, thresholds: arms whose answer is u = x + 0.2 (1 - x^2) on a line, and two arms with different axes
def arm(P0, P1, W, bend):
    lam = np.arange(41) * 0.025; x = 2 * lam - 1; u = x + bend * (1 - x * x); mid, h = (P0 + P1) / 2, (P1 - P0) / 2; perp = 1j * h * 0.3 * (1 - x * x)
    return [dict(lam=[float(l)] * 3, y=np.array([[mid + h * v + p] * 3] * 3), W_over_W0=W, friction_ps=0.85, clock=0.185, arm_type="A85", lost=False, noise_scale=0) for l, v, p in zip(lam, u, perp)], lambda l: (lambda x: mid + h * (x + bend * (1 - x * x)) + 1j * h * 0.3 * (1 - x * x))(2 * l - 1)
for trial in range(10):
    w = float(rng.uniform(0.3, 0.8)); rA, fA = arm(-0.5 + 0.1j, 0.3 + 0.4j, 1.2, 0.2); rB, fB = arm(-0.4 + 0.0j, 0.35 + 0.35j, 0.8, 0.15); rng.shuffle(rA); tA, tB = R.Table(rA), R.Table(rB)
    check("table M", abs(tA.M - abs(0.8 + 0.3j) / 2) < 1e-14); check("table u", np.allclose(tA.u, (2 * tA.lam - 1) + 0.2 * (1 - (2 * tA.lam - 1) ** 2), atol=1e-13)); check("table ends", abs(tA.u[0] + 1) < 1e-14 and abs(tA.u[-1] - 1) < 1e-14)
    exact = lambda x, b: (1 - math.sqrt(1 - 4 * b * (x - b))) / (2 * b)                 # inverse of x + b (1 - x^2)
    for x in rng.uniform(-1, 1, 5):
        l = (exact(x, 0.2) + 1) / 2; check("inverse", abs(tA.inverse_linear(x) - l) < 4e-4 and abs(tA.inverse_smooth(x) - l) < 2e-4, (x, l, tA.inverse_linear(x), tA.inverse_smooth(x)))
    lam0 = [float(t.inverse_smooth(0.0)) for t in (tA, tB)]; v0r = [dict(W_over_W0=1.2, y=np.array([[fA(lam0[0])] * 3] * 3)), dict(W_over_W0=0.8, y=np.array([[fB(lam0[1])] * 3] * 3))]; C = R.analogue_case([tA, tB], w, v0r); a = C["a"]
    th = math.degrees(math.atan2((1.2 * (0.8 + 0.3j) + 0.8 * (0.75 + 0.35j)).imag, (1.2 * (0.8 + 0.3j) + 0.8 * (0.75 + 0.35j)).real)); check("theta of the set", abs(th - C["theta"]) < 1e-12); check("gain at most 1", max(C["g"]) <= 1 + 1e-15 and min(C["g"]) > 0 and abs(max(C["g"]) - 1) < 1e-15)
    for x1, x2 in rng.uniform(-1, 1, (5, 2)):                                           # v - v0 = v_unit y for held levels, up to the part that lies across the axis
        v = re(1.2 * fA(float(tA.inverse_smooth(C["g"][0] * x1))) + 0.8 * fB(float(tB.inverse_smooth(C["g"][1] * x2))), C["theta"]) - C["v0"]; check("v - v0 = v_unit y", abs(v - C["v_unit"] * (a[0] * x1 + a[1] * x2)) < 0.02, v - C["v_unit"] * (a[0] * x1 + a[1] * x2))

# ---- 6. the fit of a share
x = np.round(np.arange(-10, 11) * 0.1, 10); n = np.full(21, 100000); p = R.normal_cdf((x - 0.123) / 0.11); k = np.round(p * n); a = R.fit_share(x, k, n); b = R.fit_share_least_squares(x, k, n); check("fit", max(abs(a[0] - 0.123), abs(a[1] - 0.11), abs(b[0] - 0.123), abs(b[1] - 0.11)) < 2e-4, (a, b))

# ---- 7. slots that may be read
g = [dict(lam=[0.0] * 17, slot_len=58.581193853837874, loss=math.inf), dict(lam=[0.0] * 17, slot_len=58.581193853837874, loss=5 * 58.581193853837874 + 42.0)]
check("readable", R.readable(g, 1).tolist() == [True] * 5 + [False] * 12 and R.readable(g, 0).tolist() == [True] * 6 + [False] * 11)

print(time.strftime("%Y-%m-%d %H:%M:%S"), "tests", n_tests, "failed", len(bad))
for b in bad[:20]:
    print("  FAILED", b)
sys.exit(1 if bad else 0)
