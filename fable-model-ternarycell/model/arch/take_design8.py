# -*- coding: utf-8 -*-
"""take_design8.py: takes the numbers of lane design that this lane needs into design_numbers8.json, once, with the hashes of the sources (lane arch).
Source label: in-model, one program (the design program of Part VII), lane design, PLAN8.md, Section 4, points 1 and 3 (d).
Taken: the noise of a cell for each input code (fine grid, 200 cells per half), what a length error of one arm does to a zero, the clock table, the budget of a row of 16 for three tolerances.
usage: PY_VENV -B -X utf8 take_design8.py"""
import hashlib
import json
import os
import time

H = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(H, "..", "design")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest().upper()
P, Q = os.path.join(D, "predictions8.json"), os.path.join(D, "q_d_budget.json")
x, b = json.load(open(P, encoding="utf-8")), json.load(open(Q, encoding="utf-8"))
assert sha(P) == "8D415F5F694B997705AAE3193BCAC9BFE429FB273EB7B8D3F71644BD628829BA", "not the file that lane design's report names"
S = {s["name"]: s["programs"]["design_200"]["per_K"] for s in x["sets"]}
at = lambda name, K: next(r for r in S[name] if r["K"] == K)
out = dict(made_by="lane arch, take_design8.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="in-model, one program (the design program of Part VII; lane design, predictions for the two codes)",
           sources={"predictions8.json": dict(sha256=sha(P), written=x["written"]), "q_d_budget.json": dict(sha256=sha(Q))}, sigma={}, slope={}, clock_table={}, budget_row_of_16=[])
for ps, t in (("0.85", "85"), ("0.40", "40")):
    a8 = at("A8-" + t, 16)
    key = next(k for k in a8 if "with_noise" in k and "rms" in k)
    out["sigma"][ps] = dict(cold_burst_on=at("R-SG-" + t, 1)["spread"], cold_row16_sign=at("R-SG-" + t, 16)["spread"] / 4, cold_row16_onoff=at("R-OO-" + t, 16)["spread"] / 4, cold_sizes=a8[key] / 4)
    o = x["expected_in_the_codes"][ps]["one_arm_longer_along"]
    out["slope"][ps] = {lv: (sum(o[lv]["0.01"]) / 2 - sum(o[lv]["-0.01"]) / 2) / 2 for lv in "HL"}
    c = x["T0_and_tables"][ps + "_200"]["clock_sizes"]
    out["clock_table"][ps] = dict(g=c["g"], u=c["u"])
for r in b if isinstance(b, list) else b["rows"]:
    q = dict(friction_ps=r["friction_ps"], tolerances=r["tolerances"], trim=r["trim"], lines_steps=r["lines_steps"])
    fixed = {k: v for k, v in r["lines_steps"].items() if "thermal" not in k}
    q["fixed_part_steps"] = sum(v * v for v in fixed.values()) ** 0.5
    q["all_steps"] = sum(v * v for v in r["lines_steps"].values()) ** 0.5
    out["budget_row_of_16"].append(q)
out["note"] = "sigma in steps for one cell; slope in steps per +1 % of the length of one arm (mean of the +1 % and -1 % arms, mean of the expectations for the two codes); budget: root mean squares on a row of 16 in steps, sums worked out here as independent errors"
json.dump(out, open(os.path.join(H, "design_numbers8.json"), "w", encoding="utf-8"), indent=1)
print(json.dumps({k: out[k] for k in ("sigma", "slope")}, indent=0))
for q in out["budget_row_of_16"]:
    print(q["friction_ps"], q["tolerances"], q["trim"], "fixed %.4f, with thermal noise %.4f steps" % (q["fixed_part_steps"], q["all_steps"]), {k[:34]: round(v, 4) for k, v in q["lines_steps"].items()})
