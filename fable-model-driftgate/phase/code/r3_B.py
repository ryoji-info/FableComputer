# Round 3: read job B (R4 refinement and (c), R5, R6, R7, R3 output cells, B3). Writes r3\runs\read_B.json, rec_B.json, md_B.md.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import p6core as P
import r3_read as RR
from r3_read import f
from va_h_core import F0
RUNS = RR.RUNS
d, rows = RR.load_rows(os.path.join(RUNS, "arm_B.json"))
dA, rowsA = RR.load_rows(os.path.join(RUNS, "arm_A.json"))
AX = json.load(open(os.path.join(RUNS, "axes_r3.json"))); ax1 = AX["D1"]; j1 = ax1["j"]
readA = json.load(open(os.path.join(RUNS, "read_A.json")))
md = []; rec = []; out = {}
S = P.SLOT; TC = 1.0 / F0
nRT = 5


def split(prs):
    nf = prs[("nf", 0)]
    tune = [v for k, v in sorted(prs.items(), key=lambda kv: kv[0][1]) if k[0] == "th" and k[1] <= 8]
    tth = [(k, v) for k, v in sorted(prs.items(), key=lambda kv: kv[0][1]) if k[0] == "th" and 101 <= k[1] <= 120]
    tth2 = [(k, v) for k, v in sorted(prs.items(), key=lambda kv: kv[0][1]) if k[0] == "th2"]
    return nf, tune, tth, tth2


def test_lines(name, nf, ax, j, tth, tth2):
    res = RR.test(nf, {"th": tth, "th2": tth2}, ax, j)
    for kind in ("th", "th2"):
        t = res[kind]
        md.append("| %s | %d x thermal | %d x 16 = %d | %d | %d | %d | %s/%s/%s | %.4f/%.4f/%.4f | %.3f | %.3f |" % (
            name, t["mult"], t["rows"], t["slots"], t["wrong_S"], t["wrong_C"], t["wrong_O"], f(t["lowest_S"], 2), f(t["lowest_C"], 2),
            f(t["lowest_O"], 2), t["spread_S"], t["spread_C"], t["spread_O"], t["umax"], t["umax_margin"]))
        rec.append(dict(item=name.split()[0], design="D1" if "B3" not in name else "D1_10/2/2", case="test_%dx" % t["mult"], **t))
        for w in t["wrong_slots"][:40]:
            md.append("|  | wrong: row %d slot %d (%d,%d) %s v %.3f (nf %.3f) | | | | | | | | |" % (w["row"], w["slot"], w["pair"][0], w["pair"][1], w["output"], w["v"], w["v_nf"]))
    return res


TH_HDR = "| case | noise | rows x slots | wrong SUM | wrong CARRY | wrong OR | lowest right S/C/O | spread S/C/O | umax | margin under 0.429 |\n|---|---|---|---|---|---|---|---|---|---|"

# ---------------- R4 refinement and (c)
md.append("## R4 (b) refinement and (c) (job B, m 1783; noise-free pairs decide; read end of D1 %.3f for the scan)\n" % ax1["t_r"])
md.append("| d | mV (5 nm) | max abs Z_D equal bits | m_S new | m_C new | m_O new | min(m_S, m_C) |")
md.append("|---|---|---|---|---|---|---|")
cands = []
for k in range(3):
    g = "R4c_%d" % k; prs = rows[g]; nf = prs[("nf", 0)]
    a_, b_, Sx, Cx, Ox = RR.truth(nf["A"]["bits"], nf["B"]["bits"])
    ZD, ZP = RR.ports(nf["A"], nf["B"], j1)
    axn = RR.axes_from_nf(ZD, ZP, a_, b_)
    eq = float(np.abs(ZD[a_ == b_]).max())
    dd = nf["B"]["doff"]
    cands.append(dict(k=k, d=dd, mS=axn["m_S"], mC=axn["m_C"], mO=axn["m_O"], minSC=min(axn["m_S"], axn["m_C"]), eq=eq))
    md.append("| %+.4f | %+.1f | %.4f | %.4f | %.4f | %.4f | %.4f |" % (dd, dd * 272.5, eq, axn["m_S"], axn["m_C"], axn["m_O"], min(axn["m_S"], axn["m_C"])))
    rec.append(dict(item="R4", design="D1", case="refine_d%+.4f" % dd, d=dd, mV=dd * 272.5, maxZD_eq=eq, m_S=axn["m_S"], m_C=axn["m_C"], m_O=axn["m_O"]))
