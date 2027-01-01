# -*- coding: utf-8 -*-
"""p67_8.py (lane physics, Part VIII): P6 swapped weights and P7 tiers.  ARITHMETIC on Part VII's outer_components3.json, on p3_field8, p3_reader8, p4_lines8 and on published devices (sources.md).
written: p67_8.json ; printed: p67_8.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
F3, R3, L4 = J("p3_field8.json"), J("p3_reader8.json"), J("p4_lines8.json")
SLOT = 14.49e-12
w1 = 2 * math.pi * 1e12
W, LEN, SP = 0.686, 0.585, 0.2
CELL = 2 * (W + SP) * (LEN + SP)                                                # um2 with 200 nm of space on every side
N_CELLS = 25.6e9                                                                # weights of the model (cloud record and lane arch; Part III's count)
out = dict(what=__doc__.split("\n")[0], cell_area_um2=dict(sheet=2 * W * LEN, space_between_arms=2 * (W + SP) * LEN, space_on_all_sides=CELL))
PARM = {t: (L4["friction"][t]["power_uW"]["L"] + L4["friction"][t]["power_uW"]["H"]) / 2 for t in ("0.85", "0.40")}
WIN = 10.4 / 14.49

print("cell: sheet %.3f um2, with 200 nm between the arms %.3f, with 200 nm on all sides %.3f um2 ; %.1fe9 cells: %.0f, %.0f, %.0f cm2" % (2 * W * LEN, 2 * (W + SP) * LEN, CELL, N_CELLS / 1e9, 2 * W * LEN * N_CELLS / 1e8, 2 * (W + SP) * LEN * N_CELLS / 1e8, CELL * N_CELLS / 1e8))

print("\nP6. swapped weights, a unit of 16 lines by 16 rows (256 cells, 512 arms)")
g = J("p5_hold8.json")["inner"]
p6 = []
HBM4 = 2.0e12 * 8                                                               # bit/s per stack
need = {t: [r for r in R3["wanted"] if r["reader"] == "A" and r["friction_ps"] == t and r["K"] == 16 and r["taps"] == 4][0] for t in ("0.85", "0.40")}
for nm, N in (("one slot per read", 1), ("reads of %d slots (0.85 ps, published mixer, 4 taps)" % need["0.85"]["slots"], need["0.85"]["slots"]), ("reads of %d slots (0.40 ps)" % need["0.40"]["slots"], need["0.40"]["slots"]), ("reads of 100 slots", 100)):
    T = 8 * N * SLOT
    bits = 256 * 1.6
    e = dict(case=nm, slots_per_read=N, time_a_weight_serves_ns=T * 1e9, trits_per_s_per_unit=256 / T, Gbit_per_s_per_unit=bits / T / 1e9, units_per_HBM4_stack=HBM4 / (bits / T), driver_edges_ps_that_cost_1_percent=T * 1e12 / 100, driver_current_mA_in_that_edge=1.25e-15 / (T / 100) * 1e3)
    p6.append(e)
    print("   %-58s: a weight serves %.2f ns ; %.2e trits/s = %.0f Gbit/s per unit (5 trits in 8 bits) ; one memory stack of 2 TB/s feeds %.1f units ; an edge of %.1f ps costs 1 %% of the time (mean current %.3f mA)" % (nm, T * 1e9, e["trits_per_s_per_unit"], e["Gbit_per_s_per_unit"], e["units_per_HBM4_stack"], e["driver_edges_ps_that_cost_1_percent"], e["driver_current_mA_in_that_edge"]))
# energy of a new random weight: an arm is at H or L with probability 1/2 each (zero cells half and half), so it changes with probability 1/2
e_in, e_out = g["energy_CV2_fJ"], 2 * 0.486 * 0.298 ** 2
print("   energy of a new weight (C V^2 from the supply, an arm changes with probability 1/2): inner gate alone %.2f fJ per weight, Part VII's levels on all three gates %.2f fJ ; per weight-times-bit product (8 slots): %.3f fJ, against the clock's %.2f | %.2f fJ" % (2 * 0.25 * e_in * 1.0, 2 * 0.25 * (e_in + e_out), 2 * 0.25 * e_in / 8, 2 * PARM["0.85"] * WIN * SLOT * 1e9, 2 * PARM["0.40"] * WIN * SLOT * 1e9))
out["P6"] = dict(rates=p6, energy_per_new_weight_fJ=dict(inner_gate_alone=0.5 * e_in, all_gates=0.5 * (e_in + e_out)), clock_energy_per_product_and_slot_fJ={t: 2 * PARM[t] * WIN * SLOT * 1e9 for t in PARM})
print("   in Part VII's slot the drivers must move the inner gate by 459 mV within 1.48 ps, by data: 0.85 mA mean, 0.35/1.48 ps = 240 GHz of bandwidth: published 0.73 V differential at 212 Gbit/s in InP (P7-2-26), 0.5 to 0.8 W for one output: 512 of them 250 to 400 W")

print("\nP7. tiers")
P7 = {}
unit = 16 * 2 * (W + SP) * 16 * (LEN + SP)
print("   a unit covers %.1f x %.1f um = %.0f um2" % (32 * (W + SP), 16 * (LEN + SP), unit))
pitch = math.sqrt(unit / 32)
print("   connections: 16 clock lines in and 16 rows out per unit: one per %.1f um2, a pitch of %.1f um ; published 0.4 um (2023) and 0.2 um (2026) between wafers (source 18), 1 um and less inside a monolithic stack (source 28)" % (unit / 32, pitch))
P7["unit_um2"], P7["pitch_needed_um"] = unit, pitch
heat = []
for t in ("0.85", "0.40"):
    n = need[t]
    en = n["energy_per_product_fJ"] * 1e-15
    tok = N_CELLS * 8 * en
    arms = N_CELLS * 8 * n["arms_only_per_product_fJ"] * 1e-15
    on = PARM[t] * 2 * WIN / CELL * 1e2                                          # W/cm2 while a cell runs (uW/um2 = 100 W/cm2)
    e = dict(friction_ps=t, slots_per_read=n["slots"], energy_per_product_fJ=n["energy_per_product_fJ"], energy_per_token_J=tok, of_it_arms_J=arms, heat_of_running_cells_W_per_cm2=on, time_on_per_token_ns=8 * n["slots"] * 14.49e-3, warming_by_one_token_K=PARM[t] * 2e-6 * WIN * 8 * n["slots"] * SLOT / (CELL * 1e-12 * 1e-6 * 2.0e6))
    heat.append(e)
    print("   %s ps, resident weights, rows of 16 with 4 taps, published mixer: %.0f fJ per product, %.3f J per token (25.6e9 weights x 8 bits), of it the arms %.4f J ; while they run the cells give %.0f W/cm2 (mean over the cell's area) for %.1f ns per token ; that warms 1 um of material by %.2f K" % (t, e["energy_per_product_fJ"], tok, arms, on, e["time_on_per_token_ns"], e["warming_by_one_token_K"]))
P7["resident"] = heat
# heat through a stack cooled from one side: n tiers, the same power per area q in each: dT = q R n (n + 1) / 2
RT = [("hybrid-bonded wafers: interface 1.2 mm2 K/W measured (source 19), 10 um of silicon 0.1, 2 um of wiring oxide 1.4", 2.7), ("the same without the wiring oxide", 1.3), ("monolithic, 1 um of oxide per tier", 0.7)]
P7["stack"] = []
for nm, r in RT:
    for n in (8, 64):
        q = 40.0 / (r * n * (n + 1) / 2) * 100                                   # W/cm2 per tier for 40 K
        area = CELL * N_CELLS / 1e8 / 64
        rate = {t: q * n / 1.0 * area / [h for h in heat if h["friction_ps"] == t][0]["energy_per_token_J"] * (64 / 64) for t in ("0.85", "0.40")}
        P7["stack"].append(dict(tier=nm, mm2K_per_W=r, tiers=n, W_per_cm2_per_tier_for_40_K=q, W_per_cm2_all=q * n, tokens_per_s_at_64_tiers=rate if n == 64 else None))
        print("   %d tiers, %s: 40 K allow %.2f W/cm2 in every tier, %.0f W/cm2 in all%s" % (n, nm, q, q * n, " ; 64 tiers of %.1f cm2: %.0f W, so at most %.0f | %.0f tokens/s by heat" % (area, q * n * area, rate["0.85"], rate["0.40"]) if n == 64 else ""))
# swapped: units that run all the time
sw = []
for t in ("0.85", "0.40"):
    n = need[t]
    p = 256 * n["energy_per_product_fJ"] * 1e-15 / (n["read_time_ns"] * 1e-9)
    pa = 256 * 2 * PARM[t] * 1e-6 * WIN
    sw.append(dict(friction_ps=t, power_of_a_unit_mW=p * 1e3, arms_mW=pa * 1e3, W_per_cm2=p / (unit * 1e-8), area_mm2_at_100_W_per_cm2=p / 100 * 100))
    print("   %s ps, swapped weights, a unit that always runs: %.0f mW with its readers (arms %.1f mW) on %.0f um2: %.0f W/cm2 (published cooling: 1.7 kW/cm2 on a hot spot, 417 W/cm2 as a mean, source 29) ; at 100 W/cm2 it needs %.2f mm2, %.0f times its own area" % (t, p * 1e3, pa * 1e3, unit, p / (unit * 1e-8), p / 100 * 100, p / 100 * 1e8 / unit))
P7["swapped"] = sw

print("\n   the wave itself from tier to tier: the strips of a row of K cells drive the clock lines of the next tier (no electronics)")
wv = []
for t in ("0.85", "0.40"):
    y = L4["friction"][t]["cell_admittance_mS"]
    Yc = complex(y[0], y[1]) * 1e-3
    Vh = L4["friction"][t]["gate_voltage_mV"]
    for K in (1, 16):
        r = [q for q in F3["mV_per_count"] if q["K"] == K and q["space_nm"] == 200 and q["load_fF"] == 0.0][0]
        Ys = 1j * w1 * r["own_fF"] * 1e-15
        for R in (1, 16):
            v = r["mV_per_count"][t] * abs(Ys / (Ys + R * Yc))
            rms = math.sqrt(2 / 3 * K)
            e = dict(friction_ps=t, K=K, cells_driven=R, mV_per_count=v, needed_mV=Vh, missing_factor_full_count=Vh / (v * K), missing_factor_rms_count=Vh / (v * rms))
            wv.append(e)
            print("      %s ps, row of %2d onto the lines of %2d cells: %.2f mV per count against %.0f mV: the full count lacks a factor %.1f, the usual count (rms %.1f) a factor %.0f" % (t, K, R, v, Vh, e["missing_factor_full_count"], rms, e["missing_factor_rms_count"]))
P7["wave"] = wv
print("      and a gain would not be enough: between two tiers of a network stand the sum over 8 bit planes, the sum over 320 rows of 16 for a vector of 5,120, a scale per group and a curve that is not linear (inferred)")
out["P7"] = P7
json.dump(out, open(os.path.join(HERE, "p67_8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
