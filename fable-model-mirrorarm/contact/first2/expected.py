# -*- coding: utf-8 -*-
"""A check of the counts: how many wrong outputs would normally distributed noise give, with the spread that the test rows themselves show (rule 7) around the noise-free level of every slot?
For SUM the size |S| is compared with the threshold, for CARRY and OR the level P.  An inference, not a count.  numpy only; reads choice.json, result_first.json, rows/."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
RC = F.RC; phi = lambda x: 0.5 * math.erfc(-x / math.sqrt(2)); Dt = F.results("tune"); ch = {c["name"]: c for c in json.load(open(os.path.join(HERE, "choice.json"), encoding="utf-8"))["sets"]}
T3 = lambda v, f: " / ".join(f % x for x in v)
fm = lambda x: "%.0f" % x if x >= 9.95 else "%.1f" % x if x >= 0.095 else "%.2f" % x if x >= 0.0095 else "%.0e" % x


def expected(c, t):
    b = F.best_of(c); g = "%s_c%.3f" % (c["name"], b["clock"]); v = RC.proj(b["more"]["axes"], *RC.ports(Dt[g + "_A_nf"]["Z"], Dt[g + "_B_nf"]["Z"], b["more"]["j"])); ax = b["more"]["axes"]; out = []
    for q, (name, thr, truth) in enumerate((("SUM", ax["c_S"], RC.MNE), ("CARRY", ax["c_C"], RC.M11), ("OR", ax["c_O"], RC.MANY))):
        s = t["more"]["spread"][name]; p = 0.0
        for x, one in zip(v[q], truth):
            up = 1 - phi((thr - x) / s) + (phi((-thr - x) / s) if q == 0 else 0.0); p += (1 - up) if one else up            # up = chance to be read as one
        out.append(p * t["pairs"])
    return out


if __name__ == "__main__":
    R = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "result_first.json"), encoding="utf-8")); print("| design | contact | clock | noise | slots | counted SUM / CARRY / OR | expected from the spread | expected share of wrong SUM |\n|---|---|---|---|---|---|---|---|"); chi = n = 0
    for s in R["sets"]:
        for t in s["test"]:
            e = expected(ch[s["name"]], t); w = [t["wrong"][k] for k in F.OUT3]
            print("| %s | %s | %.3f | %g x | %d | %s | %s | %s |" % (s["design"], "%g" % s["R"] + (", law %g" % s["law"] if s["law"] else ""), s["chosen_clock"], t["noise_scale"], t["slots"], T3(w, "%d"), " / ".join(fm(x) for x in e), "%.1e" % (e[0] / t["slots"])))
            for x, y in zip(w, e):
                if y >= 5:
                    chi += (x - y) ** 2 / y; n += 1
    print("\nWhere at least 5 wrong outputs are expected (%d numbers): mean of (counted - expected)^2 / expected = %.2f (1 would be pure chance if all outputs were independent)" % (n, chi / max(n, 1)))