cb = max(cands, key=lambda c: c["minSC"])
g = "R4c_%d" % cb["k"]
nf, tune, tth, tth2 = split(rows[g])
per, jb = RR.tune(nf, tune, nRT)
b = per[jb]
md.append("\nBest d = %+.4f (%+.1f mV on a 5-nm gate, parallel plates: 0.2725 V per unit). (c) Tuning at this d (8 thermal rows, 128 slots): t_r %.3f, m_S %.4f, m_C %.4f, m_O %.4f, spreads %.4f/%.4f/%.4f, F_S %.2f, F_C %.2f, F_O %.2f, wrong %d/%d/%d of 128.\n" % (
    cb["d"], cb["d"] * 272.5, RR.RT[jb] if hasattr(RR, "RT") else d["read_ends"][jb], b["m_S"], b["m_C"], b["m_O"], b["spread_S"], b["spread_C"], b["spread_O"],
    b["F_S"], b["F_C"], b["F_O"], *b["wrong_tune"]))
rec.append(dict(item="R4", design="D1", case="trimmed_tuning", d=cb["d"], mV=cb["d"] * 272.5, t_r=d["read_ends"][jb],
                **{k: b[k] for k in ("th_S", "c_S", "m_S", "th_C", "c_C", "m_C", "th_O", "c_O", "m_O", "spread_S", "spread_C", "spread_O", "F_S", "F_C", "F_O")},
                wrong_tune=b["wrong_tune"]))
md.append(TH_HDR)
axc = dict(b); out["R4c"] = dict(best=cb, cands=cands, tune=b, t_r=d["read_ends"][jb], test=test_lines("R4 trimmed", nf, axc, jb, tth, tth2))

# ---------------- R5
md.append("\n## R5. The slot scaled by x (D1; 1 noise-free + 8 thermal rows per arm, 128 slots, noise 0.00384; job B)\n")
md.append("| x | slot (units) | t_r | m_S | m_C | m_O | F_S | F_C | F_O | wrong S/C/O of 128 | umax thermal | min(F_S,F_C) at the five read ends |")
md.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
D1row = readA["grid"]["G09"]; bb = D1row["best"]
md.append("| 1 (D1, job A) | %.2f | %.3f | %.4f | %.4f | %.4f | %.2f | %.2f | %.2f | %d/%d/%d | %.3f | %s |" % (
    S, D1row["t_r"], bb["m_S"], bb["m_C"], bb["m_O"], bb["F_S"], bb["F_C"], bb["F_O"], *bb["wrong_tune"], D1row["umax_th"],
    "/".join("%.2f" % p["Fmin"] for p in D1row["per"])))
out["R5"] = {}
for x in (0.5, 0.75, 1.5):
    g = "R5_x%g" % x; nf, tune, _, _ = split(rows[g])
    per, jb = RR.tune(nf, tune, nRT); b = per[jb]
    umt = max(max(v["A"]["umax"], v["B"]["umax"]) for v in tune)
    tr = nf["A"]["read_ends_x"][jb]
    md.append("| %g | %.2f | %.3f | %.4f | %.4f | %.4f | %.2f | %.2f | %.2f | %d/%d/%d | %.3f | %s |" % (
        x, x * S, tr, b["m_S"], b["m_C"], b["m_O"], b["F_S"], b["F_C"], b["F_O"], *b["wrong_tune"], umt, "/".join("%.2f" % p["Fmin"] for p in per)))
    rec.append(dict(item="R5", design="D1", case="x%g" % x, slot=x * S, t_r=tr, **{k: b[k] for k in ("m_S", "m_C", "m_O", "spread_S", "spread_C", "spread_O", "F_S", "F_C", "F_O")},
                    wrong_tune=b["wrong_tune"], wrong_nf=b["wrong_nf"], umax=umt))
    out["R5"][str(x)] = dict(per=per, j=jb, umax=umt)

