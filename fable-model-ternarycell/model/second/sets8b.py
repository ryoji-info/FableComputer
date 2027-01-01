# -*- coding: utf-8 -*-
"""Part VIII, second code: the sets S-SG, B2-SG, B2-OO, A8 (PLAN8.md, 2.4 to 2.6), on top of drive8.py (same files, seeds, queue).

    sets8b.py check
    sets8b.py queue <workers> <step> ...     steps as in drive8.py: tune:S-SG-85,S-SG-40  test:S-SG-85:1  tune:B2-SG-85  test:B2-SG-85  test:A8-85:1  twin:A8-85 (the noise-free twins of A8's test groups)
    sets8b.py read                           sets8b.json, logs\\sets8b.md (drive8.py read takes sets8b.json into the result file)
S-SG: own step and axis.  B2-SG, A8: step and axis of R-SG, B2-OO: of R-OO (their choice8 files must exist).  B2 and A8 set the clock by table_sizes.json (T0 (d), frozen).
Counts of B2 are in thirds of a step: the reads are taken with a third of the step, so v, spread and F come out in thirds.
Written in the first sitting (job lists checked, nothing run), 27 December 2026 (Claude Opus 5.6)."""
import json
import math
import os
import sys
import time

import numpy as np

import arms8 as A
import drive8 as D
import reader8 as R

HERE = os.path.dirname(os.path.abspath(__file__)); NS = A.NSLOT; TABLE = os.path.join(HERE, "table_sizes.json")
SW, TW = dict(weights="swapped", input="sign", tune=2, base={1: 8, 2: 4}, full={1: 32, 2: 16}), dict(weights="resident", tune=2)
NEW = {"S-SG-85": dict(SW, S=6, friction=0.85), "S-SG-40": dict(SW, S=7, friction=0.40),
       "B2-SG-85": dict(TW, S=8, friction=0.85, input="signed digit", base={1: 8}, full={1: 32}, of="R-SG-85"), "B2-SG-40": dict(TW, S=9, friction=0.40, input="signed digit", base={1: 8}, full={1: 32}, of="R-SG-40"),
       "B2-OO-85": dict(TW, S=10, friction=0.85, input="digit from zero", base={1: 4}, full={1: 16}, of="R-OO-85"), "B2-OO-40": dict(TW, S=11, friction=0.40, input="digit from zero", base={1: 4}, full={1: 16}, of="R-OO-40"),
       "A8-85": dict(weights="resident", input="x", tune=0, S=12, friction=0.85, base={1: 4}, full={1: 16}, of="R-SG-85"), "A8-40": dict(weights="resident", input="x", tune=0, S=13, friction=0.40, base={1: 4}, full={1: 16}, of="R-SG-40")}
D.SETS.update(NEW); D.PART["twin1"] = (1, 0); _rows, _tuned, _jobs, _files = D.group_rows, D.tuned, D.jobs_of, D.files


def table(f):
    return json.load(open(TABLE, encoding="utf-8"))["tables"]["%.2f" % f]


def inverse(f):
    """G: |x| -> clock size with u(G) = |x|; sizes above the last value of u stay at 1"""
    from scipy.interpolate import PchipInterpolator
    t = table(f); p = PchipInterpolator(t["u"], t["g"]); return lambda x: np.clip(p(np.minimum(x, t["u"][-1])), 0.0, 1.0)


def draws(name, part, group):
    """trit, value that the input stands for, clock factor, kind of zero: [cell][slot]; and what was drawn"""
    s = D.SETS[name]; g = np.random.default_rng([D.seed(name, part, group, 0), 8]); f = s["friction"]
    if s["weights"] == "swapped":
        t = g.integers(-1, 2, (16, NS)); t[:, 0] = t[:, 1]; z = np.array([["" if t[c, k] else "HL"[(c + 1 + max(k, 1)) % 2] for k in range(NS)] for c in range(16)])
    else:
        t = np.repeat(g.integers(-1, 2, 16)[:, None], NS, 1); z = np.full((16, NS), "", dtype="U1"); n = 0
        for c in range(16):
            if t[c, 0] == 0:
                z[c] = "HL"[n % 2]; n += 1
    if s["input"] == "sign":
        b = g.integers(0, 2, (16, NS)); b[:, 0] = 1; q = 2 * b - 1; return t, q, q.astype(float), z, b
    if s["input"] == "x":
        a = g.integers(0, 256, (16, NS)); a[:, 0] = 255; x = (2.0 * a - 255) / 255; return t, x, np.sign(x) * inverse(f)(np.abs(x)), z, a
    i = g.integers(0, 4, (16, NS)); i[:, 0] = 3; T = table(f)
    if s["input"] == "signed digit":
        d = np.array([-3, -1, 1, 3])[i]; return t, d, np.sign(d) * np.where(np.abs(d) == 1, T["g_1"], 1.0), z, d
    return t, i, np.array([0.0, T["g_1"], T["g_2"], 1.0])[i], z, i


