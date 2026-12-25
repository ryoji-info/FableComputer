# -*- coding: utf-8 -*-
"""starts of the search for wired cells: Si: the best closed cell under law G (e1c_R85b.json) with an input gate over 0.9 of its outer stretch;  T: round 1's best chain under law M (s93_T_085.json, frozen folder, read only)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
a = [b["cell"] for b in json.load(open(os.path.join(H, "e1c_R85b.json")))["best"] if b["island"] == "Si"][0]
b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "gain", "s93_T_085.json")))["best"][0]["cand"]
out = dict(Si=dict(stack=a["stack"], len=a["len"], lev=a["lev"], zeta=0.9, pump=a["pump"]), T=dict(stack=b["stack"], len=b["len"], lev=b["lev"], zeta=b["zeta"], pump=[[b["pump"][0][0], 2, b["pump"][0][1], b["pump"][0][2]]]))
json.dump(out, open(os.path.join(H, "cells_wired_start.json"), "w"), indent=1)
print(json.dumps(out))