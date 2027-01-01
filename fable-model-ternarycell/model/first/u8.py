# -*- coding: utf-8 -*-
"""Set U, unequal arms (PLAN8, 2.3), first code.  Written 27 December 2026.
usage:  u8.py table      (a) held arms with every length error: rows\\U-85\\table_*.json, rows\\U-40\\table_*.json
        u8.py trim       (b) the shift d of the inner S gate that brings a zero cell with one unequal arm back to zero: rows\\U-..\\trim<round>_*.json
        u8.py count      (a), (b) and (c) read and counted: u_first.json      (the counted rows are run by  sets8.py run U-85:test_n1 U-40:test_n1)
Axis and step everywhere: those of the set R-SG of the same friction time (cut8_R-SG-..json).  Held rows: 4 slots with the same factor and levels, read in slot 3 (the third counted slot)."""
import os
import sys

import numpy as np

import reader8 as R
import rows8 as W
import sets8 as T
from rows8 import A, HERE, now

EPS = [float(x) for x in A.V8["sets"][5]["eps_values"]]; LO, HI = (float(x) for x in A.V8["sets"][5]["trim_range"]); NAME = {"0.85": "U-85", "0.40": "U-40"}; SCAN = [round(LO + (HI - LO) * i / 20, 4) for i in range(21)]; BASE = {k: A.SETS_LV[k]["Si"] for k in "HL"}
assert A.V8["sets"][5]["name"] == "U-85" and EPS == [-0.02, -0.01, 0.0, 0.01, 0.02]
held = lambda s, what, kind, lv, eps, g, d=0.0: W.spec(s, what, kind, lv * 4, [float(g)] * 4, "0.85" if s == "U-85" else "0.40", eps=eps, tag="%s%s eps %+.2f g %+d d %+.10f" % (kind, lv, eps, g, d), **({} if d == 0 else {"lv0": dict(A.SETS_LV["L"], Si=BASE["L"] + d), "lv1": dict(A.SETS_LV["H"], Si=BASE["H"] + d)}))


def stored(s, what):
    return {r["tag"]: r for r in W.read_set(s, what)}


def run_table():
    W.pool([(os.path.join(W.ROWS, s, "table_e%+.2f.json" % e), [held(s, "table", k, lv, e, g) for k in "PN" for lv in "HL" for g in (1, -1)], {}) for s in NAME.values() for e in EPS], 3)


def trim_rows(s, what, want):
    """runs held rows of arm P for a list of (eps, level set, d) that are not there yet and returns y at the read end"""
    have = stored(s, what); todo = {}
    for e, lv, d in want:
        x = held(s, what, "P", lv, e, 1, d)
        if x["tag"] not in have:
            todo.setdefault(e, []).append(x)
    n = len(W.files(s, what)); tasks = []
    for e, sp in todo.items():
        for i in range(0, len(sp), W.BATCH):
            n += 1; tasks.append((os.path.join(W.ROWS, s, "%s_%03d.json" % (what, n)), sp[i:i + W.BATCH], {}))
    W.pool(tasks, 3); have = stored(s, what)
    return [have[held(s, what, "P", lv, e, 1, d)["tag"]] for e, lv, d in want]


def trims(fr):
    """for every eps_P and both zero cells: d (None if there is no zero in the range), and the rows at that d"""
    from scipy.interpolate import PchipInterpolator
    from scipy.optimize import brentq
    s = NAME[fr]; ax = T.axis_of(T.S[s]); st = lambda z: z * np.exp(-1j * ax["theta"]) / ax["step"]; tab = stored(s, "table"); yN = {lv: complex(tab[held(s, "table", "N", lv, 0.0, 1)["tag"]]["y"][A.RE, 3]) for lv in "HL"}; cases = [(e, lv) for e in EPS if e for lv in "HL"]
    rows = trim_rows(s, "trim", [(e, lv, d) for e, lv in cases for d in SCAN]); V = {c: [float(st(complex(r["y"][A.RE, 3]) + yN[c[1]]).real) for r in rows[i * len(SCAN):(i + 1) * len(SCAN)]] for i, c in enumerate(cases)}; pts = {c: dict(zip(SCAN, V[c])) for c in cases}; d_of = {}
    for rnd in range(6):                                              # zero of a monotone-cubic curve through the points that are there; the point it names is run and joins them
        ask = []
        for c in cases:
            x = sorted(pts[c]); y = [pts[c][k] for k in x]; ch = [i for i in range(len(x) - 1) if y[i] == 0 or y[i] * y[i + 1] < 0]
            if not ch:
                d_of[c] = None; continue
            i = min(ch, key=lambda k: min(abs(x[k]), abs(x[k + 1]))); f = PchipInterpolator(x, y); z = float(brentq(f, x[i], x[i + 1], xtol=1e-14)); z = round(z, 10); d_of[c] = z          # the zero closest to d = 0
            if z not in pts[c]:
                ask.append((c[0], c[1], z))
        if not ask:
            break
        for (e, lv, d), r in zip(ask, trim_rows(s, "trim", ask)):
            pts[e, lv][d] = float(st(complex(r["y"][A.RE, 3]) + yN[lv]).real)
        if max(abs(pts[e, lv][d]) for e, lv, d in ask) < 1e-9:
            break
    need = [(e, o, d_of[e, lv]) for e, lv in cases if d_of[e, lv] is not None for o in "HL"]; trim_rows(s, "trim", need); return d_of, pts, yN


