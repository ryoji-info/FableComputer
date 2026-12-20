# The half adder with the right number of conditions at the source end at every moment (source_forms.py): the density and a viscous
# stress of zero while fluid flows in there, and while it flows out only the density (form "density") or only the pressure that
# belongs to it (form "pressure").
# Two designs, in both codes: the final design (bias 0.5 of the threshold, clock 0.060) and the control without drift (clock 0.140).
# Every row repeats a stored row with the same noise seed, so that the two source ends can be compared slot by slot:
#   first code:  gain/r2/runs/grid/gridC (G09, tuning), gain/r3/runs/p1 and p2 (R2D1, test); control/first/tune (C5) and test
#   second code: phase/r3/runs/arm_A (G09 and D1_test); control/second/tune (C5) and test
# With the form "density" the fluid of the control comes out faster, so the next weaker clock, 0.120, is run as well ("next"): the stored
# tuning rows of that clock (control/<code>/tune, C4) and the control's test rows with the clock 0.120 in place of 0.140.
# The files of both codes are unchanged; source_forms.py replaces parts of them in memory.  Orchestrating session, 20 December 2026.
# usage: python source_rows.py first|second          (graphics processor; writes source_rows/<code>.json)
#        python source_rows.py first|second next     (the same for the control at the clock 0.120; writes source_rows/<code>_next.json)
#        python source_rows.py first|second pressure (both designs with the form "pressure"; writes source_rows/<code>_pressure.json)
#        python source_rows.py read                  (numpy only: reads all with the paper's rules, Appendix C, and against the stored rows)
import sys, os, json, time, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
OUT = os.path.join(HERE, "source_rows"); mode = sys.argv[1]; nxt = "next" in sys.argv[2:]; prs = "pressure" in sys.argv[2:]
FORM = "pressure" if prs else "density"; fname = lambda code: code + ("_next" if nxt else "_pressure" if prs else "")
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))


def first_rows():
    """rows of the stored jobs under new names: D = final design, C = control; _nf, _t<k> (tuning), _n<mult>_<k> (test)"""
    if nxt:
        return control_rows("N", "C4", 0.120)
    out = []
    grid = {r["tag"]: r for r in load(TOP, "gain", "r2", "runs", "grid", "gridC.json")["job"]["rows"]}
    p = [r for f in ("p1", "p2") for r in load(TOP, "gain", "r3", "runs", f, f + ".json")["job"]["rows"]]
    for a in "AB":
        out.append(dict(grid["G09_%s_nf" % a], tag="D_%s_nf" % a, src="G09_%s_nf" % a))
        tn = [r for t, r in grid.items() if t.startswith("G09_%s_" % a) and not t.endswith("nf")]
        assert len(tn) == 8, len(tn)
        out += [dict(r, tag="D_%s_t%d" % (a, k), src=r["tag"]) for k, r in enumerate(tn)]
        for m in (1, 2, 3, 4):
            q = [r for r in p if r["tag"].startswith("R2D1_%s_n%s" % (a, ("%.4f" % (m * 0.0038)).rstrip("0"))) and abs(r["noiseA"] - m * 0.0038) < 1e-9]
            assert len(q) == {1: 20, 2: 10, 3: 32, 4: 32}[m], (a, m, len(q))
            out += [dict(r, tag="D_%s_n%d_%d" % (a, m, k), src=r["tag"]) for k, r in enumerate(q)]
    return out + control_rows("C", "C5", 0.140)


def control_rows(new, group, clock):
    ct = {r["tag"]: r for f in ("tune", "test") for r in load(HERE, "first", f + ".json")["job"]["rows"]}; out = []
    for a in "AB":
        out.append(dict(ct["%s_%s_nf" % (group, a)], tag="%s_%s_nf" % (new, a), src="%s_%s_nf" % (group, a)))
        out += [dict(ct["%s_%s_n1_%d" % (group, a, k)], tag="%s_%s_t%d" % (new, a, k), src="%s_%s_n1_%d" % (group, a, k)) for k in range(8)]
        for m, n in ((1, 20), (2, 10), (3, 32), (4, 32)):
            out += [dict(ct["T_%s_n%d_%d" % (a, m, k)], tag="%s_%s_n%d_%d" % (new, a, m, k), src="T_%s_n%d_%d" % (a, m, k), A=clock) for k in range(n)]
    assert all(r["A"] == clock for r in out)
    return out


