# -*- coding: utf-8 -*-
"""Counts of the analogue unit (Q1, Q2, Q3, Q3G, Q3S) and of the stored state (ACC, SER) from the stored rows; no card.  Lane B, stage C part 2.

    c2_count.py            everything stored -> c2_result3_second.json (part 1's file unchanged + the sets ACC, SER + "analogue"), logs\\c2_analogue.md, logs\\c2_state.md
Definitions: PLAN3.md 2.3, 2.4, amendments A1, A2, A4, A5, A6; heads of c2_analogue.py and c2_state.py.  Standard deviations: of all reads (divided by their number).
Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import sys
import time

import numpy as np

import arms4 as A
import c2_analogue as Q
import c2_state as S
import c2_tables as TB
import ladder as R

HERE = os.path.dirname(os.path.abspath(__file__)); SLOT = R.SLOT; say = A.say; RE = 42.864
num = lambda x: None if x is None or not np.isfinite(x) else float(x)
phi = lambda z: 0.5 * math.erfc(-z / math.sqrt(2))


def readable(row):
    """[slot]: the read end 42.864 of the slot lies before the loss of the row"""
    n = len(row["lam"]); la = row["lost_at"]; return np.isfinite(row["y"][:, 1]) & (np.ones(n, bool) if la is None else np.arange(n) * SLOT + RE <= la - 0.05)


# ================================================================ analogue unit
def analogue_rows(D, name, ci, variant, scale):
    """groups of a case as arrays, or None if a row is missing: x[g][arm][slot], y complex, counted, pass number, ok"""
    q = Q.kind_of(name); n = Q.Q1ROWS[scale] if q == "Q1" else math.ceil(Q.READS[q][scale] * len(Q.GRID[q]) ** 2 / (A.NSLOT - 1)); arms = "A" if q == "Q1" else "AB"
    rows = {(r["group"], r["arm"]): r for r in D.values() if r["set"] == name and r["case_index"] == ci and r["variant"] == variant and r["noise_scale"] == scale}
    if len(rows) != n * len(arms):
        return None
    G = [[rows[g, a] for a in arms] for g in range(n)]; d = dict(x=np.array([[r["x"] for r in g] for g in G]), y=np.array([[r["y"][:, 1] for r in g] for g in G]), counted=np.array([g[0]["counted"] for g in G], bool), ok=np.array([np.all([readable(r) for r in g], 0) for g in G]), lost=[r for g in G for r in g if r["lost"]], umax=max(r["umax"] for g in G for r in g), low=min(r["density_min"] for g in G for r in g), rows=G)
    if q != "Q1":
        d["no"] = np.array([g[0]["read_no"] for g in G]); assert all(g[0]["counted"] == g[1]["counted"] and g[0]["read_no"] == g[1]["read_no"] for g in G)
    return d


def read_pair(d, c):
    """v - v0 in units of v_unit, and the target y, of every slot"""
    z = np.tensordot(np.array(c["widths_over_W0"]), np.nan_to_num(d["y"]), (0, 1)); v = (z * np.exp(-1j * math.radians(c["theta_deg"]))).real; return (v - c["v0"]) / c["v_unit"], c["a"][0] * d["x"][:, 0] + c["sign_B"] * c["a"][1] * d["x"][:, 1]


def common(d, c, e, k):
    """what every entry of Q2 and Q3 gives beside its counts"""
    return dict(reads_planned=int(d["counted"].sum()), rows_lost=len(d["lost"]), v_unit=c["v_unit"], g=c["g"], G=c["G"], theta_deg=c["theta_deg"], v0=c["v0"], T=c["T"], mean_error=float(e[k].mean()), std_error=float(e[k].std()), largest_error=float(np.abs(e[k]).max()), speed=d["umax"], density_min=d["low"])


def per_point(d, k, y, s):
    """every point of the grid: its y, number of reads, mean and standard deviation of the read (v - v0)/v_unit"""
    P = {}
    for g, j in zip(*np.where(k)):
        P.setdefault((float(d["x"][g, 0, j]), float(d["x"][g, 1, j])), []).append((float(y[g, j]), float(s[g, j])))
    return [dict(x_A=p[0], x_B=p[1], y=v[0][0], reads=len(v), mean_read=float(np.mean([t[1] for t in v])), std_read=float(np.std([t[1] for t in v]))) for p, v in sorted(P.items())]


def noise_about_the_noise_free_read(L):
    """for every entry with noise: spread = root mean square of (read - read of the same point without noise), and the wrong outputs that normal noise of this spread about the noise-free reads would give on average"""
    k = lambda x: (x["friction_ps"], x["w"], x.get("sign_B"), x.get("grid"), x.get("arm"), x["variant"]); free = {k(x): {(p["x_A"], p["x_B"]): p["mean_read"] for p in x["per_point"]} for x in L if x["noise_scale"] == 0}
    for x in L:
        if x["noise_scale"] and k(x) in free:
            F = free[k(x)]; n = sum(p["reads"] for p in x["per_point"]); sg = math.sqrt(sum(p["reads"] * (p["std_read"] ** 2 + (p["mean_read"] - F[p["x_A"], p["x_B"]]) ** 2) for p in x["per_point"]) / n); w = 0.0
            for p in x["per_point"]:
                m, y = F[p["x_A"], p["x_B"]], p["y"]
                if "grid" in x:
                    T = x["T"]; w += p["reads"] * (phi((m - T) / sg) + phi((-T - m) / sg) if abs(y) <= T else phi((T - m) / sg) if y > 0 else phi((m + T) / sg))
                elif abs(y) > 1e-9:
                    w += p["reads"] * phi(-m / sg if y > 0 else m / sg)
            x["spread_about_the_noise_free_read"], x["wrong_expected_from_noise_free_read_and_spread"] = sg, w


def q3(D, C, name, ci, variant, scale):
    q = Q.kind_of(name); arm = Q.arm_of(name); f = Q.friction_of(name); w, sB = Q.CASE[q][ci]; d = analogue_rows(D, name, ci, variant, scale)
    if d is None:
        return None
    c = C[arm, f, w, sB, variant]; s, y = read_pair(d, c); T = c["T"]; k = d["counted"] & d["ok"]; true, got = (y > -T).astype(int) + (y > T), (s > -T).astype(int) + (s > T); bad = k & (true != got); e = s - y; miss = {}; reads = {}
    for g, j in zip(*np.where(k)):
        p = (float(d["x"][g, 0, j]), float(d["x"][g, 1, j])); reads[p] = reads.get(p, 0) + 1
        if bad[g, j]:
            miss.setdefault(p, []).append((int(true[g, j]), int(got[g, j]), int(d["no"][g, j])))
    first = k & (d["no"] < 8); sig = float(e[k].std()); near = np.minimum(np.abs(y - T), np.abs(y + T)); exp = float(sum(1 - (phi((T - v) / sig) - phi((-T - v) / sig) if t == 1 else phi((v - T) / sig) if t == 2 else phi((-T - v) / sig)) for v, t in zip(y[k], true[k]))) if sig > 0 and scale else 0.0
    out = dict(friction_ps=f, w=w, grid="%dx%d" % (len(Q.GRID[q]), len(Q.GRID[q])), variant=variant, arm=arm, noise_scale=scale, reads=int(k.sum()), wrong=int(bad.sum()), points=len(reads), first_8_per_point=dict(reads=int(first.sum()), wrong=int((bad & first).sum())),
               misses=[dict(x_A=p[0], x_B=p[1], y=c["a"][0] * p[0] + c["a"][1] * p[1], times=len(m), of_reads=reads[p], true_symbol=m[0][0], read_as=[x[1] for x in m], read_numbers=[x[2] for x in m]) for p, m in sorted(miss.items())], nearest_point_to_a_threshold=float(near[k].min()), wrong_expected_from_this_noise_alone=exp, **common(d, c, e, k))
    out["per_point"] = per_point(d, k, y, s); return out


def q2(D, C, name, ci, variant, scale):
    f = Q.friction_of(name); w, sB = Q.CASE["Q2"][ci]; d = analogue_rows(D, name, ci, variant, scale)
    if d is None:
        return None
    c = C["A85", f, w, sB, variant]; s, y = read_pair(d, c); zero = np.abs(y) < 1e-9; k = d["counted"] & d["ok"]; e = s - y; u = k & ~zero; right = (s > 0) == (y > 0); near = u & (np.abs(y) < 0.02); far = u & ~near; bad = u & ~right; pts = lambda m: len({(a, b) for a, b in zip(d["x"][:, 0][m], d["x"][:, 1][m])}); miss = {}
    for g, j in zip(*np.where(bad)):
        p = (float(d["x"][g, 0, j]), float(d["x"][g, 1, j]), float(y[g, j])); miss[p] = miss.get(p, 0) + 1
    return dict(friction_ps=f, w=w, sign_B=sB, variant=variant, noise_scale=scale, points_counted=pts(u), reads=int(u.sum()), right=int((u & right).sum()), near_zero=dict(points=pts(near), reads=int(near.sum()), right=int((near & right).sum())), others=dict(points=pts(far), reads=int(far.sum()), right=int((far & right).sum())),
                largest_abs_y_of_a_miss=float(np.abs(y[bad]).max()) if bad.any() else None, misses=[dict(x_A=p[0], x_B=p[1], y=p[2], times=n) for p, n in sorted(miss.items(), key=lambda t: abs(t[0][2]))], reads_at_y_zero_not_counted=int((k & zero).sum()), per_point=per_point(d, k, y, s), **common(d, c, e, k))


def fit(x, n, m):
    """maximum likelihood of a normal distribution function: share of reads above the threshold = Phi((x - place)/width); n reads, m above"""
    from scipy.optimize import minimize
    from scipy.special import log_ndtr
    f = lambda p: -float(np.sum(m * log_ndtr((x - p[0]) / math.exp(p[1])) + (n - m) * log_ndtr(-(x - p[0]) / math.exp(p[1])))); i = int(np.argmin(np.abs(m / n - 0.5))); best = min((minimize(f, [x[i], math.log(s)], method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-9, maxiter=4000)) for s in (0.01, 0.02, 0.04, 0.08)), key=lambda r: r.fun); return float(best.x[0]), float(math.exp(best.x[1]))


def q1(D, C, name, scale):
    f = Q.friction_of(name); d = analogue_rows(D, name, 0, "corrected", scale)
    if d is None:
        return None
    c = C["Q1", f]; t = TB.Tables()["A85", 1.0, f]; k = d["counted"] & d["ok"]; y = np.nan_to_num(d["y"][:, 0]); x = d["x"][:, 0]; u = t.u(y); v = (y * np.exp(-1j * math.radians(c["theta_deg"]))).real; e = u - x; per = []; th = []
    for X in Q.X21:
        m = k & (np.abs(x - X) < 1e-9); per.append(dict(x=X, reads=int(m.sum()), mean_u=float(u[m].mean()), std_u=float(u[m].std()), mean_u_minus_x=float(e[m].mean()), std_u_minus_x=float(e[m].std())) if m.any() else dict(x=X, reads=0, mean_u=None, std_u=None, mean_u_minus_x=None, std_u_minus_x=None))
    n = np.array([p["reads"] for p in per], float); X = np.array(Q.X21)
    for r, h in zip(c["thresholds_in_M"], c["thresholds"]):
        a = np.array([int((k & (np.abs(x - z) < 1e-9) & (v > h)).sum()) for z in Q.X21], float); share = a / np.maximum(n, 1); on = int(((share > 0.02) & (share < 0.98)).sum()); q = fit(X, n, a) if on >= 3 else (None, None); th.append(dict(r=r, threshold=h, share_above=[float(z) for z in share], inputs_on_the_slope=on, x_star=q[0], width=q[1], wrong_side=int((k & ((v > h) != (x > r))).sum()), fit="error function, maximum likelihood" if on >= 3 else "no fit"))
    return dict(friction_ps=f, noise_scale=scale, reads=int(k.sum()), reads_planned=int(d["counted"].sum()), rows_lost=len(d["lost"]), width_std_u_minus_x=float(e[k].std()), shift_mean_u_minus_x=float(e[k].mean()), largest_abs_u_minus_x=float(np.abs(e[k]).max()), M=c["M"], v0=c["v0"], per_x=per, thresholds=th, speed=d["umax"], density_min=d["low"])


def analogue():
    D = Q.stored(); out = dict(tables=[], cases=None, Q1=[], Q2=[], Q3=[])
    for arm, f in TB.FILE.items():
        if os.path.exists(f):
            J = json.load(open(f)); h = A.sha(f)
            for q in J["tables"]:
                out["tables"].append(dict({k: q[k] for k in ("arm", "arm_type", "W_over_W0", "friction_ps", "clock", "g_c", "P0", "P1", "theta_deg", "M", "lambda", "u")}, sha256=h, file=os.path.basename(f), frozen_at=J["frozen_at"]))
    if not os.path.exists(Q.CASES):
        return out
    C = Q.cases(); J = json.load(open(Q.CASES)); out["cases"] = dict(file="c2_cases.json", sha256=A.sha(Q.CASES), frozen_at=J["frozen_at"], cases=J["cases"])
    for fr in ("85", "40"):
        out["Q1"] += [q1(D, C, "Q1-" + fr, sc) for sc in (0, 1, 2)]; out["Q2"] += [q2(D, C, "Q2-" + fr, ci, v, sc) for ci in range(3) for v in Q.VARIANTS["Q2"] for sc in (0, 1, 2)]
        for n in ("Q3-", "Q3G-", "Q3S-"):
            q = Q.kind_of(n + fr); out["Q3"] += [q3(D, C, n + fr, ci, v, sc) for ci in range(len(Q.CASE[q])) for v in Q.VARIANTS[q] for sc in Q.READS[q]]
    for k in ("Q1", "Q2", "Q3"):
        out[k] = [x for x in out[k] if x]
    noise_about_the_noise_free_read(out["Q3"]); noise_about_the_noise_free_read(out["Q2"]); return out


# ================================================================ stored state
def reference(friction, clock):
    import drive4
    D = {drive4.key(r): r for r in A.load(os.path.join(HERE, "rows", "ref_01.json"))["rows"]}; r = drive4.Reference(D, "A85", friction, clock); assert r.ready; return r


def noise_free_v(D, name, t):
    """[(kind, start or bits) -> v of every slot without noise]: ACC from the noise-free loop rows of the same course, SER from part 1's reference rows (slot number and the last three bits of every arm)"""
    s = S.SETS[name]
    if s["rule"] == "ACC":
        z = {}
        for k in ("toggle", "hold", "hold_96"):
            for g in (0, 1):
                r = [D.get((name, k, 0, 0, g, a)) for a in s["arms"]]
                if all(x is not None for x in r):
                    z[k, r[0]["bits"][0]] = (r[0]["bits"], R.turn(sum(x["y"][:, 1] for x in r), t["theta_deg"]))
        return lambda kind, B: z[kind, B[0][0]][1] if (kind, B[0][0]) in z and z[kind, B[0][0]][0] == B[0] else None
    ref = reference(s["friction"], s["clock"]); return lambda kind, B: R.turn(ref.y(np.array(B))[..., 1].sum(0), t["theta_deg"])