def group_rows(name, part, group):
    if name not in NEW:
        return _rows(name, part, group)
    s = D.SETS[name]; t, q, g, z, raw = draws(name, part, group); sc = D.PART[part][1]; out = []; num = float if s["input"] == "x" else int
    for c in range(16):
        for k, kind in enumerate("PN"):
            st = "".join(z[c, i] if t[c, i] == 0 else D.STATE[int(t[c, i]), kind] for i in range(NS)); sd = D.seed(name, part, group, 2 * c + k)
            out.append(A.spec(kind, st, g[c], s["friction"], scale=sc, seed=sd if sc else None, set=name, part=part, group=group, cell=c + 1, trit=[int(x) for x in t[c]], zero=[{"": "", "H": "zero-high", "L": "zero-low"}[x] for x in z[c]], drawn=[int(x) for x in raw[c]], q=[num(x) for x in q[c]], draw_seed=[D.seed(name, part, group, 0), 8]))
    return out


def scaled(name):
    """step and axis of a set: its own (S-SG), or those of its R set, for B2 with a third of the step"""
    s = D.SETS[name]; c = D.frozen(s["of"]); assert c, "no frozen choice of " + s["of"]; return dict(c, step=c["step"] / 3) if name.startswith("B2") else c


def tuned(name):
    if name not in NEW or name.startswith("S-SG"):
        return _tuned(name)
    if name.startswith("A8"):
        return None
    f0, f1 = _files(name, "tune0", 2), _files(name, "tune1", 2)
    if len(f0) < 2 or len(f1) < 2:
        return None
    D0, D1 = R.Set(f0), R.Set(f1); c = dict(scaled(name)); par = D.SETS[name]["input"] == "signed digit"; c["per_K"] = []; c["table"] = dict(file="table_sizes.json", sha256=A.sha(TABLE), written=json.load(open(TABLE))["written"], g_1=table(D.SETS[name]["friction"])["g_1"], g_2=table(D.SETS[name]["friction"])["g_2"]); c["unit"] = "third of a step"; c["from_set"] = D.SETS[name]["of"]
    for K in (1, 2, 4, 8, 16):
        s, e, m = R.spread(D1, D0, c, K); nf, _ = R.count(D0, K, c); c["per_K"].append(dict(K=K, tuning_reads=m, spread=s, spread_across=e, F_plain=0.5 / s, F_parity=1.0 / s if par else None, noise_free={k: nf[k] for k in ("reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c")}))
    c.update(speed_noise_free=float(D0.umax.max()), density_min_noise_free=float(D0.low.min()), speed_with_noise_tuning=float(D1.umax.max()), density_min_with_noise_tuning=float(D1.low.min()), rows_lost_tuning=int(D1.lost.sum())); c.pop("written", None); c.pop("set", None); c.pop("what", None); c.pop("read_end", None); return c, D0, D1


def jobs_of(step):
    p = step.split(":"); name = p[1]
    if p[0] == "twin":
        return [(D.fname(name, "twin1", g), group_rows(name, "twin1", g), "f4", dict(set=name, part="twin1", group=g)) for g in (range(*[int(x) + i for i, x in enumerate(p[3].split("-"))]) if len(p) > 3 else range(1, D.SETS[name]["base"][1] + 1))]
    if p[0] == "test" and name in NEW and len(p) < 3:
        step += ":1" if 2 not in D.SETS[name]["base"] else ""
    if name.startswith("A8"):                                                  # nothing to freeze: step, axis and table are frozen already
        r = [int(x) for x in p[3].split("-")] if len(p) > 3 else [1, D.SETS[name]["base"][1]]; return [(D.fname(name, "test1", g), group_rows(name, "test1", g), "f4", dict(set=name, part="test1", group=g)) for g in range(r[0], r[1] + 1)]
    return _jobs(step)


