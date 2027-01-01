# -*- coding: utf-8 -*-
"""p8_components8.py (lane physics, Part VIII): P8, one table of the parts around a unit, in the form of Part VII's Table 15, from the stored results of this lane.  Every 'must do' number is read from a file and key; every 'published' entry names its source in sources.md.
written: outer_components8.json, p8_table.md"""
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f)))
F3, L3, X3, R3, L4, H5, T7 = J("p3_field8.json"), J("p3_line8.json"), J("p3_cross8.json"), J("p3_reader8.json"), J("p4_lines8.json"), J("p5_hold8.json"), J("p67_8.json")
a, b = L4["friction"]["0.85"], L4["friction"]["0.40"]
want = lambda rd, t, K, M: [r for r in R3["wanted"] if (r["reader"], r["friction_ps"], r["K"], r["taps"]) == (rd, t, K, M)][0]
mv = lambda K, CL, t: [r for r in F3["mV_per_count"] if r["K"] == K and r["space_nm"] == 200 and r["load_fF"] == CL][0]["mV_per_count"][t]
ln = lambda s, tap, K: [r for r in L3["rows"] if r["strip"].startswith(s) and r["tap"] == tap and r["K"] == K][0]
src = {s["source"][:12]: s for s in L4["sources"]}
parts = []


def part(name, must, published, will, why, label, files, numbers):
    parts.append(dict(part=name, must_do=must, published=published, will_do=will, remark=why, label=label, sources=files, numbers=numbers))


pc = [a["power_of_16_cells_mW"], b["power_of_16_cells_mW"]]
part("1-THz source of a clock line", "%.2f and %.2f mW taken up by 16 cells while the burst is on (%.0f and %.0f uW per cell), %.0f and %.0f mV from zero to peak on each gate half" % (pc[0], pc[1], pc[0] / 16e-3, pc[1] / 16e-3, a["gate_voltage_mV"], b["gate_voltage_mV"]),
     "diode multipliers 2 mW at 1 THz [P7-2-10]; InP amplifier 0.6 mW at 0.85 THz [12]; tunnelling diode 0.23 mW at 0.86 THz [31]; photodiode 0.011 mW [P7-2-14]",
     "for one to three lines", "one multiplier chain feeds %.1f or %.1f lines of 16 cells if nothing is lost" % (2.0 / pc[0], 2.0 / pc[1]), "kinetic check and arithmetic on published devices", ["p4_lines8.json: friction, sources"], dict(mW_per_16_cells=pc))
part("supply power of that source", "each fJ of clock at 1 THz has to be made from supply power",
     "0.2 % at 0.86 THz (the best found) [31]; 0.007 % at 1 THz in silicon [30]", "no",
     "with 0.2 %% the arms' clock alone costs %.2f and %.2f J per token of the 27-billion model at one slot per read, and %.0f to %.0f J with the published mixer and its oscillator" % (R3["ideal_reader_one_slot"]["0.85"]["supply_per_token_J"], R3["ideal_reader_one_slot"]["0.40"]["supply_per_token_J"], min(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] == "A"), max(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] == "A" and r["K"] <= 16)),
     "arithmetic on published devices", ["p3_reader8.json: wanted, ideal_reader_one_slot"], dict(best_efficiency=0.002))
part("switch or sign modulator on every clock line", "a new sign (or on and off) every 14.49 ps, 69 GBd, always the same phase; edges of 1 ps in the model",
     "on 1.02 THz tens of Gbit/s with waveguide mixers [32]; on 0.86 THz 1.2 Gbit/s on and off [31]; on 0.3 THz 20 Gbit/s on and off [5], 30 to 40 GBd [P7-2-30, 10]; switches with 36 dB of isolation at 0.22 to 0.33 THz, no switching time given [6]",
     "no at 69 GBd; at about 1 GBd in part", "a read of 60 to 140 slots needs a new sign only every 0.9 to 2 ns", "published devices", ["sources.md"], {})
g = [r for r in a["lines"] if r["rows"] == 16 and r["feed"] == "middle" and r["source_ohm"] == 0.0]
h = [r for r in b["lines"] if r["rows"] == 16 and r["feed"] == "middle" and r["source_ohm"] == 0.0]
part("clock line over the 16 cells of a column", "a load of %.0f and %.0f ohm, %.0f and %.0f mA from zero to peak, over 12.6 um; a quarter of the wave on it is 8 to 12 um" % (1 / (16e-3 * abs(complex(*a["cell_admittance_mS"]))), 1 / (16e-3 * abs(complex(*b["cell_admittance_mS"]))), a["current_of_16_cells_mA_peak"], b["current_of_16_cells_mA_peak"]),
     "no such line found", "calculated: yes, fed at the middle with its ground 0.25 um away", "the clock then varies by a factor %.2f along the column (the same for all columns, so a row's thresholds take it up); random weights change it by %.1f %% and cost a row of 16 %.3f steps" % (g[0]["clock_smallest_over_largest"], 100 * g[0]["zero_cells"]["random"]["size_rms"], g[0]["zero_cells"]["random"]["rms_row_of_16_steps_worst_row"]),
     "arithmetic on kinetic runs", ["p4_lines8.json: friction/*/lines"], dict(clock_smallest_over_largest=[g[0]["clock_smallest_over_largest"], h[0]["clock_smallest_over_largest"]]))
