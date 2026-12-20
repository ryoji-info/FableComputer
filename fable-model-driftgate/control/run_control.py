# Control without drift: makes the jobs of PLAN.md, runs both codes, lets each code choose its clock by the rule, runs the test rows.
# usage: run_control.py           (set DRIFTGATE to the folder that holds gain/ and phase/ if it is not the folder above this one)
#        run_control.py read      (reads the stored results only; needs numpy only)
# Read rules: the functions of recount/recount.py (the paper's Appendix C).  Results: first/*.json, second/*.json, choice.json.
import importlib.util, json, os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
REC = os.environ.get("DRIFTGATE_RECOUNT") or os.path.join(HERE, "..", "recount", "recount.py")
spec = importlib.util.spec_from_file_location("recount", REC); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
CLOCKS = [0.060, 0.080, 0.100, 0.120, 0.140]; S0, S1 = -0.20, 0.40; UCAP = 0.386
A, B = [int(x) for x in R.A_BITS], [int(x) for x in R.B_BITS]
F, S = os.path.join(HERE, "first"), os.path.join(HERE, "second")
say = lambda *a: print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------- jobs
def frow(tag, arm, J, clk, mult, seed):
    return dict(J=J, A=clk, bits=A if arm == "A" else B, lv0=[S0, 0.0], lv1=[S1, 0.0], tag=tag, noiseA=round(mult * 0.0038, 6), seed=seed)


def fjob(rows):
    return dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=rows)      # no 'track': that observer runs on the processor only


def first_tune():
    rows = [frow("REG_%s_nf" % a, a, 0.05975, 0.060, 0, 0) for a in "AB"]
    for i, c in enumerate(CLOCKS, 1):
        for a, off in (("A", 0), ("B", 500)):
            rows.append(frow("C%d_%s_nf" % (i, a), a, 0.0, c, 0, 0))
            rows += [frow("C%d_%s_n1_%d" % (i, a, k), a, 0.0, c, 1, 5100000 + 1000 * i + off + k) for k in range(8)]
    return fjob(rows)


def first_test(clk):
    rows = []
    for mult, n, base in ((1, 20, 5200000), (2, 10, 5201000), (3, 32, 5202000), (4, 32, 5203000)):
        for a, off in (("A", 0), ("B", 500)):
            rows += [frow("T_%s_n%d_%d" % (a, mult, k), a, 0.0, clk, mult, base + off + k) for k in range(n)]
    return fjob(rows)


def srows(base, spec_):
    return [dict(kind=k, row=r, mult=m, seedbase=base + 10 * r) for a, b, m, k in spec_ for r in range(a, b + 1)]


def second_tune():
    nf = [dict(kind="nf", row=0, mult=0)]
    G = [dict(group="REG", f=0.5, s0=S0, s1=S1, A_clk=0.060, rows=nf)]
    G += [dict(group="C%d" % i, f=0.0, s0=S0, s1=S1, A_clk=c, rows=nf + srows(6100000 + 1000 * i, [(1, 8, 1, "th")])) for i, c in enumerate(CLOCKS, 1)]
    return dict(dev="cuda", graph=True, m=1751, groups=G)


def second_test(clk):
    sp = [(1, 64, 1, "th"), (101, 164, 2, "th2"), (201, 232, 3, "th3"), (301, 332, 4, "th4")]
    return dict(dev="cuda", graph=True, m=1751, groups=[dict(group="T", f=0.0, s0=S0, s1=S1, A_clk=clk, rows=srows(6200000, sp))])


def run(cmd, log):
    env = dict(os.environ, HA_DEVICE="cuda", DRIFTGATE=TOP)
    say("run", " ".join(os.path.basename(c) for c in cmd)); t = time.time()
    with open(log, "w", encoding="utf-8") as f:
        rc = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
    say("  return code", rc, "in %.0f s" % (time.time() - t))
    if rc:
        raise SystemExit("run failed: " + log)


