# -*- coding: utf-8 -*-
"""Set T0 (PLAN8, 2.1): systematic checks without noise, both friction times; and the frozen table of clock sizes for the two-bit and the one-slot sets.  Written 27 December 2026.
usage:  t0_8.py run        runs the arm rows (rows\\T0-85\\..., rows\\T0-40\\...)
        t0_8.py read       writes t0_first.json and prints the numbers
        t0_8.py freeze     writes table8.json (table of clock sizes, g_1, g_2) once; refuses to change it
Rows have 4 slots (0: not counted; held value and history: slot 3 = the third counted slot), the rows of a weight that changes 3 slots (slot 2 = the first slot after the change), the rows with changing clock sizes 17 slots."""
import itertools
import json
import os
import sys

import numpy as np

import reader8 as R
import rows8 as W
from rows8 import A, HERE, now

SIZES = [round(0.05 * i, 2) for i in range(21)]; OUTER = [float(v) for v in A.V8["sets"][0]["inner_only_outer_levels"]]; TAG = {"0.85": "85", "0.40": "40"}; EXTRA = 4; INPUTS = (("on_off", (0.0, 1.0)), ("sign", (-1.0, 1.0)))


def plan(fr):
    """{part: specs}"""
    s = "T0-" + TAG[fr]; out = {k: [] for k in "abcde"}; add = lambda part, kind, lv, g, tag, **kw: out[part].append(W.spec(s, part, kind, lv, g, fr, tag=tag, **kw))
    for k in "PN":
        for lv in "HL":
            for g in (1.0, -1.0):
                add("a", k, lv * 4, [g] * 4, "held %s%s g%+d" % (k, lv, g))
            for name, vals in INPUTS:
                for h in itertools.product(vals, repeat=3):
                    add("b", k, lv * 4, [1.0] + list(h), "history %s%s %s %s" % (k, lv, name, " ".join("%+d" % x for x in h)))
            for lv2 in "HL":
                for g in (1.0, -1.0):
                    add("c", k, lv + lv + lv2, [g] * 3, "change %s%s%s g%+d" % (k, lv, lv2, g))
        for g in SIZES:
            add("d", k, ("H" if k == "P" else "L") * 4, [g] * 4, "size %s %.2f" % (k, g))
        for o in OUTER:
            for lv in "HL":
                add("e", k, lv * 4, [1.0] * 4, "inner only %s%s outer %.2f" % (k, lv, o), lv0=dict(Si=-0.2, SoL=o, SoR=o), lv1=dict(Si=1.0, SoL=o, SoR=o))
    rng = np.random.default_rng(39000000000 + int(TAG[fr]))
    for r in range(EXTRA):
        g = [1.0] + [SIZES[i] for i in rng.integers(0, 21, 16)]
        for k in "PN":
            add("d", k, ("H" if k == "P" else "L") * 17, g, "changing sizes %s row %d" % (k, r + 1))
    return out


