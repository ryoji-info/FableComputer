# Round 2 read rule (BRIEF4 Section 4, fixed by the brief before any run) and the grid table.
# usage: r2_read.py tune arm_tune.json            -> r2\grid.json, r2\runs\read_tune.json
#        r2_read.py test arm_test.json [grid.json] -> adds "test" to the tested points of grid.json, r2\runs\read_test.json
#        r2_read.py other arm_x.json out.json      -> tuning-row read of other runs (F3, F4, checks) into out.json
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import p6core as P
R2D = os.path.join(HERE, "..", "r2")
VF = 0.429
UMAX_OK = 0.386


def truth(bA, bB):
    a = np.array(bA[1:]); b = np.array(bB[1:])
    return a, b, (a ^ b), (a & b)


def axes_from_nf(ZA, ZB, a, b):
    """ZA, ZB: complex (16,) counted slots of the noise-free row at one read end."""
    ZD = ZA - ZB; ZP = ZA + ZB
    m10 = (a == 1) & (b == 0)
    thS = float(np.angle(ZD[m10].mean()))
    vS = np.real(ZD * np.exp(-1j * thS))
    one_min = float(np.abs(vS[a != b]).min()); zero_max = float(np.abs(vS[a == b]).max())
    cS = 0.5 * (one_min + zero_max); mS = 0.5 * (one_min - zero_max)
    best = None
    c11 = (a == 1) & (b == 1)
    for th_deg in np.arange(0.0, 360.0, 0.5):
        th = math.radians(th_deg)
        vC = np.real(ZP * np.exp(-1j * th))
        gap = vC[c11].min() - vC[~c11].max()
        if best is None or gap > best[0]:
            best = (float(gap), th_deg, float(0.5 * (vC[c11].min() + vC[~c11].max())))
    gap, thC_deg, cC = best
    return dict(th_S=math.degrees(thS), c_S=cS, m_S=mS, one_min=one_min, zero_max=zero_max, th_C=thC_deg, c_C=cC, m_C=0.5 * gap)


def values(ZA, ZB, ax):
    ZD = ZA - ZB; ZP = ZA + ZB
    vS = np.real(ZD * np.exp(-1j * math.radians(ax["th_S"])))
    vC = np.real(ZP * np.exp(-1j * math.radians(ax["th_C"])))
    return vS, vC


def judge(vS, vC, ax, S, C):
    dS = np.abs(vS) > ax["c_S"]; dC = vC > ax["c_C"]
    wS = int(np.sum(dS != (S == 1))); wC = int(np.sum(dC != (C == 1)))
    rS = np.abs(np.abs(vS) - ax["c_S"]) / ax["m_S"] if ax["m_S"] > 0 else np.full(len(vS), np.nan)
    rC = np.abs(vC - ax["c_C"]) / ax["m_C"] if ax["m_C"] > 0 else np.full(len(vC), np.nan)
    okS = dS == (S == 1); okC = dC == (C == 1)
    return wS, wC, (float(rS[okS].min()) if okS.any() else None), (float(rC[okC].min()) if okC.any() else None)


def load_rows(path):
    d = json.load(open(path))
    rows = {}
    for r in d["rows"]:
        Z = np.array([[complex(*z) for z in zk] for zk in r["Z"]])          # (17, 5)
        rows.setdefault(r["point"], {}).setdefault((r["kind"], r["row"]), {})[r["arm"]] = dict(r, Zc=Z)
    return d, rows


def slowest_wave(pt_meta, s):
    cell = P.G1() if pt_meta["cell"] == "G1" else None
    if cell is None:
        st = json.loads(pt_meta["cell"].replace("'", '"'))["stack"]
        cell = P.make_cell("st", d_top=st[0] * 1e-9, d_S=st[1] * 1e-9, d_back=st[2] * 1e-9, frac=P.FRAC0)
    g = P.grid(cell, 240)
    s2 = s if pt_meta["gates"] == "both" else 0.0
    Hs, K, _, _ = P.profile(g, s, s2)
    return float(np.min(np.sqrt(K * Hs) - pt_meta["J"] / Hs)) / VF