def second_groups():
    cfg = load(TOP, "phase", "r3", "runs", "cfg_A.json"); g = {x["group"]: x for x in cfg["groups"]}
    ct = load(HERE, "second", "tune.json")["cfg"]["groups"] + load(HERE, "second", "test.json")["cfg"]["groups"]; c = {x["group"]: x for x in ct}
    keep = ("f", "s0", "s1", "A_clk", "rows")
    if nxt:
        assert c["C4"]["A_clk"] == 0.120
        return [dict({k: c["C4"][k] for k in keep}, group="N_tune"), dict({k: c["T"][k] for k in keep}, group="N_test", A_clk=0.120)]
    return [dict({k: s[k] for k in keep}, group=n) for n, s in (("D_tune", g["G09"]), ("D_test", g["D1_test"]), ("C_tune", c["C5"]), ("C_test", c["T"]))]


def run_first():
    os.environ["HA_DEVICE"] = "cuda"; sys.path.insert(0, os.path.join(TOP, "gain", "code", "ha"))
    import torch, g_lib, g_engine as G                          # g_lib first: it sets the constants of the 1-THz case
    import source_forms; source_forms.first(G, FORM)
    import g3_row
    job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=17, feed="top", rows=first_rows())
    jf = os.path.join(OUT, fname("first") + ".job.json"); json.dump(job, open(jf, "w"), indent=1)
    sys.argv = ["g3_row.py", jf, os.path.join(OUT, fname("first") + ".json")]; g3_row.main()


def run_second():
    sys.path.insert(0, os.path.join(TOP, "phase", "code"))
    import torch, va_h_core as VH
    import source_forms; source_forms.second(VH, FORM)
    jf = os.path.join(OUT, fname("second") + ".job.json"); json.dump(dict(dev="cuda", graph=True, m=1751, groups=second_groups()), open(jf, "w"), indent=1)
    sys.argv = ["second_rows.py", jf, os.path.join(OUT, fname("second") + ".json")]; import runpy
    runpy.run_path(os.path.join(HERE, "second_rows.py"), run_name="__main__")


