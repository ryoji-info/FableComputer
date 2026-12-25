# -*- coding: utf-8 -*-
"""Reader of the recount of round 3, second code.  Written by the subagent "recount_second" (Claude Opus 5.6) on 24 December 2026 from the TEXT of PLAN3.md
(sections 1.1 to 1.4, 2, amendments A1 to A6) and of Part VI's Appendix C.  Nothing is imported or copied from the driver's folder.

A phasor is a complex number.  An arm row is an array [slot][read end]; read ends 38.864, 42.864, 46.864.  Slot 0 is never counted."""
import glob, hashlib, json, math, os

import numpy as np

M3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SECOND = os.path.join(M3, "second")
ROWS = os.path.join(SECOND, "rows")
ROWS2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "second", "rows")
HERE = os.path.dirname(os.path.abspath(__file__))
ENDS = (38.864, 42.864, 46.864)
MAIN = 1                                              # A1: 42.864 decides
ANGLES = np.arange(720) * 0.5                         # 1.1: steps of 0.5 degrees


# ---------------------------------------------------------------------------------------------------------------- files
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def cplx(x):
    a = np.array([[[np.nan if v is None else v for v in p] for p in s] for s in x], float)
    return a[..., 0] + 1j * a[..., 1]


def load(pattern, folder=ROWS):
    """rows of all files that fit the pattern, in file order; the files named choice are never opened"""
    out, files = [], {}
    for p in sorted(glob.glob(os.path.join(folder, pattern))):
        n = os.path.basename(p)
        assert "choice" not in n
        with open(p, encoding="utf-8") as f:
            x = json.load(f)
        assert tuple(x["read_ends"]) == ENDS
        files[n] = dict(sha256=sha(p), finished=x["finished"], rows=len(x["rows"]), slot=x["slot"], runs=x["runs"])
        for i, r in enumerate(x["rows"]):
            r = dict(r)
            for k in ("y", "y_right", "y_left", "y_wall"):
                if k in r:
                    r[k] = cplx(r[k])
            r.update(file=n, at=i, slot_len=x["slot"], loss=math.inf if r["lost_at"] is None else float(r["lost_at"]))
            out.append(r)
    return out, files


def group_rows(rows, arms):
    """rows of one batch -> list of groups in the order of their number, each a list of arm rows in the order of `arms`"""
    d = {}
    for r in rows:
        k = (r["group"], r["arm"])
        assert k not in d, ("twice", k)
        d[k] = r
    gs = sorted({g for g, _ in d})
    assert len(d) == len(gs) * len(arms), "arm rows missing or too many"
    return [[d[g, a] for a in arms] for g in gs]


def readable(group, j):
    """which slots of the group may be read at read end j (R1): the read ends before the loss of every arm"""
    n = len(group[0]["lam"])
    end = np.arange(n) * group[0]["slot_len"] + ENDS[j]
    return end < min(r["loss"] for r in group)


# ------------------------------------------------------------------------------------------------- the ladder read (1.1)
def along(z, deg):
    """Re( z exp(-i theta) )"""
    t = math.radians(deg)
    return z.real * math.cos(t) + z.imag * math.sin(t)


def ladder_sum(group, j):
    """Z[slot] of a group: sum of w_i y_i"""
    return sum(r["W_over_W0"] * r["y"][:, j] for r in group)


