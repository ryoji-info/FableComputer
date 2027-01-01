# -*- coding: utf-8 -*-
"""make_paper8.py: writes FOR_THE_PAPER.md of lane physics from the stored numbers (at most 700 words of text, two tables, the list of claims with label, file and key)."""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
J = lambda f: json.load(open(P(f), encoding="utf-8"))
has = lambda f: os.path.exists(P(f))
F3, L3, R3, L4, H5, T7, T4 = J("p3_field8.json"), J("p3_line8.json"), J("p3_reader8.json"), J("p4_lines8.json"), J("p5_hold8.json"), J("p67_8.json"), J("p4_text8.json")
want = lambda r_, t, K, M: [r for r in R3["wanted"] if (r["reader"], r["friction_ps"], r["K"], r["taps"]) == (r_, t, K, M)][0]
tab = lambda r_, t, K, N: [r for r in R3["table"] if (r["reader"], r["friction_ps"], r["K"], r["slots"]) == (r_, t, K, N)][0]
ln = lambda s, K: [r for r in L3["rows"] if r["strip"].startswith(s) and r["tap"] == "middle" and r["K"] == K][0]
a, b = L4["friction"]["0.85"], L4["friction"]["0.40"]
N = J("p2_noise_summary.json") if has("p2_noise_summary.json") else None
lo = min(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] in "AB" and r["K"] <= 16)
hi = max(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] in "AB" and r["K"] <= 16)
e1 = lambda p: "0" if p < 1e-99 else ("%.0e" % p).replace("e-0", "e-")
def pw(p):
    if p < 1e-20:
        return "below 10^-20"
    if p > 0.05:
        return "%.2f" % p
    m, e = ("%.0e" % p).split("e")
    return "%s x 10^%d" % (m, int(e))


wv = {(v["friction_ps"], v["K"], v["cells_driven"]): v for v in T7["P7"]["wave"]}
ir = R3["ideal_reader_one_slot"]
sw = T7["P7"]["swapped"]
k2 = J("p3_scale8.json")["rows"] if has("p3_scale8.json") else []

text = []
w = text.append
A8 = {t: J("p2_cell8_A_%s.json" % k) for t, k in (("0.85", "85"), ("0.40", "40"))} if has("p2_cell8_A_85.json") and has("p2_cell8_A_40.json") else None
g3 = None
if A8:
    from scipy.interpolate import PchipInterpolator
    g3 = {}
    for t, d in A8.items():
        ix = {r["name"]: i for i, r in enumerate(d["rows"])}
        z = lambda n: complex(*d["S"][ix[n]][0])
        gs = [0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8, 1.0]
        st = z("H g 1.000") - z("L g 1.000")
        u = [((z("H g %.3f" % g) - z("L g %.3f" % g)) / st) for g in gs]
        g3[t] = (float(PchipInterpolator([0.0] + [v.real for v in u], [0.0] + gs)(1 / 3)), math.degrees(math.atan2(u[1].imag, u[1].real)))
