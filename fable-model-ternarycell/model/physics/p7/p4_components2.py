# -*- coding: utf-8 -*-
"""P4 (physics check of round 3, second subagent): writes outer_components3.json anew with the first subagent's program p4_components.py (imported, not changed) and adds what came after it:
  arm_A85S_with_strips: edges_nm_from_the_middle (for the drawing), cost_of_the_electrons_heat (chain H), length_factor
  strip_over_several_arms: slow_step_when_a_bit_changes_and_bias_of_the_strip (p2_slow.json), spacing for the drawing
  gate_of_three_arms: one_clock_line_for_all_arms (p4_line.json, p4_line_single.json), current and load of the whole gate
  reader_with_several_thresholds: all_errors_together (p3_budget.json), drift since the setting (p3_drift2.json)
Parts whose data do not exist yet are left out and listed under "still_to_come".
The first subagent's last form is kept as outer_components3_first_subagent.json.
usage: python p4_components2.py [> p4_components2.out]"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import p4_components as p

ex = lambda f: os.path.exists(os.path.join(HERE, f + ".json"))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
c = lambda z: complex(*z)
rd = p.rd
TODO = []


def need(*f):
    miss = [q for q in f if not ex(q)]
    TODO.extend(miss)
    return not miss


def step(run, key="S", tc=2.5):
    q = {r["lam"]: r for r in L(run)["rows"] if abs(r["tc"] - tc) < 1e-9}
    return abs(c(q[1.0][key][-1]) - c(q[0.0][key][-1])), q


def main():
    base = os.path.join(HERE, "outer_components3_base.json")                    # the first subagent's program writes here now; the final file is only written when it is complete
    old = p.P
    p.P = lambda f: base if f == "outer_components3.json" else old(f)
    p.main()
    path = os.path.join(HERE, "outer_components3.json")
    o = json.load(open(base))
    o["written_by"] += " ; additions: ../part7/model3/physics/p4_components2.py"
    o["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    arm = o["arm_A85S_with_strips"]
    # --- edges for the drawing
    e = {}
    for nm, f in (("as_modelled", 1.0), ("as_to_be_built", 0.76)):
        r = lambda v: round(v * f, 1)
        e[nm] = dict(half_length_of_the_sheet=r(385), inner_S_gate=[-r(240), r(240)], gap_right=[r(240), r(300)], outer_S_gate_right=[r(300), r(385)], clock_gate_right_half=[0.0, r(315)], slit_right=[r(315), r(325)], strip_right=[r(325), r(385)], side_contacts=[-r(80), r(80)])
    e["note"] = "x along the arm, in nm from its middle; the left half is the mirror image.  The two halves of the clock gate meet at x = 0 with a narrow gap (in the model a smooth step 10 nm wide, 10 to 90 percent).  Every edge in the model is 10 nm wide, also as to be built.  Side contacts lie at both long edges, y = -343 and +343 nm."
    e["heights_nm"] = dict(strip_and_clock_gate_lower_face=5, sheet=0, S_gates_upper_face=-5, back_gate_under_the_gap=-10, note="the model gives the S gates no thickness: the back gate is 5 nm below them and 10 nm below the sheet under the gaps.  So the S gates have to be thin (the field calculation takes 1 nm); with S gates of 5 nm the back gate would be 15 nm below the sheet under the gaps")
    arm["edges_nm_from_the_middle"] = e
    # --- heat's cost, length factor
    if need("runs_a85s_086_85_iso", "runs_a85s_082_40_iso"):
        h = {}
        for tau, cold, hot, hc, f in ((0.85, "runs_a85s_086_85_iso", "runs_a85s_076_85_p1", "runs_a85s_076_85_iso", 0.86), (0.40, "runs_a85s_082_40_iso", "runs_a85s_076_40_p1", "runs_a85s_076_40_iso", 0.82)):
            D0, _ = step(cold, tc=0.0)
            h["friction_%.2f_ps" % tau] = dict(wave_for_unequal_bits_electrons_held_at_353_K_lengths_cut_for_them=rd(D0), length_factor_of_that_arm=f, **{"hot_arm_as_to_be_built_cooling_%.1f_ps" % tc: dict(wave=rd(step(hot, tc=tc)[0]), share_lost_to_the_heat=rd(1 - step(hot, tc=tc)[0] / D0, 2)) for tc in (1.0, 2.5, 5.0)}, same_lengths_electrons_held_at_353_K=rd(step(hc, tc=0.0)[0]))
        arm["cost_of_the_electrons_heat"] = dict(what="strip read; the same comparison as round 2 made for A85: the hot arm with lengths x 0.76 against an arm whose electrons stay at 353 K, cut for them", **h)
    lf = {}
    for tau, t2, fs in ((0.85, "85", (72, 76, 80, 100)), (0.40, "40", (68, 72, 76, 100))):
        fs = [f for f in fs if ex("runs_a85s_%03d_%s_p1" % (f, t2))]
        lf["friction_%.2f_ps" % tau] = {"%.2f" % (f / 100): rd(step("runs_a85s_%03d_%s_p1" % (f, t2))[0]) for f in fs}
    arm["wave_for_unequal_bits_against_the_length_factor"] = dict(what="hot arm, 2.5 ps of cooling, measured collision law, strip read, nominal clock; 1.00 = lengths as modelled", **lf)
    # --- slower cooling, steady use
    sl = {}
    for tau, t2 in ((0.85, "85"), (0.40, "40")):
        e_ = {}
        if ex("runs_a85s_076_%s_p1_slow" % t2):
            for tc in (10.0, 20.0):
                D, q = step("runs_a85s_076_%s_p1_slow" % t2, tc=tc)
                e_["cold_start_cooling_%g_ps" % tc] = dict(wave_for_unequal_bits=rd(D), power_uW_bit_0_and_1=[rd(q[b]["P"][-1] * 1e6) for b in (0.0, 1.0)], electrons_mean_K_bit_0_and_1=[rd(q[b]["T"][-1]) for b in (0.0, 1.0)])
        if ex("p1_steady"):
            for r in L("p1_steady")["rows"]:
                if r["friction_ps"] == tau:
                    e_["steady_use_cooling_%g_ps" % r["cooling_ps"]] = dict(wave_for_unequal_bits=rd(r["step"]), power_uW_bit_0_and_1=[rd(v) for v in r["power_uW"]], electrons_mean_K_bit_0_and_1=[rd(v) for v in r["T_at_the_read"]], electrons_at_the_start_of_a_slot_K=rd(r["T_start"]))
        if e_:
            sl["friction_%.2f_ps" % tau] = e_
    if sl:
        arm["slower_cooling_and_steady_use"] = dict(what="as to be built, strip held, measured collision law; the numbers under clock_and_wave belong to a first slot that starts with electrons at 353 K", why="the cooling time of 2.5 ps comes from graphene in thicker hBN without metal close by; graphite 6 nm away made it 1.8 times and up to 4 times longer in a paper of 2026 (sources.md, 47), and this arm has metal gates 5 nm away", **sl)
    o["notes_round_3"].append("The central cooling time of 2.5 ps may be too short for an arm between metal gates 5 nm away (sources.md, 47): see arm_A85S_with_strips.slower_cooling_and_steady_use.")
    # --- slow step
    if need("p2_slow"):
        s = L("p2_slow")["rows"]
        t = {}
        for q in s:
            if q["electrons"] == "hot" and q["lengths"] == "as to be built":
                t["friction_%.2f_ps" % q["friction_ps"]] = {k: dict(slow_step_of_one_arm_mV=rd(v["slow_step_of_one_arm_mV"]), wave_step_of_one_arm_peak_mV=rd(v["wave_step_of_one_arm_peak_mV"])) for k, v in q["arms"].items() if k.startswith(("n1", "n2", "n3"))}
        o["strip_over_several_arms"]["slow_step_when_a_bit_changes"] = dict(what="the strip lies over the outer S gate, which moves by -298 mV when the bit goes from 0 to 1; the strip follows, with the same sign at both ends (the wave has opposite signs there); field calculation, hot electrons, p2_slow.out", **t)
        o["strip_over_several_arms"]["bias_of_the_strip"] = "the strip needs a fixed mean potential (that of the clock gate at rest), else the density under it changes with the bits: for example a resistor of a few kiloohm to a fixed voltage at the tap (3 kiloohm and 1 fF: 3 ps; inferred, not run)"
    o["strip_over_several_arms"]["space_between_two_arms_for_a_drawing_nm"] = dict(value=200, note="reading taken, not run: side contacts at both long edges of every arm and S gates that are wired arm by arm need room between two sheets; pitch 886 nm.  The numbers under with_200_nm_between_two_arms belong to it")
    lay = lambda n: dict(sheets_y=[[round(-n * 886 / 2 + 100 + i * 886), round(-n * 886 / 2 + 100 + i * 886 + 686)] for i in range(n)], strips_and_clock_gate_y=[round(-n * 886 / 2 + 100), round(n * 886 / 2 - 100)], tap_of_each_strip_y=0, feed_of_each_half_of_the_clock_gate_y=0)
    o["strip_over_several_arms"]["layout_across_the_arms_nm"] = dict(what="y across the arms, in nm from the middle of the gate; not scaled with 0.76; a reading taken for the drawing, not run", two_arms=lay(2), three_arms=lay(3),
        rules=["the two strips and the two halves of the clock gate run through over all arms", "every arm has its own inner S gate and its own pair of outer S gates; they are cut in the space between two sheets", "all side contacts are held at the same potential, so the contacts of two neighbouring sheets in the space between them may be one piece of metal", "tap of a strip and feed of a clock half at the middle (p2_line.out, p4_line.out)", "each strip has a bias, for example a resistor of a few kiloohm at its tap (inferred)"])
    # --- clock line
    if need("p4_line", "p4_line_single"):
        rows = [r for r in L("p4_line")["rows"] if r["arms"] in (2, 3) and r["other_arms_on_the_line"] == 0]
        sg = L("p4_line_single")["rows"]
        g = {}
        for tau, t2 in ((0.85, "85"), (0.40, "40")):
            q = {r["lam"]: r for r in L("runs_a85s_076_%s_p1" % t2)["rows"] if abs(r["tc"] - 2.5) < 1e-9}
            Y = [c(q[b]["I"]) / q[b]["V"] for b in (0.0, 1.0)]
            V = q[0.0]["V"]
            g["friction_%.2f_ps" % tau] = dict(current_per_half_peak_mA_by_the_number_of_ones=[rd(abs((3 - j) * Y[0] + j * Y[1]) * V * 1e3) for j in range(4)],
                                                 load_per_half_ohm_by_the_number_of_ones=[dict(series_resistance=rd((1 / ((3 - j) * Y[0] + j * Y[1])).real), capacitive_reactance=rd((1 / ((3 - j) * Y[0] + j * Y[1])).imag)) for j in range(4)],
                                                 source_10_ohm_per_half={"%d_arms" % r["arms"]: dict(margin_left=rd(r["margin_left"]), available_power_uW=rd(r["available_power_uW"])) for r in rows if r["friction_ps"] == tau and r["source_ohm_per_half"] == 10 and r["metal_nm"] is None},
                                                 metal_of_the_clock_gate_three_arms={"%d_nm_fed_at_the_%s" % (r["metal_nm"], r["feed"]): rd(r["margin_left"]) for r in rows if r["friction_ps"] == tau and r["source_ohm_per_half"] == 0 and r["metal_nm"] and r["arms"] == 3},
                                                 margin_left_three_arms_10_ohm_thresholds_from_single_arms=rd([r for r in sg if r["friction_ps"] == tau and r["arms"] == 3 and r["source_ohm_per_half"] == 10 and r["metal_nm"] is None][0]["margin_left_with_single_arm_thresholds"]))
        o["gate_of_three_arms"]["one_clock_line_for_all_arms"] = dict(what="the load of an arm on the clock line changes with its bit, so the arms act on each other through the line; margin left when axis and thresholds are set on the real gate, over all bit patterns; one half of the clock gate: 239 nm wide, resistivity 5e-8 ohm m (p4_line.out)", advice="source of 10 ohm per half or less, or clock gate metal of 50 nm and more fed at the middle; thresholds set with all arms on the line", **g)
    # --- errors together
    if need("p3_budget"):
        b, pr = {}, {}
        for r in L("p3_budget")["rows"]:
            if r.get("form") == "pairs":
                pr.setdefault("friction_%.2f_ps" % r["friction_ps"], {}).setdefault("%d_levels" % (r["pairs"] + 1), {})[("%.1f_fF" % r["load_fF"]).replace(".", "p")] = dict(F_settings_exact=rd(r["F_settings_exact"]), wrong_per_read=rd(r["wrong_settings_exact"], 1), F_settings_off=rd(r["F_settings_off"]), wrong_per_read_settings_off=rd(r["wrong_settings_off"], 1))
            elif r["jitter_fs"] == 0:
                b.setdefault("friction_%.2f_ps" % r["friction_ps"], {}).setdefault("%d_levels" % (r["arms"] + 1), {}).setdefault(("%.1f_fF" % r["load_fF"]).replace(".", "p"), {})[r["receiver"].replace(" ", "_")] = dict(F_settings_exact=rd(r["F_settings_exact"]), wrong_per_read=rd(r["wrong_settings_exact"], 1), F_settings_off=rd(r["F_settings_off"]), wrong_per_read_settings_off=rd(r["wrong_settings_off"], 1))
        o["reader_with_several_thresholds"]["all_errors_together"] = dict(what="arms, mixer and amplifier behind both strips (70 GHz), comparators; settings off = cooling time changed by a tenth, clock by 3 percent, one clock line of 10 ohm per half (p3_budget.out)", **b)
        o["reader_with_several_thresholds"]["all_errors_together_with_pairs_of_arms"] = dict(what="every arm has a partner on the same strip with exchanged clock halves and the opposite bit; twice the arms, clock power and S gates; published mixer and amplifier (p3_budget.out)", **pr)
    # --- what is missing
    for f in ("p2_float_85", "p2_float_40", "runs_a85_100_85_p1", "runs_a85_100_40_p1"):
        need(f)
    o["still_to_come"] = sorted(set(TODO)) or "nothing"
    o["what"] = o["what"].replace("reader_with_several_thresholds, notes_round_3.", "reader_with_several_thresholds, notes_round_3, still_to_come.")
    s = json.dumps(o, indent=1, allow_nan=False)
    open(path, "w").write(s)
    print("written outer_components3.json with the additions, %s ; still to come: %s" % (o["time"], o["still_to_come"]))


if __name__ == "__main__":
    main()
