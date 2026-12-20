# Round 3: read job A (R1 grid with E6 against round 2, EH check, D1/D2 tuning, R2 counts, R4 scan).
# Writes r3\runs\read_A.json, r3\runs\rec_A.json, r3\runs\md_A.md.
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import r3_read as RR
from r3_read import f
RUNS = RR.RUNS
d, rows = RR.load_rows(os.path.join(RUNS, "arm_A.json"))
RT = d["read_ends"]
old_grid = {r["point"]: r for r in json.load(open(os.path.join(HERE, "..", "r2", "grid.json")))}
o =json.load(open(os.path.join(HERE, "..", "r2", "runs", "arm_tune.json")))
old_rows = {}
for r in o["rows"]:
    old_rows.setdefault(r["point"], {}).setdefault((r["kind"], r["row"]), {})[r["arm"]] = r
md = []; rec = []; out = {}


def tune_group(g):
    prs = rows[g]; nf = prs[("nf", 0)]
    noisy = [v for k, v in prs.items() if k[0] == "th"]
    per, jb = RR.tune(nf, noisy, len(RT))
    umt = max(max(v["A"]["umax"], v["B"]["umax"]) for v in noisy)
    umn = max(nf["A"]["umax"], nf["B"]["umax"])
    m0 = nf["A"]
    cs = json.loads(m0["cell"])
    sl0 = RR.slowest(cs, m0["J"], m0["s0"], m0["gates"]); sl1 = RR.slowest(cs, m0["J"], m0["s1"], m0["gates"])
    b = per[jb]
    adm = bool(sum(b["wrong_nf"][:2]) == 0 and b["m_S"] > 0 and b["m_C"] > 0 and umt <= RR.UMAX_OK and sl0 >= 1 and sl1 >= 1)
    return dict(group=g, t_r=RT[jb], j=jb, per=per, best=b, umax_th=umt, umax_nf=umn, slowest_s0=sl0, slowest_s1=sl1,
                admissible=adm, J=m0["J"], f=m0["f"], s0=m0["s0"], s1=m0["s1"], A_clk=m0["A_clk"], gates=m0["gates"])


# ---- R1: the grid again with E6
md.append("## R1. The grid again with the repaired edge E6 (round 2's tuning seeds; 1 noise-free + 8 thermal rows per arm, 128 counted slots, noise 0.00384; in-model second code, GPU; job `r3\\runs\\cfg_A.json`, result `arm_A.json`)\n")
md.append("| point | edge | t_r | m_S | m_C | m_O | spread_S | spread_C | spread_O | F_S | F_C | F_O | wrong S/C/O of 128 | umax thermal | slowest s0/s1 (v_F) | adm. |")
md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
grid = {}
for i in range(1, 11):
    g = "G%02d" % i
    T = tune_group(g); grid[g] = T; b = T["best"]; og = old_grid[g]
    md.append("| %s | EH (r2) | %.3f | %.4f | %.4f | - | %.4f | %.4f | - | %.2f | %.2f | - | %d/%d/- | %.3f | %.3f/%.3f | %s |" % (
        g, og["t_r"], og["m_S"], og["m_C"], og["spread_S"], og["spread_C"], og["F_S"], og["F_C"], og["wrong_S_tune"],
        og["wrong_C_tune"], og["umax"], og["slowest_s0"], og["slowest_s1"], "yes" if og["admissible"] else "**no**"))
    md.append("| %s | **E6** | %.3f | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f | %.2f | %.2f | %.2f | %d/%d/%d | %.3f | %.3f/%.3f | %s |" % (
        g, T["t_r"], b["m_S"], b["m_C"], b["m_O"], b["spread_S"], b["spread_C"], b["spread_O"], b["F_S"], b["F_C"], b["F_O"],
        b["wrong_tune"][0], b["wrong_tune"][1], b["wrong_tune"][2], T["umax_th"], T["slowest_s0"], T["slowest_s1"],
        "yes" if T["admissible"] else "**no**"))
    rec.append(dict(item="R1", design=g, case="grid_E6", edge="E6", t_r=T["t_r"], **{k: b[k] for k in (
        "th_S", "c_S", "m_S", "th_C", "c_C", "m_C", "th_O", "c_O", "m_O", "spread_S", "spread_C", "spread_O", "F_S", "F_C", "F_O")},
        wrong_tune=b["wrong_tune"], wrong_nf=b["wrong_nf"], n_tune=b["n_tune"], lowest_tune=b["lowest_tune"], umax=T["umax_th"],
        umax_nf=T["umax_nf"], slowest_s0=T["slowest_s0"], slowest_s1=T["slowest_s1"], admissible=T["admissible"],
        old_EH=dict(t_r=og["t_r"], m_S=og["m_S"], m_C=og["m_C"], spread_S=og["spread_S"], spread_C=og["spread_C"], F_S=og["F_S"],
                    F_C=og["F_C"], wrong_S=og["wrong_S_tune"], wrong_C=og["wrong_C_tune"], umax=og["umax"], admissible=og["admissible"])))