def do(code, name, job):
    d = F if code == "first" else S; jf, of = os.path.join(d, name + ".job.json"), os.path.join(d, name + ".json")
    if os.path.exists(of):
        say(code, name, "is there already"); return
    json.dump(job, open(jf, "w"), indent=1)
    prog = os.path.join(TOP, "gain", "code", "ha", "g3_row.py") if code == "first" else os.path.join(HERE, "second_rows.py")
    run([sys.executable, "-B", prog, jf, of], os.path.join(d, name + ".log"))


# ---------------------------------------------------------------- reading
def load_first(name):
    d = json.load(open(os.path.join(F, name + ".json"), encoding="utf-8")); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"])
    return {r["tag"]: dict(Z=Z[i], u=float(d["umax"][i]), dead=bool(d["dead"][i])) for i, r in enumerate(d["job"]["rows"])}


def load_second(name):
    d = json.load(open(os.path.join(S, name + ".json"), encoding="utf-8")); out = {}
    for r in d["rows"]:
        Z = np.array(r["Z"]); tag = "%s_%s_%s" % (r["group"], r["arm"], "nf" if r["kind"] == "nf" else "n%d_%d" % (r["mult"], r["row"]))
        out[tag] = dict(Z=(Z[..., 0] + 1j * Z[..., 1]).T, u=r["umax"], dead=bool(r["bad"]))
    return out