def run_trim():
    for fr in NAME:
        print(fr, trims(fr)[0], flush=True)


def drawn(fr, Y, st, spread, reads=400000, seed=39000000500):
    """arithmetic from the table of (a), no run: made-up rows of K cells with trits, signs and length errors drawn as in the plan, and a Gaussian number of the measured spread added; what share of the reads would be wrong"""
    s = T.S[NAME[fr]]; rng = np.random.default_rng(seed); out = []; E = {(k, lv, g): np.array([st(Y[k, lv, e, g]) for e in EPS]).real for k in "PN" for lv in "HL" for g in (1, -1)}
    n = 64 * 6250; t = rng.integers(-1, 2, n); hi = np.zeros(n, bool); z = t == 0; block = z.reshape(-1, 16); hi = ((np.cumsum(block, 1) - 1) % 2 == 0).ravel(); eps = rng.choice(5, (n, 2), p=s.p); q = 2 * rng.integers(0, 2, (n, 16)) - 1; v = np.zeros((n, 16))
    for i, k in enumerate("PN"):
        h = T.at_high(k, t, hi)
        for lv, m in (("H", h), ("L", ~h)):
            for g in (1, -1):
                pick = m[:, None] & (q == g); v += np.where(pick, E[k, lv, g][eps[:, i]][:, None], 0.0)
    noise = spread * rng.standard_normal((n, 16)); c = t[:, None] * q; e0 = v - c
    for K in (1, 2, 4, 8, 16, 32, 64):
        a, b = R.runs(e0, K), R.runs(e0 + noise, K); out.append(dict(K=K, reads=int(a.size), rows=int(len(a)), rms_noise_free=float(np.sqrt((a ** 2).mean())), rms_with_noise=float(np.sqrt((b ** 2).mean())), wrong_plain_noise_free=float((np.abs(a) >= 0.5).mean()), wrong_parity_noise_free=float((np.abs(a) >= 1).mean()), wrong_plain_with_noise=float((np.abs(b) >= 0.5).mean()), wrong_parity_with_noise=float((np.abs(b) >= 1).mean())))
    return out


