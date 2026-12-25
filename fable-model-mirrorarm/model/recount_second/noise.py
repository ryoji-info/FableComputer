# -*- coding: utf-8 -*-
"""Step 5: is the noise in the stored rows the thermal noise that was asked for?  Only stored rows are used here.
n = Z(row with noise) - Z(noise-free pair, same arm, slot and read end), slots 1 to 16, only reads that ended before a failure.
REST VALUES (W = 1 um, rms per quadrature, linear, cell at rest, no clock), from programs of others:
  quarter cell: contact/ref/noise_fdt.json, sigma, levels -0.20 and +0.40, 'pres'/'wave', R = 0 and 150 ohm um;      mirrored arm: mirror/fdt_mirror.json (c50, c220);
  MC1, MC2: mirror/design_choice.json, 'noise_read_1um_bit0/1', lane C's read (divisor exact at the rest density of the outer S gate); divided by the size of 'factor_exact_over_plan_read' it is the plan's read.
A port adds the noise of two arms; over the 16 counted slots each arm has 8 slots with bit 0 and 8 with bit 1, so a port at rest has  sqrt(s0^2 + s1^2) x scale / sqrt(0.686).
Writes noise.json."""
import collections, json, math, os

import numpy as np

import reader as R
import rowsio as IO

H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, ".."); C = os.path.join(M, "..", "contact"); rng = np.random.default_rng(20261223)
js = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); ROWS = IO.load_all(); FREE = {(r["set"], r["clock"], r["arm"]): IO.arm_output(r) for r in ROWS if r["scale"] == 0}
REC = {s["name"]: s for s in js(H, "recount_second.json")["sets"]}; DET = {s["name"]: s for s in js(H, "recount_second_details.json")["sets"]}; T, OUT = [], {}


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=str(detail))); print(("ok      " if ok else "FAILED  ") + name + ": " + str(detail), flush=True)


fd = js(C, "ref", "noise_fdt.json"); g = lambda lev, i: fd["sigma"][lev]["pres"]["wave"][i]; i0, i150 = fd["contacts_ohm_um"].index(0.0), fd["contacts_ohm_um"].index(150.0); fm = js(M, "mirror", "fdt_mirror.json")["sigma"]; dc = js(M, "mirror", "design_choice.json")
REST = {s: ((g("-0.20", i), g("+0.40", i)), "noise_fdt.json") for s, i in (("QB0", i0), ("QB0p", i0), ("QB150", i150), ("QB150p", i150), ("QV150", i150), ("QV150p", i150))}
REST["M50"], REST["M220"] = [((fm[c]["bit0"], fm[c]["bit1"]), "fdt_mirror.json") for c in ("c50", "c220")]
for d in dc["designs"]:
    f = [dc["factor_exact_over_plan_read"]["%+.2f" % d["levels"]["bit%d" % b]["SoR"]][0] for b in (0, 1)]; REST[d["name"]] = (tuple(d["expected"]["noise_read_1um_bit%d" % b] / f[b] for b in (0, 1)), "design_choice.json, plan's read")
WS = 1 / math.sqrt(0.686); ends = np.arange(17)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]; BIT = dict(A=R.A, B=R.B)


def noise(s, what, sc, c):
    """{arm: [pair][16][5]} complex, nan where not read"""
    o = {}
    for a in "AB":
        rr = sorted((r for r in ROWS if (r["set"], r["what"], r["scale"], r["clock"], r["arm"]) == (s, what, sc, c, a)), key=lambda r: r["pair"]); z = []
        for r in rr:
            x = IO.arm_output(r) - FREE[(s, c, a)]
            if r["failed"]:
                x[ends > r["failed_at"]] = np.nan
            z.append(x[1:])
        o[a] = np.array(z)
    return o


