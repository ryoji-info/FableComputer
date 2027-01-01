# From the two checkers of the addition on the ternary step (31 December 2026), their program numbers.py.  Changed for the package: the paths, the name of the result, and where the lines of the paper come from.  CHANGES_FROM_THE_STUDY.md lists every changed line.
# -*- coding: utf-8 -*-
"""ternary_step.py: every number of the paper's Section 11.7 and Table B25 (the ternary step alone) and of the paragraphs on other holders of a trim in Section 9.4, made again.

For each number three values stand side by side:
  relayed : what the draft of the addition said, a text of a separate cloud task of the author (typed here; the checkers' own run searched each value in the draft; the draft is not in the package)
  print   : the arithmetic on the entries that the paper prints (its tables are parsed here from paper_lines.md, nothing is typed)
  stored  : the arithmetic on the stored results of the study (read here from the json files, nothing is typed); the paper takes its numbers from these
Values of published papers that no file of the study holds are read from ternary_step_sources.json, which says for each where it was read.

usage: python recount/ternary_step.py [<file for the result, default: again_ternary_step.json in the current folder>]          standard library only; under 1 s
writes that file and prints a table; the checkers' own result is ternary_step.json.  Label of the results: this check's arithmetic on stored results."""
import hashlib
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P8 = os.path.normpath(os.path.join(HERE, ".."))                                        # the package
MD = os.path.join(HERE, "paper_lines.md")
NEW = sys.argv[1] if len(sys.argv) > 1 else "again_ternary_step.json"
SRC = os.path.join(HERE, "ternary_step_sources.json")
FILES = {k: os.path.join(P8, "model", *v.split("/")) for k, v in dict(A2="arch2/result_arch2.json", PH3="physics/p3_reader8.json", P5="physics/p5_hold8.json", P67="physics/p67_8.json", LI="photon/result_photon.json",
                                                                     E1="first/result8_first.json", E2="second/result8_second.json", PV="common/plan8_values.json").items()}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest().upper()
load = lambda p: json.load(open(p, encoding="utf-8"))
A2, LI, P5 = load(FILES["A2"]), load(FILES["LI"]), load(FILES["P5"])
S = load(SRC) if os.path.exists(SRC) else {}
text = open(MD, encoding="utf-8").read()
relayed_text = None                                                                    # the draft is not in the package


# ---------------------------------------------------------------------------------------------- the manuscript's printed tables
def table(n):
    """rows of the Markdown table that follows '**Table n.**'"""
    i = text.index("**Table %s.**" % n)
    rows, on = [], False
    for line in text[i:].split("\n")[1:]:
        if line.startswith("|"):
            on = True
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", x) for x in c):
                rows.append(c)
        elif on:
            break
    return rows


def pick(n, start, col):
    """the cell of table n whose row begins with 'start' (a column number, or the text of the head)"""
    t = table(n)
    j = col if isinstance(col, int) else t[0].index(col)
    r = [x for x in t[1:] if x[0].startswith(start)]
    assert len(r) == 1, (n, start, len(r))
    return r[0][j]


def nums(s):
    """all numbers of a printed cell; 10<sup>k</sup> understood, thousands commas removed"""
    s = s.replace("−", "-").replace(",", "").replace("\u00a0", " ")
    s = re.sub(r"(\d+(?:\.\d+)?) × 10<sup>(-?\d+)</sup>", lambda m: repr(float(m.group(1)) * 10 ** int(m.group(2))), s)
    return [float(x) for x in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:e[-+]?\d+)?", s)]


def two(s):
    return tuple(nums(s)[:2])


