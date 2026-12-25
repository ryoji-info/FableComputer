# -*- coding: utf-8 -*-
"""Step 6: growth rates, onsets and singular values of stage B (parts B2, B3) out of the stored phasors only (second\\b_raw\\*.npz).  stageB_second.json is not opened here.
    stageB_recount.py   -> recount_stageB.json, printed log

What the files hold: Z[n, case, start] = phasor at 1 THz of the small wave over carrier period n + 1; F[n, case, start] = the number by which the wave was multiplied after that period.  One period is 1 ps.
So with v = (Re Z, Im Z):  v(n+1) = F(n) A v(n)  with one real 2 x 2 matrix A for a case, once only the slowest 1-THz wave is left (the pump at 2 THz mixes Z with its mirror image Z*, so A is not a complex number).
    rate      = ln |largest eigenvalue of A|, A by least squares over both starts and the periods 21 to 40; eigenvalues from trace and determinant
    rate_rec  = the same from the recurrence  v(n+2) = F(n+1) [ tr v(n+1) - det F(n) v(n) ], least squares for tr and det alone
    slope1/2  = slope of ln|Z(n)| - sum of ln F before n, for each start by itself
Singular values: input phasor c on the outer gates, output phasor z = alpha c + beta c*; with z0 for c = a and z1 for c = i a: alpha = (z0 - i z1)/2a, beta = (z0 + i z1)/2a; the two gains are |alpha| + |beta| and ||alpha| - |beta||."""
import glob, hashlib, json, math, os, time
import numpy as np

SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second"); RAW = os.path.join(SEC, "b_raw"); HERE = os.path.dirname(os.path.abspath(__file__)); num = lambda x: None if x is None or not np.isfinite(x) else float(x)


def pairs(Z, F, first):
    """columns x(n) = F(n) v(n) and y(n) = v(n+1) of both starts; the periods (counted from 1) of y run from first on"""
    x, y = [], []
    for j in range(Z.shape[1]):
        for n in range(first - 2, len(Z) - 1):
            x.append((F[n, j] * Z[n, j].real, F[n, j] * Z[n, j].imag)); y.append((Z[n + 1, j].real, Z[n + 1, j].imag))
    return np.array(x).T, np.array(y).T


def eig2(t, d):
    """the two eigenvalues of a real 2 x 2 matrix from trace and determinant, the larger first"""
    q = complex(t * t / 4 - d) ** 0.5; a, b = t / 2 + q, t / 2 - q; return (a, b) if abs(a) >= abs(b) else (b, a)


def rate_map(Z, F, first=21, cut=0.0):
    x, y = pairs(Z, F, first); g = x @ x.T; w, U = np.linalg.eigh(g); inv = sum(np.outer(U[:, i], U[:, i]) / w[i] for i in range(2) if w[i] > cut * cut * w[1]); A = y @ x.T @ inv; a, b = eig2(A[0, 0] + A[1, 1], A[0, 0] * A[1, 1] - A[0, 1] * A[1, 0])
    return math.log(abs(a)), abs(math.degrees(math.atan2(a.imag, a.real))), math.log(max(abs(b), 1e-300)), math.sqrt(max(w[0], 0) / w[1]), float(np.abs(A @ x - y).max() / np.abs(y).max())


def rate_recurrence(Z, F, first=21):
    M, r = [], []
    for j in range(Z.shape[1]):
        for n in range(first - 2, len(Z) - 2):
            for f in (np.real, np.imag):
                M.append((F[n + 1, j] * f(Z[n + 1, j]), -F[n + 1, j] * F[n, j] * f(Z[n, j]))); r.append(f(Z[n + 2, j]))
    M, r = np.array(M), np.array(r); s = np.abs(M).max(0); (t, d), *_ = np.linalg.lstsq(M / s, r, rcond=None); return math.log(max(abs(eig2(t / s[0], d / s[1])[0]), 1e-300))


def slope(l):
    n = np.arange(len(l)); n = n - n.mean(); return float((n * (l - l.mean())).sum() / (n * n).sum())


