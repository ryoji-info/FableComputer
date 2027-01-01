# -*- coding: utf-8 -*-
"""The sets of PLAN8, Section 2, with the first code: which arm rows they have, the frozen axis, the counts.  Written 27 December 2026.
usage:  sets8.py plan                              lists the planned rows of every set in base and full size and checks that all seeds differ (runs nothing)
        sets8.py run <set>:<what>[:a-b] ...        runs groups a to b (default: the base size) with three processes; what = tune_nf, tune_n1, test_n1, test_n2, twin_nf; a file that is there is not run again
        sets8.py freeze <set> ...                  axis, step and zeros from the noise-free tuning rows -> cut8_<set>.json (written once)
        sets8.py count [base]                      counts every set whose axis is frozen and prints a table -> sets_first.json; with "base" the base size alone -> sets_base.json
Seeds, generators and draws: notes.md, and seed_of and data below.  Row files: rows\\<set>\\<what>_g<group>.json (sets with unequal arms: <what>_e<length error>_<number>.json); layout in ROWS8.md."""
import json
import os
import sys

import numpy as np

import reader8 as R
import rows8 as W
from rows8 import A, HERE, now

NAMES = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40"]; WHAT = dict(tune_nf=(0, 0, 0), tune_n1=(1, 1, 0), test_n1=(2, 1, 2), test_n2=(3, 2, 3), twin_nf=(0, 0, 2))          # what: (number in the seed, noise scale, number in the seed of trits and inputs)
SG, OO = [-3, -1, 1, 3], [0, 1, 2, 3]


class Set:
    def __init__(self, name):
        p = [x for x in A.V8["sets"] if x["name"] == name][0]; self.name, self.i, self.kind = name, NAMES.index(name) + 1, name.rsplit("-", 1)[0]; self.fr = {"85": "0.85", "40": "0.40"}[name[-2:]]; assert A.FR[self.fr]["ps"] == p["friction_ps"]
        self.swapped = p["weights"].startswith("swapped"); self.Ks = p.get("K_values") or A.V8["rows"]["K_values"]; b, f = p["base"], p["full"]; self.tune = p.get("tuning", [0, 0]) if self.kind != "U" else [0, 0]
        self.size = dict(base=dict(tune_nf=self.tune[0], tune_n1=self.tune[1], test_n1=b["scale_1"], test_n2=b.get("scale_2", 0), twin_nf=b.get("noise_free_twins", 0)), full=dict(tune_nf=self.tune[0], tune_n1=self.tune[1], test_n1=f["scale_1"], test_n2=f.get("scale_2", 0), twin_nf=f.get("noise_free_twins", 0)))
        self.axis_of = {"U": "R-SG", "B2-SG": "R-SG", "B2-OO": "R-OO", "A8": "R-SG"}.get(self.kind, self.kind) + name[-3:]; self.scale = 3 if self.kind.startswith("B2") else 1; self.decoding = "plain" if self.kind in ("R-OO", "B2-OO") else "none" if self.kind == "A8" else "parity"
        if self.kind == "U":
            self.eps, self.p = [float(x) for x in p["eps_values"]], [float(x) for x in p["eps_probabilities"]]


S = {n: Set(n) for n in NAMES}
seed_of = lambda s, what, group, cell, kind: 20000000000 + 100000000 * s.i + 1000000 * WHAT[what][0] + 1000 * group + 2 * cell + "PN".index(kind)
data_seed = lambda s, what, group: 30000000000 + 100000000 * s.i + 1000000 * WHAT[what][2] + 1000 * group


def table(fr):
    return W.jload(HERE, "table8.json")["tables"][fr]


