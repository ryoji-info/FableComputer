# -*- coding: utf-8 -*-
"""reader3.py - my reader for the rows of round 3 (recount of the first code).

Written on 24 December 2026 from these texts only:
  * PLAN3.md, sections 1.1 to 1.4, 2, and the amendments A1 to A6;
  * PLAN2.md, sections 1.5 and 1.6; Part VI, Appendix C (rules 2 to 7) for Part VI's read in set C0;
  * ROWS3.md, c2_ROWS3.md and round 2's ROWS.md for the layout of the files.
Nothing is imported or copied from the driver's programs. The functions for reading Part VI's half adder follow
Appendix C again; I had round 2's recount (reader2.py) as an example for the way to load files.

Words
  y[row][end][slot]   stored output of one arm row (complex); slot 0 is the warm-up, slots 1 ... n-1 are counted
  group               one row for every arm of the set, in the order of the arms
  Z = sum of w_i y_i  the read of a group; v = Re(Z exp(-i theta))
  level               number of arms at bit 1; decoded level = number of thresholds below v
"""
import hashlib
import json
import math

import numpy as np

ENDS = (38.864, 42.864, 46.864)
MAIN = 1                      # 42.864, amendment A1
SLOT = 58.58
TSET = 150.0
W0 = 0.686
ANGLES = [0.5 * k for k in range(720)]          # degrees, "steps of 0.5 degrees"


# ------------------------------------------------------------------------------------------------------------- files
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def cplx(re, im):
    """nested lists (None = not read) -> complex array with nan"""
    return np.array(re, dtype=float) + 1j * np.array(im, dtype=float)


class Rows:
    """All arm rows of a file."""

    def __init__(self, path, key="y", ends=ENDS):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        self.path, self.job, self.raw = path, d["job"], d
        self.desc = d["rows"] if "rows" in d else d["job"]["rows"]
        self.y = cplx(d[key + "_re"], d[key + "_im"])
        n, ne, ns = self.y.shape
        assert n == len(self.desc), path
        self.n, self.slots = n, ns
        self.umax = [d["umax"][k] for k in range(n)]
        self.hmin = [d["hmin"][k] for k in range(n)]
        self.lost = [bool(x) for x in d["lost"]]
        self.lost_at = d["lost_at"]
        all_ends = list(self.job["read_ends"])
        t = np.array([[TSET + SLOT * s + e for s in range(ns)] for e in all_ends])
        self.ok = np.isfinite(self.y.real) & np.isfinite(self.y.imag)
        for k in range(n):
            if self.lost[k]:
                self.ok[k] &= (t <= self.lost_at[k])
        self.groups_info = d.get("groups")

    def find(self, **want):
        return [k for k, r in enumerate(self.desc) if all(r.get(a) == b for a, b in want.items())]


def groups(rows, idx, n_arms):
    """Row numbers -> list of groups (tuples of row numbers in the order of the arms), sorted by the group number.
    Every group must have every arm exactly once."""
    g = {}
    for k in idx:
        r = rows.desc[k]
        slot = g.setdefault(r["group"], {})
        assert r["arm_number"] not in slot, ("arm twice in a group", r["tag"])
        slot[r["arm_number"]] = k
    out = []
    for name in sorted(g):
        assert sorted(g[name]) == list(range(n_arms)), ("group not complete", name, sorted(g[name]))
        out.append(tuple(g[name][a] for a in range(n_arms)))
    return out


def bits_of(rows, k):
    """the bit of every slot, from the level lambda that was set (it must be 0 or 1)"""
    lam = rows.desc[k]["levels"]
    b = [int(round(x)) for x in lam]
    assert all(abs(x - y) == 0 for x, y in zip(lam, b)), rows.desc[k]["tag"]
    if "bits_of_slot" in rows.desc[k]:
        assert rows.desc[k]["bits_of_slot"] == b, rows.desc[k]["tag"]
    return b


def ladder(rows, grp, end):
    """Z[group][slot] = sum of w_i y_i, and where every arm was read"""
    Z = np.zeros((len(grp), rows.slots), complex)
    ok = np.ones((len(grp), rows.slots), bool)
    for i, g in enumerate(grp):
        for k in g:
            Z[i] += rows.desc[k]["W_over_W0"] * rows.y[k, end]
            ok[i] &= rows.ok[k, end]
    return Z, ok