def tasks():
    t = []
    for fr in A.FR:
        p = plan(fr)
        for part, sp in p.items():
            for i in range(0, len(sp), W.BATCH):
                t.append((os.path.join(W.ROWS, "T0-" + TAG[fr], "%s_%d.json" % (part, i // W.BATCH + 1)), sp[i:i + W.BATCH], {}))
    return t


pair = lambda z: [float(z.real), float(z.imag)]


def read(fr):
    rows = {r["tag"]: r for part in "abcde" for r in W.read_set("T0-" + TAG[fr], part)}; e = A.RE; y = lambda tag, slot=3: complex(rows[tag]["y"][e, slot]); held = lambda k, lv, g, slot=3: y("held %s%s g%+d" % (k, lv, g), slot) if g else 0j
    a = {k + lv: held(k, lv, 1) for k in "PN" for lv in "HL"}; ax = R.axis(a); th, s = ax["theta"], ax["step"]; st = lambda z: z * np.exp(-1j * th) / s
    big = lambda d: dict(largest_along=float(max(abs(st(z).real) for z in d)), largest_across=float(max(abs(st(z).imag) for z in d)), rows=len(d))
    out = dict(friction_ps=A.FR[fr]["ps"], clock=A.FR[fr]["clock"], step=s, theta_deg=float(np.degrees(th)), a={k: pair(v) for k, v in a.items()}, zeros={k: list(v) for k, v in ax["zeros"].items()}, held_slot=3, read_end=A.READ)
    out["mirror"] = {lv: float(max(abs(st(y("held N%s g+1" % lv, k) + y("held P%s g+1" % lv, k))) for k in (1, 2, 3))) for lv in "HL"}
    out["minus_g_against_the_other_kind"] = float(max(abs(st(y("held %s%s g-1" % (k, lv), n) - y("held %s%s g+1" % ("N" if k == "P" else "P", lv), n))) for k in "PN" for lv in "HL" for n in (1, 2, 3)))          # P with g = -1 has the voltages of N with g = +1
    his = {"on_off": [], "sign": []}; worst = {}
    for k in "PN":
        for lv in "HL":
            for name, vals in INPUTS:
                for h in itertools.product(vals, repeat=3):
                    d = y("history %s%s %s %s" % (k, lv, name, " ".join("%+d" % x for x in h))) - held(k, lv, h[-1]); his[name].append(d); worst.setdefault(name, []).append((abs(st(d)), k + lv, h))
    out["histories"] = {n: dict(big(d), worst="%s after %s" % max(worst[n])[1:]) for n, d in his.items()}
    cell = {"+1": ("H", "L"), "-1": ("L", "H"), "0H": ("H", "H"), "0L": ("L", "L")}; ch = {}
    for name, g in (("g_plus", 1), ("g_minus", -1)):
        d = []
        for f, F in cell.items():
            for t, T in cell.items():
                d.append((sum(y("change %s%s%s g%+d" % (k, F[i], T[i], g), 2) - held(k, T[i], g, 2) for i, k in enumerate("PN")), f, t))
        m = max(d, key=lambda x: abs(x[0])); ch[name] = dict(big([x[0] for x in d]), changes=len(d), worst="%s to %s" % m[1:])
    out["weight_change"] = ch
    z = np.array([y("size P %.2f" % g) + y("size N %.2f" % g) for g in SIZES]); u, w = st(z).real, st(z).imag; far = []
    for r in range(EXTRA):
        q = [rows["changing sizes %s row %d" % (k, r + 1)] for k in "PN"]; Z = st(q[0]["y"][e, 1:] + q[1]["y"][e, 1:]); i = np.rint(np.array(q[0]["g"][1:]) / 0.05).astype(int); far.append((float(np.abs(Z.real - u[i]).max()), float(np.abs(Z.imag - w[i]).max()), float(np.sqrt(((Z.real - u[i]) ** 2).mean()))))
    out["clock_sizes"] = dict(g=SIZES, u=[float(x) for x in u], w=[float(x) for x in w], changing_largest_difference=max(far[0][:2]), changing_largest_along=far[0][0], changing_largest_across=far[0][1], changing_over_4_rows=dict(largest_along=max(x[0] for x in far), largest_across=max(x[1] for x in far), rms_along=float(np.sqrt(np.mean([x[2] ** 2 for x in far])))))
    inner = []
    for o in OUTER:
        b = {k + lv: y("inner only %s%s outer %.2f" % (k, lv, o)) for k in "PN" for lv in "HL"}; x = R.axis(b); q = [rows["inner only %s%s outer %.2f" % (k, lv, o)] for k in "PN" for lv in "HL"]
        inner.append(dict(outer_level=o, step_fraction=x["step"] / s, angle_deg=float((np.degrees(x["theta"] - th) + 180) % 360 - 180), zeros={k: list(v) for k, v in x["zeros"].items()}, sizes={k: abs(v) for k, v in b.items()}, speed=max(r["umax"] for r in q), density_min=min(r["hmin"] for r in q)))
    out["inner_only"] = inner; full = [r for r in rows.values() if not r["tag"].startswith("inner only")]; out["speed"], out["density_min"] = max(r["umax"] for r in full), min(r["hmin"] for r in full); out["arm_rows"] = len(rows); out["rows_lost"] = sum(r["lost"] for r in rows.values())
    out["other_read_ends"] = []
    for k in (0, 2):
        b = {q + lv: complex(rows["held %s%s g+1" % (q, lv)]["y"][k, 3]) for q in "PN" for lv in "HL"}; x = R.axis(b); out["other_read_ends"].append(dict(read_end=A.READS[k], step=x["step"], theta_deg=float(np.degrees(x["theta"]))))
    return out


def inverse(u, g):
    """G: size of the clock for a wanted u, monotone cubic interpolation (scipy's PchipInterpolator) through the points (u_k, g_k)"""
    from scipy.interpolate import PchipInterpolator
    assert (np.diff(u) > 0).all(); return PchipInterpolator(np.array(u), np.array(g))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "run":
        W.pool(tasks(), 3)
    elif what == "read":
        d = [read(fr) for fr in A.FR]; W.dump(dict(code="first", made_by="driver", time=now(), T0=d), os.path.join(HERE, "t0_first.json"), indent=1); print(json.dumps(d, indent=1))
    elif what == "freeze":
        f = os.path.join(HERE, "table8.json"); T = {}
        for x in W.jload(HERE, "t0_first.json")["T0"]:
            fr = "%.2f" % x["friction_ps"]; c = x["clock_sizes"]; G = inverse(c["u"], c["g"]); T[fr] = dict(clock=x["clock"], step=x["step"], theta_deg=x["theta_deg"], g=c["g"], u=c["u"], w=c["w"], g_1=float(G(1 / 3)), g_2=float(G(2 / 3)), u_of_one_third=float(np.interp(1 / 3, c["g"], c["u"])))
        d = dict(what="u(g) of a held +1 cell (PLAN8, 2.1 d): along the axis of T0, in steps of T0; the inverse G is scipy's PchipInterpolator through the points (u_k, g_k)", code="first", tables=T)
        if os.path.exists(f):
            o = W.jload(f); o.pop("frozen_at"); assert o == json.loads(json.dumps(d)), "table8.json is there with other numbers"; print("table8.json is there with the same numbers")
        else:
            W.dump(dict(d, frozen_at=now()), f, indent=1)
        print("table8.json sha256", W.sha(f), "frozen", W.jload(f)["frozen_at"], {k: (v["g_1"], v["g_2"]) for k, v in T.items()})