def rule_single_arms(y, bit, n):
    """A2.  y, bit: the counted slots of all arm rows of the noise-free tuning groups together.  n arms.
    -> theta, thresholds c_1..c_n, margins m_1..m_n, the four extremes, the bounds L_j, U_j"""
    best = None
    for deg in ANGLES:
        p = along(y, deg)
        a0, a1 = p[bit == 0], p[bit == 1]
        e = (a0.min(), a0.max(), a1.min(), a1.max())
        L = [q * e[2] + (n - q) * e[0] for q in range(n + 1)]
        U = [q * e[3] + (n - q) * e[1] for q in range(n + 1)]
        m = [(L[q] - U[q - 1]) / 2 for q in range(1, n + 1)]
        if best is None or min(m) > best[0]:
            best = (min(m), float(deg), [(U[q - 1] + L[q]) / 2 for q in range(1, n + 1)], m, e, L, U)
    _, deg, c, m, e, L, U = best
    return dict(theta=deg, c=[float(v) for v in c], m=[float(v) for v in m], ends=[float(v) for v in e], L=[float(v) for v in L], U=[float(v) for v in U])


def rule_levels(Z, level, n):
    """the rule of 1.1 with the levels that occur; None if a level does not occur"""
    if any(not (level == q).any() for q in range(n + 1)):
        return None
    best = None
    for deg in ANGLES:
        v = along(Z, deg)
        lo = [v[level == q].min() for q in range(n + 1)]
        hi = [v[level == q].max() for q in range(n + 1)]
        m = [(lo[q] - hi[q - 1]) / 2 for q in range(1, n + 1)]
        if best is None or min(m) > best[0]:
            best = (min(m), float(deg), [(lo[q] + hi[q - 1]) / 2 for q in range(1, n + 1)], m)
    return dict(theta=best[1], c=[float(v) for v in best[2]], m=[float(v) for v in best[3]])


def decode(v, c):
    """number of thresholds below v"""
    v = np.asarray(v, float)
    return sum((v > t).astype(int) for t in c)


def lowest_right(v, level, true, c, m):
    """R7: smallest distance of a right decision from its nearest threshold, in units of that threshold's margin"""
    c, m = np.array(c), np.array(m)
    ok = level == true
    if not ok.any():
        return None
    d = np.abs(np.asarray(v)[ok][:, None] - c[None])
    i = d.argmin(1)
    return float((d[np.arange(len(i)), i] / m[i]).min())


def rms(e):
    e = np.asarray(e, float)
    return math.sqrt(float(np.mean(e * e))) if e.size else None


# --------------------------------------------------------------------------------------- noise-free outputs by history (R5)
class Twins:
    """(arm type, width, friction, clock) -> (slot, bit now, bit before, bit before that) -> y at the three read ends"""

    def __init__(self):
        self.d, self.worst, self.n = {}, 0.0, 0

    @staticmethod
    def history(bits, k):
        return (int(bits[k]), int(bits[k - 1]) if k >= 1 else None, int(bits[k - 2]) if k >= 2 else None)

    @staticmethod
    def name(r):
        return (r["arm_type"], r["W_over_W0"], r["friction_ps"], r["clock"])

    def add(self, r):
        assert r["noise_scale"] == 0 and not r["lost"]
        b = r["lam"]
        assert all(v in (0.0, 1.0) for v in b)
        for k in range(len(b)):
            key = self.name(r) + (k,) + self.history(b, k)
            if key in self.d:
                self.worst = max(self.worst, float(np.abs(self.d[key] - r["y"][k]).max()))
                self.n += 1
            else:
                self.d[key] = r["y"][k].copy()

    def of(self, r):
        """noise-free y of this row's slots, nan where no noise-free row has that history"""
        out = np.full(r["y"].shape, np.nan + 0j)
        for k in range(len(r["lam"])):
            q = self.d.get(self.name(r) + (k,) + self.history(r["lam"], k))
            if q is not None:
                out[k] = q
        return out


