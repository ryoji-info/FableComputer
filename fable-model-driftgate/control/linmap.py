# Linear map of the second code's round 2 (phase/code/r2_f1.py, part "map"), continued down to no drift at all.
# Orchestrating session, 20 December 2026.  Same functions, same cell, same levels; only the biases are new.
# Per state: drain answer T to the clock through the top gate, spread N per unit noise amplitude, decay rate, slowest wave.
# usage: python linmap.py <out.json> 0,0.1,0.2,0.3,0.4,0.5
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."); CODE = os.path.join(TOP, "phase", "code"); sys.path.insert(0, CODE)
out_path = sys.argv[1]; fs = [float(x) for x in sys.argv[2].split(",")]
sys.argv = ["r2_f1.py", "none"]                      # load the functions of r2_f1.py without running one of its parts
import numpy as np
import r2_f1 as F1
import p6core as P
ss = [round(x, 3) for x in np.arange(-0.30, 0.5001, 0.05)]
out = dict(fs=fs, ss=ss, states=[])
for f in fs:
    for s in ss:
        r = F1.state(f * F1.JT, s, 0.0, need_band=True); r["f"] = f; out["states"].append(r)
    P.log("f %.1f done" % f)
    P.save_json(out_path, out)


def C(r):
    return complex(*r["Ttg"])


print("\n| bias | |T| unshifted | N per A | decay rate | best pair per unit of output (s0, s1) | F per unit output | phase between them | sizes | final design's pair (-0.20, +0.40): F per unit output | its phase | its sizes |")
for f in fs:
    st = {r["s1"]: r for r in out["states"] if r["f"] == f}
    u = st[0.0]
    best = None
    for a in ss:
        for b in ss:
            if a < b and all(st[k]["sigma"] < 0 and st[k]["slowest_vF"] >= 1 for k in (a, b)):
                T0, T1 = C(st[a]), C(st[b]); N = math.hypot(st[a]["N_per_A"], st[b]["N_per_A"]) * 0.00384
                F = abs(T1 - T0) / (2 * N) / max(abs(T0), abs(T1))
                if best is None or F > best[0]:
                    best = (F, a, b, math.degrees(np.angle(T1 / T0)), abs(T0), abs(T1))
    T0, T1 = C(st[-0.2]), C(st[0.4]); N = math.hypot(st[-0.2]["N_per_A"], st[0.4]["N_per_A"]) * 0.00384
    Fd = abs(T1 - T0) / (2 * N) / max(abs(T0), abs(T1))
    print("| %.1f | %.3f | %.3f | %.4f | (%+.2f, %+.2f) | %.2f | %.1f | %.2f, %.2f | %.2f | %.1f | %.2f, %.2f |" % (
        f, abs(C(u)), u["N_per_A"], u["sigma"], best[1], best[2], best[0], best[3], best[4], best[5], Fd, math.degrees(np.angle(T1 / T0)), abs(T0), abs(T1)))
