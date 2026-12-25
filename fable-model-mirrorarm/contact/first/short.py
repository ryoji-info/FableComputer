# -*- coding: utf-8 -*-
"""The main numbers of REPORT.md in one table, straight from held_first.json, small_first.json and rest_first.json / rest_check.json (99 grid cells, read end 42.864).  numpy not needed."""
import cmath, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
H = {(r["design"], r["contact"], r["clock"], r["bit"]): r for r in rd("held_first.json")["rows"] if r["cells"] == 99 and r["variant"] == "density"}
RS = sorted({k[1] for k in H}); Z = lambda d, R, A, b: complex(math.nan, math.nan) if H[d, R, A, b]["dead"] else complex(*H[d, R, A, b]["Z"][1])
print("| contact (ohm um) | %s |" % " | ".join("%g" % R for R in RS)); line = lambda name, f: print("| %s | %s |" % (name, " | ".join(f(R) for R in RS)))
for d, A in (("N", 0.140), ("D", 0.060)):
    w = lambda R, A=A, d=d: abs(Z(d, R, A, 1) - Z(d, R, A, 0)); n = "%s, clock %.3f" % (d, A)
    line(n + ": wave for unequal bits", lambda R: "%.4f" % w(R)); line(n + ": share of it that is left", lambda R: "%.1f %%" % (100 * w(R) / w(0)))
    line(n + ": angle between the bits (degrees)", lambda R: "%.1f" % math.degrees(cmath.phase(Z(d, R, A, 1) / Z(d, R, A, 0))))
    line(n + ": size of bit 0 / of bit 1, share left", lambda R: "%.0f %% / %.0f %%" % tuple(100 * abs(Z(d, R, A, b)) / abs(Z(d, 0, A, b)) for b in (0, 1)))
S = {(r["bias"], r["level"], r["contact"]): abs(complex(*r["Z"])) for r in rd("small_first.json")["rows"] if r["cells"] == 99}
for s, n in ((0.0, "level 0"), (-0.2, "bit 0"), (0.4, "bit 1")):
    for f in (0.5, 0.7):
        line("drift gain, %s, bias %.1f of the threshold (dB)" % (n, f), lambda R: "%+.2f" % (20 * math.log10(S[f, s, R] / S[0.0, s, R])))
k = {(x["contact"], x["bit"]): x["k"] for x in rd("rest_first.json")["k"] if "k" in x}; b = {x["contact"]: x for x in rd("rest_check.json")["both_states"]}
line("noise at rest, k of bit 0 / of bit 1", lambda R: "%.3f / %.3f" % (k[R, 0], k[R, 1])); line("k(0)/k(R), both bits: measured (smoothed)", lambda R: "%.3f (%.3f)" % (b[R]["k0_over_k_measured"], b[R]["k0_over_k_smoothed"]))
