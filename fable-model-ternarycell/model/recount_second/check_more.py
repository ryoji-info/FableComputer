# Further checks of the stored rows (step 5, second part), made after the recount was stored:
#  (a) every single ARM of every row gives the output that its label (kind, level set, clock factor, length) says, within the noise:
#      noise-free outputs of a single arm from T0's held rows, T0's table of 21 sizes and set U's table, all at slot 3;
#  (b) base sizes before full sizes (plan, Section 2, and amendment A1, item 3): times of the files;
#  (c) spread of one arm by engine and level set; scale 2 against scale 1.
# Writes checks8_more.json.
import json, math, os, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
from scipy.interpolate import PchipInterpolator
import rows_in as R
import recount8 as C

HERE = os.path.dirname(os.path.abspath(__file__)); D = R.load_all(); out = dict(time=time.strftime("%Y-%m-%d %H:%M:%S")); CS = slice(1, 17)
# (a) single arms
size, eps_tab = {}, {}
for f in ("85", "40"):
    T = {}
    for r in R.raw_many("t0_size_%s_*.json" % f):
        T.setdefault(r["state"], {})[round(r["g"][3], 6)] = complex(*r["y"][3][1])
    for X, t in T.items():
        g = sorted(t); y = np.array([t[x] for x in g]); size[(f, X)] = (PchipInterpolator(g, y.real), PchipInterpolator(g, y.imag))
    for r in R.raw_many("u_table_%s_*.json" % f):
        eps_tab[(f, r["state"], round(r["eps"], 6), r["g"][3])] = complex(*r["y"][3][1])
print("(a) single arms against their labels: largest and root mean square distance (steps; along and across the axis together), by set and part")
res, acc = [], {}
for (n, pt), p in sorted(D.items()):
    f = n[-2:]; s = C.step_axis(D[("R-SG-" + f, "tune0")])["s"]; y = p.y[..., CS, 1]; g = p.g[..., CS]; want = np.zeros_like(y)
    for ki, kn in enumerate("PN"):
        for lv in "HL":
            m = p.state[:, :, ki, CS] == lv; gg = g[:, :, ki]
            if n[:2] == "U-":
                for e in (-0.02, -0.01, 0.0, 0.01, 0.02):
                    for s_ in (1.0, -1.0):
                        q = m & (np.abs(p.eps[:, :, ki, None] - e) < 1e-9) & (gg == s_); want[:, :, ki][q] = eps_tab[(f, kn + lv, round(e, 6), s_)]
            else:
                a, b = size[(f, kn + lv)]; w = np.sign(gg) * (a(np.abs(gg)) + 1j * b(np.abs(gg))); want[:, :, ki][m] = w[m]
    d = np.abs(y - want) / s; ok = np.isfinite(d); sc = {"tune0": 0, "twin1": 0, "tune1": 1, "test1": 1, "test2": 2}[pt]
    # what a wrong label would give: distance to the outputs of the other level set, or of the opposite sign
    res.append(dict(set=n, part=pt, noise_scale=sc, outputs=int(ok.sum()), largest=float(np.nanmax(d)), rms=float(np.sqrt(np.nanmean(d ** 2)))))
    for eng in sorted(set(p.engine)):
        for lv in "HL":
            q = (p.state[..., CS] == lv) & ok & (np.abs(g) == 1) & (p.engine == eng)[:, None, None, None]; o = acc.setdefault((f, sc, str(eng), lv), [0, 0.0]); o[0] += int(q.sum()); o[1] += float((d[q] ** 2).sum())
for r in res:
    print("   %-9s %-6s scale %d outputs %6d largest %.4f rms %.5f" % (r["set"], r["part"], r["noise_scale"], r["outputs"], r["largest"], r["rms"]))
