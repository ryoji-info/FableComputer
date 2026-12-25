# -*- coding: utf-8 -*-
"""Lane C's designs without noise: my noise-free pairs of the tuning rows (17 slots, switching bits, 480 cells) against the values in lane C's file ("expected_by_clock": noise-free pair of 17 slots with
switching bits, Part VI's y at the read end 42.864, its own program).  No run.  Writes logs\\compare_C.md"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
R = D.R; S = D.stored(); C = {d["name"]: d["expected_by_clock"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json"), encoding="utf-8"))["designs"]}
P = ["| set, clock | wave for unequal bits, Part VI's y at 42.864: this code, lane C, ratio | sizes bit 0, bit 1: this code; lane C | margin SUM, CARRY: this code; lane C | largest fluid speed of the pair: this code, lane C, ratio | wrong without noise |", "|---|---|---|---|---|---|"]; w = {}; s = {}
for n in ("MC1", "MC2"):
    for e in C[n]:
        A, B = [S[D.key(r)] for r in D.rows_of(D.SETS[n], "tune", 0, e["clock"])]; nf = R.ports(A["Z_part6"], B["Z_part6"], 1); ax = R.axes(*nf); z = B["Z_part6"][1][1:]; b0, b1 = z[R.b == 0].mean(), z[R.b == 1].mean(); u, v = abs(b1 - b0), max(A["umax"], B["umax"])
        w.setdefault(n, []).append(u / e["wave_unequal"]); s.setdefault(n, []).append(v / e["umax"])
        P.append("| %s, %.3f | %.4f, %.4f, %.3f | %.4f, %.4f; %.4f, %.4f | %.4f, %.4f; %.4f, %.4f | %.4f, %.4f, %.3f | %d / %d / %d |" % (n, e["clock"], u, e["wave_unequal"], u / e["wave_unequal"], abs(b0), abs(b1), e["size0"], e["size1"], ax["m_S"], ax["m_C"], e["margin"]["SUM"], e["margin"]["CARRY"], v, e["umax"], v / e["umax"], *D.wrong_without_noise(ax, nf)))
P.append(""); P.append("This code over lane C's: wave " + "; ".join("%s %.3f to %.3f" % (n, min(x), max(x)) for n, x in w.items()) + "; speed " + "; ".join("%s %.3f to %.3f" % (n, min(x), max(x)) for n, x in s.items()) + ".")
t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "compare_C.md"), "w", encoding="utf-8").write(t + "\n")