def data(s, what, group):
    """trits, inputs, clock factors, zero kinds and length errors of a group: arrays [cell][slot 0 ... 16]; slot 0: the trit of slot 1, factor +1, no input (0 in q)"""
    r = np.random.default_rng(data_seed(s, what, group)); t = r.integers(-1, 2, (16, 16)) if s.swapped else np.repeat(r.integers(-1, 2, 16)[:, None], 16, 1); j, k = np.arange(1, 17)[:, None], np.arange(1, 17)[None]
    if s.kind in ("R-SG", "U", "S-SG", "R-OO"):
        x = r.integers(0, 2, (16, 16)); q = x if s.kind == "R-OO" else 2 * x - 1; g = q.astype(float)
    elif s.kind.startswith("B2"):
        d = np.array(SG if s.kind == "B2-SG" else OO)[r.integers(0, 4, (16, 16))]; T = table(s.fr); size = np.array([0.0, T["g_1"], T["g_2"], 1.0]); x = q = d; g = np.sign(d) * size[np.abs(d)] if s.kind == "B2-SG" else size[d]
    else:
        from t0_8 import inverse
        T = table(s.fr); x = r.integers(0, 256, (16, 16)); q = (2 * x - 255) / 255; g = np.sign(q) * inverse(T["u"], T["g"])(np.abs(q))
    if s.swapped:
        high = (j + k) % 2 == 0
    else:
        z = t[:, 0] == 0; high = np.repeat(((np.cumsum(z) - 1) % 2 == 0)[:, None], 16, 1)          # the first zero cell of the group is zero-high, the next zero-low, ...
    e = r.choice(np.array(s.eps), (16, 2), p=s.p) if s.kind == "U" else np.zeros((16, 2)); first = lambda a, v=None: np.concatenate([a[:, :1] if v is None else np.full((16, 1), v), a], 1)
    return dict(t=first(t), q=first(q, 0), x=first(x, 0), g=first(g, 1.0), high=first(high), eps=e)


def at_high(kind, t, high):
    """is the arm at the level set H"""
    return (t > 0) | ((t == 0) & high) if kind == "P" else (t < 0) | ((t == 0) & high)


def specs(s, what, group):
    d = data(s, what, group); out = []
    for c in range(16):
        for i, k in enumerate("PN"):
            hi = at_high(k, d["t"][c], d["high"][c]); t = d["t"][c]
            out.append(W.spec(s.name, what, k, ["H" if x else "L" for x in hi], d["g"][c], s.fr, group=group, cell=c + 1, eps=d["eps"][c, i], trit=[int(x) for x in t], zero=("high" if d["high"][c, 0] else "low") if t[0] == 0 and not s.swapped else None, input=[None] + [float(x) if x.dtype.kind == "f" else int(x) for x in d["x"][c, 1:]], noise=WHAT[what][1], seed=seed_of(s, what, group, c + 1, k) if WHAT[what][1] else 0))
    return out


