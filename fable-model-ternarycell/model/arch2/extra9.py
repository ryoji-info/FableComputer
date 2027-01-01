# -*- coding: utf-8 -*-
"""extra9.py (lane arch, second sitting): the single numbers that the check's findings (M1) and the table for the paper (M8) ask for.  Reads machine9.json, error_model2.json, chips9.json.
Label: design arithmetic (one program), on the labels of its inputs.
usage: PY_VENV -B -X utf8 extra9.py out\\extra9.json"""
import json
import math
import os
import sys
import time
import reader9 as R

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda p: json.load(open(os.path.join(HERE, p), encoding="utf-8"))
M, E, C, M8 = J(r"out\machine9.json"), J("error_model2.json"), J(r"out\chips9.json"), json.load(open(os.path.join(HERE, "..", "arch", "out", "machine8.json"), encoding="utf-8"))
CEL = 25598361600
PS = R.PS
TK, LN = "less than one wrong read per token", "Part III's line"
ROW = {(r["version"], r["friction_ps"], r["trimmed"]): r["targets"] for r in M["M3_versions"]["rows"]}
D4 = lambda t, tr, tg=TK: ROW[("D4", t, tr)][tg]
CLK = {t: 2 * R.P_ARM[t] * R.WIN for t in PS}
MEM = M["memory_J_per_token"]["value"]["32k"]
HOST = M["host_arithmetic_J_per_token"]["value"]["32k"]["all"]
FA = M["inputs"]["full_adders_per_block_of_32"]["value"]
EFA = M["inputs"]["one_full_adder"]["value"]
P_CARD = M["inputs"]["graphics_card_power"]["value"]
O = dict(made_by="lane arch, second sitting, extra9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program)")

# ---- ideal reader (no energy, no noise, one slot per read), source at 0.2 %, per form
duty = {"D4": {t: 1.0 for t in PS}, "A2": {"0.85": (0.348 ** 2 + 1) / 2, "0.40": (0.290 ** 2 + 1) / 2}, "A8": {t: M8["clock_duty"]["value"][t]["AN8"] for t in PS}}
slots = {"D4": 8, "A2": 4, "A8": 1}
O["ideal_reader"] = {}
for v in slots:
    for form in ("held", "in_between", "swapped"):
        O["ideal_reader"]["%s, %s" % (v, form)] = {t: dict(clock_from_the_supply_J=CEL * slots[v] * CLK[t] * duty[v][t] / R.ETA, memory_J=MEM[form], host_J=HOST, sum_J=CEL * slots[v] * CLK[t] * duty[v][t] / R.ETA + MEM[form] + HOST + FA.get(v, 40) * CEL / 32 * EFA) for t in PS}
# ---- the unit with published parts, all in, per form, with and without a trim, and what a card's power allows
O["published_parts"] = {}
for r in M["M3_energy_by_part"]["rows"]:
    for t, f in r["friction"].items():
        O["published_parts"]["%s, %s, %s, %s, %s ps" % (r["version"], r["weights"], "trimmed" if r["trimmed"] else "no trim", r["target"], t)] = dict(slots=f["slots"], J_per_token=f["sum_supply"], J_per_token_devices=f["sum_devices"], tokens_per_s_at_253_W=P_CARD / f["sum_supply"], share_of_the_oscillators=f["from_the_supply"]["oscillators of the mixers"] / f["sum_supply"], times_the_card_1_95=f["sum_supply"] / 1.95,
                                                                                                                                   times_the_card_1_55=f["sum_supply"] / (1.95 * 129.9 / 163), times_the_card_0_81=f["sum_supply"] / (1.95 * 129.9 / 312))
# ---- M1 numbers
q = {}
q["A4"] = dict(M["M6"]["one_prompt"], units_with_taps_of_4={("%s ps, %s" % (t, "trimmed" if tr else "no trim")): math.ceil(M["M6"]["one_prompt"]["tok_s"] / (256 / 8 / (D4(t, tr)["slots"] * R.SLOT) / CEL)) for t in PS for tr in (True, False)})
q["A5"] = {t: dict(slots_at_the_line=ROW[("D1", t, True)][LN]["slots"], slots_for_less_than_one=ROW[("D1", t, True)][TK]["slots"], exact_slots_at_the_line=ROW[("D1", t, True)][LN]["slots_exact"], exact_slots_for_less_than_one=ROW[("D1", t, True)][TK]["slots_exact"], full_adders=FA["D1"], J_per_token_supply=ROW[("D1", t, True)][TK]["J_per_token_supply"]) for t in PS}
f8 = [4 / 1.83, 4 / 1.53]
q["A8"] = dict(products_per_kept_token=f8, J_per_kept_token={("%s ps, %s" % (t, "trimmed" if tr else "no trim")): [D4(t, tr)["J_per_token_supply"] * x for x in f8] for t in PS for tr in (True, False)}, card_with_the_head_J=1.95 * 129.9 / 312)
q["A11"] = {("%s ps, %s" % (t, "trimmed" if tr else "no trim")): next(dict(units=x["units"], cells_mm2=x["cells_mm2"], chip_mm2_for_the_device_heat=x["chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2"], chip_mm2_with_the_sources=x["chip_mm2_with_the_sources_on_it"], device_W=x["device_W_at_that_rate"], supply_kW=x["supply_kW_at_that_rate"]) for x in M["M3_three_forms"]["rows"] if x["form"] == "swapped" and x["version"] == "D4" and x["friction_ps"] == t and x["trimmed"] == tr and x["input"] == "back to back") for t in PS for tr in (True, False)}
q["A12"] = dict(slots={t: [D4(t, True)["slots"], D4(t, False)["slots"]] for t in PS}, J_per_token_supply={t: [D4(t, True)["J_per_token_supply"], D4(t, False)["J_per_token_supply"]] for t in PS}, rows_of_16_on_one_count_without_a_trim=[ROW[("D16 base band", t, False)][TK]["slots"] for t in PS], settings_GB_saved=2 * CEL * 5 / 8 / 1e9 / 2)
z = M["M3_what_taps_do"]
q["A13"] = dict(times_the_model_on_a_wafer=C["capacity"]["times_the_model"], adder_tree_mJ=z["adders_saved_J_per_token"]["all_adders"] * 1e3, adders_saved_mJ=dict(rows_of_16=z["adders_saved_J_per_token"]["rows_of_16"] * 1e3, taps_of_4=z["adders_saved_J_per_token"]["taps_of_4"] * 1e3), arms_clock_at_the_gates_mJ={t: z["arms_clock_at_the_gates_one_slot_per_read_J_per_token"][t] * 1e3 for t in PS},
                arms_clock_at_the_gates_slots_really_needed_mJ={t: [D4(t, tr)["J_per_token_by_part"]["arms"] * 1e3 for tr in (True, False)] for t in PS}, arms_clock_from_the_supply_over_adders_saved_by_taps={t: M["M4_perfect_reader"]["value"][t]["from_the_supply_J"] / z["adders_saved_J_per_token"]["taps_of_4"] for t in PS})
