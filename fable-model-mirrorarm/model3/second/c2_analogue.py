# -*- coding: utf-8 -*-
"""Part II's analogue unit on the arm (PLAN3.md, 2.4 with amendments A4, A5): rows and frozen numbers of Q1, Q2, Q3, the grid of 9 x 9 (Q3G) and Q3 on A85S (Q3S).  Lane B, stage C part 2.

Steps on the card are run by c2_go.py:
    zero                      held rows with all inputs at x = 0, no noise, 17 slots (for v0)
    cases                     (no card) theta, G_A, G_B, v_unit, g_A, g_B, v0, T, thresholds of every case -> c2_cases.json, before any row of a grid is run; refuses to change it
    <set>[:<case>[:<variant>[:<scale>]]]     the rows of a set, e.g. Q3-85, Q3-85:0:corrected:1
without the card:   c2_analogue.py check      number of rows, seeds, how often an input changes
Counting: c2_count.py.

Terms.  Pair of arms A, B with widths W_A, W_B (over W0): w = 0.7: 1.2088, 0.7912;  w = 0.5: 1, 1.   a_A = sqrt(w), a_B = sqrt(1 - w);  y = a_A x_A + s_B a_B x_B  (s_B = -1: the table of B is read at -x_B);  T = (a_A + a_B)/3
    theta = arg( W_A (P1_A - P0_A) + W_B (P1_B - P0_B) );   G_i = W_i M_i cos(theta_i - theta) / a_i;   v_unit = min(G_A, G_B);   corrected: g_i = v_unit / G_i, lambda_i = Lambda_i(g_i s_i x_i);   uncorrected: g_i = 1, lambda_i = (s_i x_i + 1)/2
    v = Re( (W_A y_A + W_B y_B) exp(-i theta) );  v0 = v of the third slot (slot 2) of the held rows with x_A = x_B = 0 (corrected: lambda_i = Lambda_i(0); uncorrected: 1/2);  thresholds v0 - T v_unit, v0 + T v_unit
Layout of the reads.  A grid of n x n points is run in passes; every pass is a random order of all points in which neighbours differ in BOTH inputs (also from one pass to the next), so both arms change their level at every
slot.  The passes stand one behind the other and are cut into rows of 16 counted slots (slots 1 to 16).  Slot 0 of a row holds a random point that differs from the point of slot 1 in both inputs; it is not counted.  Free
slots at the end of the last row get further points of the same kind; they are not counted ("counted" in the row says which slots count).  Read number r of a point (from 0) = its pass.
Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import glob
import json
import math
import os
import sys
import time

import numpy as np

import arms4 as A
import c2_tables as TB

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "rows"); say = A.say; NS = A.NSLOT; E = 1            # E: index of the read end 42.864
S_NO = {"Q1-85": 10, "Q1-40": 11, "Q2-85": 12, "Q2-40": 13, "Q3-85": 14, "Q3-40": 15, "Q3G-85": 16, "Q3G-40": 17, "Q3S-85": 18, "Q3S-40": 19}
FRICTION = {"85": 0.85, "40": 0.40}; WID = {0.7: (1.2088, 0.7912), 0.5: (1.0, 1.0)}; G5 = [-1.0, -0.5, 0.0, 0.5, 1.0]
GRID = dict(Q2=[round(-1 + 0.2 * i, 1) for i in range(11)], Q3=G5, Q3G=[-1 + 0.25 * i for i in range(9)], Q3S=G5); X21 = [round(-1 + 0.1 * i, 1) for i in range(21)]
READS = dict(Q2={0: 1, 1: 8, 2: 8}, Q3={0: 1, 1: 40, 2: 8}, Q3G={0: 1, 1: 4}, Q3S={0: 1, 1: 40, 2: 8}); CASE = dict(Q2=[(0.7, 1), (0.7, -1), (0.5, 1)], Q3=[(0.7, 1), (0.5, 1)], Q3G=[(0.7, 1)], Q3S=[(0.7, 1)])
VARIANTS = dict(Q2=("corrected", "uncorrected"), Q3=("corrected", "uncorrected"), Q3G=("corrected",), Q3S=("corrected",)); Q1ROWS = {0: 8, 1: 128, 2: 64}; CASES = os.path.join(HERE, "c2_cases.json")
kind_of = lambda name: name.split("-")[0]
friction_of = lambda name: FRICTION[name.split("-")[1]]
arm_of = lambda name: "A85S" if kind_of(name) == "Q3S" else "A85"


# ================================================================ rows that are stored
_F = {}
key = lambda r: tuple(r.get(k) for k in ("set", "arm_type", "friction_ps", "case_index", "variant", "noise_scale", "group", "arm", "W_over_W0"))


def stored():
    for f in sorted(glob.glob(os.path.join(OUT, "c2_*.json"))):
        b = os.path.basename(f)
        if f not in _F and (b.startswith("c2_Q") or b.startswith("c2_zero")):
            _F[f] = {key(r): r for r in A.load(f)["rows"]}
    D = {}
    for f, x in _F.items():
        assert not set(D) & set(x), f; D.update(x)
    return D


# ================================================================ v0 and the frozen numbers of the cases
def zero_rows():
    T = TB.Tables(); out = []
    for arm in ("A85", "A85S"):
        for f in (0.85, 0.40):
            for v in ("corrected", "uncorrected") if arm == "A85" else ("corrected",):
                for w in TB.WIDTHS[arm]:
                    t = T[arm, w, f]; l = float(t.Lambda(0.0)) if v == "corrected" else 0.5; out.append(A.spec(arm, [l] * NS, f, t.clock, width=w, set="zero", kind="held", case_index=None, variant=v, group=0, arm="W%.4f" % w, x=[0.0] * NS))
    return out


def pair(T, arm, f, w, sB, variant):
    """theta, gains and threshold place of a pair, from the frozen tables only"""
    W = WID[w]; t = [T[arm, x, f] for x in W]; a = (math.sqrt(w), math.sqrt(1 - w)); th = float(np.angle(sum(W[i] * (t[i].P1 - t[i].P0) for i in (0, 1)))); G = [W[i] * t[i].M * math.cos(t[i].theta - th) / a[i] for i in (0, 1)]; vu = min(G)
    return dict(arm_type=arm, friction_ps=f, clock=t[0].clock, w=w, sign_B=sB, variant=variant, a=list(a), widths_over_W0=list(W), theta_i_deg=[math.degrees(x.theta) for x in t], M_i=[x.M for x in t], theta_deg=math.degrees(th), G=G, v_unit=vu, g=[vu / x for x in G] if variant == "corrected" else [1.0, 1.0], T=(a[0] + a[1]) / 3)


def freeze_cases():
    T = TB.Tables(); D = stored(); out = []; Z = {(r["arm_type"], r["friction_ps"], r["variant"], r["W_over_W0"]): r for r in D.values() if r["set"] == "zero"}
    if len(Z) != len(zero_rows()):
        raise SystemExit("held rows at x = 0 are missing")

    def v0(c):
        z = sum(w * Z[c["arm_type"], c["friction_ps"], c["variant"], w]["y"][:, E] for w in c["widths_over_W0"]); v = (z * np.exp(-1j * math.radians(c["theta_deg"]))).real; return float(v[2]), [float(v[1:].min()), float(v[1:].max())]
    for f in (0.85, 0.40):
        t = T["A85", 1.0, f]; y = Z["A85", f, "corrected", 1.0]["y"][:, E]; v = (y * np.exp(-1j * t.theta)).real; out.append(dict(name="Q1", arm_type="A85", friction_ps=f, clock=t.clock, variant="corrected", theta_deg=math.degrees(t.theta), M=t.M, v_unit=t.M, v0=float(v[2]), v0_over_the_counted_slots=[float(v[1:].min()), float(v[1:].max())], thresholds_in_M=[-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3], thresholds=[float(v[2]) + r * t.M for r in (-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3)]))
        for arm, w, s, variants in (("A85", 0.7, 1, 2), ("A85", 0.7, -1, 2), ("A85", 0.5, 1, 2), ("A85S", 0.7, 1, 1)):
            for v in ("corrected", "uncorrected")[:variants]:
                c = pair(T, arm, f, w, s, v); c["v0"], c["v0_over_the_counted_slots"] = v0(c); c["thresholds"] = [c["v0"] - c["T"] * c["v_unit"], c["v0"] + c["T"] * c["v_unit"]]; out.append(dict(name="pair", **c))
    now = json.loads(json.dumps(dict(what="PLAN3.md 2.4: numbers of every case, from the frozen tables and the held rows at x = 0 (third slot, read end 42.864, no noise); fixed before any row of a grid was run", code="second", tables={os.path.basename(x): A.sha(x) for x in TB.FILE.values()}, cases=out), allow_nan=False))
    if os.path.exists(CASES):
        old = json.load(open(CASES)); assert {k: v for k, v in old.items() if k != "frozen_at"} == now, "other cases are frozen already"; say("cases are frozen already and are the same; SHA-256", A.sha(CASES)); return
    assert not [r for r in D.values() if r["set"] != "zero"], "rows of a grid exist already"
    json.dump(dict(now, frozen_at=time.strftime("%Y-%m-%d %H:%M:%S")), open(CASES, "w"), indent=1); say("%d cases frozen in c2_cases.json, SHA-256 %s" % (len(out), A.sha(CASES)))


def cases():
    """(arm type, friction, w, sign of B, variant) -> numbers; ("Q1", friction) -> numbers of the single arm"""
    return {(c["arm_type"], c["friction_ps"], c["w"], c["sign_B"], c["variant"]) if c["name"] == "pair" else ("Q1", c["friction_ps"]): c for c in json.load(open(CASES))["cases"]}


# ================================================================ order of the points, rows
def path(n, last, rng):
    """random order of the n x n points (number p = n i_A + i_B) in which every point differs from the one before it in both inputs; last: the point before the first one, or None"""
    while True:
        left, at, out = list(range(n * n)), last, []
        while left:
            ok = [p for p in left if at is None or (p // n != at // n and p % n != at % n)]
            if not ok:
                break
            at = ok[int(rng.integers(len(ok)))]; out.append(at); left.remove(at)
        if not left:
            return out


def seed(name, scale, c, group, arm):
    return 7000000000 + 10000000 * S_NO[name] + 1000000 * scale + 100000 * c + 10 * group + arm


def layout(name, c, scale):
    """[group] -> ([17 points], [17 pass numbers], [17 counted])"""
    q = kind_of(name); n = len(GRID[q]); rng = np.random.default_rng([seed(name, scale, c, 0, 0), 4]); S = []; last = None
    for p in range(READS[q][scale]):
        x = path(n, last, rng); S += [(v, p, True) for v in x]; last = x[-1]
    free = -len(S) % (NS - 1); S += [(v, READS[q][scale], False) for v in path(n, last, rng)[:free]]; out = []
    for a in range(0, len(S), NS - 1):
        r = S[a:a + NS - 1]; f = r[0][0]; ok = [p for p in range(n * n) if p // n != f // n and p % n != f % n]; r = [(ok[int(rng.integers(len(ok)))], -1, False)] + r; out.append(tuple(list(z) for z in zip(*r)))
    return out


def rows_of(name, ci=0, variant="corrected", scale=0):
    T = TB.Tables(); q = kind_of(name); f = friction_of(name); out = []; arm = arm_of(name)
    if q == "Q1":
        t = T["A85", 1.0, f]
        for g in range(Q1ROWS[scale]):
            rng = np.random.default_rng([seed(name, scale or 1, 0, g, 0), 4]); i = [int(rng.integers(21))]
            while len(i) < NS:
                i.append((i[-1] + 1 + int(rng.integers(20))) % 21)
            x = [X21[k] for k in i]; out.append(A.spec("A85", t.Lambda(x), f, t.clock, scale=scale, seed=seed(name, scale, 0, g, 0) if scale else None, set=name, kind="analogue", case_index=0, variant="corrected", group=g, arm="A", arm_index=0, x=x, counted=[False] + [True] * (NS - 1)))
        return out
    w, sB = CASE[q][ci]; c = 2 * ci + ("corrected", "uncorrected").index(variant); p = cases()[arm, f, w, sB, variant]; X = GRID[q]; n = len(X)
    for g, (pt, no, cnt) in enumerate(layout(name, c, scale)):
        for i, a in enumerate("AB"):
            x = [X[v // n] if i == 0 else X[v % n] for v in pt]; s = 1 if i == 0 else sB; t = T[arm, WID[w][i], f]; lam = t.Lambda(p["g"][i] * s * np.array(x)) if variant == "corrected" else (s * np.array(x) + 1) / 2
            out.append(A.spec(arm, lam, f, t.clock, width=WID[w][i], scale=scale, seed=seed(name, scale, c, g, i) if scale else None, set=name, kind="analogue", case_index=ci, w=w, sign_B=sB, variant=variant, group=g, arm=a, arm_index=i, x=x, counted=cnt, read_no=no))
    return out


def step_rows(step, D=None):
    """rows of a step that are not stored yet, in the order of importance"""
    p = step.split(":"); D = stored() if D is None else D; name = p[0]
    if name == "zero":
        R = zero_rows()
    elif kind_of(name) == "Q1":
        R = [r for sc in (0, 1, 2) if len(p) < 2 or int(p[1]) == sc for r in rows_of(name, scale=sc)]
    else:
        assert os.path.exists(CASES), "the cases are not frozen"; q = kind_of(name)
        R = [r for v in VARIANTS[q] for ci in range(len(CASE[q])) for sc in READS[q] if (len(p) < 2 or p[1] in ("", str(ci))) and (len(p) < 3 or p[2] in ("", v)) and (len(p) < 4 or int(p[3]) == sc) for r in rows_of(name, ci, v, sc)]
    return [r for r in R if key(r) not in D]


def parts(step):
    """[(name, estimated seconds, function)] of a step"""
    if step == "cases":
        return [("cases", 2.0, freeze_cases)]
    X = step_rows(step); file = "c2_" + step.split(":")[0]

    def job(x):
        def f():
            r, info = A.run_rows(x); A.store("rows", file, r, info)
        return f
    return [("%s part %d, %d rows" % (step, i // A.PER + 1, len(X[i:i + A.PER])), A.seconds(len(X[i:i + A.PER])) + 5.0, job(X[i:i + A.PER])) for i in range(0, len(X), A.PER)]


def check():
    sd = []; tot = 0
    for name in S_NO:
        q = kind_of(name)
        if q == "Q1":
            for sc in (0, 1, 2):
                R = rows_of(name, scale=sc); sd += [r["seed"] for r in R if r["seed"]]; tot += len(R); x = np.array([r["x"] for r in R]); print(name, "scale", sc, len(R), "rows; share of slots in which x changes: %.3f; reads per x: %d to %d" % ((x[:, 1:] != x[:, :-1]).mean(), *(lambda c: (c.min(), c.max()))(np.unique(x[:, 1:], return_counts=True)[1])))
            continue
        for ci in range(len(CASE[q])):
            for v in VARIANTS[q]:
                for sc in READS[q]:
                    R = rows_of(name, ci, v, sc); sd += [r["seed"] for r in R if r["seed"]]; tot += len(R); a, b = np.array([r["x"] for r in R if r["arm"] == "A"]), np.array([r["x"] for r in R if r["arm"] == "B"]); k = np.array([r["counted"] for r in R if r["arm"] == "A"]); z = np.round(a * 100).astype(int) * 1000 + np.round(b * 100).astype(int); u, n = np.unique(z[k], return_counts=True); l = np.array([r["lam"] for r in R]); print(name, CASE[q][ci], v, "scale", sc, len(R), "arm rows; reads", int(k.sum()), "points", len(u), "reads per point", n.min(), n.max(), "; both inputs change in %.4f of the slots; lambda %.3f to %.3f" % (((a[:, 1:] != a[:, :-1]) & (b[:, 1:] != b[:, :-1])).mean(), l.min(), l.max()))
    print("arm rows in all", tot, "; seeds", len(sd), "different", len(set(sd)), "from", min(sd), "to", max(sd))


if __name__ == "__main__":
    dict(check=check, cases=freeze_cases)[sys.argv[1]]()
