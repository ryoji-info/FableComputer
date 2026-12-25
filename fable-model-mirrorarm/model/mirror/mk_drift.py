# -*- coding: utf-8 -*-
"""C4: puts the results on the drift law into one file, drift_law.json (lane C, second sitting)"""
import json, os, time
H = os.path.dirname(os.path.abspath(__file__))
L = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8-sig"))
E = lambda n: os.path.exists(os.path.join(H, n))
NAME = {("gal", "p"): "model (Galilean)", ("dirac", "p"): "graphene, friction on the momentum", ("dirac", "v"): "graphene, friction on the velocity"}
rows = []
for r in [x for x in L("c4_lin2.json")["rows"] if x["law"] == "gal"] + L("c4_lin3_dirac.json")["rows"]:
    q = {k: v for k, v in r.items() if k not in ("walk",)}
    q["name"] = NAME[(r["law"], r["friction"])]
    q["growth_against_drift"] = dict(columns=["drift", "growth", "frequency_THz", "largest rest speed over vF"], rows=r["walk"])
    rows.append(q)
late = L("c4_late.json") if E("c4_late.json") else None
# with 150 ohm um under graphene's law the wave followed from a small drift is not the one that starts to grow: the thresholds there come from the count of growing waves of any frequency
fill = L("c4_fill.json")
for q in rows:
    for v in late:
        if q["law"] == v["law"] and q["friction"] == v["friction"] and q["R_ohm_um"] == v["R"] and q["level"] == v["level"]:
            q["threshold"] = 0.5 * sum(v["first_growing_wave_between"])
            q["threshold_over_vF"] = q["threshold"] / 0.428960
            q["how"] = "drift at which the first growing wave of any frequency appears (count, c4_late.log); a slow wave, not the one at 1 THz"
            q["largest_rest_speed_at_threshold_over_vF"] = v["largest_rest_speed_over_vF"]
    for v in fill:
        if q["law"] == "dirac" and q["friction"] == v["friction"] and q["R_ohm_um"] == 150.0 and q["level"] == v["level"]:
            q[v["point"]] = {k: v[k] for k in ("J", "gain_dB", "answer", "largest_rest_speed_over_vF")}
cnt = L("c4_count.json")["rows"]
for c in cnt:
    c["rows"] = [v for v in c["rows"] if not (abs(v[0] - 0.05975) < 1e-9 and c["level"] == 0.4)]          # step too coarse at this point; repeated with 0.0006 in c4_count_fine.log: none
pair = []
for n in ("c4_pair_100.json", "c4_pair_200.json"):
    if E(n):
        pair += L(n)["rows"]
out = dict(
    note="G4 of the plan. One program of lane C (dlaw.py linear, dtime.py in time). No second code has repeated it.",
    made=time.strftime("%Y-%m-%d %H:%M:%S"),
    units=dict(drift="q = h u in model units, rest density 1", fermi_velocity=0.428960, bias_of_part_VI=0.05975, clock_THz=1.0),
    equations=dict(
        model="q_t + (q^2/h - P)_x + (h/m) [m K (h - h_ref)]_x = -(q - h J/h_s)/tau,   m = sqrt(h_s)",
        graphene="p_t + [ sqrt(h) v^2 G(b) - m v^2 + Es (h - h_s) - m K (swing) ]_x = -friction + (m/h) P_x,   p = sqrt(h) u G(b),  G = (1 - b^2)^(-1/4),  b = u/v,  Es = m K - m v^2/(2 h_s)",
        friction_p="(p - p_s)/tau", friction_v="m (u - u_s)/tau", both="h_t + (h u)_x = 0,   tau_ee P_t + P = nu0 h u_x",
        slow_drift="waves run at u + s and u - s in the model, at u/2 + s and u/2 - s in graphene"),
    source_end="J > 0 (fluid flows in at x = 0): h' = clock - Zs q'/(m K) and no viscous stress at x = 0; q' = 0 at x = L",
    linear=rows, growing_waves=dict(what="number of growing waves of any frequency up to 4 THz (argument principle)", rows=cnt), late_thresholds=late,
    test_uniform_channel=L("t3_dlaw.json"), test_closed_forms_against_integrals=L("t11_fermi.json"), test_time_program_small_clock=L("c4_small_100.json")["rows"],
    part_VI=dict(threshold_level_0=[0.11950, 0.11922], gain_dB_at_0p7_of_the_threshold=[10.93, 10.85], wave_for_unequal_bits_design_D=0.398),
    held_pair=dict(what="Part VI's published design D held in each bit state, three slots, the third read; reads at 38.864, 42.864, 46.864, 50.864, 54.864; clock 0.06 the same swing everywhere; levels -0.20/+0.40", rows=pair))
json.dump(out, open(os.path.join(H, "drift_law.json"), "w", encoding="utf-8"), indent=1)
print("written", len(rows), "linear rows,", len(pair), "pairs")
