# -*- coding: utf-8 -*-
"""The arms of lane C's file design_choice2.json in the form of e2_tools.ARMS"""
import os; import json

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "design_choice2.json")


def arm(name):
    d = json.load(open(FILE, encoding="utf-8"))
    a = [x for x in d["arms"] if x["name"] == name][0]
    L = a["lengths_nm"]
    lv = []
    for b in ("bit0", "bit1"):
        q = a["levels"][b]
        assert q.get("SoL", 0.0) == q.get("SoR", 0.0)
        lv.append({"Si": float(q.get("Si", 0.0)), "So": float(q.get("SoL", 0.0))})
    assert a["clock"]["form"] == "V" and a["clock"]["electrodes"] == {"TL": -1.0, "TR": 1.0}
    return dict(stack=tuple(float(v) for v in a["stack_nm"]), len=(float(L["inner_S"]), float(L["gap"]), float(L["outer_S"])), lc=float(a["contact"]["l_c_nm"]), gc=float(a["contact"]["g_c"]), lev=lv[0], lev1=lv[1])
