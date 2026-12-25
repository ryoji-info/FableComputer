# -*- coding: utf-8 -*-
"""input files for the second set of rows with noise (loss of rows and noise 2)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
C, M = json.load(open(os.path.join(H, "nr_C_in.json"))), json.load(open(os.path.join(H, "nr_M_in.json")))
g = lambda L, n: json.loads(json.dumps([x for x in L if x["name"] == n][0]))
a = dict(g(C, "MC1"), clocks=[0.100, 0.120, 0.140], pairs=32, scales=[1, 2])
b = dict(g(C, "MC2"), clocks=[0.150, 0.165], pairs=32, scales=[2])
json.dump([a, b], open(os.path.join(H, "nr_C2_in.json"), "w"), indent=1)
a = dict(g(M, "M50"), clocks=[0.100, 0.140], pairs=32, scales=[2])
b = dict(g(M, "M220"), clocks=[0.100, 0.140], pairs=32, scales=[2])
json.dump([a, b], open(os.path.join(H, "nr_M2_in.json"), "w"), indent=1)
print("ok")