w("Nothing of this section was run in the two codes. It holds for hot arms as to be built and rests on one kinetic program, a field calculation and arithmetic on published devices. Two values with a stroke are for 0.85 ps / 0.40 ps.")
w("")
RW = J("p2_rows_summary.json")["friction"] if has("p2_rows_summary.json") else None
T = ("0.85", "0.40")
nread = sum(RW[t]["held"]["16"]["reads"] + RW[t]["open"]["reads"] for t in T) if RW else 0
nwrong = sum(RW[t]["held"]["16"]["wrong_parity"] + RW[t]["open"]["wrong_parity"] for t in T) if RW else 0
two = RW and "two_bits_arms" in RW["0.85"]
odd = lambda p: "1 in {:,}".format(int(round(1 / p, -int(math.floor(math.log10(1 / p))) + (1 if 1 / p > 100 else 0))))
w("**The hot cell.** A cell of weight +1 reads 0.556 / 0.375 of the rest density, with electrons at 570 to 730 K. No burst reads nothing; a burst with the opposite sign reads the exact negative. The heat of the slot before changes a step by 0.2 / 0.1 % with 2.5 ps of cooling and by 1.3 / 0.3 % with 5 ps; with the sign as input every slot has the same heat." + (" With noise in the kinetic program a hot cell has an F of %.0f / %.0f (Part VII's arithmetic: 24 / 16), and a row of 16 with the sign input and the parity %.0f / %.0f." % (N["0.85"]["F_plain_cell_1_period"], N["0.40"]["F_plain_cell_1_period"], N["0.85"]["F_plain_cell_1_period"] / 2, N["0.40"]["F_plain_cell_1_period"] / 2) if N else "") + (" Of %d reads of such rows, cell by cell with noise, %s wrong." % (nread, "none was" if nwrong == 0 else "%d were" % nwrong) if RW else ""))
w("")
if g3:
    w("**Two bits per slot.** Smaller bursts leave the electrons cooler, and the arm falls out of tune: a third of a step needs %.2f / %.2f of the clock, where the fluid says 0.26 / 0.28." % (g3["0.85"][0], g3["0.40"][0]) + (" With the right table a row of 16 has an F of only %.1f / %.1f in a read of one period, and %s / %s reads are wrong." % (RW["0.85"]["two_bits_arms"]["F_parity_row_16"], RW["0.40"]["two_bits_arms"]["F_parity_row_16"], odd(RW["0.85"]["two_bits_arms"]["wrong_reads_row_16"]), odd(RW["0.40"]["two_bits_arms"]["wrong_reads_row_16"])) if two else " So the table has to be measured on the hot arm."))
    w("")
w("**A row is a line, not a point.** Sixteen cells side by side are 28 um long. On the read strip of the drawing a quarter of the 1-THz wave is 7 um, on a strip with a thick metal head 16 to 22 um. So the cells do not count alike: without any noise the count is wrong by %.1f to %.1f steps rms. A row of 16 needs a tap for every four cells, or a size and phase set on every clock line." % (min(ln("head A", 16)["rms_error_as_it_is_steps"], ln("head B", 16)["rms_error_as_it_is_steps"]), ln("plain", 16)["rms_error_as_it_is_steps"]))
w("")
w("**The reader sets the time.** With Part VII's mixer and amplifier one slot is enough for one cell (F %.1f / %.1f) and barely for two (%.1f / %.1f). A row of 16 takes %d / %d slots on one tap, or %d / %d on four, for one wrong read in 10^9 (Table A). Weights that stay in the gates leave time for this. The clock can then stay on, its sign turns at about 1 GBd in place of 69, and a converter for the 17 possible counts exists." % (
    tab("A", "0.85", 1, 1)["F_parity_with_fixed"], tab("A", "0.40", 1, 1)["F_parity_with_fixed"], tab("A", "0.85", 2, 1)["F_parity_with_fixed"], tab("A", "0.40", 2, 1)["F_parity_with_fixed"], want("A", "0.85", 16, 1)["slots"], want("A", "0.40", 16, 1)["slots"], want("A", "0.85", 16, 4)["slots"], want("A", "0.40", 16, 4)["slots"]))
w("")
w("**The clock costs more than the arithmetic.** The best source found near 1 THz turns 0.2 %% of its supply power into waves. At that rate the published mixers and their oscillators cost %.1f to %.0f J for one token of the 27-billion model. The arms' own clock, with a perfect reader and one slot per read, costs %.2f / %.2f J. A whole graphics card takes 1.95 J per token (external, Part III). So with published parts the unit loses. Nor can the clock cross a matrix: published lines lose 6 to 43 dB over 5 mm, so every unit needs its own source." % (lo, hi, ir["0.85"]["supply_per_token_J"], ir["0.40"]["supply_per_token_J"]))
w("")
w("**Holding the weights is the easy part.** The two levels of an inner gate are 1.25 fC apart, about 7,800 electrons. A latch between two rails of 158 and 617 mV holds them and fits under an arm. A level that nothing drives would not last: with published fits, tunnelling through 5 nm of perfect hBN takes 5 mV within 20 to 90 minutes. The trim of unequal arms is harder: about 5 bits in every cell.")
w("")
w("**Swapped weights and tiers.** At one slot per read a unit of 256 cells swallows 3.5 Tbit/s of weights, so a memory stack of 2 TB/s feeds four; with slow reads a hundred. But a unit that always runs gives off %.1f / %.1f W with its readers. Even with the best published cooling it needs %.0f / %.0f times its own 356 um². Connections between tiers are fine enough. The wave itself cannot climb: a row of 16 gives a gate half of the next tier %.1f / %.1f mV per count where it needs 104 / 151 mV." % (sw[0]["power_of_a_unit_mW"] / 1e3, sw[1]["power_of_a_unit_mW"] / 1e3, round(sw[0]["W_per_cm2"] / 420, -1), round(sw[1]["W_per_cm2"] / 420, -1), wv["0.85", 16, 1]["mV_per_count"], wv["0.40", 16, 1]["mV_per_count"]))
body = "\n".join(text)
words = len(re.findall(r"\S+", body))