# ---------------------------------------------------------------------------------------------- stored values
I = {k: v["value"] for k, v in A2["inputs"].items()}
CEL, SLOT, E_FA, FA, ETA = I["products_per_token"], I["slot"], I["one_full_adder"], I["full_adders_per_block_of_32"], I["efficiency_of_the_1_THz_source"]
CLK = I["clock_of_a_cell_per_burst"]
T2 = ("0.85", "0.40")
TOK = "less than one wrong read per token"
ROW = {(r["version"], r["friction_ps"], r["trimmed"]): r["targets"][TOK] for r in A2["M3_versions"]["rows"]}
PART = {(r["version"], r["trimmed"]): r["friction"] for r in A2["M3_energy_by_part"]["rows"] if r["target"] == TOK and r["weights"] == "held"}
FORM = {(r["friction_ps"], r["trimmed"], r["form"]): r for r in A2["M3_three_forms"]["rows"] if r["version"] == "D4" and r["input"] == "back to back"}
CHIP = {r["name"]: r for r in A2["M5"]["rows"]}
chip = lambda start: [r for n, r in CHIP.items() if n.startswith(start)][0]
IDEAL = A2["single_numbers"]["ideal_reader"]
add_fJ = lambda v: FA[v] * E_FA / 32 * 1e15                                            # fJ of adding per product that stays outside the arms
plain_fJ = 248 * E_FA / 32 * 1e15
assert abs(plain_fJ * 1e-15 - chip("Part III's adder tree")["J_per_ternary_product"][0]) < 1e-20
D4 = {t: ROW[("D4", t, True)] for t in T2}
D4n = {t: ROW[("D4", t, False)] for t in T2}
clk1 = {t: 8 * CLK[t] * 1e15 for t in T2}                                              # fJ per product, one bit per burst, one slot per read
clk2 = {t: IDEAL["A2, held"][t]["clock_from_the_supply_J"] * ETA / CEL * 1e15 for t in T2}   # the same for two bits per burst

# ---------------------------------------------------------------------------------------------- printed values used more than once
B = 25.6e9                                                                             # printed in Section 2.3 and Table 2 as "25.60 billion"
assert "25.60 billion products" in text and "25,598,361,600 products" in text
slot_p = nums(re.search(r"\*\*Names: the cell.*?\"the slot\", ([\d.]+ ps)", text, re.S).group(1))[0]
b16 = pick("B16", "taps of 4", 4), pick("B16", "taps of 4", 3)
j_tr = tuple(nums(re.sub(r"\([^)]*\)", "", b16[0]))[:2])
j_no = tuple(nums(" ".join(re.findall(r"\(([^)]*)\)", b16[0])))[:2])
n_tr = tuple(nums(re.sub(r"\([^)]*\)", "", b16[1]))[:2])
n_no = tuple(nums(" ".join(re.findall(r"\(([^)]*)\)", b16[1])))[:2])
clkgate = two(pick("B17", "the arms' clock at the gates", 1))
clksup = two(pick("B17", "the arms' clock from the supply", 1))
macro = two(pick("B17", "digital memory macro in 3 nm", 1).replace("to", " "))
burst_p = tuple(nums(x)[0] for x in table("B13")[[r[0] for r in table("B13")].index("energy of one burst per cell")][1:3])
size_p = tuple(nums(x)[0] for x in table("B13")[[r[0] for r in table("B13")].index("burst sizes for one and two thirds of a step")][1:3])
m = re.search(r"all the adding of one token takes ([\d.]+) mJ\. Taps of 4 cells save a quarter of it, ([\d.]+) mJ", text)
add_p, sav_p = float(m.group(1)) * 1e-3, float(m.group(2)) * 1e-3
fa2_p = nums(pick("B16", "two bits per slot, taps of 4", 2))[0]

R = []


def rec(i, place, what, relayed, print_, stored, unit, digits, source, note="", literal=None):
    """one number (or a pair for 0.85 / 0.40 ps).  digits = significant digits for the comparison"""
    tup = lambda x: None if x is None else tuple(x) if isinstance(x, (tuple, list)) else (x,)
    relayed, print_, stored = tup(relayed), tup(print_), tup(stored)
    r = lambda x: None if x is None else tuple(float("%.*g" % (digits, y)) for y in x)
    found = None
    if literal and relayed_text:
        found = literal in relayed_text
    R.append(dict(id=i, place=place, what=what, unit=unit, relayed=relayed, from_print=print_, stored=stored, digits=digits, relayed_follows_from_print=(None if print_ is None else r(print_) == r(relayed)),
                  holds_against_stored=(None if stored is None else r(stored) == r(relayed)), stored_rounded=r(stored), source=source, note=note, literal=literal, literal_found_in_the_relayed_text=found))


