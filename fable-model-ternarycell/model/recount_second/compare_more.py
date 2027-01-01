# Step (4), second part: the driver's frozen choices, base-size counts and additions (other read ends, noise facts, Gaussian
# estimates, rates for unequal arms) against numbers of my own from the stored rows. Written after the recount was stored.
# Writes compare8_more.json.
import json, math, os, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
from scipy.special import erfc
import rows_in as R
import recount8 as C

HERE = os.path.dirname(os.path.abspath(__file__)); S = R.SEC
A = json.load(open(os.path.join(HERE, "recount8_second.json"), encoding="utf8")); J = lambda f: json.load(open(os.path.join(S, f), encoding="utf8"))
D = R.load_all(); axes = {n: C.step_axis(D[(n, "tune0")]) for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40")}
As = {s["name"]: s for s in A["sets"]}; As.update({s["name"]: s for s in A["U"]["counted"]})
out = dict(time=time.strftime("%Y-%m-%d %H:%M:%S")); CS = slice(1, 17)


class Cmp:
    def __init__(self, name):
        self.n, self.w, self.r, self.m, self.d = name, 0, 0, 0.0, []

    def __call__(self, tag, a, b, tol=1e-9):
        if isinstance(a, (list, tuple)):
            for i, (x, y) in enumerate(zip(a, b)):
                self("%s[%d]" % (tag, i), x, y, tol)
        elif a is None or b is None or isinstance(a, (int, bool, str)) and isinstance(b, (int, bool, str)):
            self.w += 1
            if a != b:
                self.d.append((tag, a, b))
        else:
            self.r += 1; self.m = max(self.m, abs(a - b))
            if abs(a - b) > tol:
                self.d.append((tag, a, b))

    def end(self):
        print("%-40s whole %4d real %4d largest difference %.2e; different: %d" % (self.n, self.w, self.r, self.m, len(self.d)))
        for x in self.d[:12]:
            print("      ", x)
        out[self.n] = dict(whole=self.w, real=self.r, largest_difference=self.m, differences=[list(x) for x in self.d])


# 1 frozen choices against the recount, and their times
c = Cmp("frozen choices (choice8_*.json)"); times = []
for n, a in As.items():
    p = os.path.join("rows", "choice8_%s.json" % n)
    if not os.path.exists(os.path.join(S, p)):
        continue
    b = J(p); u = 3 if n.startswith("B2") else 1
    c(n + " step", a["step"] / u, b["step"]); c(n + " theta", a["theta_deg"], b["theta_deg"])
    for x in "HL":
        c(n + " zeros " + x, a["zeros"][x], b["zeros"][x])                 # the driver keeps them in steps
    for i, j in zip(a["per_K"], b["per_K"]):
        for k in ("tuning_reads", "spread", "F_plain", "F_parity"):
            c("%s K %d %s" % (n, i["K"], k), i[k], j.get(k))
    first = min(time.mktime(time.strptime(h["finished"], "%Y-%m-%d %H:%M:%S")) - h["runs"][0]["seconds"] for pt in ("test1", "test2") if (n, pt) in D for h in D[(n, pt)].head)
    w = time.mktime(time.strptime(b["written"], "%Y-%m-%d %H:%M:%S")); times.append(dict(set=n, frozen=b["written"], first_test_batch_started_about=time.strftime("%H:%M:%S", time.localtime(first)), before=bool(w <= first + 1.0)))
c.end(); out["frozen before the first test row"] = times; print("   frozen before the first test batch started:", all(t["before"] for t in times), [t for t in times if not t["before"]])

# 2 counts of the base sizes
c = Cmp("base sizes (results as of 09:00, 08:57, 09:06)"); sources = {}
for f in (r"scratch\result8_second_as_of_0900.json", r"scratch\sets8b_base_size.json", r"scratch\u8_base_size.json"):
    b = J(f); L = b.get("sets") or b.get("counted") or []
    if isinstance(L, dict):
        L = list(L.values())
    for s in L:
        if s.get("size") != "base" and not (s.get("per_K") and "tests" in s["per_K"][0]):
            continue
        if s["name"] not in As or s["name"].startswith("A8"):
            if s["name"].startswith("A8"):
                for q in s["per_K"]:
                    a = [x for x in As[s["name"]]["per_K"] if x["K"] == q["K"]]
                    if a and a[0].get("base_groups_only") and q["reads"] == a[0]["base_groups_only"]["reads"]:
                        for k in ("rms_e_noise_free", "rms_e_with_noise", "ratio_dB_noise_free", "ratio_dB_with_noise"):
                            c("%s %s K %d %s" % (f, s["name"], q["K"], k), a[0]["base_groups_only"][k], q[k])
                        sources.setdefault(s["name"], set()).add(f)
            continue
        for q in s["per_K"]:
            a = [x for x in As[s["name"]]["per_K"] if x["K"] == q["K"]]
            if not a:
                continue
            for t in q["tests"]:
                m = [x for x in a[0]["tests"] if x["noise_scale"] == t["noise_scale"]]
                if not m or not m[0].get("base_groups_only") or m[0]["base_groups_only"]["groups"] != t["groups"]:
                    continue
                m = m[0]["base_groups_only"]; sources.setdefault(s["name"], set()).add(f)
                for k in ("reads", "wrong_plain", "wrong_parity", "mean_v_minus_c", "rms_v_minus_c", "largest_abs_v_minus_c"):
                    c("%s %s K %d scale %d %s" % (f, s["name"], q["K"], t["noise_scale"], k), m[k], t[k])
c.end(); print("   sets found with their base size:", sorted(sources)); out["base sizes found"] = {k: sorted(v) for k, v in sources.items()}

# 3 the other read ends
c = Cmp("other read ends (read_ends8.json)")
for r in J("read_ends8.json")["rows"]:
    n = r["set"]; e = R.ENDS.index(r["read_end"]); ax = C.step_axis(D[(n, "tune0")], e); par = C.SETS[n]["parity"]
    c("%s %s step" % (n, r["read_end"]), ax["s"], r["step"]); c("%s %s theta" % (n, r["read_end"]), math.degrees(ax["theta"]), r["theta_deg"])
    for k, v in r["counts"].items():
        K, sc = int(k[1:].split("_")[0]), int(k[-1]); t = C.tally(C.reads(D[(n, "test%d" % sc)], K, ax, 1, e), par)
        for a_, b_ in (("reads", "reads"), ("wrong_plain", "wrong_plain"), ("wrong_parity", "wrong_parity"), ("rms_v_minus_c", "rms_v_minus_c")):
            if b_ in v:
                c("%s %s %s %s" % (n, r["read_end"], k, b_), t[a_], v[b_])
        if k == "K1_scale1":
            c("%s %s F of one cell" % (n, r["read_end"]), 0.5 / t["rms_v_minus_c"], r["F_one_cell"])
c.end()

# 4 noise of one cell by size of the burst and kind of cell; following slots; excess; all sets with equal arms
NF = J("noise_facts8.json"); acc = {}; dev = {1: [], 2: []}
tab = json.load(open(os.path.join(S, "table_sizes.json"), encoding="utf8"))["tables"]
for (n, pt), p in D.items():
    if pt not in ("test1", "test2") or n[:2] == "U-":
        continue
    f = n[-2:]; k = "0.85" if f == "85" else "0.40"; ax = axes[("R-OO-" if "OO" in n else "S-SG-" if n[:2] == "S-" else "R-SG-") + f]; z = (p.y[:, :, 0, CS, 1] + p.y[:, :, 1, CS, 1]) * ax["rot"]
    g, t = p.g[:, :, 0, CS], p.trit[:, :, 0, CS]; q = p.q[:, :, 0, CS] / (3 if n.startswith("B2") else 1); e = z.real - t * q; hi = p.state[:, :, 0, CS] == "H"
    dev[1 if pt == "test1" else 2].append(e.reshape(-1, 16))
    if pt == "test1":
        m = np.abs(g)
        for lab, sel in (("no burst (g = 0)", m == 0), ("full burst (size 1)", m == 1), ("full burst, cell +1 or -1", (m == 1) & (t != 0)), ("full burst, zero-high cell", (m == 1) & (t == 0) & hi), ("full burst, zero-low cell", (m == 1) & (t == 0) & ~hi),
                         ("size above 0, up to 0.25", (m > 0) & (m <= 0.25)), ("0.25 to 0.5", (m > 0.25) & (m <= 0.5)), ("0.5 to 0.75", (m > 0.5) & (m <= 0.75)), ("0.75 to below 1", (m > 0.75) & (m < 1))):
            x = e[sel]; o = acc.setdefault((lab, k), [0, 0.0]); o[0] += x.size; o[1] += float((x ** 2).sum())
c = Cmp("noise of one cell by burst and kind (noise_facts8.json)")
for r in NF["one_cell_by_size_and_kind"]:
    for k in ("0.85", "0.40"):
        o = acc[(r["slots"], k)]; c("%s %s reads" % (r["slots"], k), o[0], r[k]["reads"]); c("%s %s spread" % (r["slots"], k), math.sqrt(o[1] / o[0]), r[k]["spread_steps"], 2e-5)
c.end()
facts = {}
for sc in (1, 2):
    x = [d / math.sqrt(np.nanmean(d ** 2)) for d in dev[sc]]; a = np.concatenate(x); ok = np.isfinite(a); pairs = ok[:, 1:] & ok[:, :-1]; lag = float((np.where(ok, a, 0)[:, 1:] * np.where(ok, a, 0)[:, :-1])[pairs].mean()); v = a[ok]
    facts[sc] = dict(sets="equal arms", reads=int(v.size), lag_1=lag, chance=1 / math.sqrt(pairs.sum()), excess=float((v ** 4).mean() / (v ** 2).mean() ** 2 - 3), excess_chance=math.sqrt(24 / v.size), largest=float(np.abs(v).max()))
    print("   scale", sc, facts[sc], "| driver (with the U sets):", NF["all_sets_one_cell"][str(sc)])
out["noise of one cell, following slots"] = facts

# 5 Gaussian estimates of summary8.json
SU = J("summary8.json"); c = Cmp("Gaussian estimates (summary8.json)")
NFs = {(s["set"], s["noise_scale"]): {k["K"]: k for k in s["per_K"]} for s in NF["sets"]}
for r in SU["estimates"]:
    u = 3 if r["set"].startswith("B2") else 1; t = [x for x in [k for k in As[r["set"]]["per_K"] if k["K"] == r["K"]][0]["tests"] if x["noise_scale"] == r["noise_scale"]][0]; s = t["rms_v_minus_c"]
    c("%s %d K %d reads" % (r["set"], r["noise_scale"], r["K"]), t["reads"], r["reads"]); c("wrong plain", t["wrong_plain"], r["wrong_plain"])
    est = t["reads"] * erfc(0.5 / (math.sqrt(2) * s)); c("%s %d K %d estimate plain, ratio" % (r["set"], r["noise_scale"], r["K"]), 1.0, r["estimate_plain"] / est, 0.05)
    if r.get("estimate_parity") is not None:
        c("wrong parity", t["wrong_parity"], r["wrong_parity"]); est = t["reads"] * erfc(1.0 / (math.sqrt(2) * s)); c("%s %d K %d estimate parity, ratio" % (r["set"], r["noise_scale"], r["K"]), 1.0, r["estimate_parity"] / est, 0.12)
c.end()

# 6 rates of wrong reads with unequal arms: my own arithmetic from the table of cells and the noise
#   a cell: trit uniform, a zero cell zero-high or zero-low with equal chance, g = +1 or -1, both lengths drawn from the plan's distribution; cells independent; normal noise of variance K x that of one cell
P = {-0.02: 1 / 16, -0.01: 4 / 16, 0.0: 6 / 16, 0.01: 4 / 16, 0.02: 1 / 16}; W = {"+1": 1 / 3, "-1": 1 / 3, "0 zero-high": 1 / 6, "0 zero-low": 1 / 6}; T = {"+1": 1, "-1": -1, "0 zero-high": 0, "0 zero-low": 0}
c = Cmp("rates with unequal arms (u_rates8.json)"); mine = []
for f in (0.85, 0.40):
    cells = [x for x in A["U"]["cells"] if x["friction_ps"] == f]; e = np.array([x["v"] - T[x["trit"]] * x["g"] for x in cells]); w = np.array([W[x["trit"]] * P[round(x["eps_P"], 2)] * P[round(x["eps_N"], 2)] / 2 for x in cells]); assert abs(w.sum() - 1) < 1e-12
    s1 = [k for k in As["U-85" if f == 0.85 else "U-40"]["per_K"] if k["K"] == 1][0]["spread_against_table"]
    for r in [x for x in J("u_rates8.json")["rows"] if x["friction_ps"] == f]:
        K = r["K"]; L = 40.0; N = 1 << 14; k = np.arange(1, 6000) * math.pi / L          # Fourier series on (-L, L): P(|X| < a) = a/L + sum 2 phi(k) sin(k a)/(k L)
        phi = (np.exp(1j * np.outer(k, e)) @ w) ** K * np.exp(-0.5 * k ** 2 * K * s1 ** 2)
        tail = lambda a: 1 - (a / L + (2 * phi.real * np.sin(k * a) / (k * L)).sum())
        m = dict(friction_ps=f, K=K, rms_fixed=math.sqrt(K * float((w * e ** 2).sum()) + K * (K - 1) * float((w * e).sum()) ** 2), rms_noise=math.sqrt(K) * s1, rate_plain=float(tail(0.5)), rate_parity=float(tail(1.0))); mine.append(m)
        c("%.2f K %d rms fixed" % (f, K), m["rms_fixed"], r["rms_fixed"], 1e-6)
        for q in ("rate_plain", "rate_parity"):
            if r[q] > 1e-10:
                c("%.2f K %d %s, ratio" % (f, K, q), 1.0, r[q] / m[q], 0.02)
        print("   %.2f ps K %2d: fixed %.4f noise %.4f; plain %.3e (driver %.3e), parity %.3e (driver %.3e); found plain %s parity %s of %s" % (f, K, m["rms_fixed"], m["rms_noise"], m["rate_plain"], r["rate_plain"], m["rate_parity"], r["rate_parity"], r.get("found_plain"), r.get("found_parity"), r.get("reads")))
c.end(); out["my rates with unequal arms"] = mine

# 7 scatter of the wrong plain reads between the 32 rows of 16 cells of set U
for f in ("85", "40"):
    p = D[("U-" + f, "test1")]; r = C.reads(p, 16, axes["R-SG-" + f], 1); w = (C.dec_plain(r["v"]) != r["c"]).mean(1)
    o = dict(set="U-" + f, wrong=int((w * 16).sum()), rate=float(w.mean()), error_from_the_scatter_of_rows=float(w.std(ddof=1) / math.sqrt(len(w))), rows_with_a_wrong_read=int((w > 0).sum()), rows=len(w)); out["scatter " + f] = o; print("  ", o)
# 8 the whole table "noise of the reads" (noise_facts8.json, sets): every set, part and K
from scipy.interpolate import PchipInterpolator
Y = {}
for f in ("85", "40"):
    for r in R.raw_many("u_table_%s_*.json" % f):
        Y[(f, r["state"], round(r["eps"], 6), r["g"][3])] = complex(*r["y"][3][1])
c = Cmp("noise of the reads, all sets and K (noise_facts8.json)")
for q in NF["sets"]:
    n = q["set"]; p = D[(n, q["part"])]; f = n[-2:]; unit = 3 if n.startswith("B2") else 1; ax = axes[("R-OO-" if "OO" in n else "S-SG-" if n[:2] == "S-" else "R-SG-") + f]
    if n[:2] in ("R-", "S-"):
        y0 = np.zeros((p.n, 16, 2, 17), complex)
        for i, kd in enumerate("PN"):
            for lv in "HL":
                m = p.state[:, :, i] == lv; y0[:, :, i][m] = ax["a"][kd + lv] * p.g[:, :, i][m]
        r0 = lambda K: C.reads(p, K, ax, unit, y=y0)["v"]
    elif n[:2] == "U-":
        y0 = np.zeros((p.n, 16, 2, 17), complex)
        for i, kd in enumerate("PN"):
            for lv in "HL":
                for e in (-0.02, -0.01, 0.0, 0.01, 0.02):
                    for sg in (1.0, -1.0):
                        m = (p.state[:, :, i] == lv) & (np.abs(p.eps[:, :, i, None] - e) < 1e-9) & (p.g[:, :, i] == sg); y0[:, :, i][m] = Y[(f, kd + lv, round(e, 6), sg)]
        r0 = lambda K: C.reads(p, K, ax, unit, y=y0)["v"]
    else:
        t = tab["0.85" if f == "85" else "0.40"]; U_ = PchipInterpolator(t["g"], t["u"]); z = unit * p.trit[:, :, 0, CS] * np.sign(p.g[:, :, 0, CS]) * U_(np.abs(p.g[:, :, 0, CS])); r0 = lambda K: np.array([z[g, cc].sum(0) for g, cc in C.index_sets(p.n, K)])
    s1 = None
    for k in q["per_K"]:
        d = (C.reads(p, k["K"], ax, unit)["v"] - r0(k["K"])) / unit; ok = np.isfinite(d); x = d[ok]; s = math.sqrt((x ** 2).mean()); s1 = s1 or s; a, b = d[:, :-1], d[:, 1:]; m = np.isfinite(a) & np.isfinite(b); w = "%s %s K %d " % (n, q["part"], k["K"])
        c(w + "reads", int(x.size), k["reads"]); c(w + "spread", s, k["spread_steps"], 1e-8); c(w + "mean", float(x.mean()), k["mean_steps"], 1e-8); c(w + "excess", float((x ** 4).mean() / s ** 4 - 3), k["excess"], 1e-5); c(w + "largest", float(np.abs(x).max() / s), k["largest_over_spread"], 1e-5)
        c(w + "following slots", float((a[m] * b[m]).sum() / math.sqrt((a[m] ** 2).sum() * (b[m] ** 2).sum())), k["lag_1"], 1e-5); c(w + "variance over K", s * s / (k["K"] * s1 * s1), k["variance_over_K_times_one_cell"], 1e-6)
c.end()
json.dump(C.clean(out), open(os.path.join(HERE, "compare8_more.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
