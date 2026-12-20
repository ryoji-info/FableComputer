# Builds MATRIX.md and matrix.json from runs\matrix_lin.json, runs\matrix_td_<cell>.json, runs\matrix_q5_*.json.
import os, json, glob, math
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, "..", "runs"); TOP = os.path.join(HERE, "..")
lin = json.load(open(os.path.join(RUNS, "matrix_lin.json")))
recs = [r for r in lin if r["q"] != "Q1grid"]
grid = [r for r in lin if r["q"] == "Q1grid"]
td = {}
for c in ("GI", "G0", "G1"):
    f = os.path.join(RUNS, "matrix_td_%s.json" % c)
    if os.path.exists(f):
        td[c] = json.load(open(f))
        for o in td[c]["rows"]:
            recs.append(dict(cell=c, visc="visc", q="Q4", case="A=%g" % o["A"], A=o["A"], J=o["J"], G=o["G"], ph=o["ph"],
                             umax=o["umax_run"], settle_rel=o["settle_rel"], source="runs/matrix_td_%s.json" % c))
        recs.append(dict(cell=c, visc="visc", q="Q4", case="A1", A1=td[c]["A1"], source="runs/matrix_td_%s.json" % c))
q5 = {}
for f in glob.glob(os.path.join(RUNS, "matrix_q5_*.json")):
    for o in json.load(open(f))["rows"]:
        q5[o["cell"]] = o
        for k, s in enumerate(o["slots"]):
            recs.append(dict(cell=o["cell"], visc="visc", q="Q5", case="slot %d bit %d" % (k, s["bit"]), A1=o["A1"], Z=s["Z"],
                             G=s["G"], ph=s["ph"], Z_slot_end=s["Z_slot_end"], umax=s["um"], source=os.path.relpath(f, TOP)))
for r in recs:
    r.setdefault("source", "runs/matrix_lin.json")
json.dump(recs, open(os.path.join(TOP, "matrix.json"), "w"), indent=1)
L = []
w = L.append
w("# Common matrix (phase role, second code; in-model, Part V's second code with the mass factor, 240 grid cells)\n")
w("All values in model units (density in units of 1e12 cm^-2, current in its unit, speeds over the Fermi velocity 0.429 where said).")
w("Linear quantities by the linearised one-step map (runs/matrix_lin.json); Q4/Q5 by time-domain runs (runs/matrix_td_*.json, runs/matrix_q5_*.json).\n")
w("## Q1 threshold\n")
w("| cell | visc | J_th | M_th | bracket J (sigma) | J at 0.7 J_th / v_F | slowest wave sqrt(K_S) - J at 0.7 / v_F | Landau ceiling passed |")
w("|---|---|---|---|---|---|---|---|")
for r in lin:
    if r["q"] == "Q1":
        w("| %s | %s | %.6f | %.5f | %.6f (%.1e) .. %.6f (%.1e) | %.4f | %.4f | %s |" % (r["cell"], r["visc"], r["J_th"], r["M_th"], r["J_lo"], r["sigma_lo"],
          r["J_hi"], r["sigma_hi"], r["drift07_over_vF"], r["slowest07_S_over_vF"], "yes" if r["landau_violated"] else "no"))
w("\nGrid check, GI inviscid (control of BRIEF3 4.10): ncell 240: J_th %.5f; " % [r for r in lin if r["q"] == "Q1" and r["cell"] == "GI" and r["visc"] == "inviscid"][0]["J_th"]
  + "; ".join("%s: J_th %.5f, regen %.2f dB" % (g["case"], g["J_th"], g["regen_dB"]) for g in grid) + ".\n")
w("## Q2 decay rate of a small disturbance (leading mode; rate per time unit, frequency over f0)\n")
w("| cell | visc | J/J_th | sigma | f/f0 |")
w("|---|---|---|---|---|")
for r in lin:
    if r["q"] == "Q2":
        w("| %s | %s | %s | %.5f | %.4f |" % (r["cell"], r["visc"], r["case"].split("=")[1], r["sigma"], r["f_over_F0"]))