# ---------------- R6, R7
md.append("\n## R6. The control curve at D1's working point (single G1 cells held in one state, J = 0.5 J_th, burst clock 0.060 through the top gate in every slot, noise-free, 5 slots; slot 4; job B)\n")
prs = rows["R6"][("nf", 0)]
ref = (prs["s+0.00"] if "s+0.00" in prs else prs["s-0.00"])["Zc"][4]
md.append("| state | |Z| at t_r = %.3f | phase vs unshifted (deg) | |Z| at the five read ends | phase vs unshifted at the five read ends | umax | slowest wave (v_F) |" % ax1["t_r"])
md.append("|---|---|---|---|---|---|---|")
r6 = {}
J = 0.5 * 0.119222
for arm, v in sorted(prs.items(), key=lambda kv: (kv[0][0], float(kv[0][1:]))):
    Z = v["Zc"][4]
    s1 = v["l1"][0]; s2 = v["l2"][0]
    sl = RR.slowest("G1", J, s1, s2=s2)
    ph = [math.degrees(np.angle(Z[k] / ref[k])) for k in range(5)]
    r6[arm] = dict(s1=s1, s2=s2, Z=[[z.real, z.imag] for z in Z], absZ=[abs(z) for z in Z], ph_vs_unshifted=ph, umax=v["umax"],
                   umax_xfrac=v["umax_xfrac"], umax_t=v["umax_t"], slowest=sl)
    md.append("| %s | %.4f | %+.2f | %s | %s | %.3f | %.3f |" % (
        ("source %+.2f" % s1) if arm[0] == "s" else ("drain %+.2f" % s2), abs(Z[j1]), ph[j1], "/".join("%.3f" % abs(z) for z in Z),
        "/".join("%+.1f" % p for p in ph), v["umax"], sl))
    rec.append(dict(item="R6", design="D1", case=arm, s_src=s1, s_drain=s2, absZ_tr=abs(Z[j1]), phase_tr=ph[j1], absZ=[abs(z) for z in Z],
                    phase=ph, umax=v["umax"], slowest=sl))
