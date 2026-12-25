# -*- coding: utf-8 -*-
"""Lane C's designs in this code beside lane C's expected numbers, and F of the test rows with three reads:  part A (Z, the plan's divisor m (K + nu^ s)), the exact divisor m K + (m/h_s) nu^ s (X), Part VI's y (Y).  Processor."""
import json, os
import numpy as np
import cell2 as M2, cellmodel as M, rows2 as R

E = {s["name"]: s["expected_by_lane_C"] for s in json.load(open(os.path.join(M.HERE, "designs_lane_C.json"), encoding="utf-8"))["sets"]}; ch = {c["name"]: c for c in json.load(open(os.path.join(R.HERE, "choice2.json"), encoding="utf-8"))["sets"]}
SC, NUH = M2.SC, M2.NUH


def factor(s, bits):
    """X/Z per slot: (K + nu^ s)/(K + nu^ s/h_s) at the ends (left and right are alike)"""
    j = M2.Job(s.geo(), [dict(lv0=s.lv[0], lv1=s.lv[1], bits=bits)], nslots=len(bits)); m, K, h = j.wall_level("right"); return ((K + NUH * SC) / (K + NUH * SC / h))[0]


def read(D, s, k):
    if k in "ZY":
        return {t: dict(v, Z=v[k]) for t, v in D.items()}
    f = {a: factor(s, R.BITS[a]) for a in "AB"}
    return {t: dict(v, Z=v["Z"] * f[v["row"]["arm"]][None]) for t, v in D.items()}


print("noise-free pair with switching bits, read end 42.864, against lane C's expected numbers (Part VI's y there)\n| design | clock | wave for unequal bits: lane C | here, Part VI's y | ratio | here, part A | here, exact divisor | sizes bit 0, bit 1: lane C | here, Part VI's y | largest speed: lane C | here |\n|---|---|---|---|---|---|---|---|---|---|---|")
for n in ("MC1", "MC2"):
    s = R.BY[n]; T = R.results("tune", n)
    for e in E[n]["expected_by_clock"]:
        g = "%s_c%.3f" % (n, e["clock"]); w = {}
        for k in "YZX":
            z = read({t: v for t, v in T.items() if t.startswith(g) and t.endswith("nf")}, s, k)[g + "_B_nf"]["Z"][1][1:]; w[k] = [z[R.RC.b == b].mean() for b in (0, 1)]
        u = max(T[g + "_%s_nf" % a]["u"] for a in "AB"); d = {k: abs(v[1] - v[0]) for k, v in w.items()}
        print("| %s | %.3f | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f, %.4f | %.4f, %.4f | %.4f | %.4f |" % (n, e["clock"], e["wave_unequal"], d["Y"], d["Y"] / e["wave_unequal"], d["Z"], d["X"], e["size0"], e["size1"], abs(w["Y"][0]), abs(w["Y"][1]), e["umax"], u))
print("\nfactor of the exact divisor over the plan's at the ends (size, angle in degrees): " + "; ".join("%s bit %d: %.4f, %.2f" % (n, b, abs(factor(R.BY[n], [b])[0]), np.degrees(np.angle(factor(R.BY[n], [b])[0]))) for n in ("MC1", "MC2") for b in (0, 1)))
print("\nchosen clock: the whole procedure (axes, thresholds, read end from the tuning rows, 64 pairs at each scale) with each read\n| design | clock | read | read end | wave for unequal bits | smaller F, tuning | scale | F of the test rows | wrong |\n|---|---|---|---|---|---|---|---|---|")
for n in ("MC1", "MC2"):
    s = R.BY[n]; c = ch[n]; clk = c["chosen_clock"]; T, N = R.results("tune", n), R.results("test", n)
    for k, lab in (("Z", "part A"), ("X", "exact divisor"), ("Y", "Part VI's y")):
        t = read(T, s, k); b = R.one_clock(s, clk, t)
        for sc in ((1.0, 2.0) if N else ()):
            x = R.count(dict(c, clocks=[b]), read(N, s, k), "n", sc, 64, b=b, nf=t); print("| %s | %.3f | %s | %.3f | %.4f | %.2f | %g | %s | %s |" % (n, clk, lab, b["read_end"], b["wave_unequal"], min(b["F"]["SUM"], b["F"]["CARRY"]), sc, R.t3(x["F"]), R.t3(x["wrong"], "%d")))
