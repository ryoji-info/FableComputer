# -*- coding: utf-8 -*-
"""Does result8_second.json hold every key that common\\result_schema8.md asks for, and no NaN?  Do the row files name what the plan (Section 3) and amendment A1 (item 5) ask for, and is no seed used twice?"""
import glob, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); bad = []


def no(x):
    raise ValueError("not a number in the file: " + x)


D = json.load(open(os.path.join(TOP, "result8_second.json"), encoding="utf-8"), parse_constant=no)
need = lambda d, keys, where: bad.extend("%s: %s" % (where, k) for k in keys.split() if k not in d)
need(D, "code made_by time python libraries device tests T0 sets U tables", "top")
for t in D["tests"]:
    need(t, "name passed detail", "tests")
for t in D["T0"]:
    need(t, "friction_ps clock step theta_deg a zeros mirror histories weight_change clock_sizes inner_only speed density_min", "T0"); need(t["histories"]["on_off"], "largest_along largest_across", "histories"); need(t["histories"]["sign"], "largest_along largest_across", "histories"); need(t["weight_change"]["g_plus"], "largest_along largest_across", "change"); need(t["clock_sizes"], "g u w changing_largest_difference", "sizes"); assert len(t["clock_sizes"]["g"]) == 21 and len(t["inner_only"]) == 3
    for i in t["inner_only"]:
        need(i, "outer_level step_fraction angle_deg zeros", "inner")
A8 = [s for s in D["sets"] if s["name"].startswith("A8")]
for s in A8:
    need(s, "name friction_ps clock weights input size theta_deg step arm_rows rows_lost per_K table", s["name"]); assert {k["K"] for k in s["per_K"]} >= {16, 64}
    for k in s["per_K"]:
        need(k, "K reads rms_e_noise_free rms_e_with_noise ratio_dB_noise_free ratio_dB_with_noise", s["name"])
for s in D["sets"]:
    if s in A8:
        continue
    if s["name"].startswith("B2"):
        need(s, "unit g_1 g_2 table", s["name"]); need(s["table"], "sha256 written", s["name"]); assert s["unit"] == "third of a step"; [need(k, "without_table", s["name"]) or need(k["without_table"], "largest_error_thirds wrong_noise_free", s["name"]) for k in s["per_K"]]
    need(s, "name friction_ps clock weights input size theta_deg step zeros largest_y_at_g_0 seconds_per_arm_row arm_rows rows_lost speed_noise_free density_min_noise_free per_K", s["name"])
    for k in s["per_K"]:
        need(k, "K tuning_reads spread F_plain F_parity tests noise_free works", s["name"]); k["noise_free"] is None or need(k["noise_free"], "reads wrong_plain wrong_parity largest_abs_v_minus_c", s["name"])
        for t in k["tests"]:
            need(t, "noise_scale groups reads wrong_plain wrong_parity mean_v_minus_c rms_v_minus_c largest_abs_v_minus_c lowest_right_plain lowest_right_parity speed_with_noise density_min_with_noise" + ("" if s["name"].startswith("B2") else " by_engine"), s["name"])
print("sets:", ", ".join("%s (%s)" % (s["name"], s["size"]) for s in D["sets"]), "; U:", ", ".join("%s (%s)" % (q["name"], q["size"]) for q in D["U"]["counted"])); U = D["U"]; need(U, "table cells trim counted", "U"); assert len(U["table"]) == 80 and len(U["trim"]) == 16 and len(U["cells"]) == 400, (len(U["table"]), len(U["trim"]), len(U["cells"]))
for r in U["table"]:
    need(r, "friction_ps kind level_set eps g y speed density_min lost", "U table")
for r in U["cells"]:
    need(r, "friction_ps eps_P eps_N trit g v w", "U cells")
for r in U["trim"]:
    need(r, "friction_ps eps_P zero d w_left speed density_min v_plus_cell v_minus_cell", "U trim")
seeds = []; n = 0; by = {}
for f in sorted(glob.glob(os.path.join(TOP, "rows", "*_g[0-9][0-9].json"))):
    d = json.load(open(f, encoding="utf-8"), parse_constant=no); e = d["engine"]; need(d, "code made_by finished engine read_ends runs set part group rows", os.path.basename(f)); need(e, "python executable numpy scipy torch device engine", os.path.basename(f)); assert len(d["rows"]) == 32
    k = (e["engine"], e["device"], d["runs"][0]["precision"], d["runs"][0].get("noise", "none" if not d["rows"][0]["noise_scale"] else "601 lanes (cell8.Tile); not named in the file, see ROWS8.md")); by[k] = by.get(k, 0) + 32
    for r in d["rows"]:
        n += 1; need(r, "set part group cell kind eps states trit g q seed noise_scale y umax density_min lost", os.path.basename(f)); assert len(r["y"]) == 17 and all(len(y) == 3 for y in r["y"]) and len(r["g"]) == len(r["states"]) == 17; seeds += [r["seed"]] if r["seed"] is not None else []
print("missing keys:", bad or "none"); print("arm rows in rows\\:", n, "; seeds:", len(seeds), "different:", len(set(seeds)))
for k, v in by.items():
    print("  ", v, "arm rows:", *k)
