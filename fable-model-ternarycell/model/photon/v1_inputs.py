# -*- coding: utf-8 -*-
"""v1_inputs.py (lane photon, Part VIII): V1, the inputs of the cloud record on a photonic read against this study's own numbers.
Reads the lanes' stored files (read-only) and prints for every input the record's value, the study's, its file and key, and whether they agree.
Label of a line = the label of the lane that made the number.  No physics is made here.
written: v1_inputs.json ; usage: PY_VENV -B -X utf8 v1_inputs.py > v1_inputs.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..")
L = lambda *p: json.load(open(os.path.join(MOD, *p), encoding="utf-8"))
F = L("physics", "p3_field8.json")
K2 = {"0.85": L("physics", "cl_k2_85.json"), "0.40": L("physics", "cl_k2_40.json")}
SC = L("physics", "p3_scale8.json")
NS = L("physics", "p2_noise_summary.json")
A2 = L("arch2", "result_arch2.json")
EM = L("arch2", "error_model2.json")
P67 = L("physics", "p67_8.json")
PS = ("0.85", "0.40")
fr = lambda K, sp, ld: [q for q in F["mV_per_count"] if q["K"] == K and q["space_nm"] == sp and q["load_fF"] == ld][0]
sc0 = {t: [r for r in SC["rows"] if r["friction_ps"] == t and r["load_fF"] == 0.0][0] for t in PS}

rows = []


def add(item, record, study, src, verdict, label):
    rows.append(dict(item=item, record=record, study=study, source=src, verdict=verdict, label=label))
    print("- %s\n    record: %s\n    study : %s\n    source: %s\n    %s  [%s]" % (item, record, study, src, verdict, label))


out = dict(what="V1: inputs of the cloud record against the study", made_by="lane photon, v1_inputs.py", time=time.strftime("%Y-%m-%d %H:%M:%S"))
print(out["what"], out["time"])

# 1 millivolts per count
v_side = {t: [r for r in K2[t]["rows"] if r["comp"] == "A 4" and r["load"] == 0.0][0]["strip_mV"] / 4 for t in PS}
v_noact_side = {t: fr(16, 0, 0.0)["mV_per_count"][t] for t in PS}
v_noact_sp = {t: fr(16, 200, 0.0)["mV_per_count"][t] for t in PS}
scale = {t: sc0[t]["scale_at_count_4"] for t in PS}
v_sp = {t: v_noact_sp[t] * scale[t] for t in PS}
add("millivolts per count on a free strip, row of 16", "1.79 / 1.23 mV",
    "arms side by side, with the strip's action on the arms: %.4f / %.4f mV ; as drawn, 200 nm between the arms: %.3f / %.3f mV with that action, %.3f / %.3f mV without" % (v_side["0.85"], v_side["0.40"], v_sp["0.85"], v_sp["0.40"], v_noact_sp["0.85"], v_noact_sp["0.40"]),
    "physics\\cl_k2_85.json, cl_k2_40.json (rows 'A 4', load 0; strip_mV / 4) = p3_scale8.json (strip_mV_per_count); p3_field8.json (mV_per_count, K 16, space 200 nm, load 0) x p3_scale8.json (scale_at_count_4)",
    "agrees for arms without spaces; the drawing's spaces take 18 %", "kinetic check, one program; field calculation")
# 2 length
arm = 0.686
L0, L1 = 32 * arm, 32 * arm + 31 * 0.2
add("length of a row of 16", "21.95 um", "%.3f um without spaces, %.2f um with 200 nm between the arms" % (L0, L1), "physics\\p3_field8.py (0.686 um per arm; 200 nm: Part VII, Section 3.5), REPORT.md, P3, table of millivolts",
    "not the same: the record left the spaces out", "field calculation; external (Part VII)")
# 3 valid counts
add("valid counts of a row of 16", "17", "17 for 16 non-zero cells (n + 1 for n), two steps apart; 5 at most for a tap of 4", "PLAN8.md, 1.3; physics\\outer_components8.json (converter)", "agrees", "plan; in-model, two codes")
# 4 the arms' own noise
c1, c3 = {t: NS[t]["cell_spread_1_period"] for t in PS}, {t: NS[t]["cell_spread_3_periods"] for t in PS}
rec_arms = {"0.85": 9.5 / 114, "0.40": 14 / 112}
add("the arms' own noise, row of 16, in counts", "%.4f / %.4f (9.5 / 114 and 14 / 112), that is F 12 / 8" % (rec_arms["0.85"], rec_arms["0.40"]),
    "hot arms: %.4f / %.4f with a read of one period (F %.1f / %.1f), %.4f / %.4f with three periods (F %.1f / %.1f)" % (4 * c1["0.85"], 4 * c1["0.40"], 0.25 / c1["0.85"], 0.25 / c1["0.40"], 4 * c3["0.85"], 4 * c3["0.40"], 0.25 / c3["0.85"], 0.25 / c3["0.40"]),
    "physics\\p2_noise_summary.json (cell_spread_1_period, cell_spread_3_periods) x 4 ; F 12 / 8 stands in arch2\\REPORT.md, Table 8, last column (first sitting: Part VII's arithmetic)",
    "not the same: the record has the older number; the arms are 1.33 / 1.32 times noisier with a read of one period and 0.92 / 0.87 of the record's with three", "kinetic program with noise, one program")
# 5 reads and bits per token
v = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in A2["M3_versions"]["rows"]}
n16, n4 = v[("D16 one tap", "0.85", True)]["reads_per_token"], v[("D4", "0.85", True)]["reads_per_token"]
add("reads and bits per token", "6.4e10 bits; with 5 bits per read this is 1.28e10 reads", "rows of 16: %.5g reads, 5 bits each = %.4g bits ; the unit as it now stands (taps of 4): %.5g reads, 3 bits each = %.4g bits" % (n16, 5 * n16, n4, 3 * n4),
    "arch2\\result_arch2.json, M3_versions (reads_per_token), M3_what_taps_do (bits_per_read)", "agrees for rows of 16; the unit now has 4 times the reads and 2.4 times the bits", "design arithmetic, one program")
# 6 the strip
add("the strip's metal", "1-nm gold, 46 nm wide, 9.5 kohm over 21.95 um = 435 ohm per um", "46 x 20 nm, 54 ohm per um (5e-8 ohm m): %.2f kohm over 21.95 um, %.2f kohm over 28.15 um" % (54 * L0 / 1e3, 54 * L1 / 1e3), "physics\\REPORT.md, P3 (the strip as a line); p3_line8.py (STRIPS)",
    "not the same: this study has no strip of 1-nm gold", "arithmetic (physics)")
add("area of a row", "150 um2 per reader = 12 rows, so 12.5 um2 per row", "%.2f um2 sheet alone, %.2f um2 with 200 nm of space on all sides ; tap of 4: %.2f um2" % (16 * P67["cell_area_um2"]["sheet"], 16 * P67["cell_area_um2"]["space_on_all_sides"], 4 * P67["cell_area_um2"]["space_on_all_sides"]), "physics\\p67_8.json (cell_area_um2)",
    "the record's row is the bare sheet; with the spaces a reader covers 6.7 rows", "external (Part VII, Table 3), physics")

out["rows"] = rows
out["values"] = dict(mV_side_by_side_with_action=v_side, mV_side_by_side_without_action=v_noact_side, mV_spaced_without_action=v_noact_sp, mV_spaced_with_action=v_sp, action_open_strip=scale, length_um=[L0, L1], arms_cell_1_period=c1, arms_cell_3_periods=c3, record_arms_row16=rec_arms, reads_rows16=n16, reads_taps4=n4,
                     cell_area_um2=P67["cell_area_um2"], own_fF_K16_side_by_side=fr(16, 0, 0.0)["own_fF"], own_fF_K16_spaced=fr(16, 200, 0.0)["own_fF"], own_fF_K4_spaced=fr(4, 200, 0.0)["own_fF"], own_fF_K4_side_by_side=fr(4, 0, 0.0)["own_fF"], F_codes_K4={k: x for k, x in EM["versions"]["D4"].items() if k in ("what", "reads_per_token")} if "D4" in EM.get("versions", {}) else None)
json.dump(out, open(os.path.join(HERE, "v1_inputs.json"), "w", encoding="utf-8"), indent=1)
print("\nwritten", time.strftime("%Y-%m-%d %H:%M:%S"))