def unwound(Z, F):
    return np.log(np.abs(Z)) - np.vstack([np.zeros((1, F.shape[1])), np.cumsum(np.log(F), 0)[:-1]])


def one(Z, F):
    """all estimates of one case; None if a number is missing"""
    if not (np.isfinite(Z).all() and np.isfinite(F).all() and (np.abs(Z) > 0).all()):
        return None
    r, turn, second, flat, misfit = rate_map(Z, F); c = rate_map(Z, F, cut=1e-3); l = unwound(Z, F)[20:]
    try:
        rr = rate_recurrence(Z, F)
    except Exception:
        rr = float("nan")
    s = [slope(l[:, j]) for j in (0, 1)]; sc = max(float(np.abs(l[:, j] - l[:, j].mean() - s[j] * (np.arange(20) - 9.5)).max()) for j in (0, 1))
    return dict(rate=r, rate_with_cut=c[0], turn_deg=c[1], second=second, flatness=flat, misfit=misfit, rate_recurrence=num(rr), slope1=s[0], slope2=s[1], scatter=sc, rate_periods_11_to_40=rate_map(Z, F, 11, 1e-3)[0], rate_periods_31_to_40=rate_map(Z, F, 31, 1e-3)[0])


def zero(rows, key="rate_with_cut"):
    """onset: the first pump at which the rate goes from below zero to zero or above; straight line between the two neighbouring pumps that have a rate"""
    ok = [r for r in rows if r.get(key) is not None and not r["lost"]]
    for a, b in zip(ok, ok[1:]):
        if a[key] < 0 <= b[key]:
            w = a[key] / (a[key] - b[key]); f = lambda k: a[k] + w * (b[k] - a[k]); return dict(p=f("p"), umax=f("umax"), density_min=f("density_min"), between=[a["p"], b["p"]])
    return None


def load(f):
    d = np.load(f); return {k: d[k] for k in d.files}


