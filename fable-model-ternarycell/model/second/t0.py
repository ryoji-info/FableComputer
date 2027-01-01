# -*- coding: utf-8 -*-
"""T0 (PLAN8.md, 2.1): systematic checks without noise, both friction times, double precision; and the mirror test (ii) of 2.7.

    t0.py run [workers]     arm rows -> raw\\t0_<part>_<friction>.json
    t0.py read              t0.json (entries of the result file, the table of clock sizes), logs\\t0.md, table_sizes.json (for sets B2 and A8)
Rows of 4 slots: slot 0 is not counted, slots 1, 2, 3 are; "the third counted slot" is slot 3.  Held rows: the same clock factor in every slot, slot 0 included.
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import itertools
import json
import math
import os
import sys
import time

import numpy as np

import arms8 as A

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "raw"); say = A.say; FR = (0.85, 0.40); SIZES = [round(0.05 * i, 2) for i in range(21)]; ST = ("PH", "PL", "NH", "NL")
CELL = {"+1": ("PH", "NL"), "-1": ("PL", "NH"), "0 zero-high": ("PH", "NH"), "0 zero-low": ("PL", "NL")}                                        # the two arms of a cell
RAND = {0.85: 8900000085, 0.40: 8900000040}                                                                                                  # seeds of the row of random sizes


def rows(f):
    s = lambda x, n=4: x[1] * n; held = [A.spec(x[0], s(x), [g] * 4, f, test="held", state=x) for g in (1.0, -1.0) for x in ST]; hist = [A.spec(x[0], s(x), [1.0] + list(h), f, test="history", state=x, code=c) for c, v in (("on_off", (0.0, 1.0)), ("sign", (-1.0, 1.0))) for h in itertools.product(v, repeat=3) for x in ST]
    change = [A.spec(k, a * 3 + b, [g] * 4, f, test="change", before=k + a, state=k + b) for g in (1.0, -1.0) for k in "PN" for a, b in (("H", "L"), ("L", "H"))]; size = [A.spec(x[0], s(x), [g] * 4, f, test="size", state=x) for g in SIZES for x in ST]
    r = [1.0] + [SIZES[i] for i in np.random.default_rng([RAND[f], 8]).integers(0, 21, 16)]; rand = [A.spec(x[0], s(x, 17), r, f, test="random sizes", state=x) for x in ST]; inner = [A.spec(k, ("H" if i > 0 else "L") * 4, [1.0] * 4, f, inner=[i] * 4, outer=[o] * 4, test="inner only", state=k + ("H" if i > 0 else "L"), outer_level=o) for o in (0.2, 0.6, 1.0) for k in "PN" for i in (1.0, -0.2)]
    return dict(held=held, history=hist, change=change, size=size, random=rand, inner=inner)


def jobs():
    out = []
    for f in FR:
        r = rows(f)
        for name in ("held", "change", "inner", "history", "size", "random"):
            x = r[name]
            for i in range(0, len(x), 32):
                out.append((os.path.join(RAW, "t0_%s_%d_%d.json" % (name, 100 * f, i // 32 + 1)), x[i:i + 32], "f8", dict(what="T0, " + name)))
    return sorted(out, key=lambda j: -len(j[1]) * len(j[1][0]["g"]))


def get(f):
    import glob
    out = {}
    for name in ("held", "change", "inner", "history", "size", "random"):
        g = sorted(glob.glob(os.path.join(RAW, "t0_%s_%d_*.json" % (name, 100 * f)))); out[name] = [r for x in g for r in A.load(x)["rows"]]
    return out


def read():
    recs, P, tab = [], [], {}; p = P.append
    for f in FR:
        D = get(f); Y = lambda r: r["y"][:, A.MAIN]; held = {(r["state"], r["g"][0]): Y(r) for r in D["held"]}
        a = {x: np.mean([held[x, g][1:] / g for g in (1.0, -1.0)]) for x in ST}; S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2; th, s = float(np.angle(S)), float(abs(S)); t = lambda z: np.asarray(z) * np.exp(-1j * th) / s; pair = lambda z: [float(np.max(np.abs(np.real(z)))), float(np.max(np.abs(np.imag(z))))]
        q = dict(friction_ps=f, clock=A.CLOCK[f], step=s, theta_deg=math.degrees(th), a={k: [v.real, v.imag] for k, v in a.items()}, zeros=dict(H=[float(t(a["PH"] + a["NH"]).real), float(t(a["PH"] + a["NH"]).imag)], L=[float(t(a["PL"] + a["NL"]).real), float(t(a["PL"] + a["NL"]).imag)]), what_step="S from the held rows with g = +1 and g = -1, slots 1 to 3")
        # (a) mirror
        q["mirror"] = {X: float(np.abs(held["N" + X, 1.0][1:] + held["P" + X, 1.0][1:]).max() / s) for X in "HL"}; q["sign_of_the_clock"] = {x: float(np.abs(held[x, 1.0][1:] + held[x, -1.0][1:]).max() / s) for x in ST}; q["slot_to_slot_held"] = {x: float(max(abs(held[x, 1.0][i] - held[x, 1.0][j]) for i in (1, 2, 3) for j in (1, 2, 3)) / s) for x in ST}
        # (b) histories
        q["histories"] = {}
        for c in ("on_off", "sign"):
            d = []; worst = None
            for r in [r for r in D["history"] if r["code"] == c]:
                g = r["g"][3]; e = complex(t(Y(r)[3] - (0.0 if g == 0 else held[r["state"], g][3]))); d.append(e)
                if worst is None or abs(e) > worst[0]:
                    worst = (abs(e), r["state"], r["g"][1:])
            u, v = pair(d); q["histories"][c] = dict(largest_along=u, largest_across=v, largest_size=float(max(abs(x) for x in d)), rows=len(d), worst=dict(state=worst[1], g=worst[2]))
        # (c) a weight that changes: the arms' own first slot after the change, put together to cells
        ch = {(r["before"], r["state"], r["g"][0]): Y(r)[3] for r in D["change"]}
        for x in ST:
            for g in (1.0, -1.0):
                ch[x, x, g] = held[x, g][3]
        q["weight_change"] = {}
        for g, name in ((1.0, "g_plus"), (-1.0, "g_minus")):
            d = {(u, v): complex(t(sum(ch[a_, b_, g] - held[b_, g][3] for a_, b_ in zip(CELL[u], CELL[v])))) for u in CELL for v in CELL}; w = max(d, key=lambda k: abs(d[k])); u, v = pair(list(d.values())); q["weight_change"][name] = dict(largest_along=u, largest_across=v, pairs=len(d), worst=dict(before=w[0], after=w[1], along=d[w].real, across=d[w].imag))
        # (d) clock sizes
        sz = {(r["state"], r["g"][0]): Y(r)[3] for r in D["size"]}; T = {c: np.array([complex(t(sz[x, g] + sz[y, g])) for g in SIZES]) for c, (x, y) in CELL.items()}; rnd = {r["state"]: Y(r) for r in D["random"]}; g = D["random"][0]["g"]; dv = {c: np.array([complex(t(rnd[x][k] + rnd[y][k])) - T[c][SIZES.index(g[k])] for k in range(1, 17)]) for c, (x, y) in CELL.items()}
        q["clock_sizes"] = dict(g=SIZES, u=[float(x.real) for x in T["+1"]], w=[float(x.imag) for x in T["+1"]], changing_largest_difference=float(np.abs(dv["+1"]).max()), changing_largest_along=pair(dv["+1"])[0], changing_largest_across=pair(dv["+1"])[1], changing_g=g, other_cells={c: dict(u=[float(x.real) for x in T[c]], w=[float(x.imag) for x in T[c]], changing_largest_difference=float(np.abs(dv[c]).max())) for c in ("-1", "0 zero-high", "0 zero-low")})
        # (e) the weight on the inner S gate alone
        q["inner_only"] = []
        for o in (0.2, 0.6, 1.0):
            b = {r["state"]: Y(r)[1:].mean() for r in D["inner"] if r["outer_level"] == o}; S1 = ((b["PH"] + b["NL"]) - (b["PL"] + b["NH"])) / 2; e = lambda z: [float(t(z).real), float(t(z).imag)]; x = [r for r in D["inner"] if r["outer_level"] == o]
            q["inner_only"].append(dict(outer_level=o, step_fraction=float(abs(S1) / s), angle_deg=float(math.degrees(np.angle(S1) - th)), zeros=dict(H=e(b["PH"] + b["NH"]), L=e(b["PL"] + b["NL"])), a={k: [v.real, v.imag] for k, v in b.items()}, speed=max(r["umax"] for r in x), density_min=min(r["density_min"] for r in x)))
        every = [r for k in ("held", "history", "change", "size", "random") for r in D[k]]; q["speed"] = max(r["umax"] for r in every); q["density_min"] = min(r["density_min"] for r in every); q["rows"] = len(every) + len(D["inner"]); q["rows_lost"] = sum(r["lost"] for r in every + D["inner"]); recs.append(q)
        from scipy.interpolate import PchipInterpolator
        u = np.array(q["clock_sizes"]["u"]); assert (np.diff(u) > 0).all(), "u does not rise everywhere"; inv = PchipInterpolator(u, SIZES); tab["%.2f" % f] = dict(g=SIZES, u=q["clock_sizes"]["u"], w=q["clock_sizes"]["w"], u_at_0=float(u[0]), g_1=float(inv(1 / 3)), g_2=float(inv(2 / 3)))
    fn = os.path.join(HERE, "table_sizes.json"); body = dict(code="second", what="table of clock sizes of PLAN8.md 2.1 (d): u(g), w(g) of a +1 cell, held, slot 3, in steps of T0; g_1 and g_2 with u = 1/3 and 2/3 by monotone (PCHIP) interpolation of g over u", tables=tab)
    if os.path.exists(fn):
        old = json.load(open(fn, encoding="utf-8")); assert {k: v for k, v in old.items() if k != "written"} == json.loads(json.dumps(body)), "the stored table is another one"
    else:
        json.dump(dict(body, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w"), indent=1)
    h = A.sha(fn); w = json.load(open(fn))["written"]; json.dump(dict(T0=recs, tables=dict(clock_sizes=dict(file="table_sizes.json", sha256=h, written=w, **tab))), open(os.path.join(HERE, "t0.json"), "w"), indent=1, allow_nan=False)
    e2 = lambda x: "%.1e" % x
    p("### T0: step, axis, zeros, mirror, histories, a weight that changes (all without noise; numbers in steps unless said)\n\n| what | 0.85 ps, clock 0.260 | 0.40 ps, clock 0.375 |\n|---|---|---|"); L = lambda name, fn: p("| %s | %s |" % (name, " | ".join(fn(q) for q in recs)))
    L("step s, angle theta (deg)", lambda q: "%.5f, %.3f" % (q["step"], q["theta_deg"])); L("zeros o_H; o_L (along, across)", lambda q: "%+.1e, %+.1e; %+.1e, %+.1e" % (*q["zeros"]["H"], *q["zeros"]["L"])); L("(a) mirror: largest size of y_N + y_P, H; L", lambda q: "%s; %s" % (e2(q["mirror"]["H"]), e2(q["mirror"]["L"]))); L("the same arm with g = -1 against g = +1: largest size of the sum", lambda q: e2(max(q["sign_of_the_clock"].values()))); L("held arm, difference between slots 1, 2, 3 (14.49 carrier periods per slot)", lambda q: e2(max(q["slot_to_slot_held"].values())))
    for c, n in (("on_off", "(b) histories, burst on or off: largest difference along; across"), ("sign", "(b) histories, sign of the burst: along; across")):
        L(n, lambda q: "%s; %s (worst: %s, g = %s)" % (e2(q["histories"][c]["largest_along"]), e2(q["histories"][c]["largest_across"]), q["histories"][c]["worst"]["state"], ", ".join("%g" % x for x in q["histories"][c]["worst"]["g"])))
    for c, n in (("g_plus", "(c) first slot after a change of the trit, g = +1: along; across"), ("g_minus", "(c) the same, g = -1: along; across")):
        L(n, lambda q: "%s; %s (worst: %s to %s)" % (e2(q["weight_change"][c]["largest_along"]), e2(q["weight_change"][c]["largest_across"]), q["weight_change"][c]["worst"]["before"], q["weight_change"][c]["worst"]["after"]))
    L("(d) sizes changing at random against the held table: along; across", lambda q: "%s; %s" % (e2(q["clock_sizes"]["changing_largest_along"]), e2(q["clock_sizes"]["changing_largest_across"]))); L("g_1 (u = 1/3); g_2 (u = 2/3)", lambda q: "%.4f; %.4f" % (tab["%.2f" % q["friction_ps"]]["g_1"], tab["%.2f" % q["friction_ps"]]["g_2"])); L("largest speed, lowest density of all rows at the plan's levels", lambda q: "%.4f, %.4f" % (q["speed"], q["density_min"])); L("arm rows (lost)", lambda q: "%d (%d)" % (q["rows"], q["rows_lost"]))
    p("\n### T0 (d): the table of clock sizes, a +1 cell held (slot 3): u along, w across, in steps\n\n| g | u, w at 0.85 ps | u, w at 0.40 ps | zero-high and zero-low cells: largest size at 0.85; 0.40 ps |\n|---|---|---|---|")
    for i, g in enumerate(SIZES):
        c = [q["clock_sizes"] for q in recs]; z = [max(math.hypot(x["other_cells"][k]["u"][i], x["other_cells"][k]["w"][i]) for k in ("0 zero-high", "0 zero-low")) for x in c]; p("| %.2f | %.4f, %+.4f | %.4f, %+.4f | %s; %s |" % (g, c[0]["u"][i], c[0]["w"][i], c[1]["u"][i], c[1]["w"][i], e2(z[0]), e2(z[1])))
    p("\n### T0 (e): the weight on the inner S gate alone (both outer gates held at one level)\n\n| friction (ps) | outer level | step over s | angle against theta (deg) | zeros o_H; o_L (along, across) | largest speed, lowest density |\n|---|---|---|---|---|---|")
    for q in recs:
        for x in q["inner_only"]:
            p("| %.2f | %+.2f | %.4f | %+.2f | %+.1e, %+.1e; %+.1e, %+.1e | %.4f, %.4f |" % (q["friction_ps"], x["outer_level"], x["step_fraction"], x["angle_deg"], *x["zeros"]["H"], *x["zeros"]["L"], x["speed"], x["density_min"]))
    p("\nTable of clock sizes: `table_sizes.json`, written %s, SHA-256 %s." % (w, h)); t = "\n".join(P); open(os.path.join(HERE, "logs", "t0.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    A.pool(jobs(), int(sys.argv[2]) if len(sys.argv) > 2 else 3) if sys.argv[1] == "run" else read()
