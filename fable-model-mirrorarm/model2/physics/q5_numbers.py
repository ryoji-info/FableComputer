# -*- coding: utf-8 -*-
"""Q5: numbers of the outer components of a half adder made of two arms A85 (arithmetic from plates, mu(n, T) of graphene and the stored kinetic runs).
Reads q3_ft.json (353 K, own heating), q1_kin.json (0 K), q1_fluid.json (laws G and M), q5_strip.json.  Writes outer_components.json and prints q5_numbers.out.
usage: python q5_numbers.py <label of the 0.85-ps run in q3_ft.json> <label of the 0.40-ps run> <length factor "as to be built">"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import A85, RS

E, KB = ka.E, ka.KB
EPS = 3.32
C0 = EPS * ka.EPS0 / 5e-9                                                   # F/m^2 of one plate, 5 nm of hBN
N0, W = 1e16, 0.686e-6
EF1 = ka.HBAR * 1e6 * math.sqrt(math.pi * N0) / E                           # eV at density 1
load = lambda f: json.load(open(os.path.join(HERE, f)))


def mu(n, T=353.0):
    """chemical potential in V at density n"""
    return (ka.mu_of(n, T) if T else 1.0) * EF1 * math.sqrt(n)


def sgate(n, T=353.0):
    """voltage of an S gate that sets density n under it, top gate at its rest value, sheet on the contact (volts, up to a constant)"""
    return E * n * N0 / C0 + 2 * mu(n, T)


def main(l85, l40, sb):
    ln = A85["len"]
    si, so = A85["si"], A85["so"]
    edge = 1.48e-12
    out = dict(about="final arm A85 (240/60/85 nm per half, side contact 160 nm, 150 ohm um, width 0.686 um, stack 5/5/5 nm of hBN); half adder = two such arms; numbers per arm if nothing else is said",
               constants=dict(C0_fF_per_um2=C0 * 1e3, V_per_density_unit_one_plate=E * N0 / C0, E_F_meV=EF1 * 1e3, temperature_K=353))
    # --- sizes
    m = dict(inner_S_gate_nm=2 * ln[0], gap_nm=ln[1], outer_S_gate_nm=ln[2], half_length_nm=sum(ln), whole_length_nm=2 * sum(ln), side_contact_nm=A85["lc"], width_nm=686,
             top_gate_each_nm=sum(ln), stack_nm=dict(top_gate_to_sheet=5, sheet_to_S_gates=5, S_gates_to_back_gate=5, material="hBN, eps 3.32"), gate_edge_nm=10)
    b = {k: (round(v * sb) if isinstance(v, (int, float)) and k not in ("width_nm", "gate_edge_nm") else v) for k, v in m.items()}
    out["sizes_as_modelled"] = m
    out["sizes_as_to_be_built"] = dict(b, factor=sb)
    # --- S gates
    S = {}
    for T in (0.0, 353.0):
        a, c = sgate(1 + si[1], T) - sgate(1 + si[0], T), sgate(1 + so[1], T) - sgate(1 + so[0], T)
        S[T] = (a, c)
    di, do = S[353.0]
    dmi, dmo = mu(1 + si[1]) - mu(1 + si[0]), mu(1 + so[1]) - mu(1 + so[0])
    Ai, Ao = 2 * ln[0] * 1e-9 * W, ln[2] * 1e-9 * W
    q = lambda dV, dm, A: C0 * A * (dV - dm) + C0 * A * dV                    # towards the sheet and towards the back gate
    qi, qo = q(di, dmi, Ai), q(do, dmo, Ao)
    sg = dict(inner_step_mV=di * 1e3, outer_step_mV=do * 1e3, inner_step_mV_zero_temperature=S[0.0][0] * 1e3, outer_step_mV_zero_temperature=S[0.0][1] * 1e3, plates_only_mV=[1.2 * E * N0 / C0 * 1e3, -0.8 * E * N0 / C0 * 1e3],
              inner_charge_fC=qi * 1e15, outer_charge_fC_each=qo * 1e15, inner_capacitance_fF=qi / di * 1e15, outer_capacitance_fF_each=qo / do * 1e15, edge_ps=1.48,
              inner_mean_current_mA=qi / edge * 1e3, outer_mean_current_mA_each=qo / edge * 1e3, energy_per_edge_fJ=(qi * di + 2 * qo * do) / 2 * 1e15,
              note="step from bit 0 to bit 1; charge on both faces of the gate (sheet above, back gate below), fringes left out")
    out["S_gates"] = sg
    # --- side contacts
    R = 150e-6 / (2 * A85["lc"] * 1e-9)
    Qs = E * N0 * W * 2 * (1.2 * ln[0] - 0.8 * ln[2]) * 1e-9
    G = lambda n: ka.G_S * math.sqrt(n) * ka.F_of(n, 353.0)
    Ct = sum(2 * C0 * G(n) / (1 + G(n)) * l * 2e-9 * W for n, l in ((1.4, ln[0]), (1.0, ln[1]), (1.6, ln[2])))
    out["side_contacts"] = dict(length_nm=A85["lc"], number=2, both_together_ohm=R, sheet_charge_per_bit_change_fC=Qs * 1e15, mean_current_in_the_edge_mA=Qs / edge * 1e3, sheet_capacitance_fF=Ct * 1e15, RC_ps=R * Ct * 1e12,
                                share_of_electrons_that_enter=[1 / (150 * math.sqrt(1 + v) * ka.F_of(1 + v, 353.0) / RS + 0.5) for v in si])
    # --- clock gates
    k1 = ka.F_of(1.0, 353.0)
    u = (1 + ka.G_S * k1) / k1 * EF1                                         # V per clock of size 1 (353 K)
    q3, q1, fl = load("q3_ft.json"), load("q1_kin.json"), load("q1_fluid.json")
    out["clock"] = dict(V_per_unit_mV=u * 1e3)
    end = E * N0 / (2 * C0)
    out["ends"] = dict(mV_per_unit_of_density_both_gates_held=end * 1e3, mV_per_unit_one_plate=2 * end * 1e3)
    A = 2 * sum(ln) * 1e-9 * W
    for tau, lab, nom in ((0.85, l85, 0.185), (0.40, l40, 0.255)):
        e = dict(nominal=nom, peak_mV_per_half=nom * u * 1e3)
        for r in q3[lab]["rows"]:
            if abs(r["A"] - nom) > 1e-9:
                continue
            row = {}
            for b_ in (0, 1):
                I = complex(*r["I"][b_])
                V = r["V"]
                Y = I / V
                P = r["P"][b_][-1]
                z = complex(*r["Y"][b_][-1])
                row["bit%d" % b_] = dict(power_uW=P * 1e6, current_per_half_mA=abs(I) * 1e3, power_from_the_gate_current_uW=V * abs(Y.real) * V * 1e6, impedance_per_half_ohm=[(1 / Y).real, (1 / Y).imag], admittance_per_half_mS=[Y.real * 1e3, Y.imag * 1e3],
                                         size=abs(z), phase_deg=math.degrees(np.angle(z)), end_swing_mV_gates_held=abs(z) * end * 1e3, electron_temperature_K=r["T"][b_][-1], hottest_place_K=max(r["Tmax"][b_]),
                                         power_density_kW_cm2=P / (A * q3[lab]["scale"]) * 1e-7, energy_per_slot_fJ=P * 11.6e-12 * 1e15)
            row["wave_for_unequal_bits"] = r["D"][-1]
            row["mV_between_bits_gates_held"] = r["D"][-1] * end * 1e3
            e["cooling %.1f ps" % r["tc"]] = row
        e["length_factor_of_the_run"] = q3[lab]["scale"]
        out["friction %.2f ps" % tau] = e
    p = os.path.join(HERE, "outer_components.json")
    json.dump(out, open(p, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]))