a = "result_arch2.json, "
# --- time
rec("N01", "11.7 Time; B25", "one product behind a perfect reader: eight slots", 0.12, 8 * slot_p / 1e3, 8 * SLOT * 1e9, "ns", 2, a + "inputs.slot; 8 slots per activation: M3_versions, D4, slots_per_activation", literal="0.12 ns")
rec("N02", "11.7 Time", "that time as a share of a period at 1 GHz: one over", 9, 1 / (8 * slot_p / 1e3), 1 / (8 * SLOT * 1e9), "", 1, "the same", literal="about a ninth of a clock period at 1 GHz")
rec("N03", "11.7 Time; B25", "one product, published reader, trimmed", (0.70, 1.4), tuple(8 * n * slot_p / 1e3 for n in n_tr), tuple(8 * D4[t]["slots"] * SLOT * 1e9 for t in T2), "ns", 2, a + "M3_versions, D4, trimmed, slots (6 / 12)", literal="0.70 / 1.4 ns")
rec("N04", "11.7 Time; B25", "one product, published reader, no trim", (0.93, 2.4), tuple(8 * n * slot_p / 1e3 for n in n_no), tuple(8 * D4n[t]["slots"] * SLOT * 1e9 for t in T2), "ns", 2, a + "M3_versions, D4, no trim, slots (8 / 21)", literal="0.93 / 2.4 ns")
rec("N05", "11.7 Time", "products that a unit makes at a time", 256, nums(re.search(r"\"The unit\" is a matrix of 16 rows and 16 clock lines, (\d+) cells", text).group(1))[0], FORM[("0.85", True, "swapped")]["cells"] / FORM[("0.85", True, "swapped")]["units"], "", 3, a + "M3_three_forms, cells over units", literal="A unit makes 256 products at a time")
rec("N08", "11.7 Time", "a unit while it reads, from the supply (relayed: about 100 W)", (100, 100), tuple(x * 1e-3 / 0.002 for x in nums(re.search(r"A unit needs ([\d]+ / [\d]+) mW at 1 THz while it reads", text).group(1))),
    tuple(FORM[(t, True, "held")]["one_unit_reading_W_of_supply"] for t in T2), "W", 1, a + "M3_three_forms, one_unit_reading_W_of_supply (arms and oscillators; amplifiers and converters add 1 to 2 W)", literal="the unit about 100 W")
extra = tuple(128 * 1e-3 + 64 * D4[t]["J_per_token_by_part"]["converter"] / (CEL * 2) / (D4[t]["slots"] * SLOT) for t in T2)
# --- energy
rec("N09", "11.7 Energy; B25", "energy per product, published reader and source, trimmed", (273, 559), tuple(x / B * 1e12 for x in j_tr), tuple(D4[t]["J_per_token_supply"] / CEL * 1e12 for t in T2), "pJ", 3, a + "M3_versions, D4, trimmed, J_per_token_supply (7.0352 / 14.3335 J); M5, 'taps of 4, less than one wrong read per token, trimmed'", literal="273 / 559 pJ")
rec("N10", "11.7 Energy; B25", "the same, no trim", (367, 977), tuple(x / B * 1e12 for x in j_no), tuple(D4n[t]["J_per_token_supply"] / CEL * 1e12 for t in T2), "pJ", 3, a + "the same, no trim (9.3522 / 25.0207 J)", literal="367 / 977 pJ")
gpu_p = nums(pick("B17", "graphics card, Ternary Bonsai 2.5", 1))[0], nums(pick("B17", "graphics card, model of September", 1))[0]
rec("N11", "11.7 Energy", "a whole graphics card, per product (1.55 and 1.95 J per token)", (61, 76), tuple(x / B * 1e12 for x in gpu_p), (chip("the same card with Ternary Bonsai 2.5, plain")["J_per_ternary_product"][0] * 1e12, chip("graphics card RTX 5090")["J_per_ternary_product"][0] * 1e12), "pJ", 2,
    a + "M5: 60.7 and 76.2 pJ", literal="61 to 76 pJ")
rec("N13", "11.7 Energy; B25", "best case: clock at the gates and the adding that stays", (8.4, 10.7), tuple((x + add_p - sav_p) / B * 1e15 for x in clkgate), tuple(clk1[t] + add_fJ("D4") for t in T2), "fJ", 2 if False else 3,
    a + "M4_perfect_reader, at_the_gates_J, over the products; inputs.one_full_adder x 184 / 32", literal="8.4 / 10.7 fJ")