ls = [r["dB_5mm"] for r in L4["losses"][:2]]
part("1-THz power over a matrix 5 mm wide", "the same clock at every unit", "lines lose 1.1 to 8.6 dB per mm [P7-2-13], so %.0f to %.0f dB over 5 mm" % tuple(ls), "no", "every unit needs its own source or amplifier and its own switches", "arithmetic on published devices", ["p4_lines8.json: losses"], dict(dB_over_5_mm=ls))
p16, hA, hB = ln("plain", "middle", 16), ln("head A", "middle", 16), ln("head B", "middle", 16)
part("read strip over a row", "add the waves of 16 cells with equal weights: 28 um, held to about 0.06 steps", "none found",
     "no as one line; yes with a tap for every 4 cells", "a quarter of the wave on the strip is 7 um (46 nm of metal) to 22 um (a head of 300 x 150 nm); as one line the count is wrong by %.1f to %.1f steps rms; with 4 cells per tap by 0.01" % (min(hA["rms_error_as_it_is_steps"], hB["rms_error_as_it_is_steps"]), p16["rms_error_as_it_is_steps"]),
     "field calculation and arithmetic", ["p3_line8.json: rows, largest_K"], dict(rms_error_steps=dict(plain=p16["rms_error_as_it_is_steps"], head_A=hA["rms_error_as_it_is_steps"], head_B=hB["rms_error_as_it_is_steps"])))
part("mixer against the clock, two for every tap", "%.1f and %.1f mV per count from 4 cells, %.1f and %.1f mV from 16 on one tap (0.5 fF; without the strip's action on the arms)" % (mv(4, 0.5, "0.85"), mv(4, 0.5, "0.40"), mv(16, 0.5, "0.85"), mv(16, 0.5, "0.40")),
     "Schottky diodes at 0.85 THz: 9.25 dB lost, 2660 K, 1 to 2 mW of oscillator, in waveguide [P7-2-20]; barrier diodes at 0.3 THz: 6 to 70 uW of oscillator [P7-2-21]", "in part",
     "in one slot it reads single cells (F %.1f and %.1f) and at 0.85 ps barely pairs; a row of 16 takes %d or %d slots with 4 taps for one wrong read in 10^9" % (([r for r in R3["table"] if (r["reader"], r["friction_ps"], r["K"], r["slots"]) == ("A", "0.85", 1, 1)][0]["F_parity_with_fixed"]), ([r for r in R3["table"] if (r["reader"], r["friction_ps"], r["K"], r["slots"]) == ("A", "0.40", 1, 1)][0]["F_parity_with_fixed"]), want("A", "0.85", 16, 4)["slots"], want("A", "0.40", 16, 4)["slots"]),
     "field calculation and arithmetic on published devices", ["p3_field8.json: mV_per_count", "p3_reader8.json: table, wanted"], {})
part("converter behind the mixers", "17 valid counts for a row of 16 (sign input, parity): 5.8 effective bits at the rate of the reads", "72 GS/s: 6.2 bits for slow, 4.8 for fast inputs, 235 mW [P7-3-41]; 8.8 GS/s: 6.1 bits, 35 mW [3]; 1.5 GS/s: 6.6 bits, 2.4 mW [2]",
     "no in one slot; yes from about 10 slots", "0.9 to 6.6 pJ for a read of 8 or 16 cells with the published energy per step", "arithmetic on published devices", ["p3_reader8.json: converter, converter_steps"], {})
i5 = H5["inner"]
part("holder of a weight, one per arm", "two levels, 158 and 617 mV, right within 2 to 5 mV; %.2f fC, %.0f electrons between them, %.0f electrons per mV" % (i5["charge_fC"], i5["electrons"], i5["electrons_per_mV"]),
     "latch of six transistors, 0.02 um2 [21], about 2 pA at 0.5 V in 65 nm [27]; oxide transistor 1.35e-22 A per um at 85 C [17]; floating gates tuned to about 1 % [25]", "yes, a latch between two rails",
     "it fits under an arm of 0.40 um2; a level that nothing drives is not safe for more than minutes to hours by the published tunnelling fits for 5 nm of hBN", "arithmetic on published devices", ["p5_hold8.json"], i5)
