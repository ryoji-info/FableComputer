# -*- coding: utf-8 -*-
"""P1, third part (physics check of round 3, second subagent): Part II's 2-bit ladder (plan 3, 2.4, Q3) on hot arms.  Arithmetic on stored kinetic runs with the electrons' own heat (nine held levels per arm).
Question: does one table that is measured on the hot arm do the job, and what happens when the cooling time is another one than at the calibration?
Everything follows the plan's 2.4: u(lam) = Re((y - (P0 + P1)/2) exp(-i th_i))/M_i ; Lambda_i = inverse of u ; theta = arg sum w_i (P1_i - P0_i) ; G_i = w_i M_i cos(th_i - theta)/a_i ; v_unit = min G ; g_i = v_unit/G_i ; lam_i = Lambda_i(g_i x_i) ;
 v = Re(sum w_i y_i exp(-i theta)) - v0, v0 = v with both inputs at 0 ; thresholds -T v_unit, +T v_unit, T = (sqrt(w) + sqrt(1 - w))/3 ; ideal symbol from y = sqrt(w) x_A + sqrt(1 - w) x_B.
Between the nine levels y is interpolated with a cubic spline; test of this on the fluid's 41 levels below.
Cases (table = Lambda and gains g ; reader = theta, v0, v_unit):
 own        table and reader from the same hot arms (what the plan's procedure gives when it is done on the hot arm)
 fluid tab  levels from the fluid's table, reader set on the hot arms (two bits and x = 0)
 straight   lam = (x + 1)/2, reader set on the hot arms
 stale all  table and reader set at 2.5 ps of cooling, arm at another cooling time
 stale tab  table of 2.5 ps, reader set again at the new cooling time
Noise: the design subagent's linear noise of each width at noise scale 1 (analogue_reference.json, sigma of the arm at the level), times sqrt(T/353 K) for the hot electrons (inferred) ; expected wrong reads of 1000 (40 per point on 25 points, 1000/81 per point on 81) from a Gaussian.
Runs: w = 0.5: lev_076_*_p1 (both arms 686 nm) ; w = 0.7: levA_076_*_p1 (829.24 nm) and levB_076_*_p1 (542.76 nm).
usage: python p1_ladder.py     printed: p1_ladder.out ; written: p1_ladder.json"""
import json
import math
import os
import time

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
ex = lambda f: os.path.exists(os.path.join(HERE, f + ".json"))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
ref = json.load(open(os.path.join(HERE, "..", "design", "analogue_reference.json")))
LAM9 = np.arange(9) / 8
OUT = {"cases": []}
Phi = lambda z: 0.5 * math.erfc(-z / math.sqrt(2))


class Table:
    """output of one arm against the level"""
    def __init__(self, lam, y, T=None, sigma=None, W=1.0):
        self.s = CubicSpline(lam, np.stack([y.real, y.imag], 1))
        self.P0, self.P1 = y[0], y[-1]
        d = self.P1 - self.P0
        self.th, self.M, self.c = np.angle(d), abs(d) / 2, (self.P0 + self.P1) / 2
        self.T = CubicSpline(lam, T) if T is not None else None
        self.sig, self.W = sigma, W

    def y(self, lam):
        a = self.s(lam)
        return complex(a[0], a[1])

    def u(self, lam):
        return ((self.y(lam) - self.c) * np.exp(-1j * self.th)).real / self.M

    def inv(self, x):
        if x <= -1:
            return 0.0
        if x >= 1:
            return 1.0
        return brentq(lambda l: self.u(l) - x, 0.0, 1.0, xtol=1e-10)

    def noise(self, lam):
        """spread along any axis, in units of density, for the arm's own width"""
        s = float(np.interp(lam, self.sig[0], self.sig[1]))
        return s * (math.sqrt(float(self.T(lam)) / 353.0) if self.T is not None else 1.0)


def fluid(ps, W):
    t = [t for t in ref["tables"] if abs(t["W_over_W0"] - W) < 1e-6 and abs(t["friction_ps"] - ps) < 1e-9][0]
    y = np.array(t["y_re"]) - 1j * np.array(t["y_im"])
    k = (np.array(t["linear_noise"]["at_lambda"], float), np.array(t["linear_noise"]["sigma_arm_scale_1"], float))
    return np.array(ref["lambda"]), y, t, k