def count():
    table, cells, trim, counted = [], [], [], []
    for fr, s in NAME.items():
        ax = T.axis_of(T.S[s]); st = lambda z: z * np.exp(-1j * ax["theta"]) / ax["step"]; tab = stored(s, "table"); Y = {}
        for e in EPS:
            for k in "PN":
                for lv in "HL":
                    for g in (1, -1):
                        r = tab[held(s, "table", k, lv, e, g)["tag"]]; y = complex(r["y"][A.RE, 3]); Y[k, lv, e, g] = y; table.append(dict(friction_ps=A.FR[fr]["ps"], kind=k, level_set=lv, eps=e, g=g, y=[y.real, y.imag], speed=r["umax"], density_min=r["hmin"], lost=r["lost"]))
        for eP in EPS:
            for eN in EPS:
                for name, (p, n) in {"+1": "HL", "-1": "LH", "0 zero-high": "HH", "0 zero-low": "LL"}.items():
                    for g in (1, -1):
                        z = st(Y["P", p, eP, g] + Y["N", n, eN, g]); cells.append(dict(friction_ps=A.FR[fr]["ps"], eps_P=eP, eps_N=eN, trit=name, g=g, v=float(z.real), w=float(z.imag)))
        d_of, pts, yN = trims(fr); tr = stored(s, "trim"); at = lambda lv, e, d: tr[held(s, "trim", "P", lv, e, 1, d)["tag"]]
        for (e, lv), d in d_of.items():
            x = dict(friction_ps=A.FR[fr]["ps"], eps_P=e, zero="zero-high" if lv == "H" else "zero-low", d=d, v_untrimmed=float(st(Y["P", lv, e, 1] + yN[lv]).real), w_untrimmed=float(st(Y["P", lv, e, 1] + yN[lv]).imag))
            if d is None:
                x.update(w_left=None, speed=None, density_min=None, v_plus_cell=None, v_minus_cell=None, v_at_the_ends_of_the_range=[pts[e, lv][LO], pts[e, lv][HI]])
            else:
                H, L = at("H", e, d), at("L", e, d); own = H if lv == "H" else L; z = lambda r, o: st(complex(r["y"][A.RE, 3]) + yN[o]); other = d_of[e, "L" if lv == "H" else "H"]
                x.update(v_left=float(z(own, lv).real), w_left=float(z(own, lv).imag), speed=own["umax"], density_min=own["hmin"], v_plus_cell=float(z(H, "L").real), v_minus_cell=float(z(L, "H").real), w_plus_cell=float(z(H, "L").imag), w_minus_cell=float(z(L, "H").imag), v_untrimmed_plus_cell=float(st(Y["P", "H", e, 1] + yN["L"]).real), v_untrimmed_minus_cell=float(st(Y["P", "L", e, 1] + yN["H"]).real), d_of_the_other_zero_cell=other)
            trim.append(x)
        X = T.arrays(T.S[s], "test_n1")
        if X is None:
            continue
        g = X["g"].astype(int); y0 = np.zeros_like(X["y"])            # the same reads without noise from the table
        for i, k in enumerate("PN"):
            for m in range(len(y0)):
                e = float(X["eps"][m, i]); y0[m, i] = [Y[k, "H" if h else "L", e, int(q)] for h, q in zip(X["high"][m, i], g[m])]
        size = "full" if X["groups"] >= T.S[s].size["full"]["test_n1"] else "base"; per = []
        for K in T.S[s].Ks:
            if K > (32 if size == "full" else 16):
                continue
            r, n = R.count(X["y"], X["t"], X["q"], ax, K, y0=y0), R.count(y0, X["t"], X["q"], ax, K); pack = lambda q, scale: dict(noise_scale=scale, groups=X["groups"], reads=q["reads"], wrong_plain=q["wrong_plain"], wrong_parity=q["wrong_parity"], mean_v_minus_c=q["mean"], rms_v_minus_c=q["rms"], largest_abs_v_minus_c=q["largest"], lowest_right_plain=q["lowest_right_plain"], lowest_right_parity=q["lowest_right_parity"])
            per.append(dict(K=K, tests=[dict(pack(r, 1), speed_with_noise=float(X["umax"].max()), density_min_with_noise=float(X["hmin"].min()))], noise_free=dict(pack(n, 0), **{"from": "table"}), spread_of_the_noise=r["spread"], works=bool(not n["wrong_parity"] and not r["wrong_parity"] and not X["lost"].any())))
        arith = drawn(fr, Y, st, per[0]["spread_of_the_noise"])
        counted.append(dict(name=s, from_the_table_with_random_draws=arith, independent_rows_of_16=X["groups"], friction_ps=A.FR[fr]["ps"], clock=A.FR[fr]["clock"], weights="resident", input="sign", size=size, theta_deg=float(np.degrees(ax["theta"])), step=ax["step"], axis_from=T.S[s].axis_of, arm_rows=X["rows"], rows_lost=int(X["lost"].sum()), seconds_per_arm_row=X["seconds"] / X["rows"], eps_of_the_arms={"%+.2f" % e: int((X["eps"] == e).sum()) for e in EPS}, eps_rms=float(np.sqrt((X["eps"] ** 2).mean())), per_K=per))
    U = dict(table=table, cells=cells, trim=trim, counted=counted); W.dump(dict(code="first", made_by="driver", time=now(), U=U), os.path.join(HERE, "u_first.json"), indent=1); return U


def show(U):
    for c in U["counted"]:
        print("%s (%s): arm rows %d, lost %d, length errors %s" % (c["name"], c["size"], c["arm_rows"], c["rows_lost"], c["eps_of_the_arms"]))
        for p in c["per_K"]:
            t, n = p["tests"][0], p["noise_free"]; print("  K %2d: with noise wrong %d plain, %d parity of %d, mean %+.4f rms %.4f largest %.4f | from the table wrong %d and %d, mean %+.4f rms %.4f | spread of the noise %.4f" % (p["K"], t["wrong_plain"], t["wrong_parity"], t["reads"], t["mean_v_minus_c"], t["rms_v_minus_c"], t["largest_abs_v_minus_c"], n["wrong_plain"], n["wrong_parity"], n["mean_v_minus_c"], n["rms_v_minus_c"], p["spread_of_the_noise"]))
        for p in c["from_the_table_with_random_draws"]:
            print("  arithmetic, K %2d: rms %.4f without and %.4f with noise; share of wrong reads plain %.2e and %.2e, parity %.2e and %.2e (%d reads of %d rows)" % (p["K"], p["rms_noise_free"], p["rms_with_noise"], p["wrong_plain_noise_free"], p["wrong_plain_with_noise"], p["wrong_parity_noise_free"], p["wrong_parity_with_noise"], p["reads"], p["rows"]))
    for x in U["trim"]:
        print(x)


if __name__ == "__main__":
    w = sys.argv[1]
    if w == "table":
        run_table()
    elif w == "trim":
        run_trim()
    elif w == "count":
        show(count())
