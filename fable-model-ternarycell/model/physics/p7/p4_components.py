# -*- coding: utf-8 -*-
"""P4 (physics check of round 3): writes outer_components3.json in the layout of round 2's outer_components.json, with the new cases added:
  the arm with strips A85S (clock, wave, strip, heat; as modelled and as to be built), a strip over several arms, a gate of three arms on one read, the stage that writes back into the S gates (accumulator of the plan's 2.3), energies.
Everything of round 2's file is kept as it is (the arm A85); what is new stands under new keys.
Sources of the new numbers: runs_*.json (kinetic runs with the electrons' own heat, r1.py), p2_field.json (field calculation of the strip), round2_outer_components.json, ..\\design\\improvement.json, ..\\..\\model2\\gain\\REPORT.md.
usage: python p4_components.py        prints a short table; the json is the result"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85

E = ka.E
C0 = 3.32 * ka.EPS0 / 5e-9
W = 0.686e-6
SB = 0.76
UNIT = 1 / 4.0448                                                            # ps per unit of the plan's time (checked below against the slot)
rd = lambda v, k=3: float(("%%.%dg" % k) % v)
P = lambda f: os.path.join(HERE, f)
load = lambda f: json.load(open(P(f)))
END = E * 1e16 / (2 * C0)                                                    # V per unit of density, both gates held
EF1 = ka.HBAR * 1e6 * math.sqrt(math.pi * 1e16) / E
mu = lambda n, T=353.0: ka.mu_of(n, T) * EF1 * math.sqrt(n)
c = lambda z: complex(*z)
deg = lambda z: math.degrees(np.angle(z))
KEY = {0.0: "no_load", 0.2: "load_0p2_fF", 0.5: "load_0p5_fF", 1.0: "load_1p0_fF"}
ln = A85["len"]

field = load("p2_field.json")
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in field}
r2 = load("round2_outer_components.json")
imp = json.load(open(os.path.join(HERE, "..", "design", "improvement.json")))


def case(run, sl, strips):
    """rows of one run (two bits, several cooling times) in the layout of round 2.  sl: length of the strip in the field calculation"""
    out = dict(run=os.path.basename(run["file"]), clock=run["rows"][0]["A"], peak_voltage_on_each_half_mV=rd(run["rows"][0]["V"] * 1e3, 4), peak_voltage_between_the_halves_mV=rd(2 * run["rows"][0]["V"] * 1e3, 4))
    area = 2 * sum(ln) * run["s"] * 1e-9 * W
    for tc in sorted({r["tc"] for r in run["rows"]}):
        q = {int(r["lam"]): r for r in run["rows"] if r["tc"] == tc and r["lam"] in (0.0, 1.0)}
        row = {}
        for b in (0, 1):
            r = q[b]
            V, I = r["V"], c(r["I"])
            Y = I / V
            Z = 1 / Y
            p = r["P"][-1]
            assert abs(V * V * Y.real - p) < 0.03 * p, (run["file"], tc, b, V * V * Y.real, p)
            z = c(r["S"][-1]) if strips else c(r["Y"][-1])
            nd = 1 + A85["so"][b]
            dmu = (mu(nd * 1.001) - mu(nd * 0.999)) / (0.002 * nd)
            d = dict(power_uW=rd(p * 1e6), clock_energy_per_slot_fJ=rd(p * 11.6e-12 * 1e15), current_per_half_peak_mA=rd(abs(I) * 1e3), load_per_half_ohm=dict(series_resistance=rd(Z.real), capacitive_reactance=rd(Z.imag)),
                     size_of_the_wave_at_an_end=rd(abs(c(r["Y"][-1]))), phase_deg=rd(deg(c(r["Y"][-1])), 4))
            if strips:
                d.update(mean_over_the_strip=rd(abs(z)), phase_of_the_mean_over_the_strip_deg=rd(deg(z), 4),
                         strip_held_at_a_fixed_potential=dict(charge_peak_aC=rd(abs(z) * F[(sl, 1, 0.0, 0.0)]["held_charge_aC_per_unit_of_one_arm"]), current_peak_mA=rd(abs(z) * F[(sl, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"])),
                         strip_not_held_peak_mV={KEY[k]: rd(abs(z) * F[(sl, 1, 0.0, k)]["mV_per_unit_of_the_sum"]) for k in KEY})
            else:
                d.update(swing_at_an_end_mV=dict(electric_potential_peak_gates_held=rd(abs(z) * END * 1e3), electrochemical_peak_gates_held=rd(abs(z) * (END + dmu) * 1e3)))
            d.update(electrons_K=dict(mean=rd(r["T"][-1]), hottest_place=rd(max(r["Tmax"]))), heat_kW_per_cm2=rd(p / area * 1e-7), lowest_and_highest_density=[rd(r["nmin"]), rd(r["nmax"])], largest_speed_over_v_F=rd(r["u"], 2))
            row["bit_%d" % b] = d
        z0, z1 = [c(q[b]["S" if strips else "Y"][-1]) for b in (0, 1)]
        D = abs(z1 - z0)
        row["wave_for_unequal_bits"] = rd(D)
        row["direction_of_the_step_between_the_bits_deg"] = rd(deg(z1 - z0), 4)
        row["half_sum_of_the_bits_across_that_direction"] = rd(abs(((z0 + z1) / 2 * np.exp(-1j * np.angle(z1 - z0))).imag))
        if strips:
            row["difference_of_the_two_bits_at_one_strip"] = dict(held_strip_current_peak_mA=rd(D * F[(sl, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"]), held_strip_charge_peak_aC=rd(D * F[(sl, 1, 0.0, 0.0)]["held_charge_aC_per_unit_of_one_arm"]),
                                                                  strip_not_held_peak_mV={KEY[k]: rd(D * F[(sl, 1, 0.0, k)]["mV_per_unit_of_the_sum"]) for k in KEY})
        row["power_uW_of_two_arms_for_input_bits_00_01_11"] = [rd((q[a]["P"][-1] + q[b]["P"][-1]) * 1e6) for a, b in ((0, 0), (0, 1), (1, 1))]
        zl = [1 / (c(q[b]["I"]) / q[b]["V"]) for b in (0, 1)]
        V = q[0]["V"]
        row["drive_from_a_line"] = {}
        for z0_ in (10.0, 25.0, 50.0):
            h = [v / (v + z0_) for v in zl]
            vs = V / (abs(h[0]) * abs(h[1])) ** 0.5
            row["drive_from_a_line"]["%.0f_ohm_per_half" % z0_] = dict(gate_voltage_bit1_over_bit0=rd(abs(h[1]) / abs(h[0])), phase_bit1_minus_bit0_deg=rd(deg(h[1] / h[0])), available_power_per_arm_uW=rd(2 * vs ** 2 / (8 * z0_) * 1e6))
        out["cooling_%.1f_ps" % tc] = row
    return out


def get(name):
    if not os.path.exists(P(name + ".json")):
        return None
    r = load(name + ".json")
    r["file"] = name
    return r


LAW = {1.0: "collision_rate_in_proportion_to_the_electron_temperature", 0.0: "collision_time_held_at_0.083_ps"}


def several(run, n, sl, tc=2.5, strips=True, gaps=(0.0, 200.0)):
    """n equal arms on one strip: levels, steps, currents; from the two bits of one run"""
    q = {int(r["lam"]): r for r in run["rows"] if r["tc"] == tc and r["lam"] in (0.0, 1.0)}
    z = [c(q[b]["S"][-1]) for b in (0, 1)]
    D = abs(z[1] - z[0])
    pw = [q[b]["P"][-1] * 1e6 for b in (0, 1)]
    held = F[(sl, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"]
    lv = [abs((n - j) * z[0] + j * z[1]) for j in range(n + 1)]
    com = abs(((z[0] + z[1]) / 2 * np.exp(-1j * np.angle(z[1] - z[0]))).imag) * n
    th = np.angle(z[1] - z[0])
    al = [((n - j) * z[0] + j * z[1]) * np.exp(-1j * th) for j in range(n + 1)]
    out = dict(number_of_arms=n, clock_power_uW_by_the_number_of_ones=[rd((n - j) * pw[0] + j * pw[1]) for j in range(n + 1)], clock_power_uW_random_bits=rd(n * (pw[0] + pw[1]) / 2), step_between_two_levels_in_units_of_density=rd(D), margin_half_of_the_step=rd(D / 2),
               size_of_the_sum_by_level_in_units_of_density=[rd(v) for v in lv], part_common_to_all_levels_across_the_read_axis=rd(com),
               read=dict(phase_of_the_read_axis_deg=rd(math.degrees(th), 4), levels_along_the_axis_in_units_of_density=[rd(v.real) for v in al], levels_across_the_axis_in_units_of_density=[rd(v.imag) for v in al], thresholds_along_the_axis_in_units_of_density=[rd((al[j].real + al[j - 1].real) / 2) for j in range(1, n + 1)],
                         note="wave of the electrons' density at the right end against the clock voltage on the right half of the clock gate; a positive phase means that the wave comes later than that voltage; the charge on the strip has the opposite sign"),
               strip_held=dict(step_between_two_levels_peak_mA=rd(D * held), size_of_the_sum_by_level_peak_mA=[rd(v * held) for v in lv]), strip_not_held_step_between_two_levels_peak_mV={}, strip_not_held_largest_size_peak_mV={})
    for g in gaps:
        if n == 1 and g:
            continue
        t = "arms_side_by_side_without_space" if not g else "with_%.0f_nm_between_two_arms" % g
        out["strip_not_held_step_between_two_levels_peak_mV"][t] = {KEY[k]: rd(D * F[(sl, n, g, k)]["mV_per_unit_of_the_sum"]) for k in KEY}
        out["strip_not_held_largest_size_peak_mV"][t] = {KEY[k]: rd(max(lv) * F[(sl, n, g, k)]["mV_per_unit_of_the_sum"]) for k in KEY}
        out.setdefault("strip_capacitance_as_a_source_fF", {})[t] = rd(F[(sl, n, g, 0.0)]["source_fF"])
        out.setdefault("strip_reactance_as_a_source_ohm_at_1_THz", {})[t] = rd(F[(sl, n, g, 0.0)]["source_ohm_1THz"])
        out.setdefault("share_of_the_clock_voltage_on_a_strip_that_is_not_held", {})[t] = {KEY[k]: rd(abs(F[(sl, n, g, k)]["clock_share"])) for k in KEY}
    return out


def main():
    out = json.loads(json.dumps(r2))
    out["what"] = "Numbers of the outer components, round 3.  First part (all keys that round 2's file has): the arm A85, unchanged from round 2.  New keys: arm_A85S_with_strips (the arm that is drawn), strip_over_several_arms, gate_of_three_arms, stage_that_writes_back, energy_per_operation, strip_not_held_with_its_action_on_the_arms, reader_with_several_thresholds, notes_round_3."
    out["written_by"] = "../part7/model3/physics/p4_components.py; the part of round 2 by ../part7/model2/physics/q5_components.py"
    out["time"] = time.strftime("%Y-%m-%d %H:%M:%S")
    st = dict(strip_each=60, slit_between_strip_and_clock_gate=10, clock_gate_half_each=sum(ln) - 70, clock_gate_ends_before_the_end_of_the_arm=70)
    base = dict(inner_S_gate=2 * ln[0], gap_between_S_gates=ln[1], outer_S_gate_each=ln[2], sheet=2 * sum(ln), side_contact_along_the_arm=A85["lc"])
    m = dict(base, **st)
    arm = dict(what="A85 with a strip in place of the last piece of the clock gate at each end (plan 3, 1.4, and amendments A3 and A8); strip at the same height as the clock gate, 5 nm above the sheet, held at a fixed potential in the model",
               nominal_clock={"0.85_ps": 0.260, "0.40_ps": 0.375},
               sizes_nm=dict(as_modelled={k: float(v) for k, v in m.items()}, as_to_be_built=dict({k: round(v * SB) for k, v in m.items()}, factor=SB), width_of_the_sheet=686,
                             note="reading taken: every length along the arm is multiplied by 0.76, the strip and the slit too (in the kinetic run 45.6 and 7.6 nm, in the field calculation 46 and 8 nm); edge of the clock gate in the model: a smooth step 10 nm wide at the inner side of the slit"),
               stack_from_top_to_bottom=["one level of metal: strip, slit, left half of the clock gate, narrow gap over the middle, right half of the clock gate, slit, strip", "hBN 5 nm", "graphene sheet with side contacts at its two long edges", "hBN 5 nm", "three S gates (inner, two outer) side by side", "hBN 5 nm", "back gate over the whole arm, held at a fixed voltage"],
               S_gates="as for A85: same sizes, voltages, charges and currents (keys S_gates and side_contacts)", clock_and_wave=dict(frequency_THz=1.0, clock_of_size_1_mV=401.6, on_for_ps=11.6, slot_ps=14.49, read_ends_ps_after_slot_start=10.6))
    for tau, t2 in ((0.85, "85"), (0.40, "40")):
        e = {}
        for tag, s, sl in (("as_to_be_built", SB, 46), ("as_modelled", 1.0, 60)):
            for pw, sfx in ((1.0, "p1"), (0.0, "p0")):
                r = get("runs_a85s_%03d_%s_%s" % (round(100 * s), t2, sfx))
                if r:
                    e.setdefault(tag, {})[LAW[pw]] = case(r, sl, True)
        r = get("runs_a85s_076_%s_p1_strip60" % t2)
        if r:
            e["variant_as_to_be_built_with_a_strip_of_60_nm_and_a_slit_of_10_nm"] = {LAW[1.0]: case(r, 60, True)}
        r = get("runs_a85_076_%s_p1" % t2)
        if r:
            e["for_comparison_A85_as_to_be_built_same_program"] = {LAW[1.0]: case(r, 46, False)}
        r = get("runs_a85_100_%s_p1" % t2)
        if r:
            e["for_comparison_A85_as_modelled_same_program"] = {LAW[1.0]: case(r, 60, False)}
        arm["clock_and_wave"]["friction_%.2f_ps" % tau] = e
    arm["strip"] = {("as_modelled" if sl == 60 else "as_to_be_built"): dict(length_nm=sl, slit_nm=10 if sl == 60 else 8, distance_to_the_sheet_nm=5,
                    strip_held=dict(charge_aC_per_unit_of_density=rd(F[(sl, 1, 0.0, 0.0)]["held_charge_aC_per_unit_of_one_arm"]), current_peak_mA_per_unit_of_density_at_1_THz=rd(F[(sl, 1, 0.0, 0.0)]["held_current_mA_per_unit_of_one_arm"]), current_from_the_clock_gate_mA_per_V=rd(F[(sl, 1, 0.0, 0.0)]["held_clock_current_mA_per_V"])),
                    strip_not_held=dict(mV_per_unit_of_density={KEY[k]: rd(F[(sl, 1, 0.0, k)]["mV_per_unit_of_the_sum"]) for k in KEY}, source_capacitance_fF=rd(F[(sl, 1, 0.0, 0.0)]["source_fF"]), source_reactance_at_1_THz_ohm=rd(F[(sl, 1, 0.0, 0.0)]["source_ohm_1THz"]),
                                        share_of_the_clock_voltage={KEY[k]: rd(abs(F[(sl, 1, 0.0, k)]["clock_share"])) for k in KEY})) for sl in (46, 60)}
    arm["strip"]["metal"] = "a line 46 nm wide and 20 nm thick has about 54 ohm per um (resistivity 5e-8 ohm m); a strip across several arms should have its tap at the middle (p2_line.out)"
    out["arm_A85S_with_strips"] = arm
    # --- several arms on one strip
    sev, g3, acc = {}, {}, {}
    S2 = r2["S_gates"]
    sgi, sgo = S2["inner"]["as_to_be_built"], S2["outer_each"]["as_to_be_built"]
    bit_fJ = sgi["energy_per_edge_fJ"] + 2 * sgo["energy_per_edge_fJ"]
    for tau, t2 in ((0.85, "85"), (0.40, "40")):
        r = get("runs_a85s_076_%s_p1" % t2)
        if not r:
            continue
        nm = "friction_%.2f_ps" % tau
        sev[nm] = {"%d_arms" % n: several(r, n, 46) for n in (1, 2, 3, 7)}
        for n, tgt in ((3, g3), (2, acc)):
            tgt[nm] = dict(sev[nm]["%d_arms" % n])
            tgt[nm]["clock_power_uW_random_bits_cooling_1_and_5_ps"] = [several(r, n, 46, tc)["clock_power_uW_random_bits"] for tc in (1.0, 5.0)]
            tgt[nm]["step_between_two_levels_in_units_of_density_cooling_1_and_5_ps"] = [several(r, n, 46, tc)["step_between_two_levels_in_units_of_density"] for tc in (1.0, 5.0)]
            tgt[nm]["energy_per_operation_fJ_random_bits"] = dict(clock=rd(n * sum(c_["P"][-1] for c_ in r["rows"] if c_["tc"] == 2.5) / 2 * 11.6e-12 * 1e15), steps_of_the_S_gates=rd(n * bit_fJ / 2), sum=rd(n * sum(c_["P"][-1] for c_ in r["rows"] if c_["tc"] == 2.5) / 2 * 11.6e-12 * 1e15 + n * bit_fJ / 2))
    out["strip_over_several_arms"] = dict(what="n equal arms A85S as to be built (strips of 46 nm) side by side under one strip at each end; bits from the run with 2.5 ps of cooling and the measured collision law; strip as in p2_field.out.  Arms add exactly in this calculation; what the strip's own voltage does to the arms is in REPORT.md, P2", **sev)
    tim = dict(read_ends_ps_after_slot_start=rd(42.864 * UNIT, 4), clock_off_ps_after_slot_start=11.6, levels_start_to_change_ps_after_slot_start=rd(51.0 * UNIT, 4), time_between_read_and_edge_ps=rd((51.0 - 42.864) * UNIT), edge_of_the_levels_ps=1.48, slot_ps=14.49)
    sg = lambda n: dict(inner_gates=n, outer_gates=2 * n, step_bit0_to_bit1_mV=dict(inner=S2["inner"]["step_bit0_to_bit1_mV"], outer=S2["outer_each"]["step_bit0_to_bit1_mV"]), charge_fC=dict(inner_each=sgi["charge_fC"], outer_each=sgo["charge_fC"], all_gates_if_every_arm_changes_sum_of_sizes=rd(n * (abs(sgi["charge_fC"]) + 2 * abs(sgo["charge_fC"])))),
                        mean_current_in_the_edge_mA=dict(inner_each=sgi["mean_current_in_the_edge_mA"], outer_each=sgo["mean_current_in_the_edge_mA"], all_gates_if_every_arm_changes_sum_of_sizes=rd(n * (abs(sgi["mean_current_in_the_edge_mA"]) + 2 * abs(sgo["mean_current_in_the_edge_mA"])))),
                        energy_per_bit_change_of_one_arm_fJ=rd(bit_fJ), note="as to be built; plates and mu(n, T); one gate line for the inner gate and one for the two outer gates of an arm")
    out["gate_of_three_arms"] = dict(what="full adder or majority gate on one read (plan 3, 2.2): three equal arms A85S as to be built, one strip across all three at each end, one stage with three thresholds", S_gates=sg(3), side_contacts="two per arm, six in all; one arm: 617 ohm for its two contacts together, 0.25 mA during an edge", times=tim, **g3)
    out["stage_that_writes_back"] = dict(what="accumulator a <- a XOR b (plan 3, 2.3): two equal arms A85S as to be built on one read; the stage finds SUM (level 1) and sets the S gates of arm a for the next slot", S_gates_of_the_written_arm=sg(1), what_the_stage_must_give=dict(inner_gate="158 mV or 617 mV above the side contact (bit 0 or 1)", outer_gates="617 mV or 319 mV",
                                         rise_time_ps=1.48, charge_per_change_fC=rd(abs(sgi["charge_fC"]) + 2 * abs(sgo["charge_fC"])), peak_current_of_a_cosine_edge_mA=dict(inner=rd(sgi["mean_current_in_the_edge_mA"] * math.pi / 2), outer_both=rd(2 * abs(sgo["mean_current_in_the_edge_mA"]) * math.pi / 2)), voltage_gain="step of the inner gate over the step of the strip between two levels: see voltage_gain_needed"),
                                         times=tim, **acc)
    for nm in acc:
        s = acc[nm]["strip_not_held_step_between_two_levels_peak_mV"]
        out["stage_that_writes_back"][nm]["voltage_gain_needed"] = {t: {k: rd(S2["inner"]["step_bit0_to_bit1_mV"] / v) for k, v in w.items()} for t, w in s.items()}
    if os.path.exists(P("p3_reader.json")):
        rr = load("p3_reader.json")
        rk = lambda e: dict(phase_error_of_the_reference_that_uses_up_half_of_the_margin_deg=rd(e["phase_error_deg"]), the_same_fs=rd(e["phase_error_fs"]), size_error_that_uses_up_half_of_the_margin=rd(e["size_error"]), largest_size_of_the_sum_over_the_allowed_error=rd(e["range_over_allowed_error"]))
        o_ = {}
        for tau in ("0.85", "0.40"):
            nm = [k for k in rr[tau] if "A85S" in k][0]
            o_["friction_%s_ps" % tau] = {"%s_arms_%d_levels" % (n, int(n) + 1): dict(plain=rk(rr[tau][nm][n]["plain"]), with_a_constant_wave_that_takes_the_common_part_away=rk(rr[tau][nm][n]["constant_wave"])) for n in ("2", "3", "7")}
        out["reader_with_several_thresholds"] = dict(what="what the read of several arms A85S as to be built asks of a mixer against the clock and of the comparators behind it (hot arms, 2.5 ps of cooling; p3_reader.out); rule: a wrong setting may use up half of a margin", comparators="as many as arms, thresholds see read.thresholds_along_the_axis_in_units_of_density of each case", bandwidth_behind_the_mixer_GHz=70, step_kept_with_that_bandwidth={"0.85_ps": 0.984, "0.40_ps": 0.997}, **o_)
    fl_ = {}
    for tau, t2 in ((0.85, "85"), (0.40, "40")):
        if os.path.exists(P("p2_float_%s.json" % t2)):
            q_ = load("p2_float_%s.json" % t2)
            fl_["friction_%.2f_ps" % tau] = [dict(load_fF=v["load_fF"], arms=v["n"], step_between_two_levels_on_the_strip_mV=rd(v["step_mV"]), over_the_step_without_action_on_the_arms=rd(v["step_ratio"]), largest_distance_of_a_level_from_a_straight_line_in_steps=rd(v["largest_distance_from_line_in_steps"]), power_of_an_arm_at_all_bits_0_and_all_bits_1_uW=[rd(p) for p in v["power_uW"]]) for v in q_["summary"]]
    if fl_:
        out["strip_not_held_with_its_action_on_the_arms"] = dict(what="kinetic runs in which the strip's voltage follows the arms and acts back on them (p2_float.py); arms A85S as to be built, side by side, 2.5 ps of cooling, measured collision law; voltage of one strip against the other end with the opposite sign", **fl_)
    st_ = imp["stage_from_published_electronics"]
    out["energy_per_operation"] = dict(what="clock and S gates of the arms against a stage of published electronics (round 2's physics check, Q6: about 1 W, 7 or 8 gate delays, 9 to 26 ps); random bits, 2.5 ps of cooling, arms A85S as to be built",
                                       arms_fJ={nm: dict(accumulator_or_half_adder=acc[nm]["energy_per_operation_fJ_random_bits"]["sum"], gate_of_three_arms=g3[nm]["energy_per_operation_fJ_random_bits"]["sum"]) for nm in acc},
                                       stage_pJ_per_decision=[22, 38], stage_power_W=1.0, slot_with_such_a_stage_ps=[22, 38],
                                       stage_over_arms={nm: dict(accumulator_or_half_adder=[rd(v * 1e3 / acc[nm]["energy_per_operation_fJ_random_bits"]["sum"], 2) for v in (22, 38)], gate_of_three_arms=[rd(v * 1e3 / g3[nm]["energy_per_operation_fJ_random_bits"]["sum"], 2) for v in (22, 38)]) for nm in acc},
                                       power_of_the_arms_uW_at_a_slot_of_14p49_ps={nm: dict(accumulator_or_half_adder=rd(acc[nm]["energy_per_operation_fJ_random_bits"]["sum"] / 14.49 * 1e3), gate_of_three_arms=rd(g3[nm]["energy_per_operation_fJ_random_bits"]["sum"] / 14.49 * 1e3)) for nm in acc},
                                       note="clock power counted as what the arm takes up; a clock line that is not matched needs more (drive_from_a_line)")
    out["notes_round_3"] = ["Bits of the arm A85S: strip read = mean of the density over the last 60 nm (as to be built 46 nm), phasor over the last period before 10.6 ps, odd part of the two ends; phases for exp(-i w t).",
                            "The two halves of the clock have opposite signs, so the two strips of an arm carry opposite signals; every millivolt and milliampere here is for one strip.",
                            "A strip that is held (a current read) keeps the arm as it was run; a strip that is not held acts back on the arm (REPORT.md, P2).",
                            "Central case: 2.5 ps of cooling and the measured collision law; the other cases give the range."]
    assert abs(58.58 * UNIT - 14.49) < 0.02
    json.dump(out, open(P("outer_components3.json"), "w"), indent=1)
    for nm, e in arm["clock_and_wave"].items():
        if not isinstance(e, dict):
            continue
        for tag, laws in e.items():
            for law, v in laws.items():
                for k, r in v.items():
                    if k.startswith("cooling"):
                        b0, b1 = r["bit_0"], r["bit_1"]
                        print("%s %-46s %-8s %s: clock %.3f %5.1f mV; %5.1f / %5.1f uW; %4.0f / %4.0f K (hottest %4.0f / %4.0f); wave for unequal bits %.3f; heat %.1f / %.1f kW/cm2; %s" % (nm, tag[:46], "p1" if "proportion" in law else "held", k, v["clock"], v["peak_voltage_on_each_half_mV"], b0["power_uW"], b1["power_uW"], b0["electrons_K"]["mean"], b1["electrons_K"]["mean"],
                              b0["electrons_K"]["hottest_place"], b1["electrons_K"]["hottest_place"], r["wave_for_unequal_bits"], b0["heat_kW_per_cm2"], b1["heat_kW_per_cm2"], json.dumps(r.get("difference_of_the_two_bits_at_one_strip", {}).get("strip_not_held_peak_mV", ""))))
    print("written outer_components3.json", out["time"])


if __name__ == "__main__":
    main()