rec("N13a", "B25", "of it the clock at the gates", (3.5, 5.9), tuple(x / B * 1e15 for x in clkgate), tuple(clk1[t] for t in T2), "fJ", 2, a + "M5, 'this Part: the arms' clock at the gates' (3.46 / 5.72 fJ); arch2\\REPORT.md, Table 9", literal="3.5 / 5.9 fJ")
rec("N13b", "B25", "of it the adding that stays behind taps of 4", 4.9, (add_p - sav_p) / B * 1e15, add_fJ("D4"), "fJ", 2, a + "inputs: 184 full adders per 32 products x 0.875 fJ", literal="4.9 fJ of adding")
rec("N14", "11.7 Energy; B25", "plain adders in 7 nm, per product", 6.6, add_p / B * 1e15, plain_fJ, "fJ", 2, a + "M5, 'Part III's adder tree in plain logic' (6.78 fJ; 0.1736 mJ per token)", literal="6.6 fJ")
rec("N15", "11.7 Energy; B25", "one burst per cell", (0.43, 0.72), burst_p, tuple(CLK[t] * 1e15 for t in T2), "fJ", 2, a + "inputs.clock_of_a_cell_per_burst", literal="0.43 / 0.72 fJ")
# --- rate
W = 1.0                                                                                # W per mm2 = 100 W per cm2, Table 12
rec("N17", "11.7 Rate; B25", "products per second and mm2 that 100 W per cm2 allow, published parts, trimmed, the source's loss counted as heat", (3.7, 1.8), tuple(W / (x / B) / 1e9 for x in j_tr), tuple(W / (D4[t]["J_per_token_supply"] / CEL) / 1e9 for t in T2), "billion", 2,
    a + "M3_versions, D4, J_per_token_supply; the same from M3_three_forms: tokens per second over chip_mm2_with_the_sources_on_it", literal="3.7 / 1.8 billion")
rec("N17a", "B25", "the same, no trim", (2.7, 1.0), tuple(W / (x / B) / 1e9 for x in j_no), tuple(W / (D4n[t]["J_per_token_supply"] / CEL) / 1e9 for t in T2), "billion", 2, "the same, no trim", literal="2.7 / 1.0 billion")
mm2 = nums(pick("12", "area that the heat of the devices asks for", 1))[:2]
rec("N17b", "not in the relayed text (point B2)", "the same rate if only the heat of the devices is counted, as Table 12 counts it", (240, 200), tuple(nums(pick("12", "tokens per second that the memory allows", 1))[0] * B / x / 1e9 for x in mm2), tuple(W / (D4[t]["J_per_token_devices"] / CEL) / 1e9 for t in T2), "billion", 2,
    a + "M3_versions, D4, J_per_token_devices (0.1067 / 0.1302 J); M3_three_forms, chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2 (130 / 159 mm2)", note="'relayed' is here the value of the notes, point B2")
rec("N18", "11.7 Rate; B25", "the same in the best case", (120, 93), tuple(W / ((x + add_p - sav_p) / B) / 1e12 for x in clkgate), tuple(W / ((clk1[t] + add_fJ("D4")) * 1e-15) / 1e12 for t in T2), "trillion", 2, "from N13", literal="120 / 93 trillion")
rec("N18a", "B25", "energy per product, perfect reader, published source", (1.7, 2.9), tuple(x / B * 1e12 for x in clksup), tuple(A2["M4_perfect_reader"]["value"][t]["from_the_supply_J"] / CEL * 1e12 for t in T2), "pJ", 2, a + "M4_perfect_reader, from_the_supply_J; M5 (1.73 / 2.86 pJ)", literal="1.7 / 2.9 pJ")
rec("N18b", "B25", "rate, perfect reader, published source", (0.58, 0.35), tuple(W / (x / B) / 1e12 for x in clksup), tuple(W / (A2["M4_perfect_reader"]["value"][t]["from_the_supply_J"] / CEL) / 1e12 for t in T2), "trillion", 2, "from N18a", literal="0.58 / 0.35 trillion")
# --- what the wave would need
duty_p = tuple((1 + x * x) / 2 for x in size_p)
two_p = tuple(4 * burst_p[i] * duty_p[i] + add_p * fa2_p / 248 / B * 1e15 for i in (0, 1))
two_s = tuple(clk2[t] + add_fJ("A2") for t in T2)
rec("N21", "11.7 What the wave would need", "two bits per burst: clock at the gates and the adding that stays", (4.2, 4.8), two_p, two_s, "fJ", 2, a + "single_numbers.ideal_reader, 'A2, held', clock_from_the_supply_J x 0.002 (0.970 / 1.550 fJ) + 120 full adders of 0.875 fJ per 32 products (3.281 fJ)", literal="4.2 / 4.8 fJ")
rec("N22", "11.7 What the wave would need", "a product with two bits per burst behind a perfect reader: four slots", 0.06, 4 * slot_p / 1e3, 4 * SLOT * 1e9, "ns", 1, a + "M3_versions, A2, slots_per_activation (4)", literal="0.06 ns")
rec("N23", "11.7 What the wave would need", "what that leaves under plain adders, per read", (2.5, 1.9), tuple(add_p / B * 1e15 - x for x in two_p), tuple(plain_fJ - x for x in two_s), "fJ", 2,
    "N14 less N21; one read per product: 4 reads of 4 cells for 4 products", literal="2.5 / 1.9 fJ")
