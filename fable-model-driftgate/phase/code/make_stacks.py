# STACKS.md from runs\d56_lin.json (+ runs\d56_td.json for the fluid speed at A = 0.0197).
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, "..", "runs"); TOP = os.path.join(HERE, "..")
L = json.load(open(os.path.join(RUNS, "d56_lin.json")))
tdf = os.path.join(RUNS, "d56_td.json")
TD = {r["name"]: r for r in json.load(open(tdf))["rows"]} if os.path.exists(tdf) else {}
o = []
w = o.append
w("# Stacks (D5) and S-gate widths (D6): phase role, second code (in-model, viscous, 240 grid cells)\n")
w("Cells with the proportions of G0 (D5) or the widths named (D6), lengths cut so that the zero-drift fundamental is the carrier;")
w("stiffness from the closed form. J fixed at 0.7 J_th of the unshifted cell. Shifts: 'both' = both S gates by the same sigma.")
w("Answers are small-signal CW at the carrier, against the unshifted cell (dB, degrees). Volts per sigma = 0.1 by the parallel-plate")
w("rule (BRIEF3 4.6). Heat = n m* v0^2 / tau against GI, at h = 1 and equal tau this is (J_0.7 / J_0.7,GI)^2 (arithmetic).")
w("Sources: runs/d56_lin.json (code/d56_lin.py), runs/d56_td.json (code/d56_td.py).\n")
w("| task | cell | stretches nm | cell nm | wave speed / v_F (stretches) | J_th | M_th | drift 0.7 J_th / v_F | slowest wave / v_F | regen dB at 0.7 | max fluid speed, CW A = 0.0197 (margin) | mV per sigma 0.1 | heat vs GI |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in L:
    td = TD.get(r["name"])
    w("| %s | %s | %s | %.1f | %s | %.5f | %.4f | %.3f | %.3f | %.2f | %s | %s | %.3f |" % (
        r["task"], r["name"], " / ".join("%.1f" % x for x in r["len_nm"]), r["L_nm"], " / ".join("%.3f" % x for x in r["wave_over_vF"]),
        r["J_th"], r["M_th"], r["drift_over_vF"], r["slowest_over_vF"], r["regen_dB"],
        ("%.3f (%.2f)" % (td["umax"], td["margin"])) if td else "-", ("%.1f" % r["mV_per_0p1"]) if r["mV_per_0p1"] else "-", r["heat_rel_GI"]))
w("\n## Answers to S-gate shifts (dB / degrees; '*' = above threshold; slowest wave / v_F in brackets)\n")
w("| task | cell | both -0.1 | both +0.1 | source gate -0.1 | source gate +0.1 | drain gate -0.1 | drain gate +0.1 |")
w("|---|---|---|---|---|---|---|---|")
for r in L:
    a = r["answers"]
    if not a:
        continue
    def f(k):
        v = a.get(k)
        return "-" if v is None else "%+.2f / %+.1f%s (%.2f)" % (v["dB"], v["deg"], "*" if v["above"] else "", v["slowest_over_vF"])
    if r["name"].startswith("one S gate"):
        w("| %s | %s | (one gate) | (one gate) | - | - | %s | %s |" % (r["task"], r["name"], f("drn -0.1"), f("drn +0.1")))
    else:
        w("| %s | %s | %s | %s | %s | %s | %s | %s |" % (r["task"], r["name"], f("both -0.2"), f("both +0.2"), f("src -0.1"), f("src +0.1"), f("drn -0.1"), f("drn +0.1")))
w("\n(D6 76 % equal widths = the 5/5/5 row of D5, which is G1 cut by my code: 135.95 / 85.22 / 135.95 nm.)")
open(os.path.join(TOP, "STACKS.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")
print("ok")
