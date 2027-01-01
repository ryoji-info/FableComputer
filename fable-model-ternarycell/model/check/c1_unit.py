# lane check, part (1b): dot products of the model's shape through the unit, bit-exact, in every version.
# Written from PLAN8.md (Sections 1 and 6) and Part III (Sections 4.1, 5.1), before any program of lane arch was opened.
# Two levels:
#  (i)  arms: every read is the sum of the phasors of 2K arms (kinds P and N, levels H and L), projected on the read axis;
#  (ii) counts: the same reads as numbers in steps, fast enough for many dot products, with noise and fixed offsets.
# Run: PY_VENV -B -X utf8 c1_unit.py            (2 threads)
import os
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "2"
import json, math, time
from fractions import Fraction
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P0 = 1 / 3            # share of zero weights, assumed as in Part III (Section 4.4)

# ------------------------------------------------------------------ activations in blocks of 32
def q80(x):           # Part III: 32 int8 values and one FP16 scale
    b = x.reshape(*x.shape[:-1], -1, 32)
    d = (np.abs(b).max(-1) / 127).astype(np.float16).astype(np.float64)
    d[d == 0] = 1
    return np.clip(np.rint(b / d[..., None]), -127, 127).astype(np.int64), d

def odd(x):           # sums of plus and minus powers of two: q' = 2a - 255, a = 0 ... 255
    b = x.reshape(*x.shape[:-1], -1, 32)
    d = np.abs(b).max(-1) / 255
    d[d == 0] = 1
    a = np.clip(np.rint((b / d[..., None] + 255) / 2), 0, 255).astype(np.int64)
    return 2 * a - 255, d

# ------------------------------------------------------------------ digits per slot: value of the input in units of one step, and the place
def digits(version, q):
    """list of (place, c-digit array, unit) ; the value q = sum place * digit"""
    if version["code"] == "onoff":            # two's complement of a value in -127 ... 127; bursts on or off
        u = q & 0xFF
        return [((-128 if m == 7 else 1 << m), (u >> m) & 1) for m in range(8)]
    if version["code"] == "sign":             # q' = 2a - 255; the sign of the burst is the bit
        a = (q + 255) >> 1
        return [(1 << m, 2 * ((a >> m) & 1) - 1) for m in range(8)]
    if version["code"] == "sizes4":           # digits -3, -1, +1, +3 of base 4
        a = (q + 255) >> 1
        return [(4 ** k, 2 * ((a >> (2 * k)) & 3) - 3) for k in range(4)]
    raise ValueError

VERS = {
    "D1": dict(code="onoff", K=1, parity=False, unit=1.0),
    "D1 sign+parity": dict(code="sign", K=1, parity=True, unit=1.0),
    "D2": dict(code="sign", K=2, parity=True, unit=1.0),
    "D4": dict(code="sign", K=4, parity=True, unit=1.0),
    "D8": dict(code="sign", K=8, parity=True, unit=1.0),
    "D16": dict(code="sign", K=16, parity=True, unit=1.0),
    "D16 plain": dict(code="sign", K=16, parity=False, unit=1.0),
    "D16 on/off": dict(code="onoff", K=16, parity=False, unit=1.0),
    "D32": dict(code="sign", K=32, parity=True, unit=1.0),
    "A2 K4": dict(code="sizes4", K=4, parity=True, unit=1 / 3),
    "A2": dict(code="sizes4", K=16, parity=True, unit=1 / 3),
}

def decode(v, n, parity):
    if parity:
        return n - 2 * np.floor((n - v) / 2 + 0.5)
    return np.floor(v + 0.5)

def round_half_up(x):
    return np.floor(x + 0.5)

