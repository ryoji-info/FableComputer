# Round 3: tables of B1 and B2 (one code) -> r3\runs\md_B12.md, rec_B12.json
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RUNS = os.path.join(HERE, "..", "r3", "runs")
md = []; rec = []
HB = 1.054571817e-34; E = 1.602176634e-19
U0 = 2.3312e6; VF = 0.429 * U0; N0 = 1e16          # speed unit (m/s), Fermi velocity 0.429 u0, rest density 1e12 cm^-2
mstar = HB * math.sqrt(math.pi * N0) / VF
VPU = mstar * U0 ** 2 / E                          # volts per unit of K (h - h_ref)
V5 = 0.2725; V2 = 0.1090                           # V per unit sigma, parallel plates, 5 nm and 2 nm (BRIEF3 4.6)
if os.path.exists(os.path.join(RUNS, "b1.json")):
    b1 = json.load(open(os.path.join(RUNS, "b1.json")))
    md.append("## B1. What a port wave can make as a steady level in a following cell (one code; `r3\\runs\\b1.json`, `code\\r3_b1.py`; CPU)\n")
    md.append("Detector: unshifted G1, no clock of its own, continuous wave at the carrier on its source clamp, %.0f units, averages over the last 8 carrier periods (the 8 before in brackets for (i), the settling check). K at the drain %.6f.\n" % (b1["T_end"], b1["K_drain"]))
    md.append("| bias (J_th) | clamp amplitude | (i) h(L) - 1 | (ii) cell mean of h - 1 | (iii) K (h - h_ref) at the drain | (iii) in mV | (iv) drain-side S stretch mean of h - 1 | umax (run) | usable |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    best = None
    for r in b1["rows"]:
        mv = 1000 * VPU * r["K_h_minus_href_drain"]
        md.append("| %.1f | %.2f | %+.5f [%+.5f] | %+.5f | %+.5f | %+.2f | %+.5f | %.3f | %s |" % (
            r["f"], r["A"], r["hL_minus1"], r["prev8"]["hL"], r["cellmean_minus1"], r["K_h_minus_href_drain"], mv, r["drainS_mean_minus1"],
            r["umax_run"], "yes" if r["usable"] else "**no**"))
        rec.append(dict(item="B1", design="detector_G1", case="f%.1f_A%.2f" % (r["f"], r["A"]), **{k: v for k, v in r.items() if k != "prev8"},
                        K_h_mV=mv, prev8=r["prev8"]))
        if r["usable"]:
            sh = max(abs(r["hL_minus1"]), abs(r["drainS_mean_minus1"]))
            if best is None or sh > best[0]:
                best = (sh, r)
    md.append("\nArithmetic (scale only): m* = hbar sqrt(pi n0) / v_F = %.4e x sqrt(pi x 1e16 m^-2) / %.4e m/s = %.4e kg; m* u0^2 / e = %.4e x (%.4e)^2 / %.4e = %.4f V per unit of K (h - h_ref)." % (
        HB, VF, mstar, mstar, U0, E, VPU))
    if best:
        sh, r = best
        md.append("Largest usable steady shift: %.4f (bias %.1f J_th, amplitude %.2f; the larger of (i) and (iv)). Against the swing an S gate needs: D1 0.60 -> %.1f %% (%.0f x too small); D2 0.45 -> %.1f %% (%.0f x); smallest admissible grid swing 0.20 -> %.1f %% (%.0f x) (arithmetic)." % (
            sh, r["f"], r["A"], 100 * sh / 0.60, 0.60 / sh, 100 * sh / 0.45, 0.45 / sh, 100 * sh / 0.20, 0.20 / sh))
        mvmax = max(1000 * VPU * abs(x["K_h_minus_href_drain"]) for x in b1["rows"] if x["usable"])
        md.append("Largest usable (iii): %.2f mV, against S-gate swings (parallel plates): D1 0.60 = %.1f mV on 5/5/5 and %.1f mV on 10/2/2; D2 0.45 = %.1f / %.1f mV; 0.20 = %.1f / %.1f mV." % (
            mvmax, 600 * V5, 600 * V2, 450 * V5, 450 * V2, 200 * V5, 200 * V2))
        rec.append(dict(item="B1", design="detector_G1", case="summary", largest_usable_shift=sh, at_f=r["f"], at_A=r["A"], ratio_D1=0.60 / sh,
                        ratio_D2=0.45 / sh, ratio_020=0.20 / sh, V_per_unit=VPU, mstar_kg=mstar, largest_usable_K_h_mV=mvmax))
b2 = json.load(open(os.path.join(RUNS, "b2.json")))
md.append("\n## B2. Tolerances of D1, linear (one code; `r3\\runs\\b2.json`, `code\\r3_b2.py`; T = top-gate clock -> y at the carrier, linearised about each static state)\n")
md.append("Nominal: |T(s0 = -0.20)| = %.3f at %.1f deg, |T(s1 = +0.40)| = %.3f at %.1f deg; SUM level |T(s1) - T(s0)| = %.3f (per unit clock).\n" % (
    b2["G_nom"]["s0"], b2["ph_nom"]["s0"], b2["G_nom"]["s1"], b2["ph_nom"]["s1"], b2["sum_level"]))
md.append("| error in one arm | T at s0: dB, deg | T at s1: dB, deg | left for (0,0) / (1,1), share of the SUM level | error allowed for a share under 10 % |")
md.append("|---|---|---|---|---|")
lab = {"src_level+0.02": "(i) source-side level +0.02", "drain_level+0.02": "(ii) drain-side level +0.02", "bias+2%": "(iii) bias current +2 %",
       "cell+1%": "(iv) cell 1 % longer", "srcS+1%": "(v) source-side S stretch 1 % longer"}
for c in b2["cases"]:
    al = c["allowed_for_10pc"]
    als = ("%.4f in level (%.1f mV on 5 nm)" % (al, 1000 * al * V5)) if c["unit"] == "level" else ("%.2f %%" % (100 * al))
    md.append("| %s | %+.2f, %+.2f | %+.2f, %+.2f | %.3f / %.3f | %s |" % (lab[c["case"]], c["s0"]["dB"], c["s0"]["ddeg"], c["s1"]["dB"], c["s1"]["ddeg"],
                                                                     c["s0"]["share"], c["s1"]["share"], als))
    rec.append(dict(item="B2", design="D1", case=c["case"], **{k: v for k, v in c.items() if k != "case"}))
md.append("\n(The allowed error is the linear scaling of the larger share to 10 %: allowed = size x 0.10 / share; arithmetic.)")
open(os.path.join(RUNS, "md_B12.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(rec, open(os.path.join(RUNS, "rec_B12.json"), "w"), indent=1)
print("\n".join(md))