def tune_point(prs, RT):
    nf = prs[("nf", 0)]
    A, B = nf["A"], nf["B"]
    a, b, S, C = truth(A["bits"], B["bits"])
    noisy = [(k, v) for k, v in prs.items() if k[0] == "th"]
    per_tr = []
    for j, tr in enumerate(RT):
        ax = axes_from_nf(A["Zc"][1:, j], B["Zc"][1:, j], a, b)
        vS0, vC0 = values(A["Zc"][1:, j], B["Zc"][1:, j], ax)
        wS0, wC0, _, _ = judge(vS0, vC0, ax, S, C)
        dS = []; dC = []; wS = wC = 0; lS = []; lC = []
        for k, v in noisy:
            vS, vC = values(v["A"]["Zc"][1:, j], v["B"]["Zc"][1:, j], ax)
            dS += list(vS - vS0); dC += list(vC - vC0)
            x = judge(vS, vC, ax, S, C); wS += x[0]; wC += x[1]
            if x[2] is not None: lS.append(x[2])
            if x[3] is not None: lC.append(x[3])
        spS = float(np.sqrt(np.mean(np.square(dS)))); spC = float(np.sqrt(np.mean(np.square(dC))))
        FS = ax["m_S"] / spS; FC = ax["m_C"] / spC
        per_tr.append(dict(t_r=tr, **ax, spread_S=spS, spread_C=spC, F_S=FS, F_C=FC, Fmin=min(FS, FC), wrong_S_nf=wS0,
                           wrong_C_nf=wC0, wrong_S_tune=wS, wrong_C_tune=wC, n_counted=16 * len(noisy),
                           lowest_S=(min(lS) if lS else None), lowest_C=(min(lC) if lC else None),
                           vS_nf=vS0.tolist(), vC_nf=vC0.tolist()))
    jbest = int(np.argmax([p["Fmin"] for p in per_tr]))
    umax_th = max(max(v["A"]["umax"], v["B"]["umax"]) for k, v in noisy) if noisy else None
    umax_nf = max(A["umax"], B["umax"])
    return per_tr, jbest, umax_th, umax_nf