D.group_rows, D.tuned, D.jobs_of = group_rows, tuned, jobs_of; _frozen = D.frozen
D.frozen = lambda name: (_frozen(D.SETS[name]["of"]) if name.startswith("A8") else _frozen(name))


# ================================================================ results
def seconds_of(files):
    """{engine: arm rows, seconds per arm row} from the heads of the row files (as drive8.one_set)"""
    out = {}
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        for i in d["runs"]:
            n = i.get("rows_of_this_file", i["rows"]); a = out.setdefault("%s, %s precision, %s noise" % (d["engine"]["device"], dict(f8="double", f4="single")[i["precision"]], "with" if d["rows"][0]["noise_scale"] else "without"), [0, 0.0]); a[0] += n; a[1] += i["seconds"] * n / i["rows"]
    return {k: dict(arm_rows=n, seconds_per_arm_row=round(t / n, 3)) for k, (n, t) in out.items()}


def b2_set(name):
    s = D.SETS[name]; x = tuned(name)
    if x is None:
        return None
    now, D0, D1 = x; f = _files(name, "test1"); T = R.Set(f) if f else None; c = scaled(name); par = s["input"] == "signed digit"; t = table(s["friction"]); from_t = (lambda q: lambda g: float(q(g)))(__import__("scipy.interpolate").interpolate.PchipInterpolator(t["g"], t["u"])); out = dict(name=name, friction_ps=s["friction"], clock=A.CLOCK[s["friction"]], weights="resident", input=s["input"], size="full" if len(f) >= s["full"][1] else "base" if len(f) >= s["base"][1] else "part of the base size", unit="third of a step", g_1=t["g_1"], g_2=t["g_2"], table=now["table"], step_from=s["of"], theta_deg=c["theta_deg"], step=3 * c["step"], zeros=c["zeros"], largest_y_at_g_0=float(np.abs(D0.Y[..., A.MAIN][:, :, :, 1:][np.repeat(D0.g[:, :, None, 1:], 2, 2) == 0]).max()) if (D0.g[:, :, 1:] == 0).any() else None, arm_rows=32 * (4 + len(f)), rows_lost=int(D0.lost.sum() + D1.lost.sum() + (T.lost.sum() if T else 0)), speed_noise_free=now["speed_noise_free"], density_min_noise_free=now["density_min_noise_free"], per_K=[])
    sec = seconds_of(_files(name, "tune0") + _files(name, "tune1") + f); out.update(seconds_per_arm_row=min(x["seconds_per_arm_row"] for k, x in sec.items() if "with noise" in k), seconds_per_arm_row_by_engine=sec)
    for p in now["per_K"]:
        K = p["K"]; only = {} if par else dict(wrong_parity=None); e = dict(p, tests=[], works=None, noise_free=dict(p["noise_free"], **only))        # the parity rule is for the signed digits only
        if T:
            q, wrong = R.count(T, K, c); q.update(only, **({} if par else dict(lowest_right_parity=None))); e["tests"].append(dict(noise_scale=1, groups=len(T.groups), **q, F_plain_test=0.5 / q["rms_v_minus_c"], F_parity_test=1.0 / q["rms_v_minus_c"] if par else None, F_test_note="0.5 or 1 over the root mean square of 3v - c of the test reads (an addition)", rows_lost=int(T.lost.sum()), speed_with_noise=float(T.umax.max()), density_min_with_noise=float(T.low.min()))); k = "wrong_parity" if par else "wrong_plain"; e["works"] = bool(q[k] == 0 and p["noise_free"][k] == 0 and not T.lost.any() and not D1.lost.any()); out.setdefault("wrong_reads", []).extend(dict(K=K, **w) for w in [w for w in wrong if par or w["plain"] != w["count"]][:60])
            F = R.Set.__new__(R.Set); F.__dict__.update(T.__dict__); h = np.sign(T.q) * np.vectorize(lambda d: 3 * from_t(abs(d) / 3))(T.q); F.z = np.repeat((T.trit * h)[..., None], len(A.ENDS), -1).astype(complex) * c["step"] * np.exp(1j * c["theta"]); q2, _ = R.count(F, K, c); e["without_table"] = dict(largest_error_thirds=q2["largest_abs_v_minus_c"], wrong_noise_free_plain=q2["wrong_plain"], wrong_noise_free_parity=q2["wrong_parity"] if par else None, wrong_noise_free=q2[k], reads=q2["reads"], how="arithmetic from the table of clock sizes with g = |d|/3, for the inputs of the test groups")
        out["per_K"].append(e)
    return out