def level_of(rows, grp):
    return np.array([[sum(bits_of(rows, k)[s] for k in g) for s in range(rows.slots)] for g in grp])


# ------------------------------------------------------------------------------------ axis and thresholds without noise
def rule_single_arms(y, bit, n):
    """Amendment A2. y, bit: outputs and bits of the counted slots of all noise-free tuning arm rows; n arms."""
    y0, y1 = y[bit == 0], y[bit == 1]
    best = None
    for deg in ANGLES:
        e = np.exp(-1j * math.radians(deg))
        a0, a1 = (y0 * e).real, (y1 * e).real
        a0_min, a0_max, a1_min, a1_max = a0.min(), a0.max(), a1.min(), a1.max()
        L = [j * a1_min + (n - j) * a0_min for j in range(n + 1)]
        U = [j * a1_max + (n - j) * a0_max for j in range(n + 1)]
        m = [0.5 * (L[j] - U[j - 1]) for j in range(1, n + 1)]
        if best is None or min(m) > min(best["margins"]):
            best = dict(theta_deg=deg, thresholds=[0.5 * (U[j - 1] + L[j]) for j in range(1, n + 1)], margins=m,
                        single_arm=dict(a0_min=a0_min, a0_max=a0_max, a1_min=a1_min, a1_max=a1_max), L=L, U=U)
    return best


def rule_occurred(Z, level, n):
    """Section 1.1: the levels that occurred. None if a level is missing."""
    if any((level == j).sum() == 0 for j in range(n + 1)):
        return None
    best = None
    for deg in ANGLES:
        v = (Z * np.exp(-1j * math.radians(deg))).real
        lo = [v[level == j].min() for j in range(n + 1)]
        hi = [v[level == j].max() for j in range(n + 1)]
        m = [0.5 * (lo[j] - hi[j - 1]) for j in range(1, n + 1)]
        if best is None or min(m) > min(best["margins"]):
            best = dict(theta_deg=deg, thresholds=[0.5 * (lo[j] + hi[j - 1]) for j in range(1, n + 1)], margins=m)
    return best


def project(Z, deg):
    return (Z * np.exp(-1j * math.radians(deg))).real


def decode(v, thresholds):
    """number of thresholds below v"""
    out = np.zeros(np.shape(v), int)
    for c in thresholds:
        out += (np.asarray(v) > c)
    return out


# --------------------------------------------------------------------------------------------------- outputs of a level
OUTPUTS = {
    2: {"SUM": lambda l: l == 1, "CARRY": lambda l: l == 2, "OR": lambda l: l >= 1},
    3: {"MAJ": lambda l: l >= 2, "SUM": lambda l: (l == 1) | (l == 3), "CARRY": lambda l: l >= 2},
    7: {"bit0": lambda l: (l & 1) == 1, "bit1": lambda l: (l & 2) == 2, "bit2": lambda l: (l & 4) == 4},
}


def lowest_right(x, thresholds, margins, right):
    """smallest distance of a right decision from its nearest threshold, in units of that threshold's margin"""
    if not right.any():
        return None
    x = x[right]
    d = np.abs(x[:, None] - np.array(thresholds)[None, :])
    j = d.argmin(axis=1)
    return float((d[np.arange(len(x)), j] / np.array(margins)[j]).min())


def batch(v, vref, level, ok, cal, n, number=None):
    """Counts of one batch over the counted slots given (all arrays [group][slot], counted slots only).
    number: what the stage added to v before it decided (None: nothing)."""
    x = v if number is None else v + number
    dec = decode(np.where(ok, x, 0.0), cal["thresholds"])
    right = ok & (dec == level)
    res = dict(slots_planned=int(ok.size), slots_read=int(ok.sum()), slots_lost=int((~ok).sum()),
               wrong_level=int((ok & (dec != level)).sum()),
               wrong={o: int((ok & (f(dec) != f(level))).sum()) for o, f in OUTPUTS[n].items()},
               lowest_right=lowest_right(x, cal["thresholds"], cal["margins"], right))
    if vref is not None:
        dv = (v - vref)[ok]
        s = float(np.sqrt(np.mean(dv ** 2)))
        res["spread"] = s
        res["mean_shift"] = float(dv.mean())
        res["F"] = [float(m / s) for m in cal["margins"]] if s > 0 else None
        res["F_min"] = min(res["F"]) if s > 0 else None
    res["decoded"] = dec
    return res