q2 = lambda n: float(np.sqrt(np.nanmean(np.abs(n) ** 2) / 2)) if np.isfinite(n).any() else None
print("1. one arm, rms per quadrature about the mean of the batch in each slot, at the read end of the set, over the rest value; and along / across the wave itself")
TAB = []
for s in REC:
    c = REC[s]["chosen_clock"]; j = IO.ENDS.index(DET[s]["read_end"]); (s0, s1), src = REST[s]
    for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
        N = noise(s, what, sc, c)
        if len(N["A"]) == 0:
            continue
        x = dict(set=s, what=what, scale=sc, clock=c, read_end=IO.ENDS[j], rest_1um=[s0, s1], source=src); den = sc * WS
        for b, rest in ((0, s0), (1, s1)):
            v, al, ac, sh = [], [], [], []
            for a in "AB":
                k = BIT[a][1:] == b; n = N[a][:, k, j]; cnt = np.isfinite(n).sum(0)
                if n.shape[1] == 0 or cnt.min() < 3:
                    n = n[:, cnt >= 3]; k = np.nonzero(k)[0][cnt >= 3]
                m = np.nanmean(n, 0); f = np.sqrt(np.isfinite(n).sum(0) / (np.isfinite(n).sum(0) - 1.0)); d = (n - m) * f; e = d * np.exp(-1j * np.angle(FREE[(s, c, a)][1:][k][:, j]))
                v.append(d[np.isfinite(d)]); al.append(e.real[np.isfinite(e)]); ac.append(e.imag[np.isfinite(e)]); sh.append(m * np.exp(-1j * np.angle(FREE[(s, c, a)][1:][k][:, j])))
            v, al, ac, sh = [np.concatenate(q) for q in (v, al, ac, sh)]
            if len(v) < 10:
                x["bit%d" % b] = None; continue
            x["bit%d" % b] = dict(samples=len(v), sigma=q2(v), over_rest=q2(v) / (rest * den), error=1 / math.sqrt(4 * len(v)) * q2(v) / (rest * den), along=float(np.sqrt(np.mean(al ** 2))) / (rest * den), across=float(np.sqrt(np.mean(ac ** 2))) / (rest * den),
                                  kurtosis=float(np.mean(al ** 4) / np.mean(al ** 2) ** 2 - 3), shift_along=float(sh.real.mean()), shift_across=float(sh.imag.mean()))
        TAB.append(x); y0, y1 = x["bit0"], x["bit1"]
        print("   %-7s %-4s x %-3g | %s" % (s, what, sc, " | ".join("bit %d: %.3f +- %.3f of rest (along %.3f, across %.3f), n %4d, mean shift along %+.5f across %+.5f" % (b, y["over_rest"], y["error"], y["along"], y["across"], y["samples"], y["shift_along"], y["shift_across"]) if y else "bit %d: -" % b for b, y in ((0, y0), (1, y1)))))
OUT["one_arm"] = TAB

print("2. the spread of the ports (Appendix C, rule 7) against the noise at rest, and its growth with the noise scale")


def boot(N, s, sc, j, ax, free, nb=400):
    """spreads of the three outputs, with errors from drawing whole pairs again"""
    A, B = N["A"][:, :, j], N["B"][:, :, j]; D, P = A - B, A + B; v = dict(SUM=D, CARRY=P, OR=P); r = {}
    for n in R.OUT:
        d = (v[n] * np.exp(-1j * math.radians(ax[n][0]))).real; sq = np.nansum(d * d, 1); m = np.isfinite(d).sum(1); val = math.sqrt(sq.sum() / m.sum()) if m.sum() else None
        if val is None:
            r[n] = None; continue
        i = rng.integers(0, len(sq), (nb, len(sq))); b = np.sqrt(sq[i].sum(1) / np.maximum(m[i].sum(1), 1)); r[n] = (val, float(b.std()), float(np.nanmean(d)))
    return r


