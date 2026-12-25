# -*- coding: utf-8 -*-
"""What rule B leaves out with drift, from noise_drift.json (reference subagent, 23 December 2026).  Writes noise_drift_sum.json and noise_drift_tables.md.
Reference at rest for the stepped levels: noise_equi.py's row 'model's stress with random forces' (120 cells, read as V/K), turned into the density of the wave with the ratio wave/terminal of
noise_fdt.py at the same level and contact.  Growth = with drift over at rest."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from noise_fdt import k_lin

J = lambda f: json.load(open(os.path.join(HERE, f)))
dr, eq, fd = J("noise_drift.json"), J("noise_equi.json")["rows"], J("noise_fdt.json")
C = dr["contacts_ohm_um"]
rest = {}
for s in (0.0, -0.20, 0.40):
    a = fd["sigma"]["%+.2f" % s]["pres"]
    w, t = np.array(a["wave"]), np.array(a["terminal"])
    rest[s] = w if s == 0 else np.array([[r["terminal_model_stress"] for r in eq if r["N"] == 120 and r["level"] == s and r["R"] == R][0] for R in C]) * w / t
sig = lambda Jd, s: np.array(dr["sigma"]["%.5f|%+.2f" % (Jd, s)])
bits = lambda f: np.sqrt(0.5 * (f(-0.20) ** 2 + f(0.40) ** 2))
chk = {("%+.2f" % s): (sig(0.002, s) / rest[s]).tolist() for s in rest if "0.00200|%+.2f" % s in dr["sigma"]}
print("check at the drift 0.002: over the cell at rest"), [print("   level %s: %s" % (k, np.round(v, 4))) for k, v in chk.items()]
kr = {s: 0.5 * (k_lin(s, 0.0, "dens") + k_lin(s, 0.0, "pres")) for s in rest}
out, L = dict(contacts_ohm_um=C, check_small_drift=chk, rest_bits=bits(lambda s: rest[s]).tolist(), drifts={}), []
for Jd in (0.05975, 0.08365):
    if "%.5f|+0.40" % Jd not in dr["sigma"]:
        continue
    kd = {s: k_lin(s, Jd) for s in rest}
    tg = {s: sig(Jd, s) / rest[s] for s in rest}
    sg = {s: kd[s] / kr[s] for s in rest}
    TB, SB = bits(lambda s: sig(Jd, s)) / bits(lambda s: rest[s]), bits(lambda s: kd[s]) / bits(lambda s: kr[s])
    out["drifts"]["%.5f" % Jd] = dict(thermal_growth={"%+.2f" % s: tg[s].tolist() for s in tg}, source_growth={"%+.2f" % s: sg[s].tolist() for s in sg}, thermal_growth_bits=TB.tolist(), source_growth_bits=SB.tolist(),
                                      rule_B_over_thermal_bits=(SB / TB).tolist(), sigma_T_bits_1um=bits(lambda s: sig(Jd, s)).tolist())
    L += ["| R (ohm um) | thermal noise, 1 um, bits | its growth by the drift: bits (-0.20, +0.40) | growth of the source noise: bits (-0.20, +0.40) | rule B over thermal noise |", "|---|---|---|---|---|"] if Jd == 0.05975 else []
    if Jd == 0.05975:
        for i, R in enumerate(C):
            L.append("| %g | %.5f | %.3f (%.3f, %.3f) | %.3f (%.3f, %.3f) | %.3f |" % (R, bits(lambda s: sig(Jd, s))[i], TB[i], tg[-0.20][i], tg[0.40][i], SB[i], sg[-0.20][i], sg[0.40][i], SB[i] / TB[i]))
    print("drift %.5f, both bits: R | thermal growth | source growth | rule B over thermal" % Jd)
    for i, R in enumerate(C):
        print("   %5.1f | %.4f | %.4f | %.4f     level 0: %.4f %.4f" % (R, TB[i], SB[i], SB[i] / TB[i], tg[0.0][i], sg[0.0][i]))
json.dump(out, open(os.path.join(HERE, "noise_drift_sum.json"), "w"), indent=1)
open(os.path.join(HERE, "noise_drift_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