MS1 = 2 / 3 * (256 ** 2 - 1) / (3 * 255 ** 2)                                     # mean of (t x)^2 of one cell for uniform trits and a uniform in 0 to 255


def a8_set(name):
    s = D.SETS[name]; f1, f0 = _files(name, "test1"), _files(name, "twin1"); n = min(len(f1), len(f0))
    if n < s["base"][1]:
        return None
    c = scaled(name); X = {1: R.Set(f1[:n]), 0: R.Set(f0[:n])}; out = dict(name=name, friction_ps=s["friction"], clock=A.CLOCK[s["friction"]], weights="resident", input="x = (2a - 255)/255, a uniform in 0 to 255; g = sign(x) G(abs(x))", size="base" if n < s["full"][1] else "full", table=dict(file="table_sizes.json", sha256=A.sha(TABLE)), step_from=s["of"], theta_deg=c["theta_deg"], step=c["step"], arm_rows=64 * n, rows_lost=int(sum(x.lost.sum() for x in X.values())), speed_with_noise=float(X[1].umax.max()), density_min_with_noise=float(X[1].low.min()), per_K=[])
    for K in (1, 16, 64):
        r = {k: x.reads(K, c) for k, x in X.items()}; e = {k: (v["v"] - v["c"])[np.isfinite(v["v"])] for k, v in r.items()}; y = r[0]["c"]; ms = float((y ** 2).mean()); q = lambda a: float(np.sqrt((a ** 2).mean())); d = lambda a: float(10 * math.log10(ms / (a ** 2).mean())); out["per_K"].append(dict(K=K, reads=int(y.size), rms_sum=math.sqrt(ms), rms_e_noise_free=q(e[0]), rms_e_with_noise=q(e[1]), mean_e_noise_free=float(e[0].mean()), mean_e_with_noise=float(e[1].mean()), ratio_dB_noise_free=d(e[0]), ratio_dB_with_noise=d(e[1]), mean_square_of_the_sum_on_average=K * MS1, ratio_dB_with_noise_average_sum=float(10 * math.log10(K * MS1 / (e[1] ** 2).mean())), chance_error_of_rms_e_with_noise=q(e[1]) / math.sqrt(2 * e[1].size)))
    out["seconds_per_arm_row_by_engine"] = seconds_of(f1[:n] + f0[:n])
    return out


def swapped_set(name):
    q, w = D.one_set(name)
    if q:
        q["wrong_reads"] = w
    return q