def read():
    spec = importlib.util.spec_from_file_location("recount", os.environ.get("DRIFTGATE_RECOUNT") or os.path.join(HERE, "..", "recount", "recount.py"))
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R); rec = {}
    f4 = lambda v: " / ".join("%.4f" % y for y in v); f2 = lambda v: " / ".join("%.2f" % y for y in v); wr = lambda v: "/".join(map(str, v))

    def lf(d):
        Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"]); return {r["tag"]: (Z[i], float(d["umax"][i])) for i, r in enumerate(d["job"]["rows"])}

    def ls(d):
        o = {}
        for r in d["rows"]:
            z = np.array(r["Z"]); o[(r["group"], r["arm"], r["kind"], r["row"])] = ((z[..., 0] + 1j * z[..., 1]).T, r["umax"])
        return o

    have = lambda *names: [f for f in names if os.path.exists(os.path.join(OUT, f))]

    def rows_of(code, files):
        """new and stored rows of one code under the same names: (design, key) -> [arm A, arm B]; key nf, t<k>, n<mult>_<k>"""
        new, old = {}, {}
        if code == "first":
            N, O = {}, {}
            for f in ((TOP, "gain", "r2", "runs", "grid", "gridC.json"), (TOP, "gain", "r3", "runs", "p1", "p1.json"), (TOP, "gain", "r3", "runs", "p2", "p2.json"), (HERE, "first", "tune.json"), (HERE, "first", "test.json")):
                O.update(lf(load(*f)))
            for f in files:
                d = load(OUT, f); z = lf(d)
                for r in d["job"]["rows"]:
                    if "_A_" in r["tag"]:
                        des, key = r["tag"].split("_A_"); new[des, key] = [z["%s_%s_%s" % (des, a, key)] for a in "AB"]
                        if not (des == "N" and key[0] == "n" and key != "nf"):      # the control's test rows were never run at 0.120 with the other source end
                            old[des, key] = [O[r["src"].replace("_A_", "_%s_" % a)] for a in "AB"]
        else:
            O = ls(load(TOP, "phase", "r3", "runs", "arm_A.json"))
            for f in ("tune", "test"):
                O.update(ls(load(HERE, "second", f + ".json")))
            N = {}
            for f in files:
                N.update(ls(load(OUT, f)))
            name = dict(D_tune="G09", D_test="D1_test", C_tune="C5", C_test="T", N_tune="C4")
            for (g, a, kind, row) in N:
                if a == "A":
                    m = {"nf": 0, "th": 1, "th2": 2, "th3": 3, "th4": 4}[kind]; key = "nf" if not m else ("t%d" % (row - 1) if g.endswith("tune") else "n%d_%d" % (m, row))
                    new[g[0], key] = [N[g, x, kind, row] for x in "AB"]
                    if g in name:
                        old[g[0], key] = [O[name[g], x, kind, row] for x in "AB"]
        return new, old

    def evaluate(D, des):
        nA, nB = D[des, "nf"]; tune = [D[des, "t%d" % k] for k in range(8)]
        (best, _) = R.choose(nA[0], nB[0], [(p[0], q[0]) for p, q in tune]); mn, j, ax, cnt = best
        z = nB[0][j][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean(); nf = R.ports(nA[0], nB[0], j)
        x = dict(t_r=R.TR[j], sizes=[abs(b0), abs(b1)], dphase=float(np.degrees(np.angle(b1 / b0))), unequal=abs(b1 - b0), margins=[ax["m_S"], ax["m_C"], ax["m_O"]], F_tune=cnt["F"], wrong_tune=cnt["wrong"],
                 umax_nf=max(nA[1], nB[1]), umax_tune=max(y[1] for pq in tune for y in pq), test=[])
        for m in (1, 2, 3, 4):
            ks = sorted(k for d, k in D if d == des and k.startswith("n%d_" % m))
            if ks:
                q = [D[des, k] for k in ks]; c = R.count(ax, nf, [R.ports(a[0], b[0], j) for a, b in q], names=ks)
                x["test"].append(dict(noise=m, n=c["n"], wrong=c["wrong"], lowest=c["lowest"], F=c["F"], umax=max(y[1] for pq in q for y in pq)))
        return x
    for code in ("first", "second"):
        new, old = rows_of(code, have(code + ".json", code + "_next.json")); pre, _ = rows_of(code, have(code + "_pressure.json")); rec[code] = {}
        for des, long_ in (("D", "final design"), ("C", "control without drift, clock 0.140"), ("N", "control without drift, clock 0.120")):
            if (des, "nf") not in new:
                continue
            a, b = evaluate(old, des), evaluate(new, des); rec[code][des] = dict(both=a, density=b); p = evaluate(pre, des) if (des, "nf") in pre else None
            if p:
                rec[code][des]["pressure"] = p
            print("\n%s code, %s:   both conditions at all times (stored rows)  |  only the density while fluid flows out%s" % (code, long_, "  |  only the pressure while it flows out" if p else ""))
            for n, k, f in (("read end", "t_r", lambda v: "%.3f" % v), ("sizes of bit 0 and bit 1", "sizes", f4), ("phase between them (degrees)", "dphase", lambda v: "%.2f" % v), ("wave for unequal bits", "unequal", lambda v: "%.4f" % v),
                            ("margins SUM / CARRY / OR", "margins", f4), ("F on the tuning rows", "F_tune", f2), ("wrong of 128 tuning slots", "wrong_tune", wr), ("fluid speed without noise", "umax_nf", lambda v: "%.4f" % v), ("fluid speed, tuning rows", "umax_tune", lambda v: "%.4f" % v)):
                print("  %-30s %-22s | %s" % (n, f(a[k]), "%-22s | %s" % (f(b[k]), f(p[k])) if p else f(b[k])))
            for i, q in enumerate(b["test"]):
                g = lambda v: "wrong %s; F %s; lowest right %s; speed %.4f" % (wr(v["wrong"]), f2(v["F"]), f2(v["lowest"]), v["umax"])
                print("  test rows, %d x thermal, %4d slots: %s | %s%s" % (q["noise"], q["n"], g(a["test"][i]) if a["test"] else "not run", g(q), " | " + g(p["test"][i]) if p else ""))
    json.dump(rec, open(os.path.join(OUT, "read.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    if mode != "read":
        os.makedirs(OUT, exist_ok=True)
    t0 = time.time(); dict(first=run_first, second=run_second, read=read)[mode]()
    if mode != "read":
        print("finished after %.0f s" % (time.time() - t0))