el = {t: LI["V3"]["three_readers"][t]["electronic"]["reader_from_the_supply_pJ"] for t in T2}
el2 = {t: (PART[("D4", True)][t]["from_the_supply"]["oscillators of the mixers"] + PART[("D4", True)][t]["from_the_supply"]["amplifiers"] + PART[("D4", True)][t]["from_the_supply"]["converters"]) / (2 * CEL) * 1e12 for t in T2}
assert all(abs(el[t] / el2[t] - 1) < 2e-3 for t in T2), (el, el2)
rec("N24", "11.7 What the wave would need", "the published chain per read of one bit, from the supply", (132, 263), two(pick("17", "pJ per read from the supply", 1)), tuple(el[t] for t in T2), "pJ", 3, "result_photon.json, V3.three_readers, electronic, reader_from_the_supply_pJ; the same from result_arch2.json, M3_energy_by_part", literal="132 / 263 pJ")
rd2 = tuple((PART[("A2", True)][t]["from_the_supply"]["oscillators of the mixers"] + PART[("A2", True)][t]["from_the_supply"]["amplifiers"] + PART[("A2", True)][t]["from_the_supply"]["converters"]) / CEL * 1e12 for t in T2)
rec("N24a", "not in the relayed text", "the published chain per read of two bits, from the supply (trimmed, 59 / 140 slots)", None, None, rd2, "pJ", 2, a + "M3_energy_by_part, A2, trimmed: oscillators, amplifiers and converters over 25.6 billion reads")
hold = [h for h in P5["holders"]]
rec("N25", "11.7; 9.4; Table 16", "bits of a trim: shifts within +-100 mV, exact to 5 mV", 5, None, math.log2(2 * 100 / 5), "bits", 1, "physics\\p5_hold8.out, last lines (5.3 bits per cell; the shifts have 38 to 46 mV rms for 1 % of scatter); outer_components8.json", literal="about 5 bits")
# --- Table B25, the rows on one bit
rec("N27", "B25", "one slot of input, published reader and source, trimmed", (34, 70), tuple(x / B / 8 * 1e12 for x in j_tr), tuple(D4[t]["J_per_token_supply"] / CEL / 8 * 1e12 for t in T2), "pJ", 2, "N09 over 8", literal="34 / 70 pJ")
rec("N28", "B25", "one read, published reader, trimmed", (87, 174), two(pick("B18", "time per read", 1)), tuple(D4[t]["slots"] * SLOT * 1e12 for t in T2), "ps", 3 if False else 2, a + "M3_versions, D4, read_time_ps", literal="87 / 174 ps")
rec("N29", "B25", "one slot", 14.5, slot_p, SLOT * 1e12, "ps", 3, a + "inputs.slot", literal="14.5 ps")
# --- published hardware
m3 = chip("digital compute-in-memory compiler, INT8")
rec("N30", "11.7; B25", "digital memory macro in 3 nm, scaled to ternary weights", (2.0, 3.9), tuple(x / B * 1e15 for x in macro), tuple(x * 1e15 for x in m3["J_per_ternary_product"]), "fJ", 2, a + "M5, first row: 125 TOPS/W, one or two operations per product, a quarter for 2-bit weights", literal="2.0 to 3.9 fJ")
v = chip("VitaLLM")
rec("N31", "B25", "VitaLLM, per product", 0.29, None, v["J_per_ternary_product"][0] * 1e12, "pJ", 2, a + "M5, VitaLLM: 0.933 mJ per token over 3.3 x 10^9 weights", literal="0.29 pJ")
tm = chip("TOM")
rec("N32", "B25", "TOM, per product", 0.77, 0.02 / B * 1e12, tm["J_per_ternary_product"][0] * 1e12, "pJ", 2, a + "M5, TOM: 5.33 W over 3,306 tokens per second, over 2.0 x 10^9 weights", note="from print: 0.02 J of Table B17", literal="0.77 pJ")
# --- Section 9.4
rec("N40", "9.4", "all trims together: one of 5 bits for each cell", 16, 25.6 * 5 / 8, CEL * 5 / 8 / 1e9, "GB", 2, a + "inputs.products_per_token (cells of the held version) x 5 bits", literal="16 GB of settings")
if S:
    g = lambda k: S[k]["value"]
    rec("N06", "11.7 Time", "products per nanosecond of the 16-nm core, from its rate per area and power", 256, None, g("VitaLLM_TOPS_per_mm2_per_W") * g("VitaLLM_mm2") * g("VitaLLM_mW") * 1e-3 * 1e3, "", 3, "[48], first VitaLLM paper: %s TOPS per mm2 and W x %s mm2 x %s mW, one operation = one product" % (g("VitaLLM_TOPS_per_mm2_per_W"), g("VitaLLM_mm2"), g("VitaLLM_mW")), literal="makes as many in every nanosecond")
    rec("N07", "11.7 Time", "power of that core", 0.066, None, g("VitaLLM_mW") * 1e-3, "W", 2, "[48], first VitaLLM paper; arch2\\sources.md, no. 5", literal="It draws 0.066 W")
    rec("N19", "11.7 Rate; B25", "rate of that core per mm2", 1.1, None, g("VitaLLM_TOPS_per_mm2_per_W") * g("VitaLLM_mW") * 1e-3, "trillion", 2, "17.4 x 0.06597", literal="1.1 trillion")
    rec("N20", "11.7 Rate; B25", "rate of the 3-nm macro, one or two operations per product", (45, 90), None, (g("Mori_TOPS_per_mm2") / 2, g("Mori_TOPS_per_mm2")), "trillion", 2, "[30], title: 90 TOPS/mm2", literal="45 to 90 trillion")
    rec("N33", "B25", "TOM, rate per mm2", 0.12, None, g("TOM_tokens_per_s") * g("TOM_products_per_token") / g("TOM_mm2") / 1e12, "trillion", 2, "[48], TOM: tokens per second x weights per token over the area", literal="0.12 trillion")
    rec("N34", "11.7; B25", "TCN-CUTIE, best layer, per product", 1.9, None, g("CUTIE_ops_per_product") / g("CUTIE_peak_TOPS_per_W") * 1e3, "fJ", 2, "[49]: 1,036 TOp/s/W, two operations per product", literal="1.9 fJ")
    if "CUTIE_mean_TOPS_per_W" in S:
        rec("N35", "B25", "TCN-CUTIE, mean of a network, per product", 4.5, None, g("CUTIE_ops_per_product") / g("CUTIE_mean_TOPS_per_W") * 1e3, "fJ", 2, S["CUTIE_mean_TOPS_per_W"]["where"], literal="4.5 fJ")
    if "CUTIE_MHz" in S:
        rec("N36", "B25", "TCN-CUTIE, one clock period", 19, None, 1e3 / g("CUTIE_MHz"), "ns", 2, S["CUTIE_MHz"]["where"], literal="19 ns")
    if "CUTIE_TOPS_per_mm2" in S:
        rec("N37", "B25", "TCN-CUTIE, products per second and mm2", 2.7, None, g("CUTIE_TOPS_per_mm2") / g("CUTIE_ops_per_product"), "trillion", 2, S["CUTIE_TOPS_per_mm2"]["where"], literal="2.7 trillion")
    if "Rumberg_nW" in S:
        rec("N41", "9.4", "power of 25.6 billion such cells", 1.7, None, g("Rumberg_nW") * 1e-9 * CEL / 1e3, "kW", 2, "[50]: %s nW per cell; result_arch2.json, inputs.products_per_token" % g("Rumberg_nW"), literal="1.7 kW")
    if "whitepaper_RTX5090_PQ2_0" in S:
        pw = I["graphics_card_power"]
        for k, nm in (("whitepaper_RTX5090_PTQ1_0", "N11a"), ("whitepaper_RTX5090_PQ2_0", "N11b")):
            rec(nm, "11.7 Energy (point of 28 December)", "a graphics card with Ternary Bonsai 2.5 at the same power, %s (%s tokens per second): J per token; pJ per product" % (k[-6:], g(k)), None, None, (pw / g(k), pw / g(k) / CEL * 1e12), "J; pJ", 3, S[k]["where"] + "; power: result_arch2.json, inputs.graphics_card_power")