out["single_arms"] = res
dist = {}
for f in ("85", "40"):
    s = C.step_axis(D[("R-SG-" + f, "tune0")])["s"]; v = {X: complex(size[(f, X)][0](1.0), size[(f, X)][1](1.0)) for X in ("PH", "PL", "NH", "NL")}
    dist[f] = dict(other_level_set=float(min(abs(v["PH"] - v["PL"]), abs(v["NH"] - v["NL"])) / s), other_sign_or_kind=float(min(2 * abs(x) for x in v.values()) / s), one_percent_of_length=float(min(abs(eps_tab[(f, X, 0.01, 1.0)] - eps_tab[(f, X, 0.0, 1.0)]) for X in v) / s))
out["distance_of_a_wrong_label"] = dist; print("   a wrong level set would be off by %s, a wrong sign or kind by %s, a length wrong by 1 %% by at least %s steps (0.85; 0.40 ps)" % tuple([round(dist[f][k], 3) for f in ("85", "40")] for k in ("other_level_set", "other_sign_or_kind", "one_percent_of_length")))
# lengths of set U: which of the five lengths fits the 16 slots of an arm best
for f in ("85", "40"):
    p = D[("U-" + f, "test1")]; s = C.step_axis(D[("R-SG-" + f, "tune0")])["s"]; hit = tot = 0
    for gi in range(p.n):
        for c in range(16):
            for ki, kn in enumerate("PN"):
                X = kn + p.state[gi, c, ki, 1]; q = [abs(np.mean([p.y[gi, c, ki, k, 1] * p.g[gi, c, ki, k] for k in range(1, 17)]) - eps_tab[(f, X, e, 1.0)]) for e in (-0.02, -0.01, 0.0, 0.01, 0.02)]
                hit += abs((-0.02, -0.01, 0.0, 0.01, 0.02)[int(np.argmin(q))] - p.eps[gi, c, ki]) < 1e-9; tot += 1
    print("   U-%s: the stored length is the best fitting of the five for %d of %d arms" % (f, hit, tot)); out["length fits U-" + f] = [int(hit), int(tot)]
# (b) order of the work
tm = lambda s: time.mktime(time.strptime(s, "%Y-%m-%d %H:%M:%S")); base, more = [], []
for (n, pt), p in D.items():
    b = {"R-": {"test1": 16, "test2": 8}, "U-": {"test1": 8}, "S-": {"test1": 8, "test2": 4}, "B2-SG": {"test1": 8}, "B2-OO": {"test1": 4}, "A8": {"test1": 4, "twin1": 4}}[[k for k in ("R-", "U-", "S-", "B2-SG", "B2-OO", "A8") if n.startswith(k)][0]].get(pt)
    for i, h in enumerate(p.head):
        t1 = tm(h["finished"]); t0 = t1 - max(r["seconds"] for r in h["runs"])
        if pt in ("tune0", "tune1") or (b and i < b):
            base.append((t1, n, pt, i + 1))
        elif b:
            more.append((t0, n, pt, i + 1))
last = max(base); early = sorted(x for x in more if x[0] < last[0] - 1); hm = lambda t: time.strftime("%H:%M:%S", time.localtime(t))
print("(b) last base file stored", hm(last[0]), last[1:], "; full-size groups started before that:", len(early), sorted({(x[1], x[2]) for x in early}), "groups", sorted({x[3] for x in early}))
out["order"] = dict(last_base_file=hm(last[0]), full_size_groups_started_before=len(early), which=sorted({"%s %s" % (x[1], x[2]) for x in early}), first=hm(min(x[0] for x in more)))
# (c) spread of one arm, by engine and level set, full bursts, both parts of y together
print("(c) spread of one arm's output (both parts together, steps), full bursts")
tab = []
for k in sorted(acc):
    n, q = acc[k]
    if n:
        r = dict(friction="0." + k[0], noise_scale=k[1], engine=k[2], level_set=k[3], outputs=n, spread=math.sqrt(q / n), chance=math.sqrt(q / n) / math.sqrt(4 * n)); tab.append(r)
        if k[1]:
            print("   %s ps scale %d %-13s %s: %6d outputs, %.5f (%.5f)" % (r["friction"], k[1], k[2], k[3], n, r["spread"], r["chance"]))
out["spread_of_one_arm"] = tab
json.dump(C.clean(out), open(os.path.join(HERE, "checks8_more.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
