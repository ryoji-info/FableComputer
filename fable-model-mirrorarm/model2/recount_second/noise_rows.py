# -*- coding: utf-8 -*-
"""Step 5: the noise of the read in the stored rows, against the prediction of the recount's own program (own_model.py: own_<job>.json).
Residual = read of a noisy row minus read of the noise-free row of the same set, clock, arm and slot, at the frozen read end; slots 1 to 16.
    noise_rows.py   -> noise_rows.json, printed log

per quadrature   sqrt( mean |residual|^2 / 2 ), by the bit that the slot holds; chance error of such a number from n residuals: 1/(2 sqrt n)
port             spread of SUM (A - B) and CARRY (A + B) along the frozen axis = rms over 1,024 slots; chance error 2.2 %
prediction       variance along the axis = [u C(bit of A) u + u C(bit of B) u] / W, mean over the slots; C from own_model.py"""
import collections, glob, json, math, os, time
import numpy as np
from second_reading import everything, group, freeze, READ_ENDS, PAIRS_AB, COUNTED, SLOT, lost_time, HERE

D = everything("rows"); D.update(everything("b_rows")); ME = json.load(open(os.path.join(HERE, "recount_second.json"), encoding="utf-8")); W = {1.0: 0.686, 2.0: 0.1715}; bitsA = np.array([PAIRS_AB[s][0] for s in COUNTED]); bitsB = np.array([PAIRS_AB[s][1] for s in COUNTED]); out = {}


def arr(r, e):
    tl = lost_time(r); return np.array([np.nan if r["y"][s][e] is None or s * SLOT + READ_ENDS[e] >= tl else r["y"][s][e] for s in COUNTED], complex)


def measure(name, what, scale, clock, e, free):
    P = group(D, name, what, scale, clock); A, B = (np.stack([arr(p[i], e) - arr(free[i], e) for p in P]) for i in (0, 1)); f = freeze(*free, e); r = {}; al = np.concatenate([A, B]); bi = np.concatenate([np.tile(bitsA, (len(A), 1)), np.tile(bitsB, (len(B), 1))]); ok = np.isfinite(al)
    for b in (0, 1):
        q = al[ok & (bi == b)]; v = np.stack([q.real, q.imag]); r["bit%d" % b] = dict(n=q.size, per_quadrature=float(np.sqrt((np.abs(q) ** 2).mean() / 2)), cov=(v @ v.T / q.size).tolist(), mean=[float(q.real.mean()), float(q.imag.mean())])
    q = al[ok]; r["all"] = float(np.sqrt((np.abs(q) ** 2).mean() / 2)); r["n"] = int(q.size); r["read_end"] = READ_ENDS[e]; r["axes"] = {o: f[o][0] for o in f}; r["ports"] = {}
    for o, z in (("SUM", A - B), ("CARRY", A + B), ("OR", A + B)):
        v = (z * np.exp(-1j * math.radians(f[o][0]))).real; w = (z * np.exp(-1j * math.radians(f[o][0]))).imag; k = np.isfinite(v); v, w = v[k], w[k]; s = float(np.sqrt((v ** 2).mean())); r["ports"][o] = dict(n=int(v.size), spread=s, across=float(np.sqrt((w ** 2).mean())), mean_over_its_error=float(v.mean() / (s / math.sqrt(v.size))), kurtosis=float((v ** 4).mean() / (v ** 2).mean() ** 2), largest=float(np.abs(v).max() / s))
    c = lambda x, y: float(np.abs((x * np.conj(y)).mean()) / np.sqrt((np.abs(x) ** 2).mean() * (np.abs(y) ** 2).mean()))
    if ok.all():
        r["between"] = dict(next_slot=c(np.concatenate([A, B])[:, 1:], np.concatenate([A, B])[:, :-1]), arms_of_a_pair=c(A, B), next_pair=c(np.concatenate([A[1:], B[1:]]), np.concatenate([A[:-1], B[:-1]])), chance=1 / math.sqrt(q.size)); one = np.sqrt((np.abs(np.concatenate([A, B])) ** 2).mean(1) / 2); r["single_rows"] = [float(one.min()), float(one.max())]
    return r


def predicted(job, clock, axes, scale):
    """from own_<job>.json: {port: spread}, and per quadrature by bit"""
    if job.startswith("P6"): job += "_soft0.01"
    f = os.path.join(HERE, "own2_%s.json" % job); f = f if os.path.exists(f) else os.path.join(HERE, "own_%s.json" % job)
    if not os.path.exists(f): return None
    j = json.load(open(f, encoding="utf-8")); C = {q["bit"]: np.array(q["cov"]) for q in j["rows"] if q["clock"] == clock and "cov" in q}
    if len(C) < 2: return None
    r = dict(bit0=math.sqrt(np.trace(C[0]) / 2 / W[scale]), bit1=math.sqrt(np.trace(C[1]) / 2 / W[scale])); u = {o: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) for o, a in axes.items()}
    r.update({o: math.sqrt(np.mean([v @ (C[a] + C[b]) @ v for a, b in (PAIRS_AB[s] for s in COUNTED)]) / W[scale]) for o, v in u.items()}); return r