PORT = []
for s in REC:
    c = REC[s]["chosen_clock"]; j = IO.ENDS.index(DET[s]["read_end"]); ax = {n: tuple(DET[s]["axes"][n]) for n in R.OUT}; rest = math.hypot(*REST[s][0]) * WS; got = {}
    for what, sc in (("test", 1), ("test", 2), ("less", 0.5)):
        N = noise(s, what, sc, c)
        if len(N["A"]):
            got[sc] = boot(N, s, sc, j, ax, None)
    PORT.append(dict(set=s, rest=rest, spread={str(k): v for k, v in got.items()}))
    line = "   %-7s at rest %.5f | x 1: %s" % (s, rest, " ".join("%s %.5f (%.3f +- %.3f)" % (n, got[1][n][0], got[1][n][0] / rest, got[1][n][1] / rest) for n in R.OUT))
    for k in (2, 0.5):
        if k in got and got[k]["SUM"]:
            line += " | x %g over x 1: %s" % (k, " ".join("%.3f +- %.3f" % (got[k][n][0] / got[1][n][0], got[k][n][0] / got[1][n][0] * math.hypot(got[k][n][1] / got[k][n][0], got[1][n][1] / got[1][n][0])) for n in ("SUM", "CARRY")))
    print(line)
OUT["ports"] = PORT
ratio = lambda p, k, n: p["spread"][str(k)][n][0] / p["spread"]["1"][n][0]; er = lambda p, k, n: ratio(p, k, n) * math.hypot(*(p["spread"][str(q)][n][1] / p["spread"][str(q)][n][0] for q in (k, 1)))
r1 = [(p["set"], n, p["spread"]["1"][n][0] / p["rest"], p["spread"]["1"][n][1] / p["rest"]) for p in PORT for n in ("SUM", "CARRY")]
test("spread of the ports at the thermal noise is the thermal noise at rest within 15 %", all(0.95 < x[2] < 1.15 for x in r1), "10 sets, 2 ports: %.3f to %.3f of the value at rest (chance about 0.02)" % (min(x[2] for x in r1), max(x[2] for x in r1)))
rh = [(p["set"], n, ratio(p, 0.5, n), er(p, 0.5, n)) for p in PORT if "0.5" in p["spread"] for n in ("SUM", "CARRY")]
test("half the noise gives half the spread", all(abs(x[2] - 0.5) < 3.5 * x[3] for x in rh), ", ".join("%s %s %.3f +- %.3f" % x for x in rh))
r2 = [(p["set"], n, ratio(p, 2, n), er(p, 2, n)) for p in PORT if p["spread"]["2"]["SUM"] and next(t for t in REC[p["set"]]["test"] if t["noise_scale"] == 2)["rows_failed"] < 3 for n in ("SUM", "CARRY")]
test("twice the noise gives twice the spread, in the sets where at most 2 rows failed", all(abs(x[2] - 2) < 3.5 * x[3] for x in r2), ", ".join("%s %s %.3f +- %.3f" % x for x in r2))
r3 = [(p["set"], n, ratio(p, 2, n), er(p, 2, n)) for p in PORT if p["spread"]["2"]["SUM"] and next(t for t in REC[p["set"]]["test"] if t["noise_scale"] == 2)["rows_failed"] >= 3 for n in ("SUM", "CARRY")]
print("      sets in which many rows failed (only what was read before the failures): " + ", ".join("%s %s %.3f +- %.3f" % x for x in r3))

print("3. independence")
wor, cor = [], collections.defaultdict(list)
for k in sorted({(r["set"], r["what"], r["scale"], r["clock"]) for r in ROWS if r["scale"] != 0}, key=str):
    N = noise(*k); A, B = N["A"], N["B"]; j = 1
    ok = np.isfinite(A).all((1, 2)) & np.isfinite(B).all((1, 2))
    if ok.sum() < 8:
        continue
    A, B = A[ok] - A[ok].mean(0), B[ok] - B[ok].mean(0); nn = lambda x: x / np.sqrt(np.mean(np.abs(x) ** 2)); a, b = nn(A[:, :, j]), nn(B[:, :, j])
    cor["arms"].append((np.mean(a * b.conj()), a.size, k)); cor["slots"].append((np.mean(a[:, 1:] * a[:, :-1].conj()), a[:, 1:].size, k))
    V = np.concatenate([nn(A[:, :, [0, 2]]).reshape(len(A), -1), nn(B[:, :, [0, 2]]).reshape(len(B), -1)]); V = np.concatenate([V.real, V.imag], 1); V /= np.sqrt((V ** 2).sum(1))[:, None]; G = V @ V.T; np.fill_diagonal(G, 0); wor.append((float(np.abs(G).max()), V.shape[1], len(V), k))