out = ["# For the paper: lane physics (draft text, tables, claims)", "", "%d words. Labels as in the list of claims. Written by a subagent (Claude Opus 5.6) from the stored results of this lane." % words, "", body, "",
       "**Table A.** What a reader of published parts makes of a row of K cells (sign input with parity; Part VII's mixer and amplifier, one tap, load 0.5 fF; hot arms, lane design's middle budget of fixed errors; Gaussian). F and wrong reads for one slot, 10, 100 and 10,000 slots per read (field calculation and arithmetic on published devices).", "",
       "| friction | K | 1 slot | 10 slots | 100 slots | 10,000 slots | arms alone, one slot, read over 3 periods: F |", "|---|---|---|---|---|---|---|"]
for t in ("0.85", "0.40"):
    for K in (1, 2, 4, 8, 16, 32):
        out.append("| %s ps | %d | " % (t, K) + " | ".join("%.1f (%s)" % (tab("A", t, K, n)["F_parity_with_fixed"], pw(tab("A", t, K, n)["wrong_with_fixed"])) for n in (1, 10, 100, 10000)) + " | %.0f |" % tab("A", t, K, 1)["F_arms_only"])
out += ["", "**Table B.** The parts around a unit: `p8_table.md` (15 lines, in the form of Part VII's Table 15).", "", "## Claims", "", "| claim | label | file: key |", "|---|---|---|"]
cl = [("step of a hot cell 0.5556 / 0.3747; 570 to 730 K; 42 / 69 uW per cell", "kinetic check, one program", "cl_k0_check.out; p2_cell8_A_*.json: S, T, P"),
      ("the opposite sign reads the exact negative; no burst reads zero; heat of the slot before 0.2 / 0.1 % (2.5 ps) and 1.3 / 0.3 % (5 ps)", "kinetic check, one program; equal in the cloud task's run and here", "cl_k1_85_read.json, cl_k1_40_read.json"),
      ("a row of 16 is 28 um; quarter wave 7 to 22 um; count wrong by 0.4 to 3.6 steps; 4 to 7 cells per tap", "field calculation and arithmetic (metal and return path estimated)", "p3_line8.json: rows, largest_K; test t_line8.out"),
      ("mV per count; the exchanged halves cancel the clock on the strip; a slit off by 1 nm leaves 0.04 / 0.09 steps per cell", "field calculation, one program", "p3_field8.json: mV_per_count, clock_pickup"),
      ("one slot for one cell, barely two; %d / %d slots for a row of 16, %d / %d with four taps" % tuple(want("A", t, 16, M)["slots"] for M in (1, 4) for t in ("0.85", "0.40")), "arithmetic on published devices", "p3_reader8.json: table, wanted"),
      ("%.1f to %.0f J per token at the supply; 0.04 / 0.07 J for the clock alone" % (lo, hi), "arithmetic on published devices (0.2 % at 0.86 THz: Ngo and others 2025, abstract)", "p3_reader8.json: wanted/supply_per_token_J, ideal_reader_one_slot"),
      ("one source of 2 mW feeds 3.0 / 1.8 lines of 16 cells; lines lose 6 to 43 dB over 5 mm", "arithmetic on published devices", "p4_lines8.json: sources, losses"),
      ("data on a 1-THz carrier: tens of Gbit/s; 1.2 Gbit/s on an oscillator at 0.86 THz; 69 GBd not published", "published work (abstracts); a search, not a review", "sources.md: 5, 10, 31, 32, 35"),
      ("1.25 fC, 7,800 electrons, 17 electrons per mV; a latch holds; tunnelling takes 5 mV in 20 to 90 minutes with the published fits", "arithmetic on published devices", "p5_hold8.json: inner, tunnelling, holders"),
      ("3.5 Tbit/s per unit, 4.5 units per memory stack; pitch 3.3 um needed, 0.2 to 0.4 um published", "arithmetic on published devices", "p67_8.json: P6, P7"),
      ("the wave from tier to tier lacks a factor 22 / 46 (usual count, one cell) to 81 / 158 (16 cells)", "field calculation and arithmetic", "p67_8.json: P7/wave")]
