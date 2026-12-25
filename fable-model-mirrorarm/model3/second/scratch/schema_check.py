# result3_second.json against result_schema3.md, parts 1 and 4: every key there, with the right kind of value; no NaN or Infinity
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def no(x): raise ValueError("NaN or Infinity in the file: " + x)
r = json.load(open(os.path.join(ROOT, "result3_second.json"), encoding="utf-8"), parse_constant=no); num = (int, float)
def need(o, keys, where):
    for k, t in keys.items():
        if k not in o: bad.append((where, k, "missing"))
        elif not isinstance(o[k], t): bad.append((where, k, type(o[k]).__name__))
need(r, dict(code=str, made_by=str, time=str, sets=list, analogue=dict), "file")
SET = dict(name=str, arm=str, friction_ps=num, clock=num, law=str, kappa=num, arms=list, read_end=num, theta_deg=num, thresholds=list, margins=list, levels_noise_free=list, spread=num, F=list, F_min=num, speed_noise_free=num, density_min_noise_free=num, tests=list, works=bool, other_read_ends=list, single_arm=dict, level_bounds=list, occurred_levels_inside_bounds=bool)
TEST = dict(kind=str, noise_scale=num, groups=int, slots_planned=int, slots_read=int, rows_lost=int, slots_lost=int, wrong_level=int, wrong=dict, lowest_right=num, F=list, spread=num, speed_with_noise=num, density_min_with_noise=num)
for s in r["sets"]:
    w = s["name"]; need(s, SET, w); n = len(s["arms"])
    if "rule_1_1" not in s or not (s["rule_1_1"] is None or {"theta_deg", "thresholds", "margins"} <= set(s["rule_1_1"])): bad.append((w, "rule_1_1", "form"))
    if s["read_end"] != 42.864 or len(s["thresholds"]) != n or len(s["margins"]) != n or len(s["F"]) != n: bad.append((w, "read end or number of thresholds", ""))
    if any(set(a) < {"name", "W_over_W0"} for a in s["arms"]): bad.append((w, "arms", "form"))
    for o in s["other_read_ends"]: need(o, dict(read_end=num, margins=list, spread=num, F_min=num), w + " other read end")
    for t in s["tests"]:
        need(t, TEST, w + " " + t["kind"]); 
        if "s_stage" not in t: bad.append((w, "s_stage", "missing"))
        if t["kind"].startswith("program"): need(t, dict(wrong_AND=int, wrong_OR=int, first_slots_after_a_change=dict), w + " " + t["kind"])
    if w.startswith("HS"): need(s, dict(clocks=list, nominal_clock=num), w)
    if "C0" in w: need(s, dict(part_VI_read=dict), w)
print("sets", [s["name"] for s in r["sets"]], "| tests", sum(len(s["tests"]) for s in r["sets"]), "| points that do not follow the schema:", bad or "none")