# ------------------------------------------------------------------ (ii) block sums by counts
def block_sums(ver, t, q, sigma_cell=0.0, off=None, rng=None, count=False):
    """t: (R, B, 32) trits, q: (R, B, 32) whole numbers. Returns U (R, B) and the number of wrong reads.
    sigma_cell: noise of one cell in steps, new in every read. off: fixed error of every cell in steps at full burst, times the digit."""
    v_ = VERS[ver]
    K, unit = v_["K"], v_["unit"]
    R, B, _ = t.shape
    tk = t.reshape(R, B, 32 // K, K)
    n = (tk != 0).sum(-1)
    U = np.zeros((R, B))
    wrong = reads = 0
    ok_ = None if off is None else off.reshape(R, B, 32 // K, K)
    for place, dig in digits(v_, q):
        dk = dig.reshape(R, B, 32 // K, K)
        c = (tk * dk).sum(-1).astype(np.float64)            # the count in units of the digit
        v = c.copy()
        if ok_ is not None:
            v += (ok_ * dk).sum(-1)                         # offsets: steps * digit; in units of the digit's unit (digit/3 of a full burst = digit units)
        if sigma_cell > 0:
            v += rng.normal(0.0, sigma_cell * math.sqrt(K) / unit, v.shape)
        cd = decode(v, n, v_["parity"])
        wrong += int((cd != c).sum()); reads += c.size
        U += place * cd.sum(-1)
    return U, wrong, reads

# ------------------------------------------------------------------ (i) one read from the arms' phasors
def table_u():
    """clock sizes and reads along the axis: lane design's table as arch lists it (0.85 ps), only to have a curved response"""
    f = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
    c = f["numbers_taken_from_lane_design"]["clock_table"]
    return {k: (np.array(c[k]["g"]), np.array(c[k]["u"])) for k in c}

def arms_dot(ver, t, q, d, s, a_H, a_L, G=None, u_of_g=None):
    """One dot product through single arms. t (B, 32), q (B, 32), d (B), s (B // 4). Every read: complex sum over 2K arms.
    P arm at level X gives a_X * r(g); the N arm (clock halves exchanged) gives minus that. r(g) = u(|g|) sign(g)."""
    B = t.shape[0]
    S = a_H - a_L                                   # a_PH + a_NL = a_H - a_L ; the step and the axis
    axis, step = S / abs(S), abs(S)
    resp = (lambda g: g) if u_of_g is None else (lambda g: np.sign(g) * u_of_g(np.abs(g)))
    if ver == "A8":
        v_ = None
        slots = [(None, q / 255.0)]                 # x in -1 ... 1
        K = 16
    else:
        v_ = VERS[ver]; K = v_["K"]
        slots = [(p, dg * v_["unit"]) for p, dg in digits(v_, q)]
    tot = [Fraction(0)] * B if ver != "A8" else np.zeros(B)
    nreads = 0
    for place, val in slots:
        g = val if G is None else np.sign(val) * G(np.abs(val))   # the clock size that makes the response equal to val
        for r in range(32 // K):
            tr, gr = t[:, r * K:(r + 1) * K], g[:, r * K:(r + 1) * K]
            zero_index = np.cumsum(tr == 0, axis=1) - 1            # zero cells alternate: first zero-high, next zero-low
            P_high = np.where(tr == 1, True, np.where(tr == -1, False, zero_index % 2 == 0))
            N_high = np.where(tr == 1, False, np.where(tr == -1, True, zero_index % 2 == 0))
            y = resp(gr) * (np.where(P_high, a_H, a_L) - np.where(N_high, a_H, a_L))
            Z = y.sum(1)
            v = (Z * np.conj(axis)).real / step
            nreads += B
            if ver == "A8":
                tot += v * 255
            else:
                n = (tr != 0).sum(1)
                c = decode(v / v_["unit"], n, v_["parity"])
                for b in range(B):
                    tot[b] += int(place) * int(c[b])
    # group scales (FP16) and block scales are exact binary fractions: exact sum with Fraction
    if ver == "A8":
        y = sum(float(s[b // 4]) * float(d[b]) * tot[b] for b in range(B))
        return tot, y, nreads
    y = sum(Fraction(float(s[b // 4])) * Fraction(float(d[b])) * tot[b] for b in range(B))
    return tot, y, nreads

def draw_net(rng, R, N, dist="t4"):
    t = rng.choice(np.array([-1, 0, 1]), size=(R, N), p=[(1 - P0) / 2, P0, (1 - P0) / 2])
    x = rng.standard_t(4, (R, N)) if dist == "t4" else rng.normal(size=(R, N))
    s = (np.abs(rng.normal(size=(R, N // 128))) * 0.02 + 0.01).astype(np.float16).astype(np.float64)
    return t, x, s

if __name__ == "__main__":
    out = dict(made_by="lane check, c1_unit.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), numpy=np.__version__,
               label="design arithmetic (a second program)")
    rng = np.random.default_rng(80801)
    # arms: Part VII, Section 4.2 (0.85 ps, wall-read, first code): bit 0 0.618 at -147.0 deg, bit 1 0.683 at -90.6 deg
    a_L = 0.618 * np.exp(1j * np.radians(-147.0)); a_H = 0.683 * np.exp(1j * np.radians(-90.6))
    tab = table_u()["0.85"]
    u_of_g = lambda g: np.interp(g, tab[0], tab[1]); G = lambda u: np.interp(u, tab[1], tab[0])
    rows = []
    for N in (5120, 6144, 17408):                 # the input lengths of the model's matrices
        t, x, s = draw_net(rng, 1, N)
        B = N // 32
        for ver in list(VERS) + ["A8"]:
            onoff = ver != "A8" and VERS[ver]["code"] == "onoff"
            q, d = (q80 if onoff else odd)(x)
            U_ref = (t.reshape(B, 32) * q[0]).sum(1)
            y_ref = sum(Fraction(float(s[0, b // 4])) * Fraction(float(d[0, b])) * int(U_ref[b]) for b in range(B))
            curved = ver == "A8" or VERS[ver]["code"] == "sizes4"
            U, y, nr = arms_dot(ver, t.reshape(B, 32), q[0], d[0], s[0], a_H, a_L, G if curved else None, u_of_g if curved else None)
            if ver == "A8":
                err = float(np.abs(U - U_ref).max()); ok = err < 1e-9
                rows.append(dict(version=ver, N=N, blocks=B, reads=nr, largest_error_of_a_block_sum=err, passed=bool(ok), relative_error_of_the_dot_product=abs(y - float(y_ref)) / abs(float(y_ref))))
            else:
                ok = all(int(a) == int(b) for a, b in zip(U, U_ref)) and y == y_ref
                rows.append(dict(version=ver, N=N, blocks=B, reads=nr, block_sums_equal=int(sum(int(a) == int(b) for a, b in zip(U, U_ref))), dot_product_equal_as_fraction=bool(y == y_ref), passed=bool(ok)))
            print(N, ver, rows[-1])
            assert nr == B * ((32 // 16) if ver == "A8" else (32 // VERS[ver]["K"]) * (4 if VERS[ver]["code"] == "sizes4" else 8))
    out["bit_exact_dot_products_from_arms"] = rows
    # a deliberate failure, to see that the test can fail: thresholds of the plain decoding half a step off
    t, x, s = draw_net(rng, 1, 5120); q, d = odd(x)
    U_ref = (t.reshape(160, 32) * q[0]).sum(1)
    keep = globals()["decode"]
    globals()["decode"] = lambda v, n, p: keep(v + 1.01, n, p)
    U, y, nr = arms_dot("D16", t.reshape(160, 32), q[0], d[0], s[0], a_H, a_L)
    globals()["decode"] = keep
    out["the_test_can_fail"] = dict(what="read shifted by 1.01 steps, D16 with parity", block_sums_equal=int(sum(int(a) == int(b) for a, b in zip(U, U_ref))), of=160)
    print(out["the_test_can_fail"])
    # many dot products by counts, no noise
    many = {}
    t, x, s = draw_net(rng, 256, 5120)
    for ver in VERS:
        q, d = (q80 if VERS[ver]["code"] == "onoff" else odd)(x)
        tb = t.reshape(256, 160, 32)
        U, w, r = block_sums(ver, tb, q)
        ref = (tb * q).sum(-1)
        many[ver] = dict(block_sums=int(U.size), equal=int((U == ref).sum()), reads=r, wrong=w)
    out["many_dot_products_without_noise"] = many
    print({k: (v["equal"], v["block_sums"]) for k, v in many.items()})
    # the yardstick of Part III: 8-bit blocks against unrounded values, 4,000 dot products of 5,120
    yard = {}
    for dist in ("gauss", "t4"):
        num = {"q80": [0.0, 0.0], "odd": [0.0, 0.0]}
        for part in range(8):
            t, x, s = draw_net(rng, 500, 5120, dist)
            sw = np.repeat(s, 128, axis=1)
            y0 = (t * sw * x).sum(1)
            for name, f in (("q80", q80), ("odd", odd)):
                q, d = f(x)
                y = (t.reshape(500, 160, 32) * q).sum(-1) * d * np.repeat(s, 4, axis=1)
                num[name][0] += float((y0 ** 2).sum()); num[name][1] += float(((y.sum(1) - y0) ** 2).sum())
        yard[dist] = {k: 10 * math.log10(a / b) for k, (a, b) in num.items()}
    out["yardstick_dB"] = yard
    print("yardstick", yard, "(Part III: 45.5 and 42.5 dB)")
    json.dump(out, open(os.path.join(HERE, "out", "c1_unit.json"), "w", encoding="utf-8"), indent=1)