w("\n## Q3 small-signal response (A = 0.002 CW, drain phasor over clamp amplitude)\n")
w("| cell | visc | J | G at f0 | phase deg | 0.90 | 0.95 | 0.98 | 1.02 | 1.05 | 1.10 | f_peak/f0 | FWHM/f0 |")
w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in lin:
    if r["q"] == "Q3" and "curve" in r:
        cv = r["curve"]
        w("| %s | %s | %s | %.3f | %.1f | %s | %.4f | %s |" % (r["cell"], r["visc"], r["case"], r["G"], r["ph"],
          " | ".join("%.2f/%.0f" % (cv[k]["G"], cv[k]["ph"]) for k in ("0.90", "0.95", "0.98", "1.02", "1.05", "1.10")), r["f_peak"],
          r["fwhm_over_f0"] if r["fwhm_over_f0"] is not None else float("nan")))
w("\n(curve entries: G/phase in degrees)\n")
w("| cell | visc | regenerative gain dB | phase change deg |")
w("|---|---|---|---|")
for r in lin:
    if r["q"] == "Q3" and r["case"] == "regen":
        w("| %s | %s | %.2f | %.1f |" % (r["cell"], r["visc"], r["regen_dB"], r["dphase"]))
w("\n## Q4 compression (CW at 0.7 J_th, viscous)\n")
w("| cell | A | G | phase deg | largest fluid speed | settling (rel. change over the last 8 periods) |")
w("|---|---|---|---|---|---|")
for c in td:
    for o in td[c]["rows"]:
        w("| %s | %g | %.3f | %.1f | %.3f | %.1e |" % (c, o["A"], o["G"], o["ph"], o["umax_run"], o["settle_rel"]))
w("")
for c in td:
    w("- %s: A1 = %.4f (1 dB below the small-signal G of the same run at A = 0.002; run length %s units)." % (c, td[c]["A1"], td[c].get("T", 400)))
w("\n## Q5 bursts (Part V's slot window, 0.7 J_th, burst of A1, bits 1,0,0,1,1,0; read rule R1)\n")
w("| cell | A1 | slot: bit, |Z|, phase, |Z| at slot end, largest fluid speed |")
w("|---|---|---|")
for c, o in q5.items():
    w("| %s | %.4f | %s |" % (c, o["A1"], "; ".join("%d: %d, %.4f, %.0f, %.4f, %.3f" % (k, s["bit"], s["Z"], s["ph"], s["Z_slot_end"], s["um"]) for k, s in enumerate(o["slots"]))))
w("\n## Q6 static S-gate shift (viscous, J fixed at 0.7 J_th of the unshifted cell, small signal)\n")
w("| cell | case | G dB rel. | phase deg | decay rate | above threshold | slowest wave / v_F |")
w("|---|---|---|---|---|---|---|")
for r in lin:
    if r["q"] == "Q6":
        w("| %s | %s | %+.2f | %+.1f | %.4f | %s | %.3f |" % (r["cell"], r["case"], r["G_dB_rel"], r["dphase"], r["sigma"],
          "yes" if r["above_threshold"] else "no", r["slowest_over_vF"]))
w("\n## Q7 an S gate as an input, Q8 the top gate as an input (swing of h_ref at f0; drain phasor per unit swing)\n")
w("| cell | q | case | |Z| per unit swing | phase deg | over the clamp drive (size, phase deg) |")
w("|---|---|---|---|---|---|")
for r in lin:
    if r["q"] in ("Q7", "Q8"):
        w("| %s | %s | %s | %.3f | %.1f | %.3f, %+.1f |" % (r["cell"], r["q"], r["case"], r["G"], r["ph"], r["ratio_to_clamp"], r["dphase_to_clamp"]))
open(os.path.join(TOP, "MATRIX.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("ok", len(recs))