za = [abs(x[0]) * math.sqrt(x[1]) for x in cor["arms"]]; zs = [abs(x[0]) * math.sqrt(x[1]) for x in cor["slots"]]
test("the two arms of a pair have independent noise", max(za) < 3.5, "%d batches: |correlation| x sqrt(number) between 0 and %.1f (chance: above 3.0 once in 8,000)" % (len(za), max(za)))
test("the noise of one slot is independent of the slot before", max(zs) < 3.5, "%d batches: largest %.1f, largest correlation %.3f" % (len(zs), max(zs), max(abs(x[0]) for x in cor["slots"])))
test("no two rows of a batch have the same or the opposite noise", max(w[0] for w in wor) < 0.7, "%d batches with 16 to 128 rows: largest |correlation| of two rows %.2f (64 numbers each; chance gives about %.2f)" % (len(wor), max(w[0] for w in wor), 4.3 / math.sqrt(64)))
allv, lab = [], []
for r in ROWS:
    if r["scale"] != 0 and not r["failed"]:
        x = (IO.arm_output(r) - FREE[(r["set"], r["clock"], r["arm"])])[1:, [0, 2]].ravel(); x = np.concatenate([x.real, x.imag]); allv.append(x / np.sqrt((x ** 2).sum())); lab.append((r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]))
V = np.array(allv); big = (0, None)
for i in range(0, len(V), 500):
    G = np.abs(V[i:i + 500] @ V.T); G[np.arange(G.shape[0]), i + np.arange(G.shape[0])] = 0; q = np.unravel_index(G.argmax(), G.shape)
    if G[q] > big[0]:
        big = (float(G[q]), (lab[i + q[0]], lab[q[1]]))
npair = len(V) * (len(V) - 1) / 2; exp_ = math.sqrt(2 * math.log(npair)) / math.sqrt(64)
test("no two rows of the whole lane share their noise", big[0] < 0.85, "%d rows without failure, %.1f million pairs: largest |correlation| %.2f (chance gives about %.2f), %s" % (len(V), npair / 1e6, big[0], exp_, big[1]))

print("4. number of wrong outputs against a normal distribution with the measured spread")
CNT = []
for s in REC:
    c = REC[s]["chosen_clock"]; j = IO.ENDS.index(DET[s]["read_end"]); ax = {n: tuple(DET[s]["axes"][n]) for n in R.OUT}; fv = R.values(FREE[(s, c, "A")][:, j], FREE[(s, c, "B")][:, j], ax)
    for t in REC[s]["test"]:
        if not t["decided"]:
            continue
        what = "less" if t["noise_scale"] == 0.5 else "test"; N = noise(s, what, t["noise_scale"], c); ok = np.isfinite(N["A"][:, :, j]) & np.isfinite(N["B"][:, :, j]); m = ok.sum(0); e = {}
        for n in R.OUT:
            d = ((N["A"][:, :, j] - N["B"][:, :, j] if n == "SUM" else N["A"][:, :, j] + N["B"][:, :, j]) * np.exp(-1j * math.radians(ax[n][0]))).real; mu = np.array([d[ok[:, k], k].mean() if m[k] else 0 for k in range(16)]); sd = math.sqrt(np.sum(np.where(ok, d - mu, 0) ** 2) / max(ok.sum() - 16, 1))
            v = fv[n] + mu; th = ax[n][1]; Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2)); p = 0.0; var = 0.0
            for k in range(16):
                one = R.TRUTH[n][k]; above = Q((th - v[k]) / sd) + (Q((th + v[k]) / sd) if n == "SUM" else 0); w = (1 - above) if one else above; p += m[k] * w; var += m[k] * w * (1 - w)
            e[n] = (p, math.sqrt(var))
        CNT.append(dict(set=s, scale=t["noise_scale"], counted=t["wrong"], expected=e)); print("   %-7s x %-3g  counted %s   expected %s" % (s, t["noise_scale"], " / ".join("%d" % t["wrong"][n] for n in R.OUT), " / ".join("%.3g +- %.2g" % e[n] for n in R.OUT)))