def read():
    L = []; P = []; p = P.append
    for name in NEW:
        q = swapped_set(name) if name.startswith("S-SG") else b2_set(name) if name.startswith("B2") else a8_set(name)
        if q:
            L.append(q)
    S, B, E = ([q for q in L if q["name"].startswith(k)] for k in ("S-SG", "B2", "A8")); f_ = D.f_; n_ = lambda x: "-" if x is None else "%d" % x
    if S:
        p(D.tables(S, [w for q in S for w in q["wrong_reads"]]))
    if B:
        p("\n### B2: two bits per input and slot (all numbers in thirds of a step; step and axis of the R set)\n\n| set | g_1, g_2 | K | tuning reads, spread | F plain; parity | noise-free: wrong plain, parity (reads) | test reads | wrong plain, parity | root mean square, largest of 3v - c | lowest right plain; parity | without the table (g = abs(d)/3): largest error, wrong plain, parity | works |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
        for q in B:
            for k in q["per_K"]:
                t = (k["tests"] or [None])[0]; w = k.get("without_table"); p("| %s | %.4f, %.4f | %d | %d, %.4f | %.2f; %s | %d, %s (%d) | %s | %s | %s | %s | %s | %s |" % (q["name"], q["g_1"], q["g_2"], k["K"], k["tuning_reads"], k["spread"], k["F_plain"], f_(k["F_parity"], 2), k["noise_free"]["wrong_plain"], n_(k["noise_free"]["wrong_parity"]), k["noise_free"]["reads"], t["reads"] if t else "-", "%d, %s" % (t["wrong_plain"], n_(t["wrong_parity"])) if t else "-", "%.4f, %.4f" % (t["rms_v_minus_c"], t["largest_abs_v_minus_c"]) if t else "-", "%s; %s" % (f_(t["lowest_right_plain"], 3), f_(t["lowest_right_parity"], 3)) if t else "-", "%.3f, %d, %s" % (w["largest_error_thirds"], w["wrong_noise_free_plain"], n_(w["wrong_noise_free_parity"])) if w else "-", {None: "-", True: "yes", False: "no"}[k["works"]]))
    if E:
        p("\n### A8: one slot per activation, read without rounding (e = v - sum of t x, in steps)\n\n| set | K | reads | root mean square of the sum | root mean square of e: without noise; with noise | ratio (dB): without noise; with noise | with noise, against the average mean square of the sum (an addition) |\n|---|---|---|---|---|---|---|")
        for q in E:
            for k in q["per_K"]:
                p("| %s | %d | %d | %.3f | %.5f; %.4f | %.1f; %.1f | %.1f |" % (q["name"], k["K"], k["reads"], k["rms_sum"], k["rms_e_noise_free"], k["rms_e_with_noise"], k["ratio_dB_noise_free"], k["ratio_dB_with_noise"], k["ratio_dB_with_noise_average_sum"]))
    json.dump(dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), sets=L), open(os.path.join(HERE, "sets8b.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P) or "no set complete"; open(os.path.join(HERE, "logs", "sets8b.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


def check():
    sd = []
    for name, s in NEW.items():
        parts = [("tune1", s["tune"])] * bool(s["tune"]) + [("test%d" % k, n) for k, n in s["full"].items()]; x = []
        for part, n in parts:
            for g in range(1, n + 1):
                r = group_rows(name, part, g); sd += [q["seed"] for q in r]; x += r
        t = np.array([q["trit"][1:] for q in x]); g = np.array([q["g"] for q in x]); q_ = np.array([q["q"][1:] for q in x], float); r = group_rows(name, "tune0" if s["tune"] else "twin1", 1); b = group_rows(name, "tune1" if s["tune"] else "test1", 1); assert all(u["g"] == v["g"] and u["trit"] == v["trit"] and u["states"] == v["states"] and u["seed"] is None for u, v in zip(r, b)) and (g[:, 0] == 1.0).all()
        for q in x:
            for k in range(NS):
                P, z = q["states"][k], q["zero"][k]; tr = q["trit"][k]; assert (P == {1: "H", -1: "L"}[tr] if q["kind"] == "P" else P == {1: "L", -1: "H"}[tr]) if tr else P == ("H" if z == "zero-high" else "L")
                if not tr and s["weights"] == "swapped" and k:
                    assert z == ("zero-high" if (q["cell"] + k) % 2 == 0 else "zero-low")
        print("%s: %d arm rows in full size; trits -1, 0, +1: %s; mean size of g %.3f; inputs %s; first row %s %s" % (name, len(x), ["%.3f" % (t == v).mean() for v in (-1, 0, 1)], np.abs(g[:, 1:]).mean(), sorted(set(q_.ravel()))[:4] if s["input"] != "x" else "from %.3f to %.3f" % (q_.min(), q_.max()), x[0]["states"], [round(v, 3) for v in x[0]["g"][:5]]))
    print("seeds:", len(sd), "different:", len(set(sd)), "from", min(sd), "to", max(sd)); f = inverse(0.85); T = table(0.85); print("G(1/3), G(2/3), G(1) at 0.85 ps:", [round(float(f(np.array(v))), 5) for v in (1 / 3, 2 / 3, 1.0)], "table", T["g_1"], T["g_2"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    D.queue(int(a[1]), a[2:]) if a[0] == "queue" else dict(check=check, read=read)[a[0]]()