out["R6"] = r6
# R7
z = np.load(os.path.join(RUNS, "arm_B_y.npz")); tt = z["t"]; Y = z["y"]; idx = list(z["idx"])
meta = [d["rows"][i] for i in idx]
md.append("\n## R7. The working point of D1 in numbers (from R6's rows s = -0.20 and +0.40; read end %.3f of slot 4; job B; and D1's switched noise-free rows of job A)\n" % ax1["t_r"])
Zs = {}
for arm in ("s-0.20", "s+0.40"):
    k = [i for i, m in enumerate(meta) if m["group"] == "R6" and m["arm"] == arm][0]
    v = prs[arm]; Z = v["Zc"][4][j1]; Zs[arm] = Z
    t1 = 4 * S + ax1["t_r"]; sel = (tt > t1 - TC) & (tt <= t1)
    yy = Y[k][sel]
    tin = (v["umax_t"] % S)
    md.append("- state %s: |Z| %.4f, phase %+.2f deg (against the clock's sin(w0 t)); y over the period ending at the read end: min %+.4f, max %+.4f; mean of h(L,t) - h_s(L) over it %+.5f (the top-gate swing averages to 0 over a whole period inside the flat window); largest fluid speed %.3f at x/L = %.3f, at t = %.2f (%.2f units into slot %d; the window is on 0 ... %.2f)." % (
        arm, abs(Z), math.degrees(np.angle(Z)), yy.min(), yy.max(), yy.mean(), v["umax"], v["umax_xfrac"], v["umax_t"], tin, int(v["umax_t"] // S), 0.8 * S))
    rec.append(dict(item="R7", design="D1", case=arm, absZ=abs(Z), phase=math.degrees(np.angle(Z)), ymin=float(yy.min()), ymax=float(yy.max()),
                    mean_h_minus_hs=float(yy.mean()), umax=v["umax"], umax_xfrac=v["umax_xfrac"], umax_t=v["umax_t"], umax_t_in_slot=tin))
Z0, Z1 = Zs["s-0.20"], Zs["s+0.40"]
md.append("- phase difference (s1 against s0) %+.2f deg; |Z1 - Z0| = %.4f; |Z0| / |Z1| = %.3f." % (math.degrees(np.angle(Z1 / Z0)), abs(Z1 - Z0), abs(Z0) / abs(Z1)))
rec.append(dict(item="R7", design="D1", case="pair", dphase=math.degrees(np.angle(Z1 / Z0)), absZ1_minus_Z0=abs(Z1 - Z0)))
for arm in ("A", "B"):
    v = rowsA["G09"][("nf", 0)][arm]
    tin = v["umax_t"] % S
    where = "during the burst" if tin <= 0.8 * S else ("at a switching edge (51 ... 57)" if 50.9 <= tin <= 57.1 else "between window and edge")
    md.append("- switched noise-free row of D1 (job A, G09 E6) arm %s: largest fluid speed %.3f at x/L = %.3f, t = %.2f = %.2f units into slot %d (%s); per slot: %s." % (
        arm, v["umax"], v["umax_xfrac"], v["umax_t"], tin, int(v["umax_t"] // S), where, "/".join("%.3f" % u for u in v["um_slot"])))
    rec.append(dict(item="R7", design="D1", case="switched_nf_arm" + arm, umax=v["umax"], umax_xfrac=v["umax_xfrac"], umax_t=v["umax_t"], umax_t_in_slot=tin, where=where,
                    um_slot=v["um_slot"]))

# ---------------- R3 output cells
L = json.load(open(os.path.join(RUNS, "links_R3.json")))
md.append("\n## R3. Ports that feed cells (D1; output cells X_S, X_C: unshifted G1 at 0.5 J_th, no clock, own clamp noise at the row's level; links fed from the stored arm waves of job A, group D1_R3; job B)\n")
md.append("Gains by the rule: g_D = %.4f / %.4f = %.4f, g_P = %.4f / %.4f = %.4f (largest |Z_D|, |Z_P| of the counted slots of D1's noise-free tuning row at t_r = %.3f). Read ends of the output cells: %s.\n" % (
    L["A_clk"], L["maxZD"], L["g_D"], L["A_clk"], L["maxZP"], L["g_P"], L["t_r"], ", ".join("%.3f" % (L["t_r"] + L["Tc"] + o) for o in (-8, -4, 0, 4, 8))))
po = rows["R3_out"]
pa = rowsA["D1_R3"]


def cellrow(key):
    v = po[key]; return dict(A=dict(v["XS"], Zc=v["XS"]["Zc"]), B=dict(v["XC"], Zc=v["XC"]["Zc"]), um=max(v["XS"]["umax"], v["XC"]["umax"]))


def outvals(key, j):
    v = po[key]
    return v["XS"]["Zc"][1:17, j], v["XC"]["Zc"][1:17, j]


nfk = ("nf", 0)
bitsA = pa[nfk]["A"]["bits"]; bitsB = pa[nfk]["B"]["bits"]
a_, b_, Sx, Cx, Ox = RR.truth(bitsA, bitsB)
tkeys = [k for k in po if k[0] == "th" and k[1] <= 4]
per = []
for j in range(5):
    XS0, XC0 = outvals(nfk, j)
    ax = RR.axes_from_nf(XS0, XC0, a_, b_); v0 = RR.values(XS0, XC0, ax)
    dd = [[], [], []]
    for k in tkeys:
        XS, XC = outvals(k, j); v = RR.values(XS, XC, ax)
        for i in range(3): dd[i] += list(v[i] - v0[i])
    sp = [float(np.sqrt(np.mean(np.square(x)))) for x in dd]
    per.append(dict(ax=ax, sp=sp, F=[ax["m_S"] / sp[0], ax["m_C"] / sp[1], ax["m_O"] / sp[2]], wrong_nf=[x["wrong"] for x in RR.judge(v0, ax, (Sx, Cx, Ox))]))
jS = int(np.argmax([p["F"][0] for p in per])); jC = int(np.argmax([p["F"][1] for p in per])); jO = int(np.argmax([p["F"][2] for p in per]))
md.append("Tuning (1 noise-free + 4 thermal rows, 64 slots): F_S / F_C / F_O at the five read ends: " + "; ".join("%.2f/%.2f/%.2f" % tuple(p["F"]) for p in per)
          + ". Read ends chosen: SUM %d, CARRY %d, OR %d (index 0 = -8). Margins there: m_S %.4f, m_C %.4f, m_O %.4f; noise-free wrong S/C/O: %s/%s/%s.\n" % (
              jS, jC, jO, per[jS]["ax"]["m_S"], per[jC]["ax"]["m_C"], per[jO]["ax"]["m_O"], per[jS]["wrong_nf"][0], per[jC]["wrong_nf"][1], per[jO]["wrong_nf"][2]))
md.append("| output | noise | rows x slots | wrong (output cell) | lowest right (cell) | spread (cell) | F (cell) = tuning margin / spread | wrong (port, same rows) | lowest right (port) | spread (port) | F (port) | umax output cells |")
md.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
r3 = {}
for kind, lo, hi in (("th", 101, 120), ("th2", 201, 210)):
    keys = sorted([k for k in po if k[0] == kind and lo <= k[1] <= hi], key=lambda kk: kk[1])
    for oi, (nm, jj) in enumerate((("SUM", jS), ("CARRY", jC), ("OR", jO))):
        ax = per[jj]["ax"]
        XS0, XC0 = outvals(nfk, jj); v0 = RR.values(XS0, XC0, ax)
        w = 0; low = []; dd = []; um = 0.0; bad = []
        for k in keys:
            XS, XC = outvals(k, jj); v = RR.values(XS, XC, ax); jd = RR.judge(v, ax, (Sx, Cx, Ox))[oi]
            w += jd["wrong"]; dd += list(v[oi] - v0[oi]); um = max(um, po[k]["XS"]["umax"], po[k]["XC"]["umax"])
            if jd["lowest"] is not None: low.append(jd["lowest"])
            bad += [(k[1], s) for s in jd["bad"]]
        spc = float(np.sqrt(np.mean(np.square(dd)))); mk = ("m_S", "m_C", "m_O")[oi]
        # ports in the same rows, D1 frozen axes
        nfp = rowsA["G09"][nfk]
        ZD0, ZP0 = RR.ports(nfp["A"], nfp["B"], j1); vp0 = RR.values(ZD0, ZP0, ax1)
        wp = 0; lowp = []; ddp = []
        for k in keys:
            ZD, ZP = RR.ports(pa[k]["A"], pa[k]["B"], j1); vp = RR.values(ZD, ZP, ax1); jd = RR.judge(vp, ax1, (Sx, Cx, Ox))[oi]
            wp += jd["wrong"]; ddp += list(vp[oi] - vp0[oi])
            if jd["lowest"] is not None: lowp.append(jd["lowest"])
        spp = float(np.sqrt(np.mean(np.square(ddp))))
        mult = po[keys[0]]["XS"]["mult"]
        md.append("| %s | %d x thermal | %d x 16 = %d | %d | %s | %.4f | %.2f | %d | %s | %.4f | %.2f | %.3f |" % (
            nm, mult, len(keys), 16 * len(keys), w, f(min(low) if low else None, 2), spc, ax[mk] / spc, wp, f(min(lowp) if lowp else None, 2), spp, ax1[mk] / spp, um))
        if bad:
            md.append("|  | wrong slots (row, slot): %s | | | | | | | | | | |" % ", ".join("(%d,%d)" % bb for bb in bad[:30]))
        rec.append(dict(item="R3", design="D1", case="%s_%dx" % (nm, mult), slots=16 * len(keys), wrong_cell=w, lowest_cell=min(low) if low else None,
                        spread_cell=spc, F_cell=ax[mk] / spc, margin_cell=ax[mk], wrong_port=wp, lowest_port=min(lowp) if lowp else None, spread_port=spp,
                        F_port=ax1[mk] / spp, umax_cells=um, read_end_index=jj, wrong_slots=bad))
out["R3"] = dict(per=per, jS=jS, jC=jC, jO=jO)

# ---------------- B3
md.append("\n## B3. The stack 10/2/2 with the repaired edge (D1's settings on my 10/2/2 cut, 325.0 nm, J = 0.5 x 0.1143968; job B; one code)\n")
nf, tune, tth, tth2 = split(rows["B3"])
per, jb = RR.tune(nf, tune, nRT); b = per[jb]
umt = max(max(v["A"]["umax"], v["B"]["umax"]) for v in tune)
cs = {"stack": [10, 2, 2]}
sl0 = RR.slowest(cs, nf["A"]["J"], -0.20); sl1 = RR.slowest(cs, nf["A"]["J"], 0.40)
vS10 = RR.make_cell(cs)["vS"]; vS5 = P.G1()["vS"]
md.append("Tuning (8 thermal rows, 128 slots): t_r %.3f, m_S %.4f, m_C %.4f, m_O %.4f, spreads %.4f/%.4f/%.4f, F_S %.2f, F_C %.2f, F_O %.2f, wrong %d/%d/%d of 128, umax %.3f, slowest wave s0/s1 %.3f/%.3f v_F. Gate levels (parallel plates): 10/2/2 %.1f / %.1f mV (swing %.1f mV; %.4f V per unit) against 5/5/5 %.1f / %.1f mV (swing %.1f mV; %.4f V per unit).\n" % (
    d["read_ends"][jb], b["m_S"], b["m_C"], b["m_O"], b["spread_S"], b["spread_C"], b["spread_O"], b["F_S"], b["F_C"], b["F_O"], *b["wrong_tune"], umt, sl0, sl1,
    -0.2e3 * vS10, 0.4e3 * vS10, 0.6e3 * vS10, vS10, -0.2e3 * vS5, 0.4e3 * vS5, 0.6e3 * vS5, vS5))
rec.append(dict(item="B3", design="D1_10/2/2", case="tuning", t_r=d["read_ends"][jb], **{k: b[k] for k in ("th_S", "c_S", "m_S", "th_C", "c_C", "m_C", "th_O", "c_O", "m_O", "spread_S", "spread_C", "spread_O", "F_S", "F_C", "F_O")},
                wrong_tune=b["wrong_tune"], umax=umt, slowest_s0=sl0, slowest_s1=sl1, mV_s0=-0.2e3 * vS10, mV_s1=0.4e3 * vS10))
md.append(TH_HDR)
out["B3"] = dict(tune=b, t_r=d["read_ends"][jb], test=test_lines("B3 10/2/2", nf, dict(b), jb, tth, tth2))

json.dump(out, open(os.path.join(RUNS, "read_B.json"), "w"), indent=1, default=lambda x: None)
json.dump(rec, open(os.path.join(RUNS, "rec_B.json"), "w"), indent=1, default=lambda x: None)
open(os.path.join(RUNS, "md_B.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