def main():
    mode = sys.argv[1]; path = sys.argv[2]
    d, rows = load_rows(path)
    RT = d["read_ends"]
    if mode in ("tune", "other"):
        recs = []; full = {}
        for pname, prs in rows.items():
            per_tr, jb, umt, umn = tune_point(prs, RT)
            m0 = prs[("nf", 0)]["A"]
            best = per_tr[jb]
            sl0 = slowest_wave(m0, m0["s0"]); sl1 = slowest_wave(m0, m0["s1"])
            adm = bool(best["wrong_S_nf"] == 0 and best["wrong_C_nf"] == 0 and best["m_S"] > 0 and best["m_C"] > 0
                       and umt is not None and umt <= UMAX_OK and sl0 >= 1.0 and sl1 >= 1.0)
            rec = dict(point=pname, f=m0["f"], J=m0["J"], gates=m0["gates"], s0=m0["s0"], s1=m0["s1"], A_clk=m0["A_clk"],
                       mode=m0["mode"], cell=m0["cell"],
                       t_r=best["t_r"], th_S=best["th_S"], c_S=best["c_S"], m_S=best["m_S"], th_C=best["th_C"], c_C=best["c_C"],
                       m_C=best["m_C"], spread_S=best["spread_S"], spread_C=best["spread_C"], F_S=best["F_S"], F_C=best["F_C"],
                       wrong_S_tune=best["wrong_S_tune"], wrong_C_tune=best["wrong_C_tune"], n_tune=best["n_counted"],
                       wrong_S_nf=best["wrong_S_nf"], wrong_C_nf=best["wrong_C_nf"], lowest_S_tune=best["lowest_S"],
                       lowest_C_tune=best["lowest_C"], umax=umt, umax_nf=umn, slowest_s0=sl0, slowest_s1=sl1,
                       slowest_unit="v_F", admissible=adm, one_min=best["one_min"], zero_max=best["zero_max"])
            recs.append(rec); full[pname] = per_tr
            print("%s t_r %.3f mS %.4f mC %.4f spS %.4f spC %.4f FS %.2f FC %.2f wS %d wC %d um %.3f sl %.3f/%.3f adm %s" % (
                pname, rec["t_r"], rec["m_S"], rec["m_C"], rec["spread_S"], rec["spread_C"], rec["F_S"], rec["F_C"],
                rec["wrong_S_tune"], rec["wrong_C_tune"], umt or -1, sl0, sl1, adm))
        recs.sort(key=lambda r: r["point"])
        if mode == "tune":
            P.save_json(os.path.join(R2D, "grid.json"), recs)
            P.save_json(os.path.join(R2D, "runs", "read_tune.json"), full)
        else:
            P.save_json(sys.argv[3], dict(recs=recs, per_tr=full))
    elif mode == "test":
        gpath = sys.argv[3] if len(sys.argv) > 3 else os.path.join(R2D, "grid.json")
        grid = json.load(open(gpath)); G = {r["point"]: r for r in grid}
        # the noise-free rows come from the tuning run
        dt_, rows_t = load_rows(os.path.join(R2D, "runs", "arm_tune.json"))
        full = {}
        for pname, prs in rows.items():
            ax = G[pname]; j = RT.index(ax["t_r"])
            nf = rows_t[pname][("nf", 0)]
            a, b, S, C = truth(nf["A"]["bits"], nf["B"]["bits"])
            vS0, vC0 = values(nf["A"]["Zc"][1:, j], nf["B"]["Zc"][1:, j], ax)
            t = {}
            for kind, lab in (("th", "thermal"), ("th2", "twice_thermal")):
                sel = [v for k, v in prs.items() if k[0] == kind]
                if not sel:
                    continue
                wS = wC = 0; lS = []; lC = []; dS = []; dC = []; um = 0.0
                for v in sel:
                    vS, vC = values(v["A"]["Zc"][1:, j], v["B"]["Zc"][1:, j], ax)
                    x = judge(vS, vC, ax, S, C); wS += x[0]; wC += x[1]
                    if x[2] is not None: lS.append(x[2])
                    if x[3] is not None: lC.append(x[3])
                    dS += list(vS - vS0); dC += list(vC - vC0); um = max(um, v["A"]["umax"], v["B"]["umax"])
                t[lab] = dict(rows=len(sel), slots=16 * len(sel), noise=sel[0]["A"]["noise"], wrong_S=wS, wrong_C=wC,
                              lowest_S=min(lS) if lS else None, lowest_C=min(lC) if lC else None,
                              spread_S=float(np.sqrt(np.mean(np.square(dS)))), spread_C=float(np.sqrt(np.mean(np.square(dC)))),
                              umax=um, umax_margin=1 - um / VF,
                              seeds=sorted(set([v["A"]["seed"] for v in sel] + [v["B"]["seed"] for v in sel])))
                print(pname, lab, t[lab]["wrong_S"], t[lab]["wrong_C"], "of", t[lab]["slots"], "spreads %.4f %.4f lowest %s %s um %.3f" % (
                    t[lab]["spread_S"], t[lab]["spread_C"], t[lab]["lowest_S"], t[lab]["lowest_C"], um))
            ax["test"] = t; full[pname] = t
        P.save_json(gpath, grid)
        P.save_json(os.path.join(R2D, "runs", "read_test_%s.json" % os.path.basename(path).replace(".json", "")), full)


if __name__ == "__main__":
    main()