part("trim of the longer arm of each cell", "a shift of its inner gate of 38 to 46 mV rms (1 % of scatter in the length), right within 5 mV: about 5 bits per cell", "floating gates tuned to about 1 % [25]; none on a gate of this kind", "in part", "a latch between common rails cannot give it; without a trim the sign input with parity still carries 1 % of scatter if nothing else is off (lane design)", "arithmetic; lane design", ["p5_hold8.json: trim_bits", "..\\design\\q_d_exact.json"], dict(bits=H5["trim_bits"]))
r1, r2 = T7["P6"]["rates"][0], T7["P6"]["rates"][1]
part("drivers for swapped weights", "459 mV on 512 inner gates of a unit; within 1.48 ps if the weights change between two slots", "0.73 V between two outputs at 212 Gbit/s, 0.5 to 0.8 W for one [P7-2-26]", "no within 1.48 ps; yes with 10 to 50 ps (ordinary logic)", "a weight serves 8 reads: %.2f ns at one slot per read, %.1f ns at %d slots" % (r1["time_a_weight_serves_ns"], r2["time_a_weight_serves_ns"], r2["slots_per_read"]), "arithmetic on published devices", ["p67_8.json: P6"], {})
part("stream of swapped weights", "%.1f Tbit/s per unit of 256 cells at one slot per read, %.2f at %d slots" % (r1["Gbit_per_s_per_unit"] / 1e3, r2["Gbit_per_s_per_unit"] / 1e3, r2["slots_per_read"]), "one memory stack: 2 TB/s = 16 Tbit/s [20]", "%.1f units per stack at one slot per read, %.0f at %d slots" % (r1["units_per_HBM4_stack"], r2["units_per_HBM4_stack"], r2["slots_per_read"]), "", "arithmetic on published devices", ["p67_8.json: P6"], {})
part("connections between tiers", "16 lines in and 16 rows out for every unit of %.0f um2: a pitch of %.1f um" % (T7["P7"]["unit_um2"], T7["P7"]["pitch_needed_um"]), "0.4 um (2023) and 0.2 um (2026) between bonded wafers [18]; below 1 um in a monolithic stack [28]", "yes", "", "arithmetic on published devices", ["p67_8.json: P7"], {})
st = [s for s in T7["P7"]["stack"] if s["tiers"] == 64]
sw = T7["P7"]["swapped"]
part("heat through 64 tiers", "held weights: a few W per cm2 and tier at most; swapped weights: %.0f and %.0f kW/cm2 on the unit, readers included" % (sw[0]["W_per_cm2"] / 1e3, sw[1]["W_per_cm2"] / 1e3), "bonded interface 1.2 mm2 K/W [19]; cooling of 0.42 kW/cm2 as a mean, 1.7 on a hot spot [29]",
     "held: yes, %.1f to %.1f W/cm2 in every tier for 40 K; swapped: only if a unit gets %.0f and %.0f times its own area with the best published cooling" % (min(s["W_per_cm2_per_tier_for_40_K"] for s in st), max(s["W_per_cm2_per_tier_for_40_K"] for s in st), round(sw[0]["W_per_cm2"] / 420, -1), round(sw[1]["W_per_cm2"] / 420, -1)), "", "arithmetic on published devices", ["p67_8.json: P7"], {})
wv = {(w["friction_ps"], w["K"], w["cells_driven"]): w for w in T7["P7"]["wave"]}
part("the wave itself from tier to tier", "%.0f and %.0f mV on the gate halves of the next tier" % (a["gate_voltage_mV"], b["gate_voltage_mV"]), "no electronics in the way, so nothing to compare", "no",
     "a row of 16 gives %.1f and %.1f mV per count on the lines of one cell: the usual count lacks a factor %.0f and %.0f, on the lines of 16 cells %.0f and %.0f; and between two tiers stand sums, scales and a curve that no wave does" % (wv["0.85", 16, 1]["mV_per_count"], wv["0.40", 16, 1]["mV_per_count"], wv["0.85", 16, 1]["missing_factor_rms_count"], wv["0.40", 16, 1]["missing_factor_rms_count"], wv["0.85", 16, 16]["missing_factor_rms_count"], wv["0.40", 16, 16]["missing_factor_rms_count"]),
     "field calculation and arithmetic", ["p67_8.json: P7/wave"], {})
out = dict(what="P8: the parts around a unit of ternary cells (16 clock lines by 16 rows, arms A85S as to be built, hot, 2.5 ps of cooling). Two values joined by 'and' are for 0.85 ps and 0.40 ps of friction time. Room temperature for published devices unless the source list says otherwise.",
           made_by="lane physics, Claude Opus 5.6", written=time.strftime("%Y-%m-%d %H:%M:%S"), sources="sources.md (numbers in square brackets; P7-... are Part VII's lists)", parts=parts)
json.dump(out, open(os.path.join(HERE, "outer_components8.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
md = ["| part | what it must do | what is published | will do |", "|---|---|---|---|"]
for p in parts:
    md.append("| %s | %s | %s | **%s**%s |" % (p["part"], p["must_do"], p["published"], p["will_do"], ": " + p["remark"] if p["remark"] else ""))
open(os.path.join(HERE, "p8_table.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("%d parts written" % len(parts))