F = collections.OrderedDict()
for S in ME["sets"] + ME["B1"]:
    if S["name"] == "A85-G-40": continue
    n = S["name"]; o = out[n] = {}
    for C in S["clocks"]:
        c = C["clock"]
        if C["read_end"] is None: continue
        e = READ_ENDS.index(C["read_end"]); free = group(D, n, "tune", 0, c)[0]; o["tune %.3f" % c] = measure(n, "tune", 1, c, e, free)
        for sc in (1, 2):
            if (n, "test", float(sc), c, 0, "A") in D: o["test %.3f x%d" % (c, sc)] = measure(n, "test", sc, c, e, free)
        if c == S["nominal_clock"]:
            if (n, "r1noise", 1.0, c, 0, "A") in D: o["r1noise %.3f" % c] = measure(n, "r1noise", 1, c, e, group(D, n, "r1noise", 0, c)[0])
            if (n, "kappa1", 1.0, c, 0, "A") in D: o["kappa1 %.3f" % c] = measure(n, "kappa1", 1, c, e, group(D, n, "kappa1", 0, c)[0])
            if (n, "finetest", 1.0, c, 0, "A") in D: o["finetest %.3f" % c] = measure(n, "finetest", 1, c, e, group(D, n, "finetune", 0, c)[0])
print("noise of the read, single arm, per quadrature, as measured in the rows (n residuals of both arms); spreads of the ports\n%-11s %-16s %5s %7s  %-9s %-9s  %-9s %-9s  | mean/error SUM, CARRY; kurtosis (3); largest/spread | single rows from, to | next slot, arms, next pair (chance)" % ("set", "rows", "n", "read end", "bit 0", "bit 1", "SUM", "CARRY"))
for n, o in out.items():
    for k, r in o.items():
        p = r["ports"]; b = r.get("between"); print("%-11s %-16s %5d %7.3f  %.6f  %.6f   %.6f  %.6f  | %+.1f %+.1f; %.2f %.2f; %.2f %.2f | %s | %s" % (n, k, r["n"], r["read_end"], r["bit0"]["per_quadrature"], r["bit1"]["per_quadrature"], p["SUM"]["spread"], p["CARRY"]["spread"], p["SUM"]["mean_over_its_error"], p["CARRY"]["mean_over_its_error"], p["SUM"]["kurtosis"], p["CARRY"]["kurtosis"], p["SUM"]["largest"], p["CARRY"]["largest"], "%.4f, %.4f" % tuple(r["single_rows"]) if b else "-", "%.3f %.3f %.3f (%.3f)" % tuple(b.values()) if b else "-"))
print("\nnoise scale 2 against 1 (expected 2; chance error 1.6 % for the arms, 3.1 % for a port)")
for n, o in out.items():
    for k in o:
        if k.endswith("x2"):
            a, b = o[k], o[k.replace("x2", "x1")]; print("   %-11s %-14s arms %.3f   SUM %.3f   CARRY %.3f" % (n, k[:-3], a["all"] / b["all"], a["ports"]["SUM"]["spread"] / b["ports"]["SUM"]["spread"], a["ports"]["CARRY"]["spread"] / b["ports"]["CARRY"]["spread"]))
print("\nagainst the recount's own program: measured / predicted.  'at rest': clock 0; 'driven': around the noise-free run with the clock")
for n, o in out.items():
    for k, r in o.items():
        c = float(k.split()[1]); sc = 2.0 if k.endswith("x2") else 1.0; job = {"r1noise": n + "_sigma0", "kappa1": n + "_kappa1", "finetest": n}.get(k.split()[0], n)
        if n == "MC2-M-85" and c == 0.15: job = "MC2-M-85_015"
        q0, q1 = predicted(job, 0.0, r["axes"], sc), predicted(job, c, r["axes"], sc)
        if q0 is None and q1 is None: continue
        r["predicted_at_rest"], r["predicted_driven"] = q0, q1; g = lambda q: "-" if q is None else "bits %.3f %.3f, SUM %.3f, CARRY %.3f" % (r["bit0"]["per_quadrature"] / q["bit0"], r["bit1"]["per_quadrature"] / q["bit1"], r["ports"]["SUM"]["spread"] / q["SUM"], r["ports"]["CARRY"]["spread"] / q["CARRY"]); print("   %-11s %-16s (n %4d) at rest: %-46s driven: %s" % (n, k, r["n"], g(q0), g(q1)))
out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(out, open(os.path.join(HERE, "noise_rows.json"), "w", encoding="utf-8"), indent=1); print(out["written"])