# ------------------------------------------------------------------------------------------ added by the second checker, 31 December 2026, from 09:58
ERR = load(os.path.join(P8, "model", "arch2", "error_model2.json"))
TAPS = A2["M3_what_taps_do"]
if S:
    rec("N06b", "11.7 Time", "the same from the arrays: 4 arrays of 8 x 8 at 1 GHz", 256, None, g("VitaLLM_arrays") * g("VitaLLM_products_per_array_and_cycle") * g("VitaLLM_GHz"), "", 3, S["VitaLLM_arrays"]["where"] + "; " + S["VitaLLM_products_per_array_and_cycle"]["where"])
    rec("N31b", "not in the relayed text", "VitaLLM per product at its peak rate", None, None, g("VitaLLM_mW") * 1e-3 / (g("VitaLLM_GOPS_per_mm2") * g("VitaLLM_mm2") * 1e9) * 1e12, "pJ", 2, "[48]: power over 1,147.98 GOPS per mm2 x 0.223 mm2")
    rec("N32a", "B25", "TOM, one clock period", 2, None, 1e3 / g("TOM_MHz"), "ns", 2, S["TOM_MHz"]["where"], literal="one clock period, 2 ns")
    rec("N32b", "B25", "TOM per product from the source's own values", 0.77, None, g("TOM_W") / g("TOM_tokens_per_s") / g("TOM_products_per_token") * 1e12, "pJ", 2, "[48]: 5.33 W / 3,306 per second / 2.0 x 10^9 (the same number as N32, not counted twice)")
    rec("N35a", "not in the relayed text", "TCN-CUTIE, mean of its second network, per product", None, None, g("CUTIE_ops_per_product") / g("CUTIE_mean_second_network_TOPS_per_W") * 1e3, "fJ", 2, S["CUTIE_mean_second_network_TOPS_per_W"]["where"])
    rec("N37a", "B25", "TCN-CUTIE, products per second and mm2, from the peak rate that its text gives", 2.7, None, g("CUTIE_TOPS_per_mm2_text") / g("CUTIE_ops_per_product"), "trillion", 2, S["CUTIE_TOPS_per_mm2_text"]["where"], note="its Table 1 gives 2.7, its text 2.5")
    rec("N42", "9.4", "cells set at 5 %", 30000, None, g("Bayat_cells") * g("Bayat_share_tuned"), "", 1, S["Bayat_share_tuned"]["where"], literal="some 30,000")
    dec = math.log10(g("Bayat_current_high_A") / g("Bayat_current_low_A"))
    five = math.log10(1.05)
    rec("N43", "9.4", "5 % of the current below threshold, as a voltage on the gate of such a cell: from the slope at the end of its axis; from the swing", (2, 2), None, (26 * math.log(1.05) / g("Bayat_slope_axis_end"), five * g("Bayat_gate_swing_V") * 1e3 / dec), "mV", 1,
        "[20], inset of Figure 2 (beta at most 0.4) and Section II (%.2f decades in up to 1.5 V)" % dec, literal="5 % is about 2 mV on the gate")
    rec("N43a", "9.4", "1 % in the same way", None, None, (26 * math.log(1.01) / g("Bayat_slope_axis_end"), math.log10(1.01) * g("Bayat_gate_swing_V") * 1e3 / dec), "mV", 1, "the same")
    rec("N43b", "9.4", "5 % for an ordinary transistor of slope factor 1.5 (26 mV x 1.5)", None, None, 26 * 1.5 * math.log(1.05), "mV", 2, "arithmetic: where the relayed 2 mV may come from")
