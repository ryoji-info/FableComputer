# -*- coding: utf-8 -*-
"""Set U, unequal arms (PLAN8.md, 1.4 and 2.3), second code.

    u8.py table [workers]        (a) held outputs of arms with eps = -0.02 ... +0.02, kinds P and N, levels H and L, g = +1 and -1 -> raw\\u_table_*.json
    u8.py trim1 [workers]        (b) first pass: inner S gate of arm P shifted by d = -0.25 ... +0.25 in steps of 0.05
    u8.py trim2 [workers]        (b) second pass: at the d found by interpolation, and 0.01 to each side
    u8.py trim3 [workers]        (b) the d of the second pass itself, g = +1 and -1
    u8.py count [workers]        (c) counted rows U-85, U-40, base size: 8 groups at noise scale 1 -> rows\\U-85_test1_*.json
    u8.py card <what> ...        on the graphics card, through with_gpu.py: trim1, trim2, trim3, count (base size), count:<first>-<last> (groups of both sets); one file per group for the counted rows
    u8.py read                   u8.json, logs\\u8.md
Rows of (a) and (b) have 4 slots, held; the read is that of slot 3 (the third counted slot).  An arm with error eps has every length times (1 + eps), its contact included (g_c = 0.5279 (1 + eps)).
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import glob
import json
import math
import os
import sys
import time

import numpy as np

import arms8 as A
import drive8 as D8
import reader8 as R

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "raw"); OUT = os.path.join(HERE, "rows"); FR = (0.85, 0.40); EPS = (-0.02, -0.01, 0.0, 0.01, 0.02); PROB = (1 / 16, 4 / 16, 6 / 16, 4 / 16, 1 / 16); say = A.say; SC = {0.85: "R-SG-85", 0.40: "R-SG-40"}
NAME = {0.85: "U-85", 0.40: "U-40"}; S_ = {"U-85": 4, "U-40": 5}; CELL = {"+1": ("PH", "NL"), "-1": ("PL", "NH"), "0 zero-high": ("PH", "NH"), "0 zero-low": ("PL", "NL")}; INNER = dict(H=1.0, L=-0.2); BASE = 8
D1 = [round(-0.25 + 0.05 * i, 2) for i in range(11)]


def write_jobs(name, rows, per=16, dtype="f8", folder=RAW, **head):
    """rows sorted by friction time and arm length, so that a file is one tile"""
    out = []
    for f in FR:
        for e in EPS:
            x = [r for r in rows if r["friction_ps"] == f and r["eps"] == e]
            for i in range(0, len(x), per):
                out.append((os.path.join(folder, "%s_%d_eps%+03d_%02d.json" % (name, 100 * f, round(1000 * e), i // per + 1)), x[i:i + per], dtype, dict(what=name, **head)))
    return out


def stored(name, folder=RAW):
    return [r for f in sorted(glob.glob(os.path.join(folder, name + "_*.json"))) for r in A.load(f)["rows"]]


def table_rows():
    return [A.spec(k, s * 4, [g] * 4, f, eps=e, test="u table", state=k + s) for f in FR for e in EPS for g in (1.0, -1.0) for k in "PN" for s in "HL"]


Y3 = lambda r: complex(r["y"][3, A.MAIN])


def table():
    return {(r["friction_ps"], r["eps"], r["state"], r["g"][0]): r for r in stored("u_table")}


def choice_of(f):
    c = D8.frozen(SC[f]); assert c, "no frozen choice of " + SC[f]; return c


turn1 = lambda z, c: (lambda x: (float(x.real), float(x.imag)))(z * np.exp(-1j * c["theta"]) / c["step"])


# ---------------------------------------------------------------- (b)
def trim_row(f, e, s, d, g, n):
    return A.spec("P", s * 4, [g] * 4, f, eps=e, inner=[INNER[s] + d] * 4, test=n, state="P" + s, d=float(d))


def zero_v(T, f, r):
    """v, w of the zero cell made of the trimmed arm P and the nominal arm N at the same level set"""
    c = choice_of(f); return turn1(Y3(r) + Y3(T[f, 0.0, "N" + r["states"][0], r["g"][0]]), c)


def root(d, v):
    """d with v = 0 by interpolation between the two neighbours of a change of sign (cubic through four points where there are four); None if v keeps its sign"""
    d, v = map(np.array, zip(*sorted(dict(zip(d, v)).items()))); i = np.nonzero(np.sign(v[:-1]) * np.sign(v[1:]) <= 0)[0]
    if not len(i):
        return None
    from scipy.interpolate import CubicSpline
    from scipy.optimize import brentq
    k = min(i, key=lambda j: abs(0.5 * (d[j] + d[j + 1]))); s = CubicSpline(d, v); return float(brentq(s, d[k], d[k + 1]))


def trims(step):
    """{(friction, eps, state): d} from the passes before `step`"""
    T = table(); X = [r for n in ("u_trim1", "u_trim2")[:step - 1] for r in stored(n) if r["g"][0] == 1.0]; out = {}
    for f in FR:
        for e in EPS:
            for s in "HL":
                if e:
                    x = [r for r in X if (r["friction_ps"], r["eps"], r["states"][0]) == (f, e, s)]; out[f, e, s] = root([r["d"] for r in x], [zero_v(T, f, r)[0] for r in x])
    return out


def trim_rows(step):
    if step == 1:
        return [trim_row(f, e, s, d, 1.0, "u trim 1") for f in FR for e in EPS if e for s in "HL" for d in D1]
    d0 = trims(step); return [trim_row(f, e, s, round(min(0.25, max(-0.25, d + x)), 5) if step == 2 else d, g, "u trim %d" % step) for (f, e, s), d in d0.items() if d is not None for x in ((-0.01, 0.0, 0.01) if step == 2 else (0.0,)) for g in ((1.0,) if step == 2 else (1.0, -1.0))]


# ---------------------------------------------------------------- (c)
def seed(name, group, arm):
    return 8000000000 + 100000000 * S_[name] + 10000000 * 1 + 1000 * group + arm


def count_rows(name, f, group):
    """resident weights, sign input; trits and bits as in the R sets, then the 32 errors of the arms from the same generator"""
    g = np.random.default_rng([seed(name, group, 0), 8]); NS = A.NSLOT; t = g.integers(-1, 2, 16); b = g.integers(0, 2, (16, NS)); b[:, 0] = 1; e = g.choice(5, size=(16, 2), p=PROB); q = 2 * b - 1; out = []; n = 0
    for c in range(16):
        z = ""
        if t[c] == 0:
            z = "HL"[n % 2]; n += 1
        for k, kind in enumerate("PN"):
            sd = seed(name, group, 2 * c + k); out.append(A.spec(kind, (z or D8.STATE[int(t[c]), kind]) * NS, q[c].astype(float), f, scale=1, seed=sd, eps=EPS[e[c, k]], set=name, part="test1", group=group, cell=c + 1, trit=[int(t[c])] * NS, zero={"": "", "H": "zero-high", "L": "zero-low"}[z], input_bit=[int(x) for x in b[c]], q=[int(x) for x in q[c]], draw_seed=[seed(name, group, 0), 8]))
    return out


def count_jobs(groups=range(1, BASE + 1)):
    out = []
    for f in FR:
        for j in write_jobs(NAME[f] + "_test1", [r for g in groups for r in count_rows(NAME[f], f, g)], 32, "f4", OUT, set=NAME[f], part="test1", groups="%d-%d" % (min(groups), max(groups))):
            out.append(j)
    return out


def card(what, single=None):
    """the same rows on the graphics card (second subagent of the first sitting): rows without noise in double, counted rows in single precision unless single = False (cell8_f4.py; tests_card8.py: 3e-7 steps apart)"""
    import card8 as K
    p = what.split(":")
    if p[0] == "count":
        r = [int(x) for x in p[1].split("-")] if len(p) > 1 else [1, BASE]; J = [(os.path.join(OUT, "%s_test1_g%02d.json" % (NAME[f], g)), count_rows(NAME[f], f, g), "", dict(set=NAME[f], part="test1", group=g)) for f in FR for g in range(r[0], r[1] + 1)]
    else:
        J = write_jobs("u_" + what, trim_rows(int(what[-1])), 32)
    if p[0] == "count" if single is None else single:
        import cell8_f4 as F; K.run_jobs(J, F.run_batch, F.engine(), K.PACK * 32)
    else:
        K.run_jobs(J)


# ---------------------------------------------------------------- results
def read():
    T = table(); rec = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), table=[], cells=[], trim=[], counted=[]); P = []; p = P.append
    for (f, e, x, g), r in sorted(T.items(), key=lambda k: (-k[0][0], k[0][1], k[0][2], -k[0][3])):
        y = Y3(r); rec["table"].append(dict(friction_ps=f, kind=x[0], level_set=x[1], eps=e, g=g, y=[y.real, y.imag], speed=r["umax"], density_min=r["density_min"], lost=r["lost"]))
    for f in FR:
        c = choice_of(f)
        for a in EPS:
            for b in EPS:
                for tr, (x, y) in CELL.items():
                    for g in (1.0, -1.0):
                        v, w = turn1(Y3(T[f, a, x, g]) + Y3(T[f, b, y, g]), c); rec["cells"].append(dict(friction_ps=f, eps_P=a, eps_N=b, trit=tr, g=g, v=v, w=w))
    pick = {(r["friction_ps"], r["eps_P"], r["eps_N"], r["trit"], r["g"]): r for r in rec["cells"]}
    p("### U (a): cells with one arm longer or shorter (held, slot 3, g = +1, without noise; steps of the R-SG set)\n\n| friction (ps) | eps of P, eps of N | +1 cell: v, w | -1 cell: v, w | zero-high: v, w | zero-low: v, w |\n|---|---|---|---|---|---|")
    for f in FR:
        for a, b in [(e, 0.0) for e in EPS] + [(0.0, e) for e in EPS if e] + [(0.01, 0.01), (0.02, -0.02)]:
            p("| %.2f | %+.2f, %+.2f | %s |" % (f, a, b, " | ".join("%+.4f, %+.4f" % (pick[f, a, b, t, 1.0]["v"], pick[f, a, b, t, 1.0]["w"]) for t in ("+1", "-1", "0 zero-high", "0 zero-low"))))
    p("\nLargest speed, lowest density in the table: %s.\n" % "; ".join("%.2f ps %.4f, %.4f" % (f, max(r["speed"] for r in rec["table"] if r["friction_ps"] == f), min(r["density_min"] for r in rec["table"] if r["friction_ps"] == f)) for f in FR))
    X3 = {(r["friction_ps"], r["eps"], r["states"][0], r["g"][0]): r for r in stored("u_trim3")}; d1 = trims(2) if stored("u_trim1") else {}
    if d1:
        p("### U (b): trim of the longer or shorter arm P by its inner S gate (range -0.25 to +0.25; eps of N = 0)\n\n| friction (ps) | eps of P | zero cell | shift d | v, w at d (g = +1); (g = -1) | v of the +1; -1 cell with the trimmed arm | speed, density at d |\n|---|---|---|---|---|---|---|")
        for f in FR:
            c = choice_of(f)
            for e in EPS:
                if not e:
                    continue
                r = {s: X3.get((f, e, s, 1.0)) for s in "HL"}; pm = [None if r["H"] is None else turn1(Y3(r["H"]) + Y3(T[f, 0.0, "NL", 1.0]), c), None if r["L"] is None else turn1(Y3(r["L"]) + Y3(T[f, 0.0, "NH", 1.0]), c)]
                for s, z in (("H", "zero-high"), ("L", "zero-low")):
                    if r[s] is None:
                        x = [q for q in stored("u_trim1") if (q["friction_ps"], q["eps"], q["states"][0]) == (f, e, s)]; v = sorted((q["d"], zero_v(T, f, q)[0]) for q in x); rec["trim"].append(dict(friction_ps=f, eps_P=e, zero=z, d=None, w_left=None, speed=None, density_min=None, v_plus_cell=None, v_minus_cell=None, v_at_ends=[v[0][1], v[-1][1]] if v else None, note="no zero of v within the range" if d1.get((f, e, s)) is None else "not run")); p("| %.2f | %+.2f | %s | no zero within the range (v = %+.4f at -0.25, %+.4f at +0.25) | | | |" % (f, e, z, v[0][1], v[-1][1])); continue
                    v, w = zero_v(T, f, r[s]); m = X3.get((f, e, s, -1.0)); vm = zero_v(T, f, m) if m else None
                    rec["trim"].append(dict(friction_ps=f, eps_P=e, zero=z, d=r[s]["d"], v_left=v, w_left=w, v_w_at_g_minus=vm, speed=max(r[s]["umax"], m["umax"] if m else 0), density_min=min(r[s]["density_min"], m["density_min"] if m else 9), v_plus_cell=None if pm[0] is None else pm[0][0], v_minus_cell=None if pm[1] is None else pm[1][0], w_plus_cell=None if pm[0] is None else pm[0][1], w_minus_cell=None if pm[1] is None else pm[1][1])); q = rec["trim"][-1]
                    p("| %.2f | %+.2f | %s | %+.4f | %+.5f, %+.4f; %s | %s; %s | %.4f, %.4f |" % (f, e, z, q["d"], v, w, "-" if vm is None else "%+.5f, %+.4f" % vm, D8.f_(q["v_plus_cell"]), D8.f_(q["v_minus_cell"]), q["speed"], q["density_min"]))
    p("\n### U (c): counted rows with unequal arms (standard deviation 1.0 %, no trim, step and axis of the R-SG set)\n\n| set | K | reads | noise | wrong, plain | wrong, parity | mean of v - c | root mean square of v - c | largest | lowest right: plain, parity |\n|---|---|---|---|---|---|---|---|---|---|")
    for f in FR:
        name = NAME[f]; F = sorted(glob.glob(os.path.join(OUT, "%s_test1_*.json" % name)))
        try:
            D = R.Set(F) if F else None
        except AssertionError:
            D = None
        if D is None:
            continue
        c = choice_of(f); Z = np.full_like(D.Y, np.nan)                         # the noise-free read of the same groups, built from the table
        for i, r in D.rows.items():
            for k in range(1, A.NSLOT):
                Z[i][k, A.MAIN] = Y3(T[f, r["eps"], r["kind"] + r["states"][k], r["g"][k]])
        F0 = R.Set.__new__(R.Set); F0.__dict__.update(D.__dict__); F0.Y = Z; F0.z = Z.sum(2); eps = np.array([r["eps"] for r in D.rows.values()]); q = dict(name=name, friction_ps=f, clock=A.CLOCK[f], weights="resident", input="sign", size="full" if len(D.groups) >= 32 else "base" if len(D.groups) >= BASE else "part of the base size", eps="independent per arm from -0.02 ... +0.02 with probabilities 1/16, 4/16, 6/16, 4/16, 1/16; standard deviation of the drawn values %.4f" % eps.std(), theta_deg=c["theta_deg"], step=c["step"], step_from=SC[f], arm_rows=len(D.rows), rows_lost=int(D.lost.sum()), speed_with_noise=float(D.umax.max()), density_min_with_noise=float(D.low.min()), per_K=[])
        for K in (1, 2, 4, 8, 16, 32):
            if K == 32 and len(D.groups) < 32:                                  # K = 32 in the full size only (PLAN8.md, 2.3 (c))
                continue
            a, wa = R.count(D, K, c); b, wb = R.count(F0, K, c); x, y = D.reads(K, c)["v"], F0.reads(K, c)["v"]; n = float(np.sqrt(np.nanmean((x - y) ** 2))); q["per_K"].append(dict(K=K, tests=[dict(noise_scale=1, groups=len(D.groups), **a)], noise_free=dict(from_="the table of (a)", **b), spread_noise=n)); q.setdefault("wrong_reads", []).extend([dict(K=K, noise=True, **w) for w in wa[:40]] + [dict(K=K, noise=False, **w) for w in wb[:40]])
            for t, m in ((a, "scale 1"), (b, "none (table)")):
                p("| %s | %d | %d | %s | %d | %d | %+.4f | %.4f | %.4f | %s, %s |" % (name, K, t["reads"], m, t["wrong_plain"], t["wrong_parity"], t["mean_v_minus_c"], t["rms_v_minus_c"], t["largest_abs_v_minus_c"], D8.f_(t["lowest_right_plain"], 3), D8.f_(t["lowest_right_parity"], 3)))
        rec["counted"].append(q)
    json.dump(rec, open(os.path.join(HERE, "u8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "u8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    w = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 and w != "card" else 3
    if w == "card":
        for x in sys.argv[2:]:
            card(x)
    elif w == "read":
        read()
    elif w == "count":
        A.pool(count_jobs(), n)
    elif w == "table":
        A.pool(write_jobs("u_table", table_rows()), n)
    else:
        A.pool(write_jobs("u_" + w, trim_rows(int(w[-1]))), n)
