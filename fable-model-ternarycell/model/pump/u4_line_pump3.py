# -*- coding: utf-8 -*-
"""u4_line_pump3.py (lane pump, U4): what the pump gives a line pair, with the gate halves at the far end of the pair's stub (pairstub.py), at the pump sizes with which the kinetic runs reach the wanted voltage (25 % for three cells at 0.85 ps, 30 % for two at 0.40 ps).
Cells and loads from u2_load2.json ; the level is compared with the kinetic run of the same pair (u2_joined_line_*.json).  In-model, one program.
written: u4_line_pump3.json, printed: u4_line_pump3.out"""
import json
import math
import os
import time

import pairfast as pf
import u2_load as ul
import u4_points3 as up

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f)))
out = dict(what=__doc__.split("\n")[0], line=[])
for f, n, p, src, cx in (("0.85", 3, 0.25, "u2_joined_line_85.json", 0.0), ("0.85", 3, 0.25, "u2_joined_line_85_cx.json", 0.585), ("0.40", 2, 0.30, "u2_joined_line_40_p30.json", 0.35), ("0.40", 2, 0.30, "u2_joined_line_40_p30.json", 0.669), ("0.40", 2, 0.25, "u2_joined_line_40_cx.json", 0.669)):
    q = [r for r in L("u2_load2.json")["rows"] if r["friction_ps"] == f and r["cells"] == n][0]
    k = [r for r in L(src)["rows"] if r["n"] == n and abs(r["cext"] - cx) < 1e-9][0]
    cell = ul.cell_with(q["load_mS"], q["load_fF"])
    r = up.pump_of(q["V"], p, 0.1, GL=q["load_mS"], CL=q["load_fF"], CB=0.0, **cell)
    e = dict(friction_ps=f, cells=n, V=q["V"], pump=p, sheet_taken_out_fF=cx, kinetic_pair_mV=k["pair_mV"], kinetic_line_mV=k["line_mV"], kinetic_supply_mW=k["supply_mW"], kinetic_uW_per_cell=k["uW_per_cell"], kinetic_efficiency=k["efficiency"], kinetic_step=k["step"], ratio=q["ratio"], **r)
    out["line"].append(e)
    print("%s ps, %d cells, %.0f %%: pump %.2f mA, %.3f mVA, %+.4f mW ; level %.0f mV with the fixed load, %.0f mV with kinetic arms (sheet %.3f fF taken out: line %.0f mV, %.2f mW, %.2f %%)" % (f, n, 100 * p, r["pump_mA"], r["pump_mVA"], r["pump_real_mW"], r["level_mV"], k["pair_mV"], cx, k["line_mV"], k["supply_mW"], 100 * k["efficiency"]), flush=True)
json.dump(out, open(os.path.join(HERE, "u4_line_pump3.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