shifts = [abs(x["d"]) for k in ("E1", "E2") for x in load(FILES[k])["U"]["trim"] if x["d"] is not None]
rec("N44", "9.4", "charge that a trim of an arm 1 or 2 % off asks for, smallest and largest, in 10^12 per cm2 (relayed: less than 3)", None, None, (min(shifts), max(shifts)), "10^12/cm2", 2, "result8_first.json and result8_second.json, U / trim / d, in units of the rest density of 10^12 per cm2 (%d values)" % len(shifts), literal="a trim needs less")
rec("N45", "11.7 What the wave would need", "one bit per burst in slots of 6 ps: clock at the gates and the adding that stays, taps of 4", None, None, tuple(TAPS["arms_clock_at_the_gates_slot_of_6_ps_J_per_token"][t] / CEL * 1e15 + add_fJ("D4") for t in T2), "fJ", 2, a + "M3_what_taps_do, arms_clock_at_the_gates_slot_of_6_ps_J_per_token; Section 7.4: slots of 6 / 5 ps possible with held weights (one program)", note="at 0.85 ps just below plain adders (6.78 fJ), at 0.40 ps above")
rec("N46", "11.7 What the wave would need", "one bit per burst, a row of 16 read as one count: clock at the gates and the adding that stays", None, None, tuple(clk1[t] + add_fJ("D16") for t in T2), "fJ", 2, a + "inputs: 72 full adders per 32 products; REPORT.md of arch2, Table 1, A13", note="no real strip allows such a row (Section 13.3); below plain adders at 0.85 ps")
rec("N47", "11.7", "share of the adding that the arms save: one bit; two bits per burst, taps of 4", None, None, (1 - 184 / 248, 1 - 120 / 248), "", 2, a + "inputs.full_adders_per_block_of_32")
rows2 = [r for r in ERR["whole_budget"]["rows"] if r["tolerances"] == "middle" and r["trim"] == "trimmed"]
k2 = [k for k in rows2[0]["versions"] if k.startswith("A2") and "16" not in k][0]
rec("N48", "11.7 What the wave would need", "two bits per slot, taps of 4, middle errors, trimmed, ideal reader over three periods: wrong reads expected per token", None, None, tuple([r for r in rows2 if abs(r["friction_ps"] - float(t)) < 1e-9][0]["versions"][k2]["three periods"]["wrong_reads_per_token"] for t in T2), "", 2, "error_model2.json, whole_budget, version '%s'; Table 11: exact / 87 dB" % k2)
rec("N49", "11.7 Rate (point B2)", "the same rates with the heat of the devices alone, no trim", None, None, tuple(W / (D4n[t]["J_per_token_devices"] / CEL) / 1e9 for t in T2), "billion", 2, a + "M3_versions, D4, no trim, J_per_token_devices")
f10 = {t: FORM[(t, True, "held")] for t in T2}
kk = [k for k in f10["0.85"] if "sources_on_it" in k]
rec("N50", "11.7 Rate (point B2)", "the trimmed rate once more from the area with the sources on it (Figure 10(a)) at 1,219 tokens per second", (3.7, 1.8), None, tuple(BWT * CEL / f10[t][kk[0]] / 1e9 for t in T2 for BWT in [A2["M6"]["rows"][1]["tok_s_held_3TBs"]]), "billion", 2, a + "M3_three_forms, held, %s; M6, 32 k, held" % kk[0], note="the same number as N17 by another way, not counted twice")
rec("N51", "11.7 Time", "power per area of the 16-nm core, W per cm2 (below the 100 assumed)", None, None, g("VitaLLM_mW") * 1e-3 / g("VitaLLM_mm2") * 100 if S else None, "W/cm2", 2, "[48]")
out = dict(what="numbers of the relayed addition (Section 11.7, Table B25, Section 9.4) made again", made_by="recount/ternary_step.py", time=time.strftime("%Y-%m-%d %H:%M:%S"),
           sha256={"paper_lines.md": sha(MD), **{os.path.relpath(p, P8): sha(p) for p in FILES.values()}}, unit_amplifiers_and_converters_W=extra, rows=R)
json.dump(out, open(NEW, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

f = lambda x: "-" if x is None else " / ".join("%.4g" % y for y in x)
print("%-5s %-34s %-78s %-14s %-18s %-20s %-8s %s" % ("id", "place", "what", "relayed", "from print", "stored", "unit", "relayed: follows from print; holds against stored; words found"))
for r in R:
    print("%-5s %-34s %-78s %-14s %-18s %-20s %-8s %s; %s; %s" % (r["id"], r["place"][:34], r["what"][:78], f(r["relayed"]), f(r["from_print"]), f(r["stored"]), r["unit"], r["relayed_follows_from_print"], r["holds_against_stored"], r["literal_found_in_the_relayed_text"]))
n = [r for r in R if r["relayed"] and r["holds_against_stored"] is not None and r["literal"]]
print("numbers with a relayed value:", len(n), "; hold:", sum(r["holds_against_stored"] for r in n), "; differ:", ", ".join(r["id"] for r in n if not r["holds_against_stored"]))
print("amplifiers and converters of a unit while it reads, W: %.2f / %.2f" % extra)
