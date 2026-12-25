import os; import json, sys
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "result3_first.json"), encoding="utf-8"))
print({k: (v if not isinstance(v, (list, dict)) else type(v).__name__ + " " + str(len(v))) for k, v in d.items()})
need_set = ["name","arm","friction_ps","clock","law","kappa","arms","read_end","theta_deg","thresholds","margins","levels_noise_free","spread","F","F_min","speed_noise_free","density_min_noise_free","tests","works","other_read_ends","single_arm","level_bounds","occurred_levels_inside_bounds","rule_1_1"]
need_test = ["kind","noise_scale","s_stage","groups","slots_planned","slots_read","rows_lost","slots_lost","wrong_level","wrong","lowest_right","F","spread","speed_with_noise","density_min_with_noise"]
for s in d["sets"]:
    miss = [k for k in need_set if k not in s]
    print(s["name"], "| arm", s["arm"], s["friction_ps"], s["clock"], "| missing:", miss, "| extra:", sorted(set(s) - set(need_set)))
    for t in s["tests"]:
        m = [k for k in need_test if k not in t]
        print("   ", t["kind"], t["noise_scale"], "missing:", m, "extra:", sorted(set(t) - set(need_test)))
    if "clocks" in s: print("    clocks:", [sorted(c) for c in s["clocks"]][:1], [c.get("clock") for c in s["clocks"]], "nominal", s.get("nominal_clock"))
def nan(x):
    if isinstance(x, float): return x != x or x in (float("inf"), float("-inf"))
    if isinstance(x, dict): return any(nan(v) for v in x.values())
    if isinstance(x, list): return any(nan(v) for v in x)
    return False
print("NaN or infinity:", nan(d))
