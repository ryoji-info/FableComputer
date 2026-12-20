# writes r2\GRID.md from r2\grid.json (and r2\runs\read_tune.json for the per-read-end table)
import os, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R2D = os.path.join(HERE, "..", "r2")
g = json.load(open(os.path.join(R2D, "grid.json")))
full = json.load(open(os.path.join(R2D, "runs", "read_tune.json")))
L = []
L.append("# GRID (round 2, second code, phase folder)\n")
L.append("In-model, second code with the mass factor (CHANGES.md 1), G1 lengths 136.056 / 85.290 / 136.056 nm, 240 cells, viscous.")
L.append("Clock through the top gate in every slot (Part V's window), bits on the S gate(s) as BRIEF4 Sections 2-3, read rule BRIEF4")
L.append("Section 4. J_th = 0.119222 (round 1). Tuning rows: 1 noise-free + 8 thermal (0.00384) per arm, 128 counted slots.")
L.append("Job r2\\runs\\cfg_tune.json, result r2\\runs\\arm_tune.json, read r2\\runs\\read_tune.json (code\\r2_grid.py, code\\r2_read.py).\n")
L.append("## Tuning rows, at the read end chosen for each point\n")
L.append("| point | f | gates | s0 | s1 | A_clk | t_r | m_S | spread_S | F_S | m_C | spread_C | F_C | wrong S / C (128) | nf wrong S / C | umax (thermal) | slowest s0 / s1 (v_F) | admissible |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in g:
    L.append("| %s | %.1f | %s | %+.2f | %+.2f | %.4f | %.3f | %.4f | %.4f | %.2f | %.4f | %.4f | %.2f | %d / %d | %d / %d | %.3f | %.3f / %.3f | %s |" % (
        r["point"], r["f"], r["gates"], r["s0"], r["s1"], r["A_clk"], r["t_r"], r["m_S"], r["spread_S"], r["F_S"], r["m_C"],
        r["spread_C"], r["F_C"], r["wrong_S_tune"], r["wrong_C_tune"], r["wrong_S_nf"], r["wrong_C_nf"], r["umax"],
        r["slowest_s0"], r["slowest_s1"], "yes" if r["admissible"] else "no"))
L.append("\nAxes and thresholds (noise-free row, chosen read end): th_S, c_S, th_C, c_C\n")
L.append("| point | th_S deg | c_S | th_C deg | c_C | lowest right level S / C (tuning) |")
L.append("|---|---|---|---|---|---|")
for r in g:
    L.append("| %s | %.2f | %.5f | %.1f | %.5f | %s / %s |" % (r["point"], r["th_S"], r["c_S"], r["th_C"], r["c_C"],
             "%.2f" % r["lowest_S_tune"] if r["lowest_S_tune"] is not None else "-", "%.2f" % r["lowest_C_tune"] if r["lowest_C_tune"] is not None else "-"))
L.append("\n## min(F_S, F_C) at each of the five read ends (tuning rows)\n")
L.append("| point | 38.864 | 42.864 | 46.864 | 50.864 | 54.864 |")
L.append("|---|---|---|---|---|---|")
for p in sorted(full):
    L.append("| %s | %s |" % (p, " | ".join("%.2f (S %.2f, C %.2f)" % (x["Fmin"], x["F_S"], x["F_C"]) for x in full[p])))
adm = [r for r in g if r["admissible"]]
if adm:
    b = max(adm, key=lambda r: min(r["F_S"], r["F_C"]))
    L.append("\n## Choice\n")
    L.append("Admissible points: %s. Best point by the rule (largest min(F_S, F_C)): **%s** (min %.2f)." % (
        ", ".join(r["point"] for r in adm), b["point"], min(b["F_S"], b["F_C"])))
tested = [r for r in g if "test" in r]
if tested:
    L.append("\n## Test rows (seeds not used before; axes, thresholds and t_r frozen from the tuning rows)\n")
    L.append("| point | noise | rows | counted slots | wrong SUM | wrong CARRY | lowest right level S / C | spread S / C | umax | margin under 0.429 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in tested:
        for lab, t in r["test"].items():
            L.append("| %s | %s (%.5f) | %d | %d | %d | %d | %s / %s | %.4f / %.4f | %.3f | %.3f |" % (
                r["point"], lab, t["noise"], t["rows"], t["slots"], t["wrong_S"], t["wrong_C"],
                "%.2f" % t["lowest_S"] if t["lowest_S"] is not None else "-", "%.2f" % t["lowest_C"] if t["lowest_C"] is not None else "-",
                t["spread_S"], t["spread_C"], t["umax"], t["umax_margin"]))
open(os.path.join(R2D, "GRID.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
