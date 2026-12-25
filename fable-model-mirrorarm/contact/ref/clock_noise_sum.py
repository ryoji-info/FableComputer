# -*- coding: utf-8 -*-
"""Sets thermal noise and source noise of the driven cell side by side (reference subagent, 23 December 2026) -> clock_noise.json, with the text for REPORT.md under "words".
Input: clock_noise_thermal_pressure_wide25_0-4.json, ..._5-10.json (random forces of a cell 25 um wide, scaled to 1 um), ..._wide400_8-8.json, clock_noise_source_pressure.json, and for the record clock_noise_thermal_pressure.json (1 um, copies lost).
growth = noise with the clock on over noise with the clock off, same contact and drift; rule B over thermal = growth of the source noise over growth of the thermal noise, with drift times the ratio that the linear cell gives with the clock off (noise_drift_sum.py)."""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
P = [J("clock_noise_thermal_pressure_wide25_%s.json" % k) for k in ("0-4", "5-10")]
t = {k: P[0][k] + P[1][k] for k in ("states", "rms", "rms_level", "error", "dropped_by_state")}
X = J("clock_noise_thermal_pressure_wide400_8-8.json")               # the one state that lost copies at 25 um, with the noise of a cell 400 um wide
j = t["states"].index(X["states"][0])
lost25 = sum(t["dropped_by_state"][j])
assert sum(map(sum, t["dropped_by_state"])) == lost25 and X["dropped"] == 0
for k in ("rms", "rms_level", "error"):
    t[k][j] = X[k][0]
s, n, d = J("clock_noise_source_pressure.json"), J("noise_ref.json"), J("noise_drift_sum.json")
assert t["states"] == s["states"]
one, lin_ = J("clock_noise_thermal_pressure.json"), J("noise_forms_lin.json")
C = n["contacts_ohm_um"]
e = J("noise_equi.json")
rest = lambda R: float(np.sqrt(np.mean([[r["terminal_model_stress"] for r in e["rows"] if r["N"] == 120 and r["level"] == lv and r["R"] == R][0] ** 2 for lv in (-0.20, 0.40)])))
kd = J("noise_drift.json")["k"]["0.05975"]
rows, chk = [], []
idx = {(x["J"], x["R"], x["A"]): i for i, x in enumerate(t["states"])}
for (JJ, R, A), i in idx.items():
    if A == 0:
        q = C.index(R)
        chk.append(dict(J=JJ, R=R, thermal=t["rms"][i], thermal_error=t["error"][i], thermal_linear=rest(R) if JJ == 0 else d["drifts"]["0.05975"]["sigma_T_bits_1um"][q],
                        source=s["rms"][i], source_error=s["error"][i], source_linear=n["k_lin"]["pres"]["bits"][q] if JJ == 0 else kd["k_drift"][q]))
        continue
    o = idx[JJ, R, 0.0]
    g, ge = [], []
    for x in (t, s):
        g.append(x["rms"][i] / x["rms"][o]); ge.append(g[-1] * float(np.hypot(x["error"][i] / x["rms"][i], x["error"][o] / x["rms"][o])))
    base = 1.0 if JJ == 0 else d["drifts"]["0.05975"]["rule_B_over_thermal_bits"][C.index(R)]                 # with drift rule B is already a little high with the clock off
    q = base * g[1] / g[0]
    rows.append(dict(J=JJ, R=R, A=A, with_drift_clock_off=base, thermal_growth=g[0], thermal_growth_error=ge[0], source_growth=g[1], source_growth_error=ge[1], rule_B_over_thermal=q, error=q * float(np.hypot(ge[0] / g[0], ge[1] / g[1])),
                     thermal_levels=[t["rms_level"][i][k] / t["rms_level"][o][k] for k in (0, 1)], source_levels=[s["rms_level"][i][k] / s["rms_level"][o][k] for k in (0, 1)]))
nm = lambda x: "N" if x["J"] == 0 else "D"
L = ["| clock off: design, R | thermal noise, 1 um: this run | linear | source noise per unit size: this run | linear |", "|---|---|---|---|---|"]
for x in chk:
    L.append("| %s, %g | %.5f +- %.5f | %.5f%s | %.4f +- %.4f | %.4f |" % (nm(x), x["R"], x["thermal"], x["thermal_error"], x["thermal_linear"], "" if x["J"] == 0 else " (wave; V/K about 3 % more)", x["source"], x["source_error"], x["source_linear"]))
