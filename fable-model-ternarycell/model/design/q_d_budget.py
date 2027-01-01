# -*- coding: utf-8 -*-
"""q_d_budget.py (lane design, PLAN8 Section 4, 3 (d)): one budget for a row of 16 cells, sign input, full clock: all errors together, added in squares (independent errors of every arm, line and gate), for three sets of tolerances.
Every line is a sensitivity of q_d_exact.json times an assumed error.  The assumed errors are examples, not measured values.  Hot arms: Part VII gave F 24 and 16 for two hot arms by arithmetic (its Section 11) against 34 and 24 here, so the thermal line is
scaled by 35.0/24 and 24.9/16.  Writes q_d_budget.json."""
import json
import math
import os

from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
X = json.load(open(os.path.join(HERE, "q_d_exact.json")))
CASES = {"tight": dict(level_mV=2, line=0.01, width=0.005, length=0.005, phase=2, scale=0.005), "middle": dict(level_mV=5, line=0.02, width=0.01, length=0.01, phase=3, scale=0.01), "loose": dict(level_mV=10, line=0.03, width=0.02, length=0.02, phase=5, scale=0.02)}
out = []
for ps in ("0.85", "0.40"):
    o = X[ps]
    e = o["per_error"]
    for nm, c in CASES.items():
        u = [q for q in o["unequal"] if abs(q["sd"] - c["length"]) < 1e-9][0]["cases"]
        for trim, key in (("no trim", "no trim"), ("trimmed", "trim, a shift of its own for each level set")):
            across = u[key]["row16_rms_across"]
            L = {"thermal noise, 353 K": 4 * o["noise_cell"], "held level of the inner gates, %g mV" % c["level_mV"]: c["level_mV"] * e["inner"]["row16_per_mV"], "held level of the outer gates, %g mV" % c["level_mV"]: c["level_mV"] * e["outer_both"]["row16_per_mV"],
                 "clock size on each line, %g %%" % (100 * c["line"]): 100 * c["line"] * e["clock"]["row16_rms_per_1_percent_independent_lines"], "width of the arms, %g %%" % (100 * c["width"]): 100 * c["width"] * e["width"]["row16_per_1_percent"],
                 "length of the arms, %g %%, %s" % (100 * c["length"], trim): u[key]["row16_rms_along"], "phase of the reference, %g degrees, on the part across the axis" % c["phase"]: across * math.sin(math.radians(c["phase"])),
                 "the reader's scale, %g %%" % (100 * c["scale"]): 100 * c["scale"] * o["reader_scale"]["row16_rms_per_1_percent"]}
            fixed = math.sqrt(sum(v * v for k, v in L.items() if not k.startswith("thermal")))
            r = dict(friction_ps=float(ps), tolerances=nm, trim=trim, lines_steps=L, fixed_errors=fixed)
            for th, f in (("cold", 1.0), ("hot", 35.0 / 24 if ps == "0.85" else 24.9 / 16)):
                t = math.hypot(fixed, f * L["thermal noise, 353 K"])
                r[th] = dict(total=t, F_plain=0.5 / t, F_parity=1 / t, wrong_plain=2 * float(ndtr(-0.5 / t)), wrong_parity=2 * float(ndtr(-1 / t)))
            out.append(r)
            print("%s ps, %-6s, %-8s: fixed errors %.4f steps; cold: total %.4f, F plain %.2f parity %.2f, wrong per read %.1e / %.1e; hot: F %.2f / %.2f, %.1e / %.1e" % (
                ps, nm, trim, fixed, r["cold"]["total"], r["cold"]["F_plain"], r["cold"]["F_parity"], r["cold"]["wrong_plain"], r["cold"]["wrong_parity"], r["hot"]["F_plain"], r["hot"]["F_parity"], r["hot"]["wrong_plain"], r["hot"]["wrong_parity"]))
            if nm == "middle":
                for k, v in L.items():
                    print("        %-62s %.4f" % (k, v))
json.dump(out, open(os.path.join(HERE, "q_d_budget.json"), "w"), indent=1)