adm = [g for g in grid if grid[g]["admissible"]]
best = max(adm, key=lambda g: grid[g]["best"]["Fmin"]) if adm else None
rank = sorted(adm, key=lambda g: -grid[g]["best"]["Fmin"])
md.append("\nAdmissible with E6: %s. Not admissible: %s. The rule of BRIEF4 5.2 would choose **%s** (min(F_S, F_C) = %.2f); next %s." % (
    ", ".join(adm), ", ".join([g for g in grid if g not in adm]) or "none", best, grid[best]["best"]["Fmin"],
    ", ".join("%s %.2f" % (g, grid[g]["best"]["Fmin"]) for g in rank[1:4])))
md.append("min(F_S, F_C) at the five read ends (E6): " + "; ".join("%s %s" % (g, "/".join("%.2f" % p["Fmin"] for p in grid[g]["per"])) for g in grid))
out["grid"] = {g: {k: v for k, v in grid[g].items()} for g in grid}
out["rule_choice"] = best

# ---- EH reproduces round 2
md.append("\n### EH against the stored round-2 rows (noise-free, arms A and B)\n")
for g, og in (("G06_EH", "G06"), ("G09_EH", "G09")):
    for arm in ("A", "B"):
        n = rows[g][("nf", 0)][arm]; ol = old_rows[og][("nf", 0)][arm]
        Zo = np.array([[complex(*z) for z in zk] for zk in ol["Z"]])
        dz = float(np.max(np.abs(n["Zc"] - Zo))); rel = dz / float(np.max(np.abs(Zo)))
        du = float(np.max(np.abs(np.array(n["um_slot"]) - np.array(ol["um_slot"]))))
        md.append("- %s arm %s with EH against round 2's stored row (`r2\\runs\\arm_tune.json`): max |dZ| over 17 slots x 5 read ends %.2e (relative %.2e); max d(slot umax) %.2e." % (og, arm, dz, rel, du))
        rec.append(dict(item="R1", design=og, case="EH_vs_round2_arm" + arm, max_dZ=dz, rel_dZ=rel, max_dumax_slot=du))
# ---- G06 per-slot fluid speed, arm A noise-free
bitsA = rows["G06"][("nf", 0)]["A"]["bits"]
o6 = old_rows["G06"][("nf", 0)]["A"]["um_slot"]; n6 = rows["G06"][("nf", 0)]["A"]["um_slot"]
md.append("\n### G06, arm A, noise-free: largest fluid speed per slot (EH = round 2, E6 = repaired)\n")
md.append("| slot | " + " | ".join(str(k) for k in range(17)) + " |")
md.append("|---|" + "---|" * 17)
md.append("| bit a | " + " | ".join(str(b) for b in bitsA) + " |")
md.append("| EH (round 2) | " + " | ".join("%.3f" % u for u in o6) + " |")
md.append("| E6 | " + " | ".join("%.3f" % u for u in n6) + " |")
o6b = old_rows["G06"][("nf", 0)]["B"]["um_slot"]; n6b = rows["G06"][("nf", 0)]["B"]["um_slot"]
md.append("| arm B, EH | " + " | ".join("%.3f" % u for u in o6b) + " |")
md.append("| arm B, E6 | " + " | ".join("%.3f" % u for u in n6b) + " |")
rec.append(dict(item="R1", design="G06", case="umax_per_slot_nf", bits_A=bitsA, armA_EH=o6, armA_E6=n6, armB_EH=o6b, armB_E6=n6b))
# thermal rows of G06: max per slot over the 8 rows
th6 = [v for k, v in rows["G06"].items() if k[0] == "th"]
um6 = np.max([[v[a]["um_slot"] for a in ("A", "B")] for v in th6], axis=(0, 1))
md.append("| G06 thermal rows, max over 8 rows and both arms, E6 | " + " | ".join("%.3f" % u for u in um6) + " |")