def state_test(D, name, kind, scale, s_stage, n):
    s = S.SETS[name]; G = S.groups_of(D, name, kind, scale, s_stage, n)
    if G is None:
        return None
    t = S.frozen(name); c, m = np.array(t["thresholds"]), np.array(t["margins"]); K = len(G[0][0]["lam"]); NF = noise_free_v(D, name, t); q = {k: 0 for k in ("planned", "read", "wrong_level", "SUM", "CARRY", "updates", "wrong_updates", "upd0", "wrong_upd0", "ideal_reads", "ideal_wrong", "ideal_level_wrong", "sum_bits", "wrong_sum", "wrong_sum_held", "carries", "written", "wrong_carries", "wrong_carries_held", "words", "wrong_words", "rows_err")}; low = []; dv = []; dx = []; stage_ok = True; list_ = []
    for g, rows in enumerate(G):
        B = [r["bits"] for r in rows]; ok = np.all([readable(r) for r in rows], 0); v = np.array([np.nan if x is None else x for x in rows[0]["stage_v"]], float); rnd = np.array(rows[0]["stage_random"]); lev = np.array(rows[0]["stage_level"]); wr = rows[0]["stage_written"]; x = v + rnd; held = np.sum(B, 0); err = False
        v2 = R.turn(np.nan_to_num(sum(r["y"][:, 1] for r in rows)), t["theta_deg"]); assert np.abs(v2 - np.nan_to_num(v))[ok].max() < 1e-9; assert np.array_equal(R.decode(np.nan_to_num(x, nan=-9e9), c), lev)      # the stage's v is the stored read, its level the one that the thresholds give
        assert all(wr[k] == B[s["written"]][k + 1] for k in range(K - 1)); nf = NF(kind, B); id_ = rows[0]["ideal_bits"], rows[1]["ideal_bits"]
        for k in range(K):
            if k == 0:
                if s["rule"] == "ACC":
                    q["upd0"] += 1; q["wrong_upd0"] += int(ok[0] and (lev[0] == 1) != (held[0] == 1))
                continue
            q["planned"] += 1
            if not ok[k]:
                continue
            q["read"] += 1; bad = lev[k] != held[k]; q["wrong_level"] += int(bad); q["SUM"] += int((lev[k] % 2) != (held[k] % 2)); q["CARRY"] += int((lev[k] >= 2) != (held[k] >= 2))
            if not bad:
                j = int(np.argmin(np.abs(x[k] - c))); low.append(abs(x[k] - c[j]) / m[j])
            if nf is not None:
                dv.append(v[k] - nf[k]); dx.append(x[k] - nf[k])
            if s["rule"] == "ACC":
                q["updates"] += 1; w = int(lev[k] == 1); a, b = B[0][k], B[1][k]; bu = w != (a ^ b); q["wrong_updates"] += int(bu); ia, ib = id_[0][k], id_[1][k]; br = w != (ia ^ ib); q["ideal_reads"] += 1; q["ideal_wrong"] += int(br); q["ideal_level_wrong"] += int(lev[k] != ia + ib); err |= bool(bu or br)
                if bu or br or bad:
                    list_.append(dict(group=g, slot=k, a=a, b=b, level_read=int(lev[k]), v=num(v[k]), random=float(rnd[k])))
        if s["rule"] == "SER":
            for w0 in (1, 9):
                ks = range(w0, w0 + 8); cy = 0; wrong = False; full = all(ok[k] for k in ks)
                if not full:
                    err = True; continue                                         # a word that was not read to its end: counted as lost (slots_lost), not as a wrong word
                q["words"] += 1
                for i, k in enumerate(ks):
                    a, b = B[0][k], B[1][k]; tot = a + b + cy; sm, co = tot & 1, int(tot >= 2); got_s, got_c = int(lev[k] in (1, 3)), int(lev[k] >= 2); q["sum_bits"] += 1; q["carries"] += 1; q["written"] += int(i < 7); q["wrong_sum"] += int(got_s != sm); q["wrong_carries"] += int(got_c != co); q["wrong_sum_held"] += int(got_s != held[k] % 2); q["wrong_carries_held"] += int(got_c != int(held[k] >= 2)); wrong |= got_s != sm or (i == 7 and got_c != co)
                    if got_s != sm or got_c != co:
                        list_.append(dict(group=g, slot=k, held=int(held[k]), level_read=int(lev[k]), v=num(v[k]), random=float(rnd[k])))
                    cy = co
                q["wrong_words"] += int(wrong); err |= wrong
        q["rows_err"] += int(err)
    allr = [r for g in G for r in g]; sp = float(np.sqrt(np.mean(np.square(dv)))) if dv else None; sx = float(np.sqrt(np.mean(np.square(dx)))) if dx else None
    out = dict(kind=kind, noise_scale=scale, s_stage=s_stage, groups=n, slots_planned=q["planned"], slots_read=q["read"], rows_lost=sum(r["lost"] for r in allr), slots_lost=q["planned"] - q["read"], wrong_level=q["wrong_level"], wrong=dict(SUM=q["SUM"], CARRY=q["CARRY"]), lowest_right=float(min(low)) if low else None, F=None if not sp else [float(z) for z in m / sp], spread=sp, spread_with_the_stage=sx, slots_in_spread=len(dv), speed_with_noise=max(r["umax"] for r in allr), density_min_with_noise=min(r["density_min"] for r in allr), wrong_decisions=list_)
    if s["rule"] == "ACC":
        out.update(updates=q["updates"], wrong_updates=q["wrong_updates"], update_of_slot_0=dict(updates=q["upd0"], wrong=q["wrong_upd0"]), reads_against_ideal_sequence=dict(reads=q["ideal_reads"], wrong=q["ideal_wrong"], wrong_level=q["ideal_level_wrong"]), rows_with_an_error=q["rows_err"])
    else:
        out.update(sum_bits=q["sum_bits"], wrong_sum_bits=q["wrong_sum"], carries_written=q["written"], carries_decided=q["carries"], wrong_carries=q["wrong_carries"], words=q["words"], wrong_words=q["wrong_words"], rows_with_an_error=q["rows_err"], against_the_bits_held=dict(wrong_sum_bits=q["wrong_sum_held"], wrong_carries=q["wrong_carries_held"]))
    out["lost"] = [dict(group=r["group"], arm=r["arm"], seed=r["seed"], lost_at=r["lost_at"], slot=int(r["lost_at"] // SLOT)) for r in allr if r["lost"]]; return out


TESTS = dict(ACC=[("toggle", sc, st, S.NTOGGLE) for sc in (1, 2) for st in (0, 1)] + [("hold", sc, st, S.NHOLD) for sc in (1, 2) for st in (0, 1)] + [("hold_96", sc, 1, S.N96) for sc in (1, 2)], SER=[("words", sc, st, S.NWORDS) for sc in (1, 2) for st in (0, 1)])
NOISE_FREE = dict(ACC=[("toggle", 2), ("hold", 2), ("hold_96", 2)], SER=[("words", 4)])


def state_sets():
    D = S.stored(); out = []
    for name, s in S.SETS.items():
        x = S.tuned(D, name)
        if x is None or not os.path.exists(os.path.join(HERE, "rows", "c2_choice_%s.json" % name)):
            continue
        D0, D1, now = x; t = S.frozen(name); assert json.loads(json.dumps(now[RE])) == t, "frozen thresholds and tuning rows of %s do not agree" % name; free = [y for y in (state_test(D, name, k, 0, 0, n) for k, n in NOISE_FREE[s["rule"]]) if y]; tests = [y for y in (state_test(D, name, *z) for z in TESTS[s["rule"]]) if y]; full = len(tests) == len(TESTS[s["rule"]])
        bad = lambda y: y["wrong_level"] + y["rows_lost"] + sum(y["wrong"].values()) + y.get("wrong_updates", 0) + y.get("wrong_words", 0) + (y["reads_against_ideal_sequence"]["wrong"] if s["rule"] == "ACC" else 0); one = [y for y in tests if y["noise_scale"] == 1]
        out.append(dict(name=name, arm="A85", friction_ps=s["friction"], clock=s["clock"], law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=1.0) for a in s["arms"]], loop={"ACC": "a <- SUM", "SER": "c <- CARRY, 0 before each word"}[s["rule"]], **t, speed_noise_free=D0.umax, density_min_noise_free=D0.low, speed_with_noise_tuning=D1.umax, density_min_with_noise_tuning=D1.low, rows_lost_tuning=len(D1.lost), noise_free_loop_rows=free, tests=tests,
                        works=None if not full else bool(t["wrong_level_noise_free"] == 0 and min(t["margins"]) > 0 and not D1.lost and all(bad(y) == 0 for y in free + one)), other_read_ends=[{k: now[e][k] for k in ("read_end", "theta_deg", "margins", "spread", "F", "F_min")} for e in R.ENDS if e != RE]))
    return out


# ================================================================ tables
f4 = lambda v, d=4: "-" if v is None else "%.*f" % (d, v)


def tables_analogue(a):
    P = []; p = P.append; pick = lambda L, **k: next((x for x in L if all(x[i] == v for i, v in k.items())), None); w3 = lambda x, first=False: "-" if x is None else "%d of %d" % ((x["first_8_per_point"]["wrong"], x["first_8_per_point"]["reads"]) if first else (x["wrong"], x["reads"]))
    p("### The 2-bit ladder Q3: wrong symbols\n\n| friction (ps) | w, grid, arm | variant | without noise | noise scale 1 | the first 8 reads per point (scale 1) | noise scale 2 |\n|---|---|---|---|---|---|---|")
    for f in (0.85, 0.40):
        for w, g, arm, vs in ((0.7, "5x5", "A85", 2), (0.5, "5x5", "A85", 2), (0.7, "9x9", "A85", 1), (0.7, "5x5", "A85S", 1)):
            for v in ("corrected", "uncorrected")[:vs]:
                x = [pick(a["Q3"], friction_ps=f, w=w, grid=g, arm=arm, variant=v, noise_scale=s) for s in (0, 1, 2)]
                if any(x):
                    p("| %.2f | %.1f, %s, %s | %s | %s | %s | %s | %s |" % (f, w, g, arm, v, w3(x[0]), w3(x[1]), "-" if g == "9x9" else w3(x[1], True), w3(x[2])))
    r = lambda x: "-" if x is None else "%d of %d (%d of %d; %d of %d)" % (x["right"], x["reads"], x["near_zero"]["right"], x["near_zero"]["reads"], x["others"]["right"], x["others"]["reads"]); h = lambda x: "-" if x is None else f4(x["largest_abs_y_of_a_miss"])
    p("\n### The sign of a weighted sum Q2: right signs (apart: points with |y| below 0.02; the others)\n\n| friction (ps) | w, sign of B | variant | without noise | noise scale 1 | noise scale 2 | largest abs(y) of a miss: no noise, scale 1, scale 2 |\n|---|---|---|---|---|---|---|")
    for f in (0.85, 0.40):
        for w, s in ((0.7, 1), (0.7, -1), (0.5, 1)):
            for v in ("corrected", "uncorrected"):
                x = [pick(a["Q2"], friction_ps=f, w=w, sign_B=s, variant=v, noise_scale=k) for k in (0, 1, 2)]
                if any(x):
                    p("| %.2f | %.1f, %s | %s | %s | %s | %s | %s |" % (f, w, "+" if s > 0 else "-", v, *(r(y) for y in x), ", ".join(h(y) for y in x)))
    p("\n### Comparator Q1: width and shift in units of x\n\n| friction (ps) | noise scale | reads | width (standard deviation of u - x) | shift (mean of u - x) | per x: smallest and largest width | per x: smallest and largest shift | thresholds: inputs on the slope; fitted x*, width |\n|---|---|---|---|---|---|---|---|")
    for q in a["Q1"]:
        s = [y["std_u_minus_x"] for y in q["per_x"] if y["reads"]]; m = [y["mean_u_minus_x"] for y in q["per_x"] if y["reads"]]; p("| %.2f | %d | %d | %.5f | %+.5f | %.5f, %.5f | %+.5f, %+.5f | %s |" % (q["friction_ps"], q["noise_scale"], q["reads"], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"], min(s), max(s), min(m), max(m), "; ".join("%+.3f: %d, %s" % (t["r"], t["inputs_on_the_slope"], "no fit" if t["x_star"] is None else "%+.4f, %.4f" % (t["x_star"], t["width"])) for t in q["thresholds"])))
    if a["cases"]:
        p("\n### The frozen numbers of the cases (`c2_cases.json`)\n\n| friction (ps) | arm | w, sign of B | variant | theta (deg) | G_A, G_B | v_unit | g_A, g_B | v0 (range over the counted slots of the held row) | T | thresholds |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for c in a["cases"]["cases"]:
            if c["name"] == "pair":
                p("| %.2f | %s | %.1f, %s | %s | %.4f | %.5f, %.5f | %.5f | %.5f, %.5f | %.5f (%.5f to %.5f) | %.5f | %.5f, %.5f |" % (c["friction_ps"], c["arm_type"], c["w"], "+" if c["sign_B"] > 0 else "-", c["variant"], c["theta_deg"], *c["G"], c["v_unit"], *c["g"], c["v0"], *c["v0_over_the_counted_slots"], c["T"], *c["thresholds"]))
            else:
                p("| %.2f | %s | Q1, one arm | %s | %.4f | M = %.5f | - | 1 | %.5f (%.5f to %.5f) | - | %s |" % (c["friction_ps"], c["arm_type"], c["variant"], c["theta_deg"], c["M"], c["v0"], *c["v0_over_the_counted_slots"], ", ".join("%.5f" % x for x in c["thresholds"])))
    p("\n### Q2 and Q3: error of the read, (v - v0)/v_unit - y, and what the noise alone would give\n\n| set | friction (ps) | w, sign of B | variant | scale | reads | mean error | standard deviation | largest | rows lost | largest speed, lowest density | spread about the noise-free read of the same point | wrong: counted; expected from the noise-free reads and this spread |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k in ("Q3", "Q2"):
        for x in a[k]:
            p("| %s | %.2f | %.1f, %s | %s | %d | %d | %+.5f | %.5f | %.4f | %d | %.4f, %.3f | %s | %s |" % (k + (" " + x["grid"] + " " + x["arm"] if k == "Q3" else ""), x["friction_ps"], x["w"], "+" if x.get("sign_B", 1) > 0 else "-", x["variant"], x["noise_scale"], x["reads"], x["mean_error"], x["std_error"], x["largest_error"], x["rows_lost"], x["speed"], x["density_min"], f4(x.get("spread_about_the_noise_free_read"), 5), "%d%s" % (x["wrong"] if k == "Q3" else x["reads"] - x["right"], "; %.1f" % x["wrong_expected_from_noise_free_read_and_spread"] if x["noise_scale"] else "")))
    p("\n### Q3: every miss (point, y, true symbol, times of its reads)\n")
    for x in a["Q3"]:
        if x["misses"]:
            p("- %.2f ps, w = %.1f, %s, %s, %s, scale %d: %s" % (x["friction_ps"], x["w"], x["grid"], x["arm"], x["variant"], x["noise_scale"], "; ".join("(%+g, %+g) y = %+.4f, symbol %d read as %s, %d of %d" % (m["x_A"], m["x_B"], m["y"], m["true_symbol"], "/".join(str(v) for v in sorted(set(m["read_as"]))), m["times"], m["of_reads"]) for m in x["misses"])))
    p("\n### Q2: the misses (point, y, times), up to 16 per entry, sorted by abs(y)\n")
    for x in a["Q2"]:
        if x["misses"]:
            p("- %.2f ps, w = %.1f, sign of B %s, %s, scale %d: %d points: %s" % (x["friction_ps"], x["w"], "+" if x["sign_B"] > 0 else "-", x["variant"], x["noise_scale"], len(x["misses"]), "; ".join("(%+g, %+g) y = %+.4f, %d" % (m["x_A"], m["x_B"], m["y"], m["times"]) for m in x["misses"][:16])))
    return "\n".join(P)


def tables_state(L):
    P = []; p = P.append; acc = [s for s in L if s["name"].startswith("ACC")]; ser = [s for s in L if s["name"].startswith("SER")]
    p("### Stored state: wrong decisions\n\n| set | rows | s_stage | noise scale | groups | slots read of planned (rows lost) | wrong updates | wrong reads against the ideal sequence | rows with an error | wrong sum bits | wrong carries | wrong words |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in acc:
        for t in s["tests"]:
            p("| %s | %s | %d | %d | %d | %d of %d (%d) | %d of %d | %d of %d | %d | - | - | - |" % (s["name"], t["kind"], t["s_stage"], t["noise_scale"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["wrong_updates"], t["updates"], t["reads_against_ideal_sequence"]["wrong"], t["reads_against_ideal_sequence"]["reads"], t["rows_with_an_error"]))
    for s in ser:
        for t in s["tests"]:
            p("| %s | %s | %d | %d | %d | %d of %d (%d) | - | - | %d | %d of %d | %d of %d | %d of %d |" % (s["name"], t["kind"], t["s_stage"], t["noise_scale"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["rows_with_an_error"], t["wrong_sum_bits"], t["sum_bits"], t["wrong_carries"], t["carries_decided"], t["wrong_words"], t["words"]))
    p("\n### Thresholds and margins of the sets (single-arm rule, read end 42.864), and the levels that occurred in the tuning rows without noise\n\n| set | works | axis (deg) | single arm: bit 0 from, to; bit 1 from, to | level: bounds L, U; occurred from, to (slots) | thresholds | margins | spread | F | rule of 1.1: axis, margins | inside the bounds | other read ends: smallest margin, F |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        a = s["single_arm"]; r = s["rule_1_1"]; p("| %s | %s | %.1f | %.4f, %.4f; %.4f, %.4f | %s | %s | %s | %.5f | %s | %s | %s | %s |" % (s["name"], {None: "-", True: "yes", False: "no"}[s["works"]], s["theta_deg"], a["a0_min"], a["a0_max"], a["a1_min"], a["a1_max"], "<br>".join("%d: %.4f, %.4f; %s, %s (%d)" % (b["level"], b["L"], b["U"], f4(o["v_min"]), f4(o["v_max"]), o["slots"]) for b, o in zip(s["level_bounds"], s["levels_noise_free"])), ", ".join("%.4f" % v for v in s["thresholds"]), ", ".join("%.4f" % v for v in s["margins"]), s["spread"], ", ".join("%.2f" % v for v in s["F"]), "a level did not occur" if r is None else "%.1f; %s" % (r["theta_deg"], ", ".join("%.4f" % v for v in r["margins"])), "yes" if s["occurred_levels_inside_bounds"] else "NO", "; ".join("%.3f: %.4f, %.2f" % (o["read_end"], min(o["margins"]), o["F_min"]) for o in s["other_read_ends"])))
    p("\n### The loop rows one by one\n\n| set | rows | s_stage | scale | wrong level | lowest right (of the margin) | spread of v; of v + stage | smallest F of these rows | update of slot 0: wrong of | largest speed, lowest density |\n|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        for t in s["noise_free_loop_rows"] + s["tests"]:
            u = t.get("update_of_slot_0"); p("| %s | %s | %d | %d | %d of %d | %s | %s; %s | %s | %s | %.4f, %.3f |" % (s["name"], t["kind"], t["s_stage"], t["noise_scale"], t["wrong_level"], t["slots_read"], f4(t["lowest_right"], 3), f4(t["spread"], 5), f4(t["spread_with_the_stage"], 5), "-" if not t["F"] or not t["noise_scale"] else "%.2f" % min(t["F"]), "-" if u is None else "%d of %d" % (u["wrong"], u["updates"]), t["speed_with_noise"], t["density_min_with_noise"]))
    lost = [(s["name"], t, r) for s in L for t in s["tests"] for r in t["lost"]]; p("\nLost rows: %s" % ("none" if not lost else "")); [p("- %s, %s, scale %d, s_stage %d, group %d, arm %s, seed %d: lost at t = %.1f (slot %d)" % (n, t["kind"], t["noise_scale"], t["s_stage"], r["group"], r["arm"], r["seed"], r["lost_at"], r["slot"])) for n, t, r in lost]
    bad = [(s["name"], t, r) for s in L for t in s["tests"] for r in t["wrong_decisions"]]; p("\nWrong decisions, one by one: %s" % ("none" if not bad else "")); [p("- %s, %s, scale %d, s_stage %d: %s" % (n, t["kind"], t["noise_scale"], t["s_stage"], json.dumps(r))) for n, t, r in bad[:60]]
    return "\n".join(P)


def first_tables(a, L):
    """the two tables that open the report"""
    P = []; p = P.append; pick = lambda K, **k: next((x for x in K if all(x[i] == v for i, v in k.items())), None)
    p("**Table 1. The analogue unit.** Q3: wrong symbols of reads (in brackets: the first 8 reads per point). Q2: wrong signs of reads (points with y = 0 not counted; in brackets: wrong at the points with abs(y) below 0.02).\n\n| set | friction (ps) | case | corrected: without noise | corrected: scale 1 | corrected: scale 2 | uncorrected: without noise | uncorrected: scale 1 | uncorrected: scale 2 |\n|---|---|---|---|---|---|---|---|---|")
    w3 = lambda x: "-" if x is None else "**%d** of %d" % (x["wrong"], x["reads"]) + (" (%d of %d)" % (x["first_8_per_point"]["wrong"], x["first_8_per_point"]["reads"]) if x["noise_scale"] == 1 and x["grid"] == "5x5" else ""); w2 = lambda x: "-" if x is None else "**%d** of %d" % (x["reads"] - x["right"], x["reads"]) + (" (%d of %d)" % (x["near_zero"]["reads"] - x["near_zero"]["right"], x["near_zero"]["reads"]) if x["near_zero"]["reads"] else "")
    for f in (0.85, 0.40):
        for label, w, g, arm, vs in (("Q3, 5 x 5 points", 0.7, "5x5", "A85", 2), ("Q3, 5 x 5 points", 0.5, "5x5", "A85", 2), ("Q3, 9 x 9 points", 0.7, "9x9", "A85", 1), ("Q3 on A85S (strip read), 5 x 5 points", 0.7, "5x5", "A85S", 1)):
            p("| %s | %.2f | w = %.1f | %s |" % (label, f, w, " | ".join(w3(pick(a["Q3"], friction_ps=f, w=w, grid=g, arm=arm, variant=v, noise_scale=s)) if i < vs else "not planned" for i, v in enumerate(("corrected", "uncorrected")) for s in (0, 1, 2)).replace("- |", "- |")))
        for w, s_ in ((0.7, 1), (0.7, -1), (0.5, 1)):
            p("| Q2, 11 x 11 points | %.2f | w = %.1f%s | %s |" % (f, w, ", weight of B negative" if s_ < 0 else "", " | ".join(w2(pick(a["Q2"], friction_ps=f, w=w, sign_B=s_, variant=v, noise_scale=s)) for v in ("corrected", "uncorrected") for s in (0, 1, 2))))
    p("\nQ1 has no wrong or right. Its width and shift (one standard arm, corrected table; in units of x):\n\n| friction (ps) | noise scale | reads | width: standard deviation of u - x | shift: mean of u - x |\n|---|---|---|---|---|")
    for q in a["Q1"]:
        p("| %.2f | %s | %d | %.4f | %+.4f |" % (q["friction_ps"], q["noise_scale"] or "0 (addition)", q["reads"], q["width_std_u_minus_x"], q["shift_mean_u_minus_x"]))
    p("\n**Table 2. The stored state.** Rows with noise; s_stage = 1: the stage adds random numbers as large as the spread of the read.\n\n| set | friction (ps) | s_stage | noise scale | rows | wrong updates | wrong reads against the ideal sequence | wrong sum bits | wrong carries | wrong words | rows lost |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for s in L:
        for t in sorted(s["tests"], key=lambda t: (t["s_stage"], t["noise_scale"])):
            acc = s["name"].startswith("ACC"); r = t.get("reads_against_ideal_sequence"); p("| %s | %.2f | %d | %d | %d %s | %s | %s | %s | %s | %s | %d |" % (s["name"], s["friction_ps"], t["s_stage"], t["noise_scale"], t["groups"], dict(toggle="toggle", hold="hold", hold_96="hold of 96 slots", words="rows of 2 words")[t["kind"]], "**%d** of %d" % (t["wrong_updates"], t["updates"]) if acc else "-", "**%d** of %d" % (r["wrong"], r["reads"]) if acc else "-", "-" if acc else "**%d** of %d" % (t["wrong_sum_bits"], t["sum_bits"]), "-" if acc else "**%d** of %d" % (t["wrong_carries"], t["carries_decided"]), "-" if acc else "**%d** of %d" % (t["wrong_words"], t["words"]), t["rows_lost"]))
    return "\n".join(P)


def main():
    a = analogue(); L = state_sets(); old = json.load(open(os.path.join(HERE, "result3_second.json"))); fn = os.path.join(HERE, "c2_result3_second.json"); rec = dict(old, sets=old["sets"] + L, analogue=a, part_1=dict(file="result3_second.json", sha256=A.sha(os.path.join(HERE, "result3_second.json")), time=old["time"], note="everything of part 1 is here unchanged; new are the sets ACC-85, ACC-40, SER-85, SER-40 and analogue"), time=time.strftime("%Y-%m-%d %H:%M:%S"), row_files_part_2=sorted(f for f in os.listdir(os.path.join(HERE, "rows")) if f.startswith("c2_")))
    json.dump(rec, open(fn + ".tmp", "w"), indent=1, allow_nan=False); os.replace(fn + ".tmp", fn); t1, t2 = tables_analogue(a), tables_state(L) if L else "no set of 2.3 yet"
    open(os.path.join(HERE, "logs", "c2_first.md"), "w", encoding="utf-8").write(first_tables(a, L) + "\n"); open(os.path.join(HERE, "logs", "c2_analogue.md"), "w", encoding="utf-8").write(t1 + "\n"); open(os.path.join(HERE, "logs", "c2_state.md"), "w", encoding="utf-8").write(t2 + "\n"); print(t2 + "\n\n" + t1); say("c2_result3_second.json: %d sets, %d + %d + %d entries of Q1, Q2, Q3, SHA-256 %s" % (len(rec["sets"]), len(a["Q1"]), len(a["Q2"]), len(a["Q3"]), A.sha(fn)))


if __name__ == "__main__":
    main()