def extremes(rows, idx):
    return dict(speed=max(float(rows.umax[k]) for k in idx), density=min(float(rows.hmin[k]) for k in idx),
                rows_lost=sum(rows.lost[k] for k in idx))


def freeze(rows, nf, no, n, end):
    """Tuning of a set at one read end: nf = groups without noise, no = the same groups with noise."""
    lev = level_of(rows, nf)[:, 1:]
    flat = [k for g in nf for k in g]
    y = np.concatenate([rows.y[k, end, 1:] for k in flat])
    b = np.concatenate([np.array(bits_of(rows, k)[1:]) for k in flat])
    cal = rule_single_arms(y, b, n)
    Z, ok = ladder(rows, nf, end)
    assert ok.all()
    v = project(Z, cal["theta_deg"])[:, 1:]
    occ = []
    inside = True
    for j in range(n + 1):
        w = v[lev == j]
        occ.append(dict(level=j, v_min=float(w.min()) if w.size else None, v_max=float(w.max()) if w.size else None, slots=int(w.size)))
        if w.size:
            inside &= bool(w.min() >= cal["L"][j] - 1e-12 and w.max() <= cal["U"][j] + 1e-12)
    cal["levels_noise_free"] = occ
    cal["inside"] = inside
    cal["rule_1_1"] = rule_occurred(Z[:, 1:], lev, n)
    quiet = batch(v, None, lev, ok[:, 1:], cal, n)
    cal["noise_free_wrong"] = dict(wrong_level=quiet["wrong_level"], wrong=quiet["wrong"], slots=quiet["slots_read"])
    if no is not None:
        lev2 = level_of(rows, no)[:, 1:]
        assert (lev2 == lev).all()
        for a, b2 in zip(nf, no):
            for k, q in zip(a, b2):
                assert rows.desc[k]["levels"] == rows.desc[q]["levels"]
        Zn, okn = ladder(rows, no, end)
        r = batch(project(Zn, cal["theta_deg"])[:, 1:], v, lev, okn[:, 1:], cal, n)
        r.pop("decoded")
        cal["tuning_with_noise"] = r
        cal["spread"], cal["F"], cal["F_min"] = r["spread"], r["F"], r["F_min"]
    return cal


# ------------------------------------------------------------------------------ Part VI's read (Appendix C, rules 2 to 7)
def part6_axes(za, zb, a, b):
    zd, zp = za - zb, za + zb
    a, b = np.asarray(a), np.asarray(b)
    th = float(np.angle(zd[(a == 1) & (b == 0)].mean()))
    s = np.abs((zd * np.exp(-1j * th)).real)
    lo, hi = s[a != b].min(), s[a == b].max()
    cal = {"SUM": (th, 0.5 * (lo + hi), 0.5 * (lo - hi))}
    for name, high in (("CARRY", (a & b) == 1), ("OR", (a | b) == 1)):
        best = None
        for deg in ANGLES:
            v = (zp * np.exp(-1j * math.radians(deg))).real
            gap = v[high].min() - v[~high].max()
            if best is None or gap > best[0]:
                best = (gap, math.radians(deg), 0.5 * (v[high].min() + v[~high].max()))
        cal[name] = (best[1], best[2], 0.5 * best[0])
    return cal


def part6_v(za, zb, cal):
    zd, zp = za - zb, za + zb
    return {"SUM": np.abs((zd * np.exp(-1j * cal["SUM"][0])).real), "CARRY": (zp * np.exp(-1j * cal["CARRY"][0])).real,
            "OR": (zp * np.exp(-1j * cal["OR"][0])).real}


def part6_signed(za, zb, cal):
    v = part6_v(za, zb, cal)
    v["SUM"] = ((za - zb) * np.exp(-1j * cal["SUM"][0])).real
    return v