cl += [("a whole graphics card takes 1.95 J per token (RTX 5090, 129.9 tokens per second, the model of September)", "external, Part III, Section 3.1; read in its text and in lane arch", "part6\\sources\\parts\\Fable-Computer-Part-III.txt, line 225; ..\\arch\\REPORT.md, line 231"),
       ("a unit that always runs gives off %.2f / %.2f W with its readers on 356 um2; the best published cooling takes 0.42 kW/cm2 as a mean, so it needs %.0f / %.0f times its area" % (sw[0]["power_of_a_unit_mW"] / 1e3, sw[1]["power_of_a_unit_mW"] / 1e3, round(sw[0]["W_per_cm2"] / 420, -1), round(sw[1]["W_per_cm2"] / 420, -1)), "arithmetic on published devices", "p67_8.json: P7/swapped; sources.md: 29"),
       ("the trim asks for about 5 bits in every cell; a latch of 0.02 um2 fits under an arm of 0.40 um2", "arithmetic on lane design's tolerances; published work", "p5_hold8.json: trim_bits, holders; sources.md: 21")]
if g3:
    cl.insert(2, ("a third of a step needs %.3f / %.3f of the clock in the hot arm (fluid 0.258 / 0.279); at a quarter of the clock the step turns by %.0f / %.0f degrees (fluid 10 / 12)" % (g3["0.85"][0], g3["0.40"][0], abs(g3["0.85"][1]), abs(g3["0.40"][1])), "kinetic check, one program; fluid: design program", "p2_cell8_A_85.json, p2_cell8_A_40.json; ..\\design\\clock_table8.json"))
if N:
    cl.insert(2, ("F of a hot cell %.1f / %.1f from noise in the kinetic program (one period), %.1f / %.1f (three periods)" % (N["0.85"]["F_plain_cell_1_period"], N["0.40"]["F_plain_cell_1_period"], N["0.85"]["F_plain_cell_3_periods"], N["0.40"]["F_plain_cell_3_periods"]), "kinetic check with noise, one program; chance error 3 to 5 %; a second form of the friction's noise changes it by 2 to 3 %", "p2_noise_summary.json; tests t_noise_rest.json, t_noise_fdt_*.json, t_noise_form8.json"))
if RW:
    k = 4 if N else 2
    cl.insert(k, ("%d reads of rows of 16 hot cells with noise, sign input, parity: %d wrong ; one fixed scale (%.2f / %.2f) serves strips that are not held" % (nread, nwrong, RW["0.85"]["open"]["scale"], RW["0.40"]["open"]["scale"]), "kinetic check with noise, one program; a count, not a rate", "p2_rows_summary.json: held/16, open"))
    if two:
        q = [RW[t]["two_bits_arms"] for t in T]
        cl.insert(k + 1, ("two bits per slot in hot arms: a row of 16 has F %.2f / %.2f, wrong reads %.1e / %.1e, which alone leave %.0f / %.0f dB" % (*[v["F_parity_row_16"] for v in q], *[v["wrong_reads_row_16"] for v in q], *[v["dB_from_wrong_reads"] for v in q]), "kinetic check with noise, one program; the rate is arithmetic from the measured spread (Gaussian)", "p2_rows_summary.json: two_bits, two_bits_arms"))
for x in cl:
    out.append("| %s | %s | `%s` |" % x)
open(P("FOR_THE_PAPER.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("FOR_THE_PAPER.md: %d words of text" % words)
