# -*- coding: utf-8 -*-
"""R3: collects the two noise methods and k_lin into noise_ref.json and prints the tables (reference subagent, 23 December 2026).
Reads noise_fdt.json and noise_equi.json; computes k_lin once more in all three readings of the stress at the source end, and with drift."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from noise_fdt import *         # noqa

f = json.load(open(os.path.join(HERE, "noise_fdt.json")))
e = json.load(open(os.path.join(HERE, "noise_equi.json")))
R = np.array(CONTACTS)
key = lambda s: "%+.2f" % s
sT = {key(s): np.array(f["sigma"][key(s)]["pres"]["wave"]) for s in LEVELS}
sV = {key(s): np.array(f["sigma"][key(s)]["pres"]["terminal"]) for s in LEVELS}
eq = {key(s): np.array([r["terminal"] for r in e["rows"] if r["N"] == 240 and r["level"] == s]) for s in LEVELS}
eqm = {key(s): np.array([r["terminal_model_stress"] for r in e["rows"] if r["N"] == 120 and r["level"] == s]) for s in LEVELS}
eq120 = {key(s): np.array([r["terminal"] for r in e["rows"] if r["N"] == 120 and r["level"] == s]) for s in LEVELS}
k = {fo: {key(s): k_lin(s, 0.0, fo) for s in LEVELS} for fo in ("dens", "half", "pres")}
kD = {key(s): k_lin(s, 0.05975) for s in LEVELS}
bits = lambda d: np.sqrt((d["-0.20"] ** 2 + d["+0.40"] ** 2) / 2)
S, SV, SE, SM, SE120 = bits(sT), bits(sV), bits(eq), bits(eqm), bits(eq120)
K = {fo: bits(k[fo]) for fo in k}
KD = bits(kD)
ratio = {fo: S / S[0] * K[fo][0] / K[fo] for fo in K}
ratio_model = SM / SM[0] * K["half"][0] / K["half"]
width = {fo: (S[0] / (A_VI * K[fo][0])) ** 2 for fo in K}
width0 = {fo: (sT["+0.00"][0] / (A_VI * k[fo]["+0.00"][0])) ** 2 for fo in K}

out = dict(note="Thermal noise of the drain phasor, cell without drift at 353 K, 1 um wide; rms per quadrature. R3 of the reference subagent. Meaning of the quantities: noise_fdt.py, noise_equi.py, REPORT.md",
           contacts_ohm_um=list(CONTACTS), levels=list(LEVELS), temperature_K=TEMP, theta_1um=THETA1,
           read_response="w(x) = sinc^2(x-1) + sinc^2(x+1), x = f/f0", tone_check=f["tone_check"],
           sigma_T={**{q: v.tolist() for q, v in sT.items()}, "bits": S.tolist()},
           sigma_T_what="density at the wall that belongs to the wave, y_w = V/(K + nu^ s); fluctuation-dissipation theorem; contact holds the whole pressure; passive stress",
           sigma_terminal_fdt={**{q: v.tolist() for q, v in sV.items()}, "bits": SV.tolist()},
           sigma_terminal_equipartition={**{q: v.tolist() for q, v in eq.items()}, "bits": SE.tolist()},
           sigma_terminal_model_stress_random_forces={**{q: v.tolist() for q, v in eqm.items()}, "bits": SM.tolist()},
           two_methods_ratio={q: (eq[q] / sV[q]).tolist() for q in eq},
           k_lin={fo: {**{q: v.tolist() for q, v in k[fo].items()}, "bits": K[fo].tolist()} for fo in k},
           k_lin_drift_0p05975={**{q: v.tolist() for q, v in kD.items()}, "bits": KD.tolist()},
           width_um_where_0p00384_is_thermal=dict(bits=width, unshifted=width0),
           rule_B_ratio={fo: v.tolist() for fo, v in ratio.items()},
           rule_B_ratio_model_stress_noise=ratio_model.tolist())
json.dump(out, open(os.path.join(HERE, "noise_ref.json"), "w"), indent=1)

print("thermal noise of the drain phasor, rms per quadrature, 1 um wide, 353 K, no drift")
print("  R     sigma_T: level 0   -0.20    +0.40    both bits | terminal V/K, both bits: theorem  equipartition  ratio | with the model's stress and random forces")
for i, r in enumerate(R):
    print("%5.1f        %.5f  %.5f  %.5f  %.5f  |            %.5f     %.5f      %.4f | %.5f" % (r, sT["+0.00"][i], sT["-0.20"][i], sT["+0.40"][i], S[i], SV[i], SE[i], SE[i] / SV[i], SM[i]))
print("largest distance of the two methods over all levels and contacts: %.2f %%" % (100 * max(np.abs(eq[q] / sV[q] - 1).max() for q in eq)))
print("\nk_lin per unit size A of the source noise")
print("  R      half: level 0  -0.20   +0.40  both bits | both bits: dens    pres | with the drift 0.05975, both bits (two conditions)")
for i, r in enumerate(R):
    print("%5.1f         %.4f  %.4f  %.4f  %.4f |           %.4f  %.4f | %.4f" % (r, k["half"]["+0.00"][i], k["half"]["-0.20"][i], k["half"]["+0.40"][i], K["half"][i], K["dens"][i], K["pres"][i], KD[i]))
print("\nrule B:  A_n(R)/A_n(0) = [sigma_T(R)/sigma_T(0)] [k(0)/k(R)], mean square over the two bit states")
print("  R     sigma_T(R)/sigma_T(0)   k(0)/k(R)   A_n(R)/A_n(0)  (dens, pres) | with the model-stress noise")
for i, r in enumerate(R):
    print("%5.1f        %.4f             %7.4f       %7.4f    (%.4f, %.4f) | %.4f" % (r, S[i] / S[0], K["half"][0] / K["half"][i], ratio["half"][i], ratio["dens"][i], ratio["pres"][i], ratio_model[i]))
print("\nwidth at which Part VI's size 0.00384 is the thermal noise of the cell without a contact: both bits %.3f um (dens %.3f, pres %.3f); unshifted %.3f um (dens %.3f, pres %.3f)"
      % (width["half"], width["dens"], width["pres"], width0["half"], width0["dens"], width0["pres"]))