def part6_count(za, zb, ok, za0, zb0, a, b, cal):
    a, b = np.asarray(a), np.asarray(b)
    truth = {"SUM": (a ^ b) == 1, "CARRY": (a & b) == 1, "OR": (a | b) == 1}
    v, vs, v0 = part6_v(za, zb, cal), part6_signed(za, zb, cal), part6_signed(za0, zb0, cal)
    out = dict(wrong={}, F={}, spread={}, lowest_right={}, margin={})
    for o in ("SUM", "CARRY", "OR"):
        th, c, m = cal[o]
        right = (v[o] > c) == truth[o]
        out["wrong"][o] = int((ok & ~right).sum())
        s = float(np.sqrt(np.mean((vs[o] - v0[o])[ok] ** 2)))
        out["spread"][o], out["F"][o], out["margin"][o] = s, float(m / s), float(m)
        out["lowest_right"][o] = float((np.abs(v[o] - c)[ok & right] / m).min())
    return out


# ------------------------------------------------------------------------------------------------------- analogue unit
def inverse(u, lam):
    """Lambda(x): monotone cubic interpolation (PCHIP, Fritsch and Butland's rule with the three-point end slopes)
    through (u_k, lambda_k). My own few lines; compared with scipy's in a test."""
    u, lam = np.asarray(u, float), np.asarray(lam, float)
    assert (np.diff(u) > 0).all(), "u is not monotone"
    h, d = np.diff(u), np.diff(lam) / np.diff(u)
    s = np.zeros(len(u))
    for k in range(1, len(u) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            s[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    def end(h0, h1, d0, d1):
        t = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if t * d0 <= 0:
            return 0.0
        if d0 * d1 < 0 and abs(t) > 3 * abs(d0):
            return 3 * d0
        return t

    s[0], s[-1] = end(h[0], h[1], d[0], d[1]), end(h[-1], h[-2], d[-1], d[-2])

    def f(x):
        x = np.asarray(x, float)
        k = np.clip(np.searchsorted(u, x, side="right") - 1, 0, len(u) - 2)
        t = (x - u[k]) / h[k]
        return ((1 + 2 * t) * (1 - t) ** 2 * lam[k] + t * (1 - t) ** 2 * h[k] * s[k] + t ** 2 * (3 - 2 * t) * lam[k + 1]
                + t ** 2 * (t - 1) * h[k] * s[k + 1])

    return f


def make_table(held, friction, W):
    """held rows of one arm -> P0, P1, theta, M, u, inverse (PLAN3, 2.4), read end 42.864"""
    rows = sorted((r for r in held if r["friction_ps"] == friction and r["W_over_W0"] == W), key=lambda r: r["lam"])
    lam = np.array([r["lam"] for r in rows])
    y = np.array([complex(*r["y"][MAIN]) for r in rows])
    assert len(lam) == 41 and np.allclose(lam, np.arange(41) * 0.025, atol=1e-12)
    P0, P1 = y[0], y[-1]
    th = float(np.angle(P1 - P0))
    M = float(abs(P1 - P0) / 2)
    u = ((y - 0.5 * (P0 + P1)) * np.exp(-1j * th)).real / M
    return dict(friction=friction, W=W, lam=lam, y=y, P0=P0, P1=P1, theta=th, M=M, u=u, inv=inverse(u, lam),
                clock=sorted({r["clock"] for r in rows}))


def unit(w, tA, tB):
    """theta of the set, G_A, G_B, v_unit, g_A, g_B (PLAN3, 2.4 'Read of a set')"""
    wA, wB = tA["W"], tB["W"]
    th = float(np.angle(wA * (tA["P1"] - tA["P0"]) + wB * (tB["P1"] - tB["P0"])))
    aA, aB = math.sqrt(w), math.sqrt(1 - w)
    GA = wA * tA["M"] * math.cos(tA["theta"] - th) / aA
    GB = wB * tB["M"] * math.cos(tB["theta"] - th) / aB
    vu = min(GA, GB)
    return dict(theta=th, G=[GA, GB], v_unit=vu, g=[vu / GA, vu / GB], a=[aA, aB], T=(aA + aB) / 3)