def tune_table(code):
    D = load_first("tune") if code == "first" else load_second("tune"); ks = range(8) if code == "first" else range(1, 9); res = []
    for i, c in enumerate(CLOCKS, 1):
        g = "C%d" % i; nA, nB = D[g + "_A_nf"], D[g + "_B_nf"]
        tune = [(D["%s_A_n1_%d" % (g, k)], D["%s_B_n1_%d" % (g, k)]) for k in ks]
        (best, _) = R.choose(nA["Z"], nB["Z"], [(p["Z"], q["Z"]) for p, q in tune]); mn, j, ax, cnt = best
        um = max(x["u"] for pq in tune for x in pq); nfok = min(ax["m_S"], ax["m_C"], ax["m_O"]) > 0
        z = nB["Z"][j][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean()
        res.append(dict(clock=c, j=int(j), t_r=R.TR[j], axes=ax, F=cnt["F"], wrong=cnt["wrong"], lowest=cnt["lowest"], spread=cnt["spread"], umax_tune=um,
                        umax_nf=max(nA["u"], nB["u"]), noise_free_ok=bool(nfok), admissible=bool(nfok and um <= UCAP), min_F=float(mn),
                        size0=abs(b0), size1=abs(b1), dphase=float(np.degrees(np.angle(b1 / b0))), unequal=float(abs(b1 - b0)),
                        dead=any(x["dead"] for pq in tune for x in pq)))
    return D, res


def regression(code, D):
    if code == "first":
        d, Z, t = lf_top("gain", "r3", "runs", "p1", "p1.json"); ref = [Z[t["R2D1_A_nf"]], Z[t["R2D1_B_nf"]]]; u = [d["umax"][t["R2D1_A_nf"]], d["umax"][t["R2D1_B_nf"]]]
    else:
        d = json.load(open(os.path.join(TOP, "phase", "r3", "runs", "arm_A.json"), encoding="utf-8")); ref, u = [], []
        for a in "AB":
            r = [r for r in d["rows"] if r["group"] == "G09" and r["kind"] == "nf" and r["arm"] == a][0]; z = np.array(r["Z"])
            ref.append((z[..., 0] + 1j * z[..., 1]).T); u.append(r["umax"])
    return max(float(np.abs(D["REG_%s_nf" % a]["Z"] - r).max()) for a, r in zip("AB", ref)), max(abs(D["REG_%s_nf" % a]["u"] - x) for a, x in zip("AB", u))


def lf_top(*rel):
    d = json.load(open(os.path.join(TOP, *rel), encoding="utf-8")); return d, np.array(d["Zre"]) + 1j * np.array(d["Zim"]), {r["tag"]: i for i, r in enumerate(d["job"]["rows"])}


def show_tune(code, res):
    print("\n%s code, no drift, levels %+.2f / %+.2f, tuning rows (128 slots per clock)" % (code, S0, S1))
    print("| clock | read end | F SUM / CARRY / OR | wrong | margins | sizes bit 0, bit 1 | phase between them | unequal-bit wave | fluid speed, thermal (noise-free) | admissible |")
    for r in res:
        print("| %.3f | %.3f | %.2f / %.2f / %.2f | %d/%d/%d | %.4f / %.4f / %.4f | %.3f, %.3f | %.1f | %.3f | %.4f (%.4f) | %s |" % (
            r["clock"], r["t_r"], *r["F"], *r["wrong"], r["axes"]["m_S"], r["axes"]["m_C"], r["axes"]["m_O"], r["size0"], r["size1"], r["dphase"], r["unequal"],
            r["umax_tune"], r["umax_nf"], "yes" if r["admissible"] else "no"))


def pick(res):
    ok = [r for r in res if r["admissible"]]
    return max(ok, key=lambda r: r["min_F"]) if ok else None


def show_test(code, ch):
    D = load_first("tune") if code == "first" else load_second("tune"); T = load_first("test") if code == "first" else load_second("test")
    g = "C%d" % (CLOCKS.index(ch["clock"]) + 1); j = ch["j"]; nf = R.ports(D[g + "_A_nf"]["Z"], D[g + "_B_nf"]["Z"], j); out = []
    print("\n%s code, no drift, clock %.3f, test rows with new seeds (axes, thresholds and read end %.3f frozen)" % (code, ch["clock"], ch["t_r"]))
    print("| noise | wrong SUM / CARRY / OR | slots | lowest right | F | fluid speed |")
    for mult in (1, 2, 3, 4):
        off = {1: 0, 2: 100, 3: 200, 4: 300}[mult] if code == "second" else 0
        ks = sorted(int(t.split("_")[-1]) for t in T if t.startswith("T_A_n%d_" % mult))
        rows = [R.ports(T["T_A_n%d_%d" % (mult, k)]["Z"], T["T_B_n%d_%d" % (mult, k)]["Z"], j) for k in ks]
        c = R.count(ch["axes"], nf, rows, names=["r%d" % k for k in ks]); um = max(T["T_%s_n%d_%d" % (a, mult, k)]["u"] for a in "AB" for k in ks)
        out.append(dict(noise=mult, n=c["n"], wrong=c["wrong"], lowest=c["lowest"], F=c["F"], spread=c["spread"], umax=um, wrong_slots=c["wrong_slots"]))
        print("| %d x | %d / %d / %d | %d | %.3f / %.3f / %.3f | %.2f / %.2f / %.2f | %.4f |" % (mult, *c["wrong"], c["n"], *c["lowest"], *c["F"], um))
        for w in c["wrong_slots"]:
            print("      wrong: row %s, slot %d, input %s, %s, level %+.3f" % (w[0], w[1], tuple(w[2]), w[3], w[4]))
    return out


if __name__ == "__main__":
    reading = len(sys.argv) > 1 and sys.argv[1] == "read"; rec = {}
    if not reading:
        do("first", "tune", first_tune()); do("second", "tune", second_tune())
    for code in ("first", "second"):
        D, res = tune_table(code); dz, du = regression(code, D); ch = pick(res)
        print("\n%s code: the final design's noise-free pair again, against the stored rows of round 3: largest difference of a phasor %.1e, of a fluid speed %.1e" % (code, dz, du))
        show_tune(code, res); say("%s code chooses" % code, None if ch is None else ch["clock"])
        rec[code] = dict(tuning=res, regression=[dz, du], choice=ch)
        if ch is not None:
            if not reading:
                do(code, "test", first_test(ch["clock"]) if code == "first" else second_test(ch["clock"]))
            rec[code]["test"] = show_test(code, ch)
    if not reading:
        json.dump(rec, open(os.path.join(HERE, "choice.json"), "w"), indent=1, default=float)
    say("finished")