# ---- D2 tuning
D2 = tune_group("D2"); D1 = grid["G09"]
md.append("\n## R1. Tuning rows of D1 (= G09 with E6, above) and D2 (new seeds 3010010+; E6)\n")
md.append("| design | t_r | th_S | c_S | m_S | th_C | c_C | m_C | th_O | c_O | m_O | spread S/C/O | F_S | F_C | F_O | wrong S/C/O of 128 | umax thermal | slowest s0/s1 |")
md.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for nm, T in (("D1", D1), ("D2", D2)):
    b = T["best"]
    md.append("| %s | %.3f | %.2f | %.4f | %.4f | %.1f | %.4f | %.4f | %.1f | %.4f | %.4f | %.4f/%.4f/%.4f | %.2f | %.2f | %.2f | %d/%d/%d | %.3f | %.3f/%.3f |" % (
        nm, T["t_r"], b["th_S"], b["c_S"], b["m_S"], b["th_C"], b["c_C"], b["m_C"], b["th_O"], b["c_O"], b["m_O"], b["spread_S"],
        b["spread_C"], b["spread_O"], b["F_S"], b["F_C"], b["F_O"], b["wrong_tune"][0], b["wrong_tune"][1], b["wrong_tune"][2],
        T["umax_th"], T["slowest_s0"], T["slowest_s1"]))
    rec.append(dict(item="R1", design=nm, case="tuning_axes", t_r=T["t_r"], **{k: b[k] for k in (
        "th_S", "c_S", "m_S", "th_C", "c_C", "m_C", "th_O", "c_O", "m_O", "spread_S", "spread_C", "spread_O", "F_S", "F_C", "F_O")},
        wrong_tune=b["wrong_tune"], wrong_nf=b["wrong_nf"], umax=T["umax_th"], slowest_s0=T["slowest_s0"], slowest_s1=T["slowest_s1"]))
md.append("D2 min(F_S, F_C) at the five read ends: " + "/".join("%.2f" % p["Fmin"] for p in D2["per"]))
out["D2"] = D2
axes = {"D1": dict(D1["best"], t_r=D1["t_r"], j=D1["j"]), "D2": dict(D2["best"], t_r=D2["t_r"], j=D2["j"]),
        "G01": dict(grid["G01"]["best"], t_r=grid["G01"]["t_r"], j=grid["G01"]["j"])}
json.dump({k: {kk: vv for kk, vv in v.items() if kk not in ("v_nf",)} for k, v in axes.items()}, open(os.path.join(RUNS, "axes_r3.json"), "w"), indent=1)

# ---- R2 counts
md.append("\n## R2. Counts with fresh seeds (axes, thresholds and read ends frozen from the corrected tuning rows; in-model second code)\n")
md.append("| design | noise | rows x slots | wrong SUM | wrong CARRY | wrong OR | lowest right S/C/O | spread S/C/O | umax | margin under 0.429 |")
md.append("|---|---|---|---|---|---|---|---|---|---|")
wrong_list = []
for nm, grp, nfg in (("D1", "D1_test", "G09"), ("D2", "D2_test", "D2"), ("G01", "G01_test", "G01")):
    ax = axes[nm]; j = ax["j"]
    nf = rows[nfg][("nf", 0)]
    byk = {}
    for k, v in sorted(rows[grp].items(), key=lambda kv: kv[0][1]):
        byk.setdefault(k[0], []).append((k, v))
    res = RR.test(nf, byk, ax, j)
    for kind in ("th", "th2", "th3", "th4"):
        if kind not in res: continue
        t = res[kind]
        md.append("| %s | %d x thermal (%.5f) | %d x 16 = %d | %d | %d | %d | %s/%s/%s | %.4f/%.4f/%.4f | %.3f | %.3f |" % (
            nm, t["mult"], t["noise"], t["rows"], t["slots"], t["wrong_S"], t["wrong_C"], t["wrong_O"], f(t["lowest_S"], 2),
            f(t["lowest_C"], 2), f(t["lowest_O"], 2), t["spread_S"], t["spread_C"], t["spread_O"], t["umax"], t["umax_margin"]))
        rec.append(dict(item="R2", design=nm, case="%dx_thermal" % t["mult"], **{k: v for k, v in t.items()}))
        for w in t["wrong_slots"]:
            wrong_list.append(dict(design=nm, mult=t["mult"], **w))
    out["R2_" + nm] = res
