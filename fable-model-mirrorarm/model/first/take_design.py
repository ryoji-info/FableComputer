# -*- coding: utf-8 -*-
"""Turns lane C's design file into the sets MC1 and MC2 of rows2.py.  Reads lane_C_design_choice_copy.json (copy of mirror\\design_choice.json, taken once at 19:41 JST on 23 December 2026); writes designs_lane_C.json.
Nothing is chosen here: lengths, contact, levels, clock electrodes, form and clocks are taken as they stand in the file."""
import hashlib, json, os
import numpy as np
import cellmodel as M

f = os.path.join(M.HERE, "lane_C_design_choice_copy.json"); d = json.load(open(f, encoding="utf-8")); assert d["status"] == "READY" and len(d["designs"]) <= 2
out = []
for x in d["designs"]:
    l, c = x["lengths_nm"], x["contact"]; gc = 169.75 * 2 * c["l_c_nm"] * 1e-3 / (150 * 0.686); assert abs(gc - c["g_c"]) < 1e-3 and x["geometry"] == "mirror" and x["name"] in ("MC1", "MC2")
    s = dict(name=x["name"], geometry="mirror", design=x["name"], contact="c%g" % c["l_c_nm"], form=x["clock"]["form"], clocks=x["clocks"], fast=x["clock"]["electrodes"], levels=[x["levels"]["bit0"], x["levels"]["bit1"]], g_c=c["g_c"], l_c_nm=c["l_c_nm"], lengths_nm=[l["inner_S"], l["gap"], l["outer_S"]],
             expected_by_lane_C={k: x[k] for k in ("expected", "expected_by_clock")})
    g = M.Geo("mirror", s["lengths_nm"]); j = M.Job(g, [dict(lv0=s["levels"][0], lv1=s["levels"][1], bits=[0, 1])], nslots=2)
    for b in (0, 1):
        hs = 1 + j.LV[0, b] @ j.WS; k = [g.N // 2 + 1, int(np.argmin(np.abs(g.x * M.LU - (l["inner_S"] + l["gap"] / 2)))), g.NN]; K = g.K0 * M.G.kfac(hs, g.g0); v = np.sqrt(hs * K)
        print("%s bit %d: %d cells of %.3f nm; rest density at x = 0, middle of the gap, end: %s; K there %s; charge at rest %.5f; largest wave speed %.3f, times dt/dx %.3f" % (s["name"], b, g.N, g.dx * M.LU, np.round(hs[k], 4), np.round(K[k], 4), hs[1:-1].sum() * g.dx, v[1:-1].max(), v[1:-1].max() * j.dt / g.dx))
    out.append(s)
json.dump(dict(what="designs of lane C for rows2.py, made by take_design.py", source="mirror\\design_choice.json", source_time=d["time"], sha256=hashlib.sha256(open(f, "rb").read()).hexdigest(), read_note=d["factor_exact_over_plan_read"], sets=out), open(os.path.join(M.HERE, "designs_lane_C.json"), "w", encoding="utf-8"), indent=1)
print("written:", [s["name"] for s in out])
