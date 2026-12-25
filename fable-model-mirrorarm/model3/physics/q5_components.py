# -*- coding: utf-8 -*-
"""Q5: writes outer_components.json (numbers of the outer components of a half adder made of two arms A85) and prints them.  Second form of q5_numbers.py.
Sources of the numbers: plates (C0 = eps0 3.32/5 nm), mu(n, T) of graphene (kin_arm.mu_of), stored kinetic runs with the electrons' own heat (q3_ft.json), strip (q5_strip.json).
usage: python q5_components.py <length factor = "as to be built"> <run for 0.85 ps> <run for 0.40 ps> <run for 0.85 ps with collisions in proportion to T> <the same for 0.40 ps>"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85, share

E = ka.E
EPS = 3.32
C0 = EPS * ka.EPS0 / 5e-9
N0, W = 1e16, 0.686e-6
EF1 = ka.HBAR * 1e6 * math.sqrt(math.pi * N0) / E
TK = 353.0
EDGE = 1.48e-12
load = lambda f: json.load(open(os.path.join(HERE, f)))
rd = lambda v, k=3: float(("%%.%dg" % k) % v)


def mu(n, T=TK):
    return (ka.mu_of(n, T) if T else 1.0) * EF1 * math.sqrt(n)


def main(sb, l85, l40, p85, p40):
    ln, si, so = A85["len"], A85["si"], A85["so"]
    vt = (E * N0 / C0 + 2 * mu(1.0)) / 2                                      # top gate at rest = S gate at density 1, volts above the side contact
    vs = lambda n: E * n * N0 / C0 + 2 * mu(n) - vt
    out = dict(
        what="Numbers of the outer components of the final arm A85 of round 2; a half adder is two such arms, one for each input bit.  One arm unless something else is said.",
        written_by=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "physics", "q5_components.py"), time=time.strftime("%Y-%m-%d %H:%M:%S"),
        assumptions=dict(sheet_temperature_K=TK, density_1="1e12 electrons per cm^2", hBN_eps=EPS, C0_one_plate_fF_per_um2=rd(C0 * 1e3, 4), volts_per_density_1_one_plate_mV=rd(E * N0 / C0 * 1e3, 4), Fermi_energy_at_density_1_meV=rd(EF1 * 1e3, 4),
                         fringes="left out", waves="nonlinear kinetic runs at 353 K with the electrons' own heat, lengths as to be built, cooling times 1.0, 2.5, 5.0 ps (2.5 is the central case); two laws for the collisions among the electrons: the plan's 0.083 ps at every temperature, and 0.083 ps x 353 K / T (the measured dependence on temperature)", convention="phases for exp(-i w t); impedances are written for engineers: series resistance and capacitive reactance"))
    m = dict(inner_S_gate=2 * ln[0], gap_between_S_gates=ln[1], outer_S_gate_each=ln[2], top_gate_half_each=sum(ln), sheet=2 * sum(ln), side_contact_along_the_arm=A85["lc"])
    out["sizes_nm"] = dict(as_modelled={k: v for k, v in m.items()}, as_to_be_built=dict({k: round(v * sb) for k, v in m.items()}, factor=sb), width_of_the_sheet=686,
                           note="the two halves of the top gate meet over the middle of the inner S gate; the gap between them was modelled as a smooth step about 10 nm wide; side contacts at both long edges, centred on the middle of the arm")
    out["stack_from_top_to_bottom"] = ["top gate in two halves (clock)", "hBN 5 nm", "graphene sheet with side contacts at its two long edges", "hBN 5 nm", "three S gates (inner, two outer) side by side", "hBN 5 nm", "back gate over the whole arm, held at a fixed voltage"]
    # S gates
    S = {}
    for nm, lv, area in (("inner", si, 2 * ln[0] * 1e-9 * W), ("outer_each", so, ln[2] * 1e-9 * W)):
        v0, v1 = vs(1 + lv[0]), vs(1 + lv[1])
        dv, dm = v1 - v0, mu(1 + lv[1]) - mu(1 + lv[0])
        for tag, a in (("as_modelled", area), ("as_to_be_built", area * sb)):
            q_ = C0 * a * (dv - dm) + C0 * a * dv
            S.setdefault(nm, dict(density_under_the_gate=[1 + lv[0], 1 + lv[1]], volts_above_the_side_contact_mV=[rd(v0 * 1e3), rd(v1 * 1e3)], step_bit0_to_bit1_mV=rd(dv * 1e3), step_at_zero_temperature_mV=rd(((lv[1] - lv[0]) * E * N0 / C0 + 2 * EF1 * (math.sqrt(1 + lv[1]) - math.sqrt(1 + lv[0]))) * 1e3)))
            S[nm][tag] = dict(charge_fC=rd(q_ * 1e15), capacitance_fF=rd(q_ / dv * 1e15), mean_current_in_the_edge_mA=rd(q_ / EDGE * 1e3), energy_per_edge_fJ=rd(q_ * dv / 2 * 1e15))
    S["edge_ps"] = 1.48
    S["note"] = "top gate at %.0f mV above the side contact at rest (density 1 with the S gate at the same voltage); work functions not included; charge on both faces of the S gate (sheet above, back gate below)" % (vt * 1e3)
    S["largest_field_in_the_hBN_MV_per_cm"] = rd(max((vs(2.0) - mu(2.0)), vt - mu(0.8)) / 5e-7 * 1e-6)
    out["S_gates"] = S
    # side contacts
    G = lambda n: ka.G_S * math.sqrt(n) * ka.F_of(n, TK)
    ct = lambda f: sum(2 * C0 * G(n) / (1 + G(n)) * l * 2e-9 * W * f for n, l in ((1.4, ln[0]), (1.0, ln[1]), (1.6, ln[2])))
    qs = E * N0 * W * 2 * (1.2 * ln[0] - 0.8 * ln[2]) * 1e-9
    out["side_contacts"] = dict(resistance_ohm_um=150, number=2, share_of_arriving_electrons_that_enter=[rd(share(1 + v, 150.0, TK)) for v in si])
    for tag, f in (("as_modelled", 1.0), ("as_to_be_built", sb)):
        R = 150e-6 / (2 * A85["lc"] * f * 1e-9)
        out["side_contacts"][tag] = dict(both_together_ohm=rd(R), charge_into_the_sheet_bit0_to_bit1_fC=rd(qs * f * 1e15), mean_current_in_the_edge_mA=rd(qs * f / EDGE * 1e3), sheet_capacitance_fF=rd(ct(f) * 1e15), resistance_times_capacitance_ps=rd(R * ct(f) * 1e12))
    # clock and ends
    k1 = ka.F_of(1.0, TK)
    u = (1 + ka.G_S * k1) / k1 * EF1
    end = E * N0 / (2 * C0)
    strip = [r for r in load("q5_strip.json")]
    pick = {(r["l1"], r["load"]): r for r in strip}
    q3 = load("q3_ft.json")
    area = 2 * sum(ln) * sb * 1e-9 * W
    out["clock_and_wave"] = dict(frequency_THz=1.0, clock_of_size_1_mV=rd(u * 1e3, 4), on_for_ps=11.6, slot_ps=14.49, read_ends_ps_after_slot_start=10.6)
    for tau, lab, nom, law in ((0.85, l85, 0.185, "collision_time_held_at_0.083_ps"), (0.40, l40, 0.255, "collision_time_held_at_0.083_ps"), (0.85, p85, 0.185, "collision_rate_in_proportion_to_the_electron_temperature"), (0.40, p40, 0.255, "collision_rate_in_proportion_to_the_electron_temperature")):
        run = q3[lab]
        assert abs(run["scale"] - sb) < 1e-9 and abs(run["tau"] - tau) < 1e-9
        e = dict(run=lab, clock=nom, peak_voltage_on_each_half_mV=rd(nom * u * 1e3), peak_voltage_between_the_halves_mV=rd(2 * nom * u * 1e3))
        for r in run["rows"]:
            if abs(r["A"] - nom) > 1e-9:
                continue
            V, row = r["V"], {}
            for b in (0, 1):
                I = complex(*r["I"][b])
                Y = I / V
                Z = 1 / Y
                P = r["P"][b][-1]
                z = complex(*r["Y"][b][-1])
                assert abs(V * V * Y.real - P) < 0.02 * P
                nd = 1 + so[b]
                dmu = (mu(nd * 1.001) - mu(nd * 0.999)) / (0.002 * nd)
                row["bit_%d" % b] = dict(power_uW=rd(P * 1e6), clock_energy_per_slot_fJ=rd(P * 11.6e-12 * 1e15), current_per_half_peak_mA=rd(abs(I) * 1e3), load_per_half_ohm=dict(series_resistance=rd(Z.real), capacitive_reactance=rd(Z.imag)), size_of_the_wave_at_an_end=rd(abs(z)),
                                         phase_deg=rd(math.degrees(np.angle(z)), 4), swing_at_an_end_mV=dict(electric_potential_peak_gates_held=rd(abs(z) * end * 1e3), electrochemical_peak_gates_held=rd(abs(z) * (end + dmu) * 1e3)),
                                         strip_60nm_over_the_crest_end_peak_mV={k: rd(abs(z) * pick[(60, c)]["V_mV"]) for k, c in (("no_load", 0.0), ("load_0p2_fF", 0.2), ("load_0p5_fF", 0.5), ("load_1p0_fF", 1.0))},
                                         electrons_K=dict(mean=rd(r["T"][b][-1]), hottest_place=rd(max(r["Tmax"][b]))), heat_kW_per_cm2=rd(P / area * 1e-7))
            D = r["D"][-1]
            # the same clock line for both bits: gate voltage behind a real source impedance Z0 per half, and the power that such a source must have available
            zl = [1 / (complex(*r["I"][b]) / V) for b in (0, 1)]                      # exp(-i w t): capacitor = + i
            row["drive_from_a_line"] = {}
            for z0 in (10.0, 25.0, 50.0):
                h = [q_ / (q_ + z0) for q_ in zl]
                vsrc = V / (abs(h[0]) * abs(h[1])) ** 0.5
                row["drive_from_a_line"]["%.0f_ohm_per_half" % z0] = dict(gate_voltage_bit1_over_bit0=rd(abs(h[1]) / abs(h[0])), phase_bit1_minus_bit0_deg=rd(math.degrees(np.angle(h[1] / h[0]))), available_power_per_arm_uW=rd(2 * vsrc ** 2 / (8 * z0) * 1e6))
            row["wave_for_unequal_bits"] = rd(D)
            row["difference_of_the_two_bits_at_an_end_mV"] = dict(electric_potential_gates_held=rd(D * end * 1e3), strip_60nm_no_load=rd(D * pick[(60, 0.0)]["V_mV"]), strip_60nm_0p2_fF=rd(D * pick[(60, 0.2)]["V_mV"]), strip_60nm_0p5_fF=rd(D * pick[(60, 0.5)]["V_mV"]), strip_60nm_1_fF=rd(D * pick[(60, 1.0)]["V_mV"]))
            row["half_adder_clock_power_uW_for_input_bits_00_01_11"] = [rd((r["P"][a][-1] + r["P"][b][-1]) * 1e6) for a, b in ((0, 0), (0, 1), (1, 1))]
            e["cooling_%.1f_ps" % r["tc"]] = row
        out["clock_and_wave"].setdefault("friction_%.2f_ps" % tau, {})[law] = e
    p60 = pick[(60, 0.0)]
    out["strip_over_the_crest_end"] = dict(length_nm=60, slit_to_the_clock_gate_nm=10, distance_to_the_sheet_nm=5, mV_per_density_1=dict(no_load=rd(p60["V_mV"]), **{"load_%s_fF" % str(c).replace(".", "p"): rd(pick[(60, c)]["V_mV"]) for c in (0.2, 0.5, 1.0)}), source_capacitance_fF=rd(p60["source_fF"]), source_reactance_at_1_THz_ohm=rd(p60["Z1THz"]),
                                           share_of_the_clock_voltage_that_couples_in=rd(p60["clock"]), other_lengths_nm={str(l): dict(no_load=rd(pick[(l, 0.0)]["V_mV"]), load_0p5_fF=rd(pick[(l, 0.5)]["V_mV"])) for l in (20, 40, 73, 85)},
                                           note="field calculation (q5_strip.out); the strip takes the place of the last piece of the top gate and floats; the modelled arm has the clock gate there, so an arm with the strip was not run")
    p = os.path.join(HERE, "outer_components.json")
    json.dump(out, open(p, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(float(sys.argv[1]), *sys.argv[2:6])