md.append("\nWrong slots (row, slot, input pair, output, v against its noise-free value):")
if not wrong_list:
    md.append("- none")
byd = {}
for w in wrong_list:
    byd.setdefault((w["design"], w["mult"]), []).append(w)
for (dn, mu), ws in byd.items():
    md.append("- %s, %d x thermal (%d wrong): " % (dn, mu, len(ws)) + "; ".join(
        "r%d s%d (%d,%d) %s %.3f [%.3f]" % (w["row"], w["slot"], w["pair"][0], w["pair"][1], w["output"], w["v"], w["v_nf"]) for w in ws[:60])
        + (" ..." if len(ws) > 60 else ""))

# ---- R4 scan (a), (b)
ax1 = axes["D1"]; j = ax1["j"]
A = rows["G09"][("nf", 0)]["A"]
a_, b_, S, C, O = RR.truth(A["bits"], rows["G09"][("nf", 0)]["B"]["bits"])
md.append("\n## R4. Unequal arms (D1; arm B every stretch 1 %% longer: 137.417 / 86.143 / 137.417 nm; noise-free; read end %.3f)\n" % ax1["t_r"])
md.append("| d (arm B offset) | mV (5 nm) | max abs Z_D equal bits | share of SUM level | wrong S/C/O, D1 axes | lowest right S/C/O, D1 axes | m_S new | m_C new | m_O new | min(m_S,m_C) |")
md.append("|---|---|---|---|---|---|---|---|---|---|")
scan = []
nfB = rows["R4_scan"][("nf", 0)]
ZA = A["Zc"][1:17, j]
sumlev = float(np.mean(np.abs((ZA - rows["G09"][("nf", 0)]["B"]["Zc"][1:17, j])[a_ != b_])))
for arm, Bv in sorted(nfB.items(), key=lambda kv: kv[1]["doff"]):
    ZB = Bv["Zc"][1:17, j]; ZD = ZA - ZB; ZP = ZA + ZB
    eq = np.abs(ZD[a_ == b_]).max()
    v = RR.values(ZD, ZP, ax1); jj = RR.judge(v, ax1, (S, C, O))
    axn = RR.axes_from_nf(ZD, ZP, a_, b_)
    sc = dict(d=Bv["doff"], mV=Bv["doff"] * 272.5, maxZD_eq=float(eq), share=float(eq / sumlev), wrong_D1axes=[x["wrong"] for x in jj],
              lowest_D1axes=[x["lowest"] for x in jj], m_S=axn["m_S"], m_C=axn["m_C"], m_O=axn["m_O"], minSC=min(axn["m_S"], axn["m_C"]),
              umax=Bv["umax"])
    scan.append(sc)
    md.append("| %+.3f | %+.1f | %.4f | %.3f | %d/%d/%d | %s/%s/%s | %.4f | %.4f | %.4f | %.4f |" % (
        sc["d"], sc["mV"], sc["maxZD_eq"], sc["share"], *sc["wrong_D1axes"], *[f(x, 2) for x in sc["lowest_D1axes"]], sc["m_S"], sc["m_C"], sc["m_O"], sc["minSC"]))
    rec.append(dict(item="R4", design="D1", case="scan_d%+.3f" % sc["d"], **sc))
bs = max(scan, key=lambda s: s["minSC"])
md.append("\nMatched pair (D1 noise-free, both arms G1) at the same read end: m_S %.4f, m_C %.4f, m_O %.4f; mean SUM level |Z_D| of the a != b slots %.4f. Best d of the 0.01 scan: %+.3f." % (
    ax1["m_S"], ax1["m_C"], ax1["m_O"], sumlev, bs["d"]))
out["R4_scan"] = scan; out["R4_best_coarse"] = bs["d"]; out["sumlev"] = sumlev
json.dump(out, open(os.path.join(RUNS, "read_A.json"), "w"), indent=1, default=lambda x: None)
json.dump(rec, open(os.path.join(RUNS, "rec_A.json"), "w"), indent=1, default=lambda x: None)
open(os.path.join(RUNS, "md_A.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