def tasks(s, what, a, b):
    if s.kind != "U":
        return [(os.path.join(W.ROWS, s.name, "%s_g%02d.json" % (what, g)), specs(s, what, g), {}) for g in range(a, b + 1)]
    out = []; todo = {}
    for g in range(a, b + 1):                                         # unequal arms: rows of one length share a batch
        for x in specs(s, what, g):
            todo.setdefault(x["eps"], []).append(x)
    for e in sorted(todo):
        for i in range(0, len(todo[e]), W.BATCH):
            out.append((os.path.join(W.ROWS, s.name, "%s_e%+.2f_g%02d-%02d_%d.json" % (what, e, a, b, i // W.BATCH + 1)), todo[e][i:i + W.BATCH], {}))
    return out


# ------------------------------------------------------------------ reading
LIMIT = {}                                                            # {what: groups}: count only the first groups of a kind of row (set by "count base")


def arrays(s, what, end=A.RE):
    """all stored rows of a kind, cells of all groups one after the other: y[cell][P, N][slot 1 ... 16], trit, value q, factor g, high, umax, hmin, lost, eps; checked against the plan of the rows.
    While a run is on, only the groups 1 ... G that are there without a gap are taken (second sitting)"""
    fs = W.files(s.name, what); rows = []; per_row = {}; seen = {}
    for f in fs:
        d = W.load(f); sec = d["engine"]["seconds_of_one_thread"] / len(d["rows"])
        for r in d["rows"]:
            k = (r["group"], r["cell"], r["kind"]); assert k not in per_row, (s.name, what, k, "is there twice"); per_row[k] = sec; seen[r["group"]] = seen.get(r["group"], 0) + 1; rows.append(r)
    G = 0; top = min(LIMIT.get(what, 10 ** 9), s.size["base"][what]) if LIMIT else 10 ** 9
    while seen.get(G + 1) == 32 and G < top:
        G += 1
    rows = [r for r in rows if r["group"] <= G]
    if not rows:
        return None
    by = {(r["group"], r["cell"], r["kind"]): r for r in rows}; assert len(by) == len(rows) == 32 * G, (s.name, what, len(rows), G); n = 16 * G
    out = dict(y=np.zeros((n, 2, 16), complex), t=np.zeros((n, 16), int), q=np.zeros((n, 16)), g=np.zeros((n, 16)), high=np.zeros((n, 2, 16), bool), eps=np.zeros((n, 2)), umax=np.zeros((n, 2)), hmin=np.zeros((n, 2)), lost=np.zeros((n, 2), bool), groups=G, rows=len(rows), seconds=0.0)
    for g in range(1, G + 1):
        d = data(s, what, g)
        for c in range(16):
            m = 16 * (g - 1) + c
            for i, k in enumerate("PN"):
                r = by[g, c + 1, k]; hi = at_high(k, d["t"][c], d["high"][c]); assert r["trit"] == d["t"][c].tolist() and r["g"] == d["g"][c].tolist() and r["levels"] == ["H" if x else "L" for x in hi] and r["eps"] == d["eps"][c, i] and r["noise_scale"] == WHAT[what][1] and r["seed"] == (seed_of(s, what, g, c + 1, k) if WHAT[what][1] else None)
                out["y"][m, i] = r["y"][end, 1:]; out["high"][m, i] = hi[1:]; out["eps"][m, i], out["umax"][m, i], out["hmin"][m, i], out["lost"][m, i] = r["eps"], r["umax"], r["hmin"], r["lost"]
            out["t"][m], out["q"][m], out["g"][m] = d["t"][c, 1:], d["q"][c, 1:], d["g"][c, 1:]
    out["seconds"] = sum(per_row[k] for k in by)
    return out


def freeze(names):
    for n in names:
        s = S[n]; f = os.path.join(HERE, "cut8_%s.json" % n); ends = []
        for e, t1 in enumerate(A.READS):
            x = arrays(s, "tune_nf", e); assert x and x["groups"] == s.tune[0] and not x["lost"].any(); a, k = R.means(x["y"], x["high"], np.repeat(x["g"][:, None], 2, 1)); ax = R.axis(a); z = np.abs(x["y"])[np.repeat(x["g"][:, None], 2, 1) == 0]
            ends.append(dict(read_end=t1, theta_rad=ax["theta"], theta_deg=float(np.degrees(ax["theta"])), step=ax["step"], a={q: [v.real, v.imag] for q, v in a.items()}, slots=k, zeros={q: list(v) for q, v in ax["zeros"].items()}, largest_y_at_g_0=float(z.max()) if len(z) else None, largest_y_at_g_0_in_steps=float(z.max() / ax["step"]) if len(z) else None))
        d = dict(set=n, code="first", read_end=A.READ, groups=x["groups"], tuning_rows_sha256={os.path.basename(p): W.sha(p) for p in W.files(n, "tune_nf")}, speed_noise_free=float(x["umax"].max()), density_min_noise_free=float(x["hmin"].min()), ends=ends, layout="ends: read ends 38.864, 42.864, 46.864; every count uses 42.864")
        if os.path.exists(f):
            o = W.jload(f); o.pop("frozen_at"); assert o == json.loads(json.dumps(d)), "%s is there with other numbers" % f; print(os.path.basename(f), "is there with the same numbers")
        else:
            W.dump(dict(d, frozen_at=now()), f, indent=1)
        q = ends[A.RE]; print("%s: step %.5f, theta %.3f deg, zeros H %+.1e %+.1e, L %+.1e %+.1e, largest |y| at g = 0 %s, slots %s, speed %.4f, density %.4f, frozen %s, sha256 %s" % (n, q["step"], q["theta_deg"], *q["zeros"]["H"], *q["zeros"]["L"], q["largest_y_at_g_0"], q["slots"], d["speed_noise_free"], d["density_min_noise_free"], W.jload(f)["frozen_at"], W.sha(f)), flush=True)


def axis_of(s, e=A.RE):
    q = W.jload(HERE, "cut8_%s.json" % s.axis_of)["ends"][e]
    return dict(theta=q["theta_rad"], step=q["step"], zeros=q["zeros"])


PUBLIC = lambda r: {k: v for k, v in r.items() if k not in ("v", "w", "c", "n", "ok", "bad_plain", "bad_parity", "spread", "shift", "spread_across")}


def counted(n, e=A.RE):
    """the entry of a set for result8_first.json (layout: result_schema8.md)"""
    s = S[n]; ax = axis_of(s, e); X = {w: arrays(s, w, e) for w in WHAT}; X = {w: x for w, x in X.items() if x}; cut = W.jload(HERE, "cut8_%s.json" % s.axis_of); q = cut["ends"][e]; per = []; secs = sum(x["seconds"] for x in X.values()); nrows = sum(x["rows"] for x in X.values())
    size = next((k for k in ("full", "base") if all((X[w]["groups"] if w in X else 0) >= m for w, m in s.size[k].items())), "not complete"); cnt = lambda w, K, **kw: R.count(X[w]["y"], X[w]["t"], X[w]["q"], ax, K, s.scale, **kw); lost = sum(int(x["lost"].sum()) for x in X.values())
    for K in s.Ks:
        d = dict(K=K); fits = lambda w: w in X and X[w]["groups"] * 16 >= K; nf = cnt("tune_nf", K) if fits("tune_nf") else None          # two tuning groups are too few for K = 64
        if fits("tune_n1") and fits("tune_nf"):
            r = cnt("tune_n1", K, y0=X["tune_nf"]["y"]); d.update(tuning_reads=r["reads"], spread=r["spread"], F_plain=0.5 / r["spread"], F_parity=1.0 / r["spread"], mean_shift=r["shift"], spread_across=r["spread_across"], tuning_with_noise=dict(wrong_plain=r["wrong_plain"], wrong_parity=r["wrong_parity"]))
        d["tests"] = []
        for w in ("test_n1", "test_n2"):
            if fits(w) and X[w]["groups"] * 16 // K * 16 >= (64 if K > 16 else 1):
                r = cnt(w, K); t = dict(noise_scale=WHAT[w][1], groups=X[w]["groups"], reads=r["reads"], lost_reads=r["lost_reads"], wrong_plain=r["wrong_plain"], wrong_parity=r["wrong_parity"], mean_v_minus_c=r["mean"], rms_v_minus_c=r["rms"], largest_abs_v_minus_c=r["largest"], rms_across=r["rms_across"], lowest_right_plain=r["lowest_right_plain"], lowest_right_parity=r["lowest_right_parity"], F_plain_from_rms=0.5 / r["rms"], F_parity_from_rms=1.0 / r["rms"], speed_with_noise=float(X[w]["umax"].max()), density_min_with_noise=float(X[w]["hmin"].min()))
                t["wrong_reads"] = [dict(read=int(i) + 1, slot=int(k) + 1, count=float(r["c"][i, k]), v=float(r["v"][i, k]), n=int(r["n"][i, k]), plain=bool(r["bad_plain"][i, k]), parity=bool(r["bad_parity"][i, k])) for i, k in np.argwhere(r["bad_plain"] | r["bad_parity"])][:200]; d["tests"].append(t)
        if s.decoding == "plain":                                     # parity is a rule for the signed inputs only
            for x in [d] + d["tests"] + ([d["tuning_with_noise"]] if "tuning_with_noise" in d else []):
                x.update({k: None for k in ("F_parity", "wrong_parity", "lowest_right_parity", "F_parity_from_rms") if k in x})
            for t in d["tests"]:
                t["wrong_reads"] = [dict(x, parity=None) for x in t["wrong_reads"] if x["plain"]]
        if nf:
            d["noise_free"] = dict(reads=nf["reads"], wrong_plain=nf["wrong_plain"], wrong_parity=nf["wrong_parity"] if s.decoding != "plain" else None, mean_v_minus_c=nf["mean"], rms_v_minus_c=nf["rms"], largest_abs_v_minus_c=nf["largest"])
        key = "wrong_" + s.decoding; one = [t for t in d["tests"] if t["noise_scale"] == 1]; d["works"] = bool(nf and one and not nf[key] and not one[0][key] and not lost) if s.decoding != "none" and nf else None; per.append(d)
    return dict(name=n, friction_ps=A.FR[s.fr]["ps"], clock=A.FR[s.fr]["clock"], weights="swapped" if s.swapped else "resident", input={"R-SG": "sign", "R-OO": "on or off", "U": "sign", "S-SG": "sign", "B2-SG": "two bits, signed sizes", "B2-OO": "two bits, sizes from zero", "A8": "one slot per activation"}[s.kind], size=size, groups={w: x["groups"] for w, x in X.items()}, decoding_of_works=s.decoding, unit="third of a step" if s.scale == 3 else "step", read_end=A.READS[e],
                theta_deg=q["theta_deg"], step=q["step"], axis_from=s.axis_of, axis_frozen_at=cut["frozen_at"], a=q["a"], zeros=q["zeros"], largest_y_at_g_0=q["largest_y_at_g_0"], seconds_per_arm_row=secs / nrows, arm_rows=nrows, rows_lost=lost, speed_noise_free=float(X["tune_nf"]["umax"].max()) if "tune_nf" in X else None, density_min_noise_free=float(X["tune_nf"]["hmin"].min()) if "tune_nf" in X else None, per_K=per, **(dict({k: table(s.fr)[k] for k in ("g_1", "g_2")}, table_sha256=W.sha(os.path.join(HERE, "table8.json")), table_frozen_at=W.jload(HERE, "table8.json")["frozen_at"], without_table=[without_table(s, X["test_n1"], K) for K in s.Ks]) if s.scale == 3 and "test_n1" in X else {}))


def without_table(s, X, K):
    """arithmetic (no run): the noise-free read of the same rows if the digits were set as g = |d|/3 instead of through the table; in thirds of a step"""
    from scipy.interpolate import PchipInterpolator
    T = table(s.fr); u = PchipInterpolator(np.array(T["g"]), np.array(T["u"])); d = X["q"]; v = 3 * R.runs(X["t"] * np.sign(d) * u(np.abs(d) / 3), K); c = R.runs(X["t"] * d, K); n = R.runs((X["t"] != 0).astype(int), K); got = R.parity(v, n) if s.decoding == "parity" else R.plain(v)
    return dict(K=K, reads=int(v.size), largest_error_thirds=float(np.abs(v - c).max()), rms_error_thirds=float(np.sqrt(((v - c) ** 2).mean())), wrong_noise_free=int((got != c).sum()))


def counted_a8(n, e=A.RE):
    """A8 (2.6): the read is not rounded; error e = v - sum t_j x_j in steps, with noise and without"""
    s = S[n]; ax = axis_of(s, e); X, Y = arrays(s, "test_n1", e), arrays(s, "twin_nf", e); assert (X["t"] == Y["t"]).all() and (X["q"] == Y["q"]).all(); per = []; dB = lambda c, d: float(10 * np.log10((c ** 2).mean() / (d ** 2).mean()))
    for K in s.Ks:
        r, r0 = (R.count(x["y"], x["t"], x["q"], ax, K) for x in (X, Y)); c = r["c"]; per.append(dict(K=K, reads=int(c.size), rms_e_noise_free=r0["rms"], rms_e_with_noise=r["rms"], mean_e_noise_free=r0["mean"], mean_e_with_noise=r["mean"], largest_e_noise_free=r0["largest"], largest_e_with_noise=r["largest"], rms_of_the_sum=float(np.sqrt((c ** 2).mean())), ratio_dB_noise_free=dB(c, r0["v"] - c), ratio_dB_with_noise=dB(c, r["v"] - c)))
    return dict(name=n, friction_ps=A.FR[s.fr]["ps"], clock=A.FR[s.fr]["clock"], weights="resident", input="one slot per activation", size="full" if X["groups"] >= s.size["full"]["test_n1"] else "base", groups=dict(test_n1=X["groups"], twin_nf=Y["groups"]), decoding_of_works="none", unit="step", read_end=A.READS[e], theta_deg=float(np.degrees(ax["theta"])), step=ax["step"], axis_from=s.axis_of, arm_rows=X["rows"] + Y["rows"], rows_lost=int(X["lost"].sum() + Y["lost"].sum()), seconds_per_arm_row=(X["seconds"] + Y["seconds"]) / (X["rows"] + Y["rows"]), speed_with_noise=float(X["umax"].max()), density_min_with_noise=float(X["hmin"].min()), per_K=per, table_sha256=W.sha(os.path.join(HERE, "table8.json")), table_frozen_at=W.jload(HERE, "table8.json")["frozen_at"])


def show(d):
    if d["decoding_of_works"] == "none":
        print("%s (%s size; groups %s): %d arm rows, lost %d; %s" % (d["name"], d["size"], d["groups"], d["arm_rows"], d["rows_lost"], "; ".join("K %d: %d reads, rms of e %.4f without noise and %.4f with, ratio %.2f and %.2f dB" % (p["K"], p["reads"], p["rms_e_noise_free"], p["rms_e_with_noise"], p["ratio_dB_noise_free"], p["ratio_dB_with_noise"]) for p in d["per_K"]))); return
    print("%s (%s size; groups %s): step %.5f, theta %.3f deg, %.2f s of one thread per arm row, %d arm rows, lost %d" % (d["name"], d["size"], d["groups"], d["step"], d["theta_deg"], d["seconds_per_arm_row"], d["arm_rows"], d["rows_lost"]))
    q = lambda x, n=0: "-" if x is None else "%.*f" % (n, x)
    for p in d["per_K"]:
        nf = p.get("noise_free"); print("  K %2d: spread %s F plain %s parity %s | no noise: %s | %s | works %s" % (p["K"], q(p.get("spread"), 4), q(p.get("F_plain"), 2), q(p.get("F_parity"), 2), "wrong %s plain, %s parity of %d, largest %.4f" % (q(nf["wrong_plain"]), q(nf["wrong_parity"]), nf["reads"], nf["largest_abs_v_minus_c"]) if nf else "-", "; ".join("scale %d: wrong %s plain, %s parity of %d, mean %+.4f, rms %.4f, lowest right %s and %s" % (t["noise_scale"], q(t["wrong_plain"]), q(t["wrong_parity"]), t["reads"], t["mean_v_minus_c"], t["rms_v_minus_c"], q(t["lowest_right_plain"], 3), q(t["lowest_right_parity"], 3)) for t in p["tests"]), p["works"]), flush=True)


if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else ""
    if w == "plan":
        for size in ("base", "full"):
            seeds = [x["seed"] for s in S.values() for what, m in s.size[size].items() for g in range(1, m + 1) for x in specs(s, what, g) if x["noise_scale"]]; rows = {n: sum(32 * m for m in s.size[size].values()) for n, s in S.items()}; assert len(set(seeds)) == len(seeds); print(size, "arm rows", rows, "together", sum(rows.values()), "with noise", len(seeds), "all seeds different")
    elif w == "run":
        todo = []
        for j in sys.argv[2:]:
            p = j.split(":"); s = S[p[0]]; a, b = (int(x) for x in p[2].split("-")) if len(p) > 2 else (1, s.size["base"][p[1]]); todo += tasks(s, p[1], a, b)
        W.pool(todo, A.V8["threads"]["first"])
    elif w == "freeze":
        freeze(sys.argv[2:])
    elif w == "count":                                                # count: everything that is there -> sets_first.json;  count base: the base size alone -> sets_base.json
        base = sys.argv[2:3] == ["base"]; LIMIT.update({k: 10 ** 9 for k in WHAT} if base else {})
        ready = lambda n: os.path.exists(os.path.join(HERE, "cut8_%s.json" % S[n].axis_of)) and W.files(n, "test_n1") and S[n].kind != "U" and (S[n].kind != "A8" or W.files(n, "twin_nf")); out = [(counted_a8 if S[n].kind == "A8" else counted)(n) for n in NAMES if ready(n)]; W.dump(dict(code="first", made_by="driver", time=now(), sets=out), os.path.join(HERE, "sets_base.json" if base else "sets_first.json"), indent=1)
        for d in out:
            show(d)
    else:
        sys.exit(__doc__)