def reader(tb, w, lam0):
    """axis, v0, v_unit, gains from the arms' two bits and the levels lam0 of x = 0"""
    a = (math.sqrt(w), math.sqrt(1 - w))
    th = np.angle(sum(t.W * (t.P1 - t.P0) for t in tb))
    G = [t.W * t.M * math.cos(t.th - th) / a_ for t, a_ in zip(tb, a)]
    vu = min(G)
    v0 = (sum(t.W * t.y(l) for t, l in zip(tb, lam0)) * np.exp(-1j * th)).real
    return th, v0, vu, [vu / g for g in G]


def grid(n):
    x = np.linspace(-1, 1, n)
    return [(p, q) for p in x for q in x]


def ladder(arms, lev, rd, w, pts):
    """arms: tables of what the arms do now ; lev(i, x): level set for input x of arm i ; rd = (theta, v0, v_unit)"""
    a = (math.sqrt(w), math.sqrt(1 - w))
    T = sum(a) / 3
    th, v0, vu = rd
    wrong, far, bad, exp_wrong, worst = 0, 0.0, [], 0.0, 0.0
    for p, q in pts:
        yi = a[0] * p + a[1] * q
        l = [lev(0, p), lev(1, q)]
        v = (sum(t.W * t.y(m) for t, m in zip(arms, l)) * np.exp(-1j * th)).real - v0
        r = v / vu
        sym, idl = int(r > T) - int(r < -T), int(yi > T) - int(yi < -T)
        if sym != idl:
            wrong += 1
            bad.append((round(p, 2), round(q, 2), round(yi, 3), round(r, 3)))
        far = max(far, abs(r - yi))
        s = math.sqrt(sum((t.W * t.noise(m)) ** 2 for t, m in zip(arms, l))) / vu
        pr = {1: 1 - Phi((T - r) / s), -1: Phi((-T - r) / s)}
        pr[0] = 1 - pr[1] - pr[-1]
        exp_wrong += (1 - pr[idl]) / len(pts)
        worst = max(worst, s)
    return dict(points=len(pts), wrong_without_noise=wrong, wrong_points=bad, largest_error_of_the_read=far, expected_wrong_of_1000=1000 * exp_wrong, spread_in_v_unit=worst)