# ------------------------------------------------------------------------------------------------------- analogue unit (2.4)
class Table:
    """my own table of one arm from the stored held rows (third slot, read end 42.864)"""

    def __init__(self, rows):
        rows = sorted(rows, key=lambda r: r["lam"][0])
        lam = [r["lam"][0] for r in rows]
        assert all(len(set(r["lam"])) == 1 and len(r["lam"]) == 3 and not r["lost"] and r["noise_scale"] == 0 for r in rows)
        assert np.allclose(lam, np.arange(41) * 0.025, atol=1e-12) and len(rows) == 41
        self.lam, y = np.array(lam), np.array([r["y"][2, MAIN] for r in rows])
        self.y, self.P0, self.P1 = y, complex(y[0]), complex(y[-1])
        d = self.P1 - self.P0
        self.theta, self.M, self.mid = math.degrees(math.atan2(d.imag, d.real)), abs(d) / 2, (self.P0 + self.P1) / 2
        self.u = along(y - self.mid, self.theta) / self.M
        self.W, self.friction, self.clock, self.arm_type = rows[0]["W_over_W0"], rows[0]["friction_ps"], rows[0]["clock"], rows[0]["arm_type"]
        assert all((r["W_over_W0"], r["friction_ps"], r["clock"], r["arm_type"]) == (self.W, self.friction, self.clock, self.arm_type) for r in rows)
        assert (np.diff(self.u) > 0).all(), "u is not monotone"

    def inverse_linear(self, x):
        return np.interp(np.asarray(x, float), self.u, self.lam)

    def inverse_smooth(self, x):
        from scipy.interpolate import PchipInterpolator
        return PchipInterpolator(self.u, self.lam)(np.clip(np.asarray(x, float), self.u[0], self.u[-1]))

    def read(self, y):
        """u of any read of this arm"""
        return along(y - self.mid, self.theta) / self.M


def analogue_case(tabs, w, v0_rows):
    """2.4, "Read of a set, and the gain of each input".  tabs: the tables of the arms A, B; v0_rows: their held rows at x = 0 (same variant)"""
    a = (math.sqrt(w), math.sqrt(1 - w))
    d = sum(t.W * (t.P1 - t.P0) for t in tabs)
    th = math.degrees(math.atan2(d.imag, d.real))
    G = [t.W * t.M * math.cos(math.radians(t.theta - th)) / q for t, q in zip(tabs, a)]
    vu = min(G)
    v0 = float(along(sum(r["W_over_W0"] * r["y"][2, MAIN] for r in v0_rows), th))
    return dict(theta=th, a=a, G=G, v_unit=vu, g=[vu / q for q in G], v0=v0, T=(a[0] + a[1]) / 3)


def normal_cdf(z):
    from scipy.special import ndtr
    return ndtr(z)


def fit_share(x, above, n):
    """R13: binomial maximum likelihood of share = Phi((x - x*)/s); starting point from the straight line through the slope"""
    from scipy.optimize import minimize
    x, k, n = np.array(x, float), np.array(above, float), np.array(n, float)

    def loss(p):
        q = np.clip(normal_cdf((x - p[0]) / math.exp(p[1])), 1e-300, 1 - 1e-16)
        return -float(np.sum(k * np.log(q) + (n - k) * np.log1p(-q)))
    s = k / n
    i = int(np.argmin(np.abs(s - 0.5)))
    best = min((minimize(loss, [x[i], math.log(s0)], method="Nelder-Mead", options=dict(xatol=1e-10, fatol=1e-12, maxiter=20000, maxfev=20000)) for s0 in (0.02, 0.05, 0.1)), key=lambda r: r.fun)
    return float(best.x[0]), float(math.exp(best.x[1]))


def fit_share_least_squares(x, above, n):
    """the same function, plain least squares on the shares (given beside)"""
    from scipy.optimize import least_squares
    x, s = np.array(x, float), np.array(above, float) / np.array(n, float)
    i = int(np.argmin(np.abs(s - 0.5)))
    best = min((least_squares(lambda p: normal_cdf((x - p[0]) / math.exp(p[1])) - s, [x[i], math.log(s0)], xtol=1e-14, ftol=1e-14, gtol=1e-14) for s0 in (0.02, 0.05, 0.1)), key=lambda r: r.cost)
    return float(best.x[0]), float(math.exp(best.x[1]))
