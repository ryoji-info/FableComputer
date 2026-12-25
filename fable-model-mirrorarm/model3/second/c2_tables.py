# -*- coding: utf-8 -*-
"""Tables Lambda(x) of the analogue unit (PLAN3.md, 2.4, "The table of each arm"), lane B, stage C part 2.

through with_gpu.py:   c2_tables.py run            41 held levels, no noise, 3 slots, for the six arms of A85 (3 widths, 2 friction times) and for the four arms of A85S (2 widths, 2 friction times; for Q3S)
without the card:      c2_tables.py freeze         rows -> c2_tables.json (the six tables of A85), c2_tables_A85S.json (four tables); refuses to change a file that exists; prints SHA-256 and time
                       c2_tables.py look           how monotone, how smooth, how exact the interpolation is -> logs\\c2_tables_look.md

Definition.  y(lambda) = output of the third slot (slot 2) at the read end 42.864 of a row that holds lambda in all three slots.  P0 = y(0), P1 = y(1), theta = arg(P1 - P0), M = |P1 - P0| / 2,
u(lambda) = Re( (y - (P0 + P1)/2) exp(-i theta) ) / M.  Lambda(x) = inverse of u: piecewise cubic Hermite interpolation of the 41 points (u, lambda) with u as the abscissa and the slopes of Fritsch and Carlson
(scipy.interpolate.PchipInterpolator), which is monotone between monotone points and passes through all of them.
Use:   T = Tables();  a = T["A85", 1.2088, 0.85];  a.P0, a.P1, a.theta (rad), a.M;  a.Lambda(x) -> lambda;  a.u(y) -> u of an output y
Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import glob
import json
import math
import os
import sys
import time

import numpy as np

import arms4 as A

HERE = os.path.dirname(os.path.abspath(__file__)); say = A.say
CLOCK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
WIDTHS = dict(A85=(1.0, 1.2088, 0.7912), A85S=(1.2088, 0.7912)); FR = (0.85, 0.40)
LAM = [round(0.025 * i, 3) for i in range(41)]
FILE = dict(A85=os.path.join(HERE, "c2_tables.json"), A85S=os.path.join(HERE, "c2_tables_A85S.json"))


def rows(arm):
    return [A.spec(arm, [x] * 3, f, CLOCK[arm, f], width=w, set="table", kind="held", level_index=i) for f in FR for w in WIDTHS[arm] for i, x in enumerate(LAM)]


def run():
    for arm in ("A85", "A85S"):
        if glob.glob(os.path.join(HERE, "rows", "c2_table_%s_*.json" % arm)):
            say(arm, "rows are there already"); continue
        r, info = A.run_rows(rows(arm), nslot=3); A.store("rows", "c2_table_%s" % arm, r, info)


def build(arm):
    """the tables of an arm type from the stored rows"""
    f = sorted(glob.glob(os.path.join(HERE, "rows", "c2_table_%s_*.json" % arm)))[-1]; R = A.load(f)["rows"]; out = []
    for fr in FR:
        for w in WIDTHS[arm]:
            r = sorted((x for x in R if x["friction_ps"] == fr and x["W_over_W0"] == w), key=lambda x: x["level_index"]); assert [x["lam"][0] for x in r] == LAM and not any(x["lost"] for x in r); y = np.array([x["y"][2, 1] for x in r]); P0, P1 = y[0], y[-1]; th = float(np.angle(P1 - P0)); M = float(abs(P1 - P0) / 2); z = (y - 0.5 * (P0 + P1)) * np.exp(-1j * th) / M
            q = dict(arm="W%.4f" % w, arm_type=arm, W_over_W0=w, friction_ps=fr, clock=CLOCK[arm, fr], g_c=r[0]["g_c"], P0=[float(P0.real), float(P0.imag)], P1=[float(P1.real), float(P1.imag)], theta_deg=math.degrees(th), M=M); q["lambda"] = LAM; q["u"] = [float(v) for v in z.real]
            q.update(u_across=[float(v) for v in z.imag], y=[[float(v.real), float(v.imag)] for v in y], umax=[x["umax"] for x in r], density_min=[x["density_min"] for x in r]); out.append(q)
    return os.path.basename(f), A.sha(f), out


def freeze():
    for arm in ("A85", "A85S"):
        src, h, t = build(arm)
        for q in t:
            assert all(b > a for a, b in zip(q["u"], q["u"][1:])), "u is not monotone: %s %.2f ps, width %.4f" % (arm, q["friction_ps"], q["W_over_W0"])
        d = dict(what="tables Lambda(x) of PLAN3.md 2.4: 41 held levels, no noise, third slot, read end 42.864; u(lambda) along the axis of the two bits; Lambda = inverse of u by monotone cubic interpolation (PCHIP) of the points (u, lambda)", code="second", rows=src, rows_sha256=h, tables=t)
        now = json.loads(json.dumps(d, allow_nan=False))
        if os.path.exists(FILE[arm]):
            old = json.load(open(FILE[arm])); assert {k: v for k, v in old.items() if k != "frozen_at"} == now, "another table is frozen already"; say(arm, "tables are frozen already and are the same; SHA-256", A.sha(FILE[arm])); continue
        json.dump(dict(now, frozen_at=time.strftime("%Y-%m-%d %H:%M:%S")), open(FILE[arm], "w"), indent=1); say("%s: %d tables frozen in %s, SHA-256 %s" % (arm, len(t), os.path.basename(FILE[arm]), A.sha(FILE[arm])))


class Table:
    def __init__(self, q):
        from scipy.interpolate import PchipInterpolator
        self.q = q; self.w, self.friction, self.clock, self.arm_type = q["W_over_W0"], q["friction_ps"], q["clock"], q["arm_type"]; self.P0, self.P1 = complex(*q["P0"]), complex(*q["P1"]); self.theta, self.M = math.radians(q["theta_deg"]), q["M"]; self.f = PchipInterpolator(np.array(q["u"]), np.array(q["lambda"]), extrapolate=False)

    def Lambda(self, x):
        """level for the input x; x is held inside [-1, 1] against rounding only"""
        x = np.asarray(x, float); assert np.all(np.abs(x) <= 1 + 1e-9); return np.clip(self.f(np.clip(x, self.q["u"][0], self.q["u"][-1])), 0.0, 1.0)

    def u(self, y):
        return ((np.asarray(y) - 0.5 * (self.P0 + self.P1)) * np.exp(-1j * self.theta)).real / self.M


class Tables(dict):
    """(arm type, width, friction time) -> Table, from the frozen files"""

    def __init__(self):
        for arm, f in FILE.items():
            if os.path.exists(f):
                for q in json.load(open(f))["tables"]:
                    self[arm, q["W_over_W0"], q["friction_ps"]] = Table(q)


def look():
    from scipy.interpolate import PchipInterpolator
    P = []; p = P.append; p("| arm | friction (ps) | width / W0 | theta (deg) | M | smallest and largest step of u per 0.025 of lambda | lambda for x = -1, -0.5, 0, 0.5, 1 | largest distance across the axis (of M) | Lambda from every second point against all points: largest difference in lambda, in u | largest speed | lowest density |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for arm in ("A85", "A85S"):
        for q in build(arm)[2]:
            u, l = np.array(q["u"]), np.array(q["lambda"]); d = np.diff(u); mono = bool((d > 0).all())
            if mono:
                f, g = PchipInterpolator(u, l), PchipInterpolator(u[::2], l[::2]); x = np.linspace(-1, 1, 2001); e = np.abs(f(x) - g(x)); b = PchipInterpolator(l, u); eu = np.abs(b(np.clip(g(x), 0, 1)) - x).max(); s = "%.4f, %.4f" % (e.max(), eu); v = ", ".join("%.4f" % f(t) for t in (-1, -0.5, 0, 0.5, 1))
            else:
                s = v = "NOT MONOTONE"
            p("| %s | %.2f | %.4f | %.4f | %.5f | %.4f, %.4f | %s | %.3f | %s | %.4f | %.4f |" % (arm, q["friction_ps"], q["W_over_W0"], q["theta_deg"], q["M"], d.min(), d.max(), v, np.abs(q["u_across"]).max(), s, max(q["umax"]), min(q["density_min"])))
    t = "\n".join(P); open(os.path.join(HERE, "logs", "c2_tables_look.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        dict(run=run, freeze=freeze, look=look)[a]()
