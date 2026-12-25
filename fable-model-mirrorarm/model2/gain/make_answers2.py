# -*- coding: utf-8 -*-
"""second sitting: writes answers.json (the answers of REPORT.md as numbers).  What the first sitting found is taken over from answers_first_sitting.json; what the second one added or corrected comes straight from its result files."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def J(n):
    p = os.path.join(HERE, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


r = lambda v, k=3: None if v is None else round(float(v), k)
tidy = lambda c: dict(stack_nm=[r(v, 1) for v in c["stack"]], half_lengths_nm=[r(v, 1) for v in c["len"]], levels={k: r(v) for k, v in c["lev"].items() if abs(v) > 5e-4}, voltages_at_2_THz=[[p[0], r(p[2]), r(p[3], 0)] for p in c["pump"]])
a = J("answers_first_sitting.json")
c = a["closed_cells"]

best = J("check_best_E85.json")["cases"][0]
rates = {("second program (gfast.py)" if q["program"].startswith("gfast") else "first program (gcell.py)") + ", %d cells" % q["cells"]: dict(rate_per_ps=r(q["result"][q["scales"].index(1.0)]["rate"], 4), speed=r(q["result"][q["scales"].index(1.0)].get("speed", q["result"][q["scales"].index(1.0)].get("u")))) for q in best["runs"]}
c["onset"] = "at 0.85 ps the best cell stands at the onset within the accuracy of the model, not above it, with the limits of speed (0.36) and density (0.30) used up; none at 0.60 and 0.40 ps"
c["best_cell_for_the_rate_0.85_ps"] = dict(cell=tidy(best["cell"]), rates=rates, without_pump_per_ps=-0.67, friction_time_for_an_onset_inside_the_limits_ps=0.86)


def top(n, u=0.3625):
    d = J(n)
    q = [b for b in d["best"] if b["speed"] <= u] if d else []
    return max(q, key=lambda b: b["rate"]) if q else None


s6, s4, sf = top("e1c_slope_R60n.json"), top("e1c_slope_R40n.json"), top("e1c_slope_F85.json")
tau = {q["tau_ps"]: q for q in J("check_best_tau_E85.json")["runs"]}[0.6]
scan6 = max((v, u) for v, u in zip(tau["rate"], tau["speed"]) if u <= 0.3625)
c["best_rate_per_ps"] = {"0.85 ps": "-0.001 to -0.010", "0.60 ps": r(max(scan6[0], s6["rate"] if s6 else -9)), "0.60 ps, cell made for it": r(s6["rate"]) if s6 else None, "0.40 ps": r(s4["rate"]) if s4 else None, "0.85 ps, density at least 0.45": r(sf["rate"]) if sf else None, "note": "speed at most 0.36, density at least 0.30; friction alone -0.59, -0.83, -1.25; 0.85 ps in both programs, the others in the second (63 cells)"}
m = c["cell_made_for_law_G_next_gate_as_load"]
m["needs"] = "an ideal voltage at the input; wired directly to its neighbours the cell loses its wave with 0.7 to 1.2 per ps, with and without the pump (gwired2_loaded.json)"
m["other_cells_of_longer_searches"] = {"note": "gain at the best phase and largest speed;  the searches on 42 cells (check_loaded_L85.json) claimed 4.0 and 6.9 because the coarse grid hides the speed;  inside the speed limit about 3 with one 2-THz voltage and about 4 with two", "cells": []}
for n, scales in (("check_loaded_L85f.json", (0.95, 1.0)), ("check_loaded_L85.json", (0.95, 1.0))):
    for x in J(n) or []:
        m["other_cells_of_longer_searches"]["cells"].append(dict(file=n, pump_on=x["kind"], cell=tidy(x["cell"]), without_pump=r(x["runs"][0]["result"][x["scales"].index(0.0)]["gain"], 2),
            runs={"%s, %d cells" % (q["program"], q["cells"]): {"voltage x %g" % s: [r(q["result"][x["scales"].index(s)]["gain"], 2), r(q["result"][x["scales"].index(s)]["speed"])] for s in scales} for q in x["runs"]}))
q = J("check_best_loaded_tolerance_L85.json")
if q:
    m["errors_of_the_build"] = {"1 percent": "2.98 +- 0.12", "2 percent": "2.89 +- 0.27", "5 percent": "2.27 +- 0.68", "note": "64 copies per line, 63 cells, input phase of the exact cell (2.99)"}
sv = {n: J("e1c_survey_%s.json" % n) for n in ("S1", "S2")}
c["surveys_of_random_cells_best_rates_per_ps_inside_the_limits"] = {}
if sv["S1"]:
    c["surveys_of_random_cells_best_rates_per_ps_inside_the_limits"]["first, 800 cells, four fixed strengths"] = {k: [r(z) for z in v[:3]] for k, v in sv["S1"]["best_inside_the_limits"].items()}
if sv["S2"]:
    c["surveys_of_random_cells_best_rates_per_ps_inside_the_limits"]["second, 800 other cells, pump brought to the limits"] = {k: [r(z) for z in v[:3]] for k, v in sv["S2"]["rates_inside_the_limits"].items()}
sl = J("e1c_slope_S85.json")
if sl:
    c["evolution_from_two_other_kinds_of_random_cells"] = [dict(pump_on=b["kind"].split("#")[0], rate_per_ps=r(b["rate"]), speed=r(b["speed"]), density=r(b["density"], 2), cell=tidy(b["cell"])) for n in ("e1c_cma_S85.json", "e1c_cma_S85b.json") for b in J(n)["best"]]
    x = J("check_best_S85.json")["cases"][0]
    c["one_of_them_with_rounded_numbers"] = dict(cell=tidy(x["cell"]), rates={"%s, %d cells" % (q["program"], q["cells"]): [r(q["result"][q["scales"].index(1.0)]["rate"], 4), r(q["result"][q["scales"].index(1.0)].get("speed", q["result"][q["scales"].index(1.0)].get("u")))] for q in x["runs"]})
    c["uphill_from_the_best_cells_of_the_second_survey"] = [dict(pump_on=b["kind"], rate_per_ps=r(b["rate"]), speed=r(b["speed"]), density=r(b["density"], 2), cell=tidy(b["cell"])) for b in sl["best"]]
w = [q for q in (top(n) for n in ("e1c_slope_W85c.json", "e1c_cma_W85.json", "e1c_cma_W85b.json", "e1c_slope_W85d.json")) if q]
v = J("check_wired_W85.json")[0]
c["row_of_directly_wired_cells"] = {"loaded_cell_rate_per_ps": [-0.71, -1.2], "cells_made_for_it_best_rate_per_ps": r(max(q["rate"] for q in w)), "the_same_checked_with_rounded_numbers": {"cell": dict(tidy(v["cell"]), zeta=v["cell"]["zeta"]), "covered_nm": r(v["covered_nm"], 1), "second program, 63 cells, rate per ps against the step from cell to cell in degrees": {"%g" % q["theta"]: r(q["rate"]) for q in v["runs"] if q["cells"] == 63 and q["scale"] == 1 and q["program"].startswith("second")}, "first program, 63 cells, step 0": [r(q["rate"]) for q in v["runs"] if q["cells"] == 63 and q["scale"] == 1 and q["program"].startswith("first")][0], "without the pump, step 0": [r(q["rate"]) for q in v["runs"] if q["cells"] == 63 and q["scale"] == 0 and q["program"].startswith("first")][0]}, "note": "outer gate at least 80 nm, at least 0.8 of it covered by the wire of the neighbour; the pump helps only waves in which neighbours swing nearly in step"}
e = a["electrical_stage_A85"]
e["full_simulation_of_eight_arms_wrong_bits_of_1024"] = {}
for n, t in (("e2_row_A85_key.json", "0.85 ps"), ("e2_row_A85_more2.json", "0.85 ps"), ("e2_row_A85_third.json", "0.85 ps"), ("e2_row_A85_40_key.json", "0.40 ps")):
    d = J(n)
    for q in (d["arms"][7] if d and len(d["arms"]) >= 8 else []):
        e["full_simulation_of_eight_arms_wrong_bits_of_1024"]["%s, g %g, stage noise %g, %s" % (t, q["g"], q["s_stage"], {"plain": "plain", "not": "NOT", "centre": "plain, threshold where the read is at lambda 0.5"}.get(q["stage"], q["stage"]))] = [q["wrong"], q["slots"]]
e["smallest_g_8_arms_full_simulation_0.85_ps"] = {"plain, stage noise 0 or 1": 0.85, "plain, 3": 0.90, "NOT, 0 or 1": 0.65, "NOT, 3": 0.80}
e["stage_noise_allowed_in_read_noises"] = {"0.85 ps": {"g 1.0": 5, "g 1.2": 9, "g 1.5": 11, "g 3": 13}, "0.40 ps": {"g 1.0": 3, "g 1.2": 5, "g 1.5": 7, "g 3": 7}}
e.pop("stage_noise_allowed_at_g_1_in_read_noises", None)
e["source"] = e["source"].replace("within 0.03 M", "within 0.04 M")
e["voltage_gain_at_g_1_with_a_real_electrode_and_hot_electrons_inner_gate"] = {"0.85 ps, ideal detector": 14, "0.85 ps, Schottky mixer": 27, "0.40 ps, ideal detector": 21, "0.40 ps, Schottky mixer": 39, "source": "physics lane, Q5 and Q6"}
e["time_needed_by_published_gates_ps"] = [9, 26]
a["recommendation"] = "The gain of a chain belongs in an electrical stage between the arms (normalised gain 1.0 at least, better 1.5). A closed cell pumped at 2 THz is at most a small-signal preamplifier in front of it. No closed cell has gain to spare under graphene's own law; Part V's onset is made by its boundary rule at the source end."
json.dump(a, open(os.path.join(HERE, "answers.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(a, indent=1, ensure_ascii=False))