s8 = math.sqrt((2 / 3) / 12) / 127.5
g = {"0.85": 0.61, "0.40": 0.70}
q["A14"] = {t: dict(reads_of_one_period=(R.CELL[t] / s8) ** 2, periods_in_one_burst=1 + ((R.CELL[t] / s8) ** 2 - 1) / g[t], slots_in_one_burst=(1 + ((R.CELL[t] / s8) ** 2 - 1) / g[t]) / 14.49, fixed_errors_alone_dB=M["M3_A8"]["value"]["%s ps, fixed errors alone" % t], slots_with_the_published_reader=M["M3_A8"]["value"]["%s ps, 42.5 dB" % t]["slots_per_read"]) for t in PS}
q["A15"] = dict(reads_over_the_lanes_of_part_III={t: [D4(t, True)["J_per_token_supply"] / 2.0e-3, D4(t, False)["J_per_token_supply"] / 0.9e-3] for t in PS}, reads_at_the_devices_over_the_lanes={t: [D4(t, True)["J_per_token_devices"] / 2.0e-3, D4(t, False)["J_per_token_devices"] / 0.9e-3] for t in PS}, bits_read_out_per_product=64 * 3 * 8 / 256, part_III=0.406, first_sitting=2.5)
q["A3"] = dict(A2_rows_of_16_drawn_dB={r["friction_ps"] + ", %d period(s)" % r["periods"]: r["dB"] for r in J(r"out\t_a2_drawn.json")["rows"] if r["K"] == 16 and r["activations"].startswith("like")}, A2_taps_of_4_drawn={r["friction_ps"] + ", %d period(s)" % r["periods"]: "%d wrong of %d" % (r["wrong"], r["reads"]) for r in J(r"out\t_a2_drawn.json")["rows"] if r["K"] == 4 and r["activations"].startswith("like")},
               wrong_reads_per_token_rows_of_16_one_period={t: M["M4_laws"]["value"][t]["arms_noise"]["row of 16"]["wrong_reads_per_token_one_period"] for t in PS})
q["B1"] = dict(arms=2 * CEL, dead_arms_at_a_share_of_1e_5=2 * CEL * 1e-5)
O["M1_numbers"] = q
# ---- KV cache in the gates, trimmed and not
O["KV_in_the_gates_times_dearer_than_the_traffic_saved"] = {("%s ps, %s" % (t, "trimmed" if tr else "no trim")): D4(t, tr)["J_per_token_supply"] / (8 * CEL) * 6442450944 * 48 / (65536 * 32768 * 32e-12) for t in PS for tr in (True, False)}
O["KV_in_the_gates_J_per_token_32k"] = {("%s ps, %s" % (t, "trimmed" if tr else "no trim")): D4(t, tr)["J_per_token_supply"] / (8 * CEL) * 6442450944 * 48 for t in PS for tr in (True, False)}
# ---- two bits per slot against one bit per slot
O["A2_over_D4_supply"] = {t: ROW[("A2", t, True)][TK]["J_per_token_supply"] / D4(t, True)["J_per_token_supply"] for t in PS}
O["swapped_stream_Tbit_s"] = {("%s ps, %s" % (t, "trimmed" if tr else "no trim")): 256 * 1.6 / (8 * D4(t, tr)["slots"] * R.SLOT) / 1e12 for t in PS for tr in (True, False)}
O["share_of_time_a_held_tap_works"] = {t: 8 * D4(t, True)["slots"] * R.SLOT * 1218.85 for t in PS}
O["load_range_slots"] = M["M3_load_of_a_tap"]["value"]
json.dump(O, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print(json.dumps({k: v for k, v in O.items() if k not in ("published_parts",)}, indent=1)[:9000])
for k, v in O["published_parts"].items():
    if k.startswith(("D4", "A2")) and ("less than" in k or "held" in k):
        print("%-90s %3d slots %.2f J (devices %.3f) ; %.0f tokens/s at 253 W ; %.1f x 1.95 J, %.1f x 1.55, %.1f x 0.81 ; oscillators %.0f %%" % (k, v["slots"], v["J_per_token"], v["J_per_token_devices"], v["tokens_per_s_at_253_W"], v["times_the_card_1_95"], v["times_the_card_1_55"], v["times_the_card_0_81"], 100 * v["share_of_the_oscillators"]))