if __name__ == "__main__":
    out = dict(made_by="recount", what="stage B, parts B2 and B3, from second\\b_raw", files={}, B2_all_rows=[], B2=[], direct=[], independent=[], B3=[], loaded=[])
    # ------------------------------------------------------------------------------------------------ B2: every case of every batch
    P = {}
    for f in sorted(glob.glob(os.path.join(RAW, "b2_*.npz"))):
        n = os.path.basename(f)[3:-4]; out["files"][os.path.basename(f)] = hashlib.sha256(open(f, "rb").read()).hexdigest(); d = load(f)
        if n.endswith(".free"):
            continue
        for i in range(len(d["p"])):
            lost = bool(d["lost"][i]); S = d["S"][i]; m = int(d["cells"]); e = None if lost else one(d["Z"][:, i], d["F"][:, i]); r = dict(batch=n, law=str(d["law"]), end=str(d["end"]), width=float(d["wid"]), k_edge=float(d["k_edge"]), cells=m, tau=str(d["tau"][i]), R=float(d["R"][i]), a0=float(d["a0"][i]), p=float(d["p"][i]), lost=lost, umax=None if lost else num(d["umax"][i]), density_min=None if lost else num(d["low"][i]), rest=None if lost else num(d["rest"][i]))
            r["state_finite"] = bool(np.isfinite(S).all()); r["steps_per_half_period"] = int(d["m"]); r["periods"] = len(d["Z"]); r.update(e or dict(rate=None, rate_with_cut=None)); out["B2_all_rows"].append(r)
            z = np.abs(d["Z"][:, i]) * d["F"][:, i]; r["wave_after_the_factor"] = None if lost or not np.isfinite(z).all() else [float(z.min()), float(z.max())]      # must be a0: then the factors are those of the text
            if not n.startswith(("main_", "control_")):
                P.setdefault((r["law"], r["tau"], r["R"], r["end"], r["width"], r["k_edge"], r["cells"], r["a0"]), {}).setdefault(r["p"], []).append(r)
    bad = [(r["batch"], r["p"], r["R"], r["wave_after_the_factor"]) for r in out["B2_all_rows"] if r["wave_after_the_factor"] and max(abs(q / r["a0"] - 1) for q in r["wave_after_the_factor"]) > 1e-9]; print("factors: |Z| x factor = wanted size in every period of every case, except %d cases %s" % (len(bad), bad[:4]))
    print("cases: %d, lost %d, without a readable rate though not lost %d" % (len(out["B2_all_rows"]), sum(r["lost"] for r in out["B2_all_rows"]), sum(not r["lost"] and r["rate"] is None for r in out["B2_all_rows"])))
    # ------------------------------------------------------------------------------------------------ one row per pump: of the rows of the same case the one whose pumped state changes least; the others are kept beside it
    for k in sorted(P, key=lambda k: (k[3], k[4], k[5], k[6], k[7], k[0] != "M", k[1] != "85", k[2])):
        rows = []
        for p in sorted(P[k]):
            c = sorted(P[k][p], key=lambda r: (r["lost"], r["rate"] is None, r["rest"] if r["rest"] is not None else 9)); r = dict(c[0]); r["others"] = [dict(batch=x["batch"], lost=x["lost"], rate_with_cut=x["rate_with_cut"], rest=x["rest"], umax=x["umax"]) for x in c[1:]]; rows.append(r)
        o = zero(rows); alt = {}
        for q in ("rate", "rate_recurrence", "slope1", "slope2", "rate_periods_11_to_40", "rate_periods_31_to_40"):
            z = zero(rows, q); alt[q] = z and z["p"]
        out["B2"].append(dict(zip(("law", "tau", "R", "end", "width", "k_edge", "cells", "a0"), k), onset=o, onset_by_other_estimates=alt, lost_pumps=[r["p"] for r in rows if r["lost"]], rows=rows))
    # ------------------------------------------------------------------------------------------------ direct runs, independent program
    for f in sorted(glob.glob(os.path.join(RAW, "b2_*.free.npz"))):
        d = load(f); A = np.abs(d["Z"]); s = lambda i, a, b: slope(np.log(A[a:b, i])) if np.isfinite(A[a:b, i]).all() and (A[a:b, i] > 0).all() else None
        for i in range(len(d["p"])):
            lost = np.isfinite(d["lost_at"][i]); out["direct"].append(dict(batch=os.path.basename(f)[3:-9], law=str(d["law"]), end=str(d["end"]), k_edge=float(d["k_edge"]), cells=int(d["cells"]), tau=str(d["tau"][i]), R=float(d["R"][i]), p=float(d["p"][i]), lost_at=num(d["lost_at"][i]), lost_after_ps=float(d["lost_at"][i] * 0.24735) if lost else None, size={str(n): num(A[n - 1, i]) for n in (6, 11, 21, 41, 61, 101, 150)}, slope_11_20=s(i, 10, 20), slope_21_60=s(i, 20, 60), slope_61_150=s(i, 60, 150), umax_last_ten=None if lost else float(d["umax"][140:, i].max()), density_min_last_ten=None if lost else float(d["low"][140:, i].min())))
    for f in sorted(glob.glob(os.path.join(RAW, "b2indep_*.npz"))):
        n = os.path.basename(f)[8:-4]; out["files"][os.path.basename(f)] = hashlib.sha256(open(f, "rb").read()).hexdigest(); d = load(f); A = np.abs(d["Z1"]); T = len(A)
        if n.startswith("try"):
            continue
        s = lambda i, a, b: slope(np.log(A[a:b, i])) if np.isfinite(A[a:b, i]).all() and (A[a:b, i] > 0).all() else None; rows = [dict(p=float(p), slope_second_half=s(i, T // 2, T), slope_second_quarter=s(i, T // 4, T // 2), size_last=num(A[-1, i]), umax_last_ten=num(d["umax"][-10:, i].max()), density_min_last_ten=num(d["low"][-10:, i].min())) for i, p in enumerate(d["p"])]; z = None
        for a, b in zip(rows, rows[1:]):
            g, h = [x["slope_second_half"] if x["slope_second_half"] is not None else x["slope_second_quarter"] for x in (a, b)]
            if z is None and g is not None and h is not None and g < 0 <= h: z = a["p"] + (b["p"] - a["p"]) * g / (g - h)
        out["independent"].append(dict(run=n, law=str(d["law"]), R=float(d["R"]), tau=str(d["tau"]), cells=int(d["cells"]), wall=str(d["wall"]), periods=T, rows=rows, onset=z))
    # ------------------------------------------------------------------------------------------------ B3
    for f in sorted(glob.glob(os.path.join(RAW, "b3_*.npz"))):
        n = os.path.basename(f)[3:-4]; out["files"][os.path.basename(f)] = hashlib.sha256(open(f, "rb").read()).hexdigest(); d = load(f)
        def gains(z, a):
            al, be = (z[0] - 1j * z[1]) / (2 * a), (z[0] + 1j * z[1]) / (2 * a); return abs(al) + abs(be), abs(abs(al) - abs(be)), al, be
        if "loaded" in n:
            for i in range(0, len(d["scale"]), 2):
                assert d["phase"][i] == 0 and d["phase"][i + 1] == 90; a = float(d["input"][i]); g, h = gains(d["U"][i:i + 2] * 1.1979, a), gains(d["y"][i:i + 2], a); out["loaded"].append(dict(cells=int(d["cells"]), scale=float(d["scale"][i]), input=a, largest=g[0], smallest=g[1], density_largest=h[0], density_smallest=h[1], umax=float(d["umax"][i:i + 2].max()), density_min=float(d["low"][i:i + 2].min())))
            t = d["t"]; w0 = 2 * math.pi * 0.24735; T0 = 1 / 0.24735; k = (t > 38.864 - T0) & (t <= 38.864); X = np.stack([np.sin(w0 * t[k]), np.cos(w0 * t[k]), np.ones(k.sum()), np.sin(2 * w0 * t[k]), np.cos(2 * w0 * t[k]), np.sin(3 * w0 * t[k]), np.cos(3 * w0 * t[k])], 1); c = np.linalg.lstsq(X, d["odd_U"][k], rcond=None)[0]; mine = c[0] + 1j * c[1]; out.setdefault("loaded_phasor_from_the_time_series", {})[n] = float(np.abs(mine - d["U"]).max() / np.abs(d["U"]).max()); continue
        rates = []
        for i, s in enumerate(d["rate_scales"]):
            r = one(d["Z"][:, i], d["F"][:, i]) or {}; r.update(scale=float(s), lost=bool(d["lost"][i]), umax=float(d["umax"][20:, i].max()), density_min=float(d["low"][20:, i].min()), p=float(s)); rates.append(r)
        slots = []; K = len(d["slot_scale"]); none = d["slot_y"][K:]                                      # the last rows: no input
        for i in range(0, K, 2):
            assert d["slot_phase"][i] == 0 and d["slot_phase"][i + 1] == 90 and d["slot_input"][i] == d["slot_input"][i + 1] and d["slot_scale"][i] == d["slot_scale"][i + 1]; a = float(d["slot_input"][i]); g = gains(d["slot_y"][i:i + 2, 0], a)
            slots.append(dict(scale=float(d["slot_scale"][i]), input=a, largest=g[0], smallest=g[1], in_phase_part=[g[2].real, g[2].imag], mirrored_part=[g[3].real, g[3].imag], at_the_other_read_ends=[list(gains(d["slot_y"][i:i + 2, e], a)[:2]) for e in range(1, d["slot_y"].shape[1])], umax=float(d["slot_umax"][i:i + 2].max()), density_min=float(d["slot_low"][i:i + 2].min()), lost=bool(np.isfinite(d["slot_lost"][i:i + 2]).any())))
        o = zero(rates); out["B3"].append(dict(cell=str(d["cell"]), law=str(d["law"]), cells=int(d["cells"]), twice="_x2" in n, rates=rates, one_slot=slots, zero_of_the_rate=o and o["p"], output_without_input=float(np.abs(none).max())))
    out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); g = os.path.join(HERE, "recount_stageB.json"); json.dump(out, open(g, "w", encoding="utf-8"), indent=1); print("recount_stageB.json written %s, SHA-256 %s\n" % (out["written"], hashlib.sha256(open(g, "rb").read()).hexdigest()))
    # ------------------------------------------------------------------------------------------------ what it says
    f = lambda x, s="%+.4f": "-" if x is None else s % x
    for b in out["B2"]:
        o = b["onset"]; print("law %s 0.%s ps %5.1f ohm um, end %s width %g, edge %g, %d cells, wave %g: onset %s%s; by the other estimates %s; lost at %s" % (b["law"], b["tau"], b["R"], b["end"], b["width"], b["k_edge"], b["cells"], b["a0"], "none" if o is None else "%.5f" % o["p"], "" if o is None else " (speed %.4f, density %.4f, between %g and %g)" % (o["umax"], o["density_min"], *o["between"]), ", ".join(f(v, "%.4f") for v in b["onset_by_other_estimates"].values()), b["lost_pumps"] or "no pump"))
        if b["end"] == "density" and b["width"] == 0 and b["k_edge"] == 10 and b["cells"] == 240 and b["a0"] == 0.005:
            for r in b["rows"]:
                print("     p %.4f %-8s %s rate %s (no cut %s, recurrence %s, slopes %s %s, periods 11-40 %s, 31-40 %s; turn %s; scatter %s) speed %s density %s rest %s%s" % (r["p"], r["batch"], "LOST" if r["lost"] else "    ", f(r.get("rate_with_cut")), f(r.get("rate")), f(r.get("rate_recurrence")), f(r.get("slope1")), f(r.get("slope2")), f(r.get("rate_periods_11_to_40")), f(r.get("rate_periods_31_to_40")), f(r.get("turn_deg"), "%.0f"), f(r.get("scatter"), "%.3f"), f(r["umax"], "%.4f"), f(r["density_min"], "%.4f"), f(r["rest"], "%.0e"), "".join("; other: %s %s" % (x["batch"], f(x["rate_with_cut"])) for x in r["others"])))
    print()
    for b in out["B3"]:
        print("%s law %s, %d cells: output without input %.1e; zero of the rate %s" % (b["cell"], b["law"], b["cells"], b["output_without_input"], b["zero_of_the_rate"]))
        for r in b["rates"]: print("     rate at scale %.2f: %s (no cut %s, recurrence %s, slopes %s %s, 11-40 %s, 31-40 %s) speed %.4f density %.4f" % (r["scale"], f(r["rate_with_cut"]), f(r["rate"]), f(r["rate_recurrence"]), f(r["slope1"]), f(r["slope2"]), f(r["rate_periods_11_to_40"]), f(r["rate_periods_31_to_40"]), r["umax"], r["density_min"]))
        for r in b["one_slot"]: print("     one slot, scale %.2f, input %g: gains %.4f and %.4f; speed %.4f%s" % (r["scale"], r["input"], r["largest"], r["smallest"], r["umax"], "  LOST" if r["lost"] else ""))
    for r in out["loaded"]: print("loaded cell, %d cells, scale %.2f, input %g: gains %.4f %.4f (density at the wall %.4f %.4f), speed %.4f" % (r["cells"], r["scale"], r["input"], r["largest"], r["smallest"], r["density_largest"], r["density_smallest"], r["umax"]))
    print("loaded cell, phasor of the wire's voltage fitted by me to the stored time series against the stored phasor:", out["loaded_phasor_from_the_time_series"])
    for r in out["independent"]: print("independent program %-12s law %s %5.1f ohm um 0.%s ps %d cells wall %s: onset %s; slopes %s" % (r["run"], r["law"], r["R"], r["tau"], r["cells"], r["wall"], f(r["onset"], "%.4f"), ", ".join("%g: %s" % (x["p"], f(x["slope_second_half"] if x["slope_second_half"] is not None else x["slope_second_quarter"], "%+.3f")) for x in r["rows"])))