if __name__ == "__main__":
    print("test against the design subagent's numbers (fluid, its own tables; REPORT of lane C, D2: wrong points without noise and expected wrong of 1000 on the 5x5 grid: w 0.7 corrected 0 and 1.7 / 6.6, uncorrected 4 and 160 / 2 and 64 ; w 0.5 corrected 0 and 0.0 / 0.02, uncorrected 0 and 27 / 0 and 1.8 ; 9x9, w 0.7 corrected: 2.5 / 5.3 of 324):")
    for ps in (0.85, 0.40):
        for w, Ws in ((0.7, (1.2088, 0.7912)), (0.5, (1.0, 1.0))):
            FT = [Table(*fluid(ps, W)[:2], None, fluid(ps, W)[3], W) for W in Ws]
            l0 = [t.inv(0.0) for t in FT]
            r_, rs = reader(FT, w, l0), reader(FT, w, [0.5, 0.5])
            a = ladder(FT, lambda i, x: FT[i].inv(r_[3][i] * x), r_[:3], w, grid(5))
            a9 = ladder(FT, lambda i, x: FT[i].inv(r_[3][i] * x), r_[:3], w, grid(9))
            b = ladder(FT, lambda i, x: (x + 1) / 2, rs[:3], w, grid(5))
            print("   %.2f ps, w %.1f: v_unit %.4f, gains %.3f %.3f ; corrected %d of 25, %.2f of 1000 (9x9: %.2f of 324) ; uncorrected %d of 25, %.0f of 1000 ; spread %.4f v_unit" % (ps, w, r_[2], *r_[3], a["wrong_without_noise"], a["expected_wrong_of_1000"], a9["expected_wrong_of_1000"] * 0.324, b["wrong_without_noise"], b["expected_wrong_of_1000"], a["spread_in_v_unit"]))
    for ps in (0.85, 0.40):
        for W in (1.0, 1.2088, 0.7912):
            l, y, t, k = fluid(ps, W)
            a, b = Table(l, y), Table(l[::5], y[::5])
            e = max(abs(a.y(v) - b.y(v)) for v in l) / a.M
            print("test of the interpolation from nine levels, fluid, %.2f ps, W %.4f: largest error %.5f M ; of the inverse at 21 inputs %.5f" % (ps, W, e, max(abs(a.inv(x) - b.inv(x)) for x in np.linspace(-1, 1, 21))))
    for ps, t2 in ((0.85, "85"), (0.40, "40")):
        for w, files, Ws in ((0.5, ("lev", "lev"), (1.0, 1.0)), (0.7, ("levA", "levB"), (1.2088, 0.7912))):
            names = [f + "_076_%s_p1" % t2 for f in files]
            approx = not all(ex(n) for n in names)
            if approx:                                                       # the runs of the wide and the narrow arm do not exist yet: the standard arm's hot outputs, their distance from the middle scaled with M(W)/M(1) of the fluid
                print("=== %.2f ps, w %.1f: runs not there yet (%s) ; APPROXIMATION from the standard arm" % (ps, w, ", ".join(names)))
                names = ["lev_076_%s_p1" % t2] * 2
            H = {}
            for tc in (1.0, 2.25, 2.5, 2.75, 5.0):
                if tc in (2.25, 2.75) and not all(ex(n + "_tenth") for n in names):
                    continue
                tb = []
                for n, W in zip(names, Ws):
                    r = sorted([q for q in L(n + ("_tenth" if tc in (2.25, 2.75) else ""))["rows"] if abs(q["tc"] - tc) < 1e-9], key=lambda q: q["lam"])
                    assert np.allclose([q["lam"] for q in r], LAM9)
                    _, _, t, k = fluid(ps, W)
                    y_ = np.array([complex(*q["Y"][-1]) for q in r])
                    if approx:
                        m_ = (y_[0] + y_[-1]) / 2
                        y_ = m_ + (y_ - m_) * t["M"] / fluid(ps, 1.0)[2]["M"]
                    tb.append(Table(LAM9, y_, [q["T"][-1] for q in r], k, W))
                H[tc] = tb
            FT = []
            for W in Ws:
                l, y, t, k = fluid(ps, W)
                FT.append(Table(l, y, None, k, W))
            base = H[2.5]
            lam0 = [t.inv(0.0) for t in base]
            th, v0, vu, g = reader(base, w, lam0)
            thf, v0f, vuf, gf = reader(FT, w, [t.inv(0.0) for t in FT])
            print("=== %.2f ps, w %.1f, arms %s ; hot arm at 2.5 ps: M %s, axis %.1f deg, v_unit %.4f, gains %s ; level of x = 0: %s (fluid %s)" % (ps, w, " and ".join(names), " ".join("%.4f" % t.M for t in base), np.degrees(th), vu, " ".join("%.3f" % v for v in g), " ".join("%.3f" % v for v in lam0), " ".join("%.3f" % t.inv(0.0) for t in FT)))
            own = lambda tb, gg: (lambda i, x: tb[i].inv(gg[i] * x))
            for tc in (2.5, 1.0, 2.25, 2.75, 5.0):
                if tc not in H:
                    continue
                arms = H[tc]
                cs = []
                l0 = [t.inv(0.0) for t in arms]
                r_ = reader(arms, w, l0)
                cs.append(("own table, own reader", own(arms, r_[3]), r_[:3]))
                lf = [t.inv(0.0) for t in FT]
                rf = reader(arms, w, lf)
                cs.append(("fluid's table, own reader", own(FT, gf), rf[:3]))
                rs = reader(arms, w, [0.5, 0.5])
                cs.append(("straight line, own reader", lambda i, x: (x + 1) / 2, rs[:3]))
                if tc != 2.5:
                    cs.append(("table and reader of 2.5 ps", own(base, g), (th, v0, vu)))
                    rn = reader(arms, w, lam0)
                    cs.append(("table of 2.5 ps, own reader", own(base, g), rn[:3]))
                for nm, lev, rd in cs:
                    e = {}
                    for n in (5, 9):
                        e["%dx%d" % (n, n)] = ladder(arms, lev, rd, w, grid(n))
                    a5, a9 = e["5x5"], e["9x9"]
                    OUT["cases"].append(dict(friction_ps=ps, w=w, cooling_ps=tc, case=nm, approximation=approx, **e))
                    print("   cooling %.2f ps, %-28s: wrong without noise %d of 25, %2d of 81 ; largest error of the read %.3f v_unit ; expected wrong with noise %.1f of 1000 (5x5), %.1f of 1000 (9x9) ; spread %.4f v_unit%s" % (tc, nm, a5["wrong_without_noise"], a9["wrong_without_noise"], max(a5["largest_error_of_the_read"], a9["largest_error_of_the_read"]), a5["expected_wrong_of_1000"], a9["expected_wrong_of_1000"], a5["spread_in_v_unit"], " ; wrong at y = " + ", ".join("%.3f" % b[2] for b in a5["wrong_points"]) if a5["wrong_points"] else ""))
    OUT["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(OUT, open(os.path.join(HERE, "p1_ladder.json"), "w"), indent=1)
    print("written", OUT["written"])