OUT["counts"] = CNT; zz = [(x["counted"][n] - x["expected"][n][0]) / max(x["expected"][n][1], 0.5) for x in CNT for n in R.OUT]
test("counts of wrong outputs fit a normal distribution with the measured spread", max(abs(z) for z in zz) < 4, "%d counts: largest deviation %.1f standard deviations, root mean square %.2f" % (len(zz), max(abs(z) for z in zz), math.sqrt(np.mean([z * z for z in zz if abs(z) > 0.01]))))

print("5. against lane C's own program with noise (mir3.py, 100 cells per half, 16 pairs per clock, W = 0.686 um): noise of one arm at the same clock and read end, rms per quadrature")
LC = []
for f in ("nr_M", "nr_C"):
    n = np.load(os.path.join(M, "mirror", f + ".npz")); inp = {x["name"]: x for x in js(M, "mirror", f + "_in.json")}
    for s, x in inp.items():
        for i, c in enumerate(x["clocks"]):
            per = n[s + "_Z"].shape[0] // len(x["clocks"]); Z = n[s + "_Z"][i * per:(i + 1) * per]; dead = np.isfinite(n[s + "_dead"][i * per:(i + 1) * per]); r = next(q for q in REC[s]["clocks"] if q["clock"] == c); j = IO.ENDS.index(r["read_end"])
            here = noise(s, "tune", 1, c); o = []
            for b in (0, 1):
                mine, his = [], []
                for a, k in (("A", 0), ("B", 1)):
                    kk = BIT[a][1:] == b; u = here[a][:, kk, j]; mine.append((u - np.nanmean(u, 0)).ravel() * math.sqrt(len(u) / (len(u) - 1)))
                    w = Z[2 + k::2][~dead[2 + k::2]][:, 1:][:, kk, j] - Z[k][1:][kk, j]
                    if len(w) > 2:
                        his.append((w - w.mean(0)).ravel() * math.sqrt(len(w) / (len(w) - 1)))
                o.append((q2(np.concatenate(mine)), q2(np.concatenate(his)) if his else None, int(sum(len(h) for h in his)), sum(len(m) for m in mine)))
            LC.append(dict(set=s, clock=c, read_end=r["read_end"], bit0=o[0], bit1=o[1])); print("   %-5s %.3f end %.3f: %s" % (s, c, r["read_end"], "   ".join("bit %d %.5f here (%d), %s there (%d)" % (b, v[0], v[3], "%.5f" % v[1] if v[1] else "-", v[2]) for b, v in enumerate(o))))
OUT["lane_C"] = LC; rr = [(x["bit%d" % b][0] / x["bit%d" % b][1], math.hypot(1 / math.sqrt(4 * x["bit%d" % b][3]), 1 / math.sqrt(4 * x["bit%d" % b][2]))) for x in LC for b in (0, 1) if x["bit%d" % b][1]]; w = [1 / e ** 2 for _, e in rr]; mean = sum(a * b for (a, _), b in zip(rr, w)) / sum(w)
test("noise of one arm under the clock agrees with lane C's own program", abs(mean - 1) < 0.05 and max(abs(a - 1) / e for a, e in rr) < 4, "%d values: mean ratio %.3f +- %.3f, single ones %.2f to %.2f, largest deviation %.1f times its chance" % (len(rr), mean, 1 / math.sqrt(sum(w)), min(a for a, _ in rr), max(a for a, _ in rr), max(abs(a - 1) / e for a, e in rr)))
json.dump(dict(tests=T, **OUT), open(os.path.join(H, "noise.json"), "w"), indent=1, default=str); print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
