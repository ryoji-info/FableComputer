# -*- coding: utf-8 -*-
"""Stiffness at the wall for the rest densities of lane C's designs, and what a fixed divisor would do to the linear noise of the read (processor, a second)"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell2b as B, cell2 as M
K1 = M.P.Kclosed(1.0, M.CS); li = {(r["name"], r["bit"]): r["odd"]["wave"] for r in json.load(open(os.path.join(HERE, "restC_lin.json")))}; ch = {d["name"]: d["expected"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json")))["designs"]}
for n, b, h in (("MC1", 0, 2.0), ("MC1", 1, 1.1), ("MC2", 0, 1.5), ("MC2", 1, 1.05)):
    K = M.P.Kclosed(h, M.CS); m = math.sqrt(h); a = abs(m * (K + B.NUS)); one = abs(K1 + B.NUS); e = abs((K + B.NUS) / (K + B.NUS / h)); v = li[n, b]; c = ch[n]["noise_read_1um_bit%d" % b]
    print("%s bit %d, h_s %.2f at the wall: K %.4f (at 1: %.4f), m K over K(1) %.4f | own linear read (part A) %.6f, exact divisor %.6f, divisor of density 1 (V over K(1) + nu s) %.6f | lane C %.6f: over these %.4f, %.4f, %.4f" % (n, b, h, K, K1, m * K / K1, v, v * e, v * a / one, c, c / v, c / (v * e), c / (v * a / one)))