L += ["", "| clock on: design, R, clock | thermal noise, on over off (bit 0, bit 1) | source noise, on over off (bit 0, bit 1) | rule B over thermal noise, clock on (with drift: times the 1.067 or 1.046 of the table above) |", "|---|---|---|---|"]
for x in rows:
    L.append("| %s, %g, %.3f | %.3f +- %.3f (%.2f, %.2f) | %.3f +- %.3f (%.2f, %.2f) | **%.2f +- %.2f** |" % (nm(x), x["R"], x["A"], x["thermal_growth"], x["thermal_growth_error"], *x["thermal_levels"], x["source_growth"], x["source_growth_error"], *x["source_levels"], x["rule_B_over_thermal"], x["error"]))
r_ = {(nm(x), x["R"], x["A"]): x for x in rows}
v = lambda *k: "%.2f" % r_[k]["rule_B_over_thermal"]
tg, sg = [x["thermal_growth"] for x in rows], [x["source_growth"] for x in rows]
wd = n["width_um_where_0p00384_is_thermal"]["bits"]
wd = wd["half"] if isinstance(wd, dict) else (wd[1] if isinstance(wd, list) else wd)
a0 = r_["N", 0.0, 0.140]
rb = n["rule_B_ratio"]["half"][C.index(57.2)]
W = ["**With the clock on** the cell is driven hard, and its answer to a small noise is not the one at rest. Test (`clock_noise.py`; third program, 100 cells, pressure form, 16 copies per bit level that differ only in their noise,",
     "5 slots with 6 reads each inside the burst): once with random forces at the places of loss (thermal noise, 353 K), once with Part VI's source noise. With the clock off both give the linear numbers (first table).",
     "With the clock on the thermal noise at the drain changes by a factor of %.2f to %.2f. The source noise at the drain falls, by a factor of %.2f to %.2f. **So with the clock on rule B gives less than the thermal noise**: %s of it without a contact" % (min(tg), max(tg), max(sg), min(sg), v("N", 0.0, 0.140)),
     "at the clock 0.140 (N), %s at 57.2 and 0.140, %s at 57.2 and 0.320, %s at 100 and 0.320; with drift %s without a contact at 0.060 and %s at 57.2 and 0.200. The opposite error with drift (above) is a few percent." % (
         v("N", 57.2, 0.140), v("N", 57.2, 0.320), v("N", 100.0, 0.320), v("D", 0.0, 0.060), v("D", 57.2, 0.200)), "",
     "What it means. Part VI's size is the thermal noise of a cell %.2f um wide at rest. In the burst at the clock 0.140 it is that of a cell about %.1f um wide. For the thermal noise of the narrower cell in the burst the sizes would have to be" % (wd, wd / a0["rule_B_over_thermal"] ** 2),
     "divided by the last column. The step from no contact to 57.2 ohm um would then be %.2f at the clock 0.140 on both sides, or %.2f from 0.140 without to 0.320 with the contact, instead of rule B's %.2f." % (
         rb * a0["rule_B_over_thermal"] / r_["N", 57.2, 0.140]["rule_B_over_thermal"], rb * a0["rule_B_over_thermal"] / r_["N", 57.2, 0.320]["rule_B_over_thermal"], rb),
     "A likely reason, not tested: the thermal noise has parts at all frequencies, and the driven cell mixes them into the band of the read; the source noise has parts within 25 % of the carrier only, and there the driven cell answers less.",
     "The random forces were those of a cell 25 um wide, scaled back to 1 um. At 1 um %d of %d copies ran away: the velocity noise of a single grid cell is then about 0.06, and with the clock or the drift on top the source end passes the wave speed." % (one["dropped"], len(one["states"]) * 2 * one["copies"]),
     "Whether a real cell would do so this model cannot say, because on the scale of one grid cell (3.6 nm) it is not valid. At 25 um only one state lost copies, %d of 32: the final design's bit 0 without a contact, where the fluid at the source reaches 0.41 at a density of 0.59," % lost25,
     "close to the wave speed there. That state was run with the noise of a cell 400 um wide (no copy lost).", ""]
json.dump(dict(check=chk, rows=rows, words="\n".join(W + L)), open(os.path.join(HERE, "clock_noise.json"), "w", encoding="utf-8"), indent=1)
print("\n".join(W + L))
