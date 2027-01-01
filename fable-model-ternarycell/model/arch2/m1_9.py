# -*- coding: utf-8 -*-
"""m1_9.py (lane arch, second sitting): M1, the check's findings on the machine arithmetic, taken or refused, and the table of the unit's choices (M3a).  Numbers come from the result files.
written: out\\m1_table.json, out\\m1_table.md, out\\choices9.json, out\\choices9.md"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *a: json.load(open(os.path.join(HERE, *a), encoding="utf-8"))
X, M, E = J("out", "extra9.json"), J("out", "machine9.json"), J("error_model2.json")
Q = X["M1_numbers"]
PS = ("0.85", "0.40")
FI = {f["id"]: f for f in json.load(open(os.path.join(HERE, "..", "check", "findings.json"), encoding="utf-8"))["findings"]}
bud = lambda t, tol, tr, v, p: next(b for b in E["whole_budget"]["rows"] if b["friction_ps"] == float(t) and b["tolerances"] == tol and b["trim"] == tr)["versions"][v][p]
pp = X["published_parts"]
ha = lambda t, tr=True: pp["D4, held, %s, less than one wrong read per token, %s ps" % ("trimmed" if tr else "no trim", t)]
two = lambda f: " / ".join(f(t) for t in PS)
pw = lambda x: "{:,.0f}".format(x) if x < 1e5 else "%.1f × 10^%d" % (x / 10 ** len(str(int(x))) * 10, len(str(int(x))) - 1)
R = []


def short(c):
    """'0 ; 0 wrong of 4,096 ; 4,096 reads' -> '0 ; 0 of 4,096 reads each'"""
    a, b = c.replace(" reads", "").split(" wrong of ")
    n = b.split(" ; ")
    return a + " of " + (n[0] + " reads each" if n[0] == n[1] else b)


def row(i, verdict, now, where):
    R.append(dict(id=i, severity_there=FI[i]["severity"], verdict=verdict, now=now, where=where))


z = bud("0.40", "loose", "trimmed", "D16", "one period")["wrong_reads_per_token"], bud("0.40", "loose", "trimmed", "D16", "three periods")["wrong_reads_per_token"]
row("A1", "taken", "No entry is called exact any more; the expected number of wrong reads per token stands in its place. Example of the check (rows of 16, loose class, trimmed, 0.40 ps, 6,226 with the old noise): %s with a read of one period, %s with three. Taps of 4 in the same class: below 10^-4." % (pw(z[0]), pw(z[1])), "Table 8b; error_model2.json: whole_budget, unequal_arms")
V = {(r["version"], r["friction_ps"], r["trimmed"]): r["targets"] for r in M["M3_versions"]["rows"]}
s = lambda v, tr, g: two(lambda t: str(V[(v, t, tr)][g]["slots"]))
LN, TK = "Part III's line", "less than one wrong read per token"
row("A2", "taken", "Every slot count and every joule names its share of wrong reads. Taps of 4: %s slots at Part III's line, %s for less than one wrong read per token (without the trim %s and %s)." % (s("D4", True, LN), s("D4", True, TK), s("D4", False, LN), s("D4", False, TK)), "Tables 2, 3, 4, 6")
a2 = Q["A3"]["A2_rows_of_16_drawn_dB"]
row("A3", "taken; one conclusion refused", "The noise of hot arms (F 18 / 12) is in every number. Rows of 16 at 0.40 ps with a read of one period: %.0f wrong reads per token (the check: about 25). One slot per activation: 19.0 / 15.5 dB. **Refused:** that two bits per slot in rows of 16 no longer reach the line at 0.85 ps (about 39 dB). My drawn reads give %.1f dB (3,840,000 reads, 1,707 wrong), the expectation 44.4. The 39 dB take all places alike; for the activations that Part III assumes, the place that weighs most holds only 15 %% full-size digits, and a small burst is quieter. So it stands 2 dB above the line; 4 %% of error in the noise is about 3 dB, so it is on the line. With lane design's middle budget it fails (%.0f dB), and at 0.40 ps it fails anyway (%.0f dB)." % (Q["A3"]["wrong_reads_per_token_rows_of_16_one_period"]["0.40"], a2["0.85, 1 period(s)"], bud("0.85", "middle", "trimmed", "A2", "one period")["error_dB"], a2["0.40, 1 period(s)"]), "Tables 8, 8b; error_model2.json; out\\t_a2_drawn.json")
row("A4", "taken", "16 tokens of ONE prompt: %s tokens/s, %.0f %% of the held version; the 1,065 and 87 %% hold for 16 requests only. With taps of 4 the prompt takes %s units, not 66." % ("{:,.0f}".format(Q["A4"]["tok_s"]), 100 * Q["A4"]["share_of_held"], two(lambda t: str(Q["A4"]["units_with_taps_of_4"]["%s ps, trimmed" % t]))), "result_arch2.json: M6.one_prompt, single_numbers.M1_numbers.A4")
row("A5", "taken", "One cell with the sign of the burst and the parity is version D1 in every table: 248 full adders, %s slot at the line (%s would do), %s for less than one wrong read per token. The 504 adders belong to bursts on or off only." % (two(lambda t: str(Q["A5"][t]["slots_at_the_line"])), two(lambda t: "%.2f" % Q["A5"][t]["exact_slots_at_the_line"]), two(lambda t: str(Q["A5"][t]["slots_for_less_than_one"]))), "Tables 2, 8; error_model2.json: versions.D1-SG")
d4 = lambda t, tr: V[("D4", t, tr)][TK]
row("A6", "taken", "The stage of 1 W is given up. One table of energies by part has both ends: reads and clock %s J at the devices, %s J from the supply (taps of 4, trimmed). What costs is the oscillator power of the mixers at the published efficiency (94 %% of the sum), not the converter (0.08 J)." % (two(lambda t: "%.2f" % d4(t, True)["J_per_token_devices"]), two(lambda t: "%.1f" % d4(t, True)["J_per_token_supply"])), "Table 4")
row("A7", "taken", "Beside 1.95 J stand 1.55 J (2.5, plain) and 0.81 J (multi-token head), both inferred. The unit does not draw level: with a trim it takes %s times 1.95 J, %s times 1.55 J, %s times 0.81 J." % (two(lambda t: "%.1f" % ha(t)["times_the_card_1_95"]), two(lambda t: "%.1f" % ha(t)["times_the_card_1_55"]), two(lambda t: "%.1f" % ha(t)["times_the_card_0_81"])), "Tables 4, 6, 9; single_numbers.published_parts")
row("A8", "taken", "The price of the multi-token head stands beside its gain: 2.2 to 2.6 times the products per kept token, so %s J per kept token (trimmed, reads and clock), while the card falls to 0.81 J." % two(lambda t: "%.0f to %.0f" % tuple(Q["A8"]["J_per_kept_token"]["%s ps, trimmed" % t])), "single_numbers.M1_numbers.A8")
row("A9", "taken", "The strip is a line. Rows of more than 4 cells on one tap are withdrawn; the first sitting's 14 to 43 and 29 to 91 slots for a row of 16 describe nothing that can be built.", "Tables 2, 3")
row("A10", "taken", "Decibels are expectations over every read, no longer draws with a few wrong reads. Two bits per slot, middle class, trimmed, 0.85 ps: %.0f dB with a read of one period (fails), %.0f dB with three." % (bud("0.85", "middle", "trimmed", "A2", "one period")["error_dB"], bud("0.85", "middle", "trimmed", "A2", "three periods")["error_dB"]), "Table 8b")
g = lambda t: Q["A11"]["%s ps, trimmed" % t]
row("A11", "taken", "'0.0013 mm²' is withdrawn. The swapped version at 369 tokens/s has %s units with %s mm² of cells; the heat of its devices asks for %s mm² of chip at 100 W/cm², and %s mm² if the sources sit on it." % (two(lambda t: str(g(t)["units"])), two(lambda t: "%.3f" % g(t)["cells_mm2"]), two(lambda t: "%.0f" % g(t)["chip_mm2_for_the_device_heat"]), two(lambda t: "{:,.0f}".format(g(t)["chip_mm2_with_the_sources"]))), "Table 5")
row("A12", "taken; answered by the taps", "Taps of 4 can do without the trim: %s slots in place of %s, %s J per token in place of %s (reads and clock). That drops the 16 GB of settings. A row of 16 decided as ONE count cannot: without a trim its fixed error alone (0.177 / 0.205 steps) keeps it above one wrong read per token at any read time." % (s("D4", False, TK), s("D4", True, TK), two(lambda t: "%.1f" % d4(t, False)["J_per_token_supply"]), two(lambda t: "%.1f" % d4(t, True)["J_per_token_supply"])), "Tables 2, 3, 8b")
a = Q["A13"]
row("A13", "taken; the second sentence with a limit", "(a) Confirmed: 44 GB of memory on 462 cm² (published, 2024), %.1f times the model. (b) Confirmed: 0.007 pJ for an INT8 addition at 7 nm, so Part III's whole adder tree costs %.3f mJ per token; the arms' clock at the gates %s mJ. That the arms save no adding energy even behind a perfect reader holds with the published source (%s mJ) and for taps of 4 (they save %.3f mJ of adding). Limit: a row of 16 would save %.3f mJ, more than the clock at 0.85 ps, if the source lost nothing and such a row could be read." % (a["times_the_model_on_a_wafer"], a["adder_tree_mJ"], two(lambda t: "%.3f" % a["arms_clock_at_the_gates_mJ"][t]), two(lambda t: "%.0f" % (a["arms_clock_at_the_gates_mJ"][t] / 0.002)), a["adders_saved_mJ"]["taps_of_4"], a["adders_saved_mJ"]["rows_of_16"]), "Table 9; result_arch2.json: M3_what_taps_do; sources.md 1, 10")
b = Q["A14"]
row("A14", "taken", "The fixed errors rule the version out: the middle budget alone leaves %s dB with the trim and %s without. With a perfect reader the noise of hot arms asks for %s reads of one period, about %s slots in one long burst (growth of F² from lane design; inferred), against 8 slots of rounded reads." % (two(lambda t: "%.0f" % b[t]["fixed_errors_alone_dB"]["trimmed"]["dB"]), two(lambda t: "%.0f" % b[t]["fixed_errors_alone_dB"]["no trim"]["dB"]), two(lambda t: "%.0f" % b[t]["reads_of_one_period"]), two(lambda t: "%.0f" % b[t]["slots_in_one_burst"])), "Table 2; single_numbers.M1_numbers.A14")
c = Q["A15"]
row("A15", "taken", "Against Part III's lanes (0.9 to 2.0 mJ per token, external) the reads and the clock cost %s times as much from the supply and %s times at the devices. A unit with taps of 4 hands %.0f bits per product to the logic, Part III's lane 0.41." % (two(lambda t: "{:,.0f} to {:,.0f}".format(*(round(v, -2) for v in c["reads_over_the_lanes_of_part_III"][t]))), two(lambda t: "%.0f to %.0f" % tuple(c["reads_at_the_devices_over_the_lanes"][t])), c["bits_read_out_per_product"]), "single_numbers.M1_numbers.A15; Section 1")
row("A16", "taken", "The gain of the multi-token head is 1.53 to 1.83 on the NVIDIA cards (checked in the whitepaper's text). The prefill rates of 3,000 to 4,300 tokens/s are those of the newer cards; the A100 (1,387 and 1,405) and the laptop (416) are slower.", "here only; no number of mine uses it but A8")
row("B1", "taken; no number of my own", "Dead cells stand under 'Not done' and in error_model2.json. Held weights need 51.2 billion working arms; a share of 10^-5 is %s dead ones. The check's numbers (a small ternary network, second program): a KL of 1.1 × 10^-4 per byte at that share, 2.2 × 10^-4 at 10^-4." % "{:,.0f}".format(Q["B1"]["dead_arms_at_a_share_of_1e_5"]), "Section 5; error_model2.json: other_errors")
others = sorted((i for i in FI if i.startswith("E")), key=lambda i: int(i[1:]))
json.dump(dict(rows=R, not_mine_lane_err_alone=others, label="design arithmetic (one program) on the labels of the inputs"), open(os.path.join(HERE, "out", "m1_table.json"), "w", encoding="utf-8"), indent=1)
o = ["**Table 1. The check's findings that concern the machine arithmetic.** 'Now' gives the number that stands from here on; two values with a stroke are for 0.85 / 0.40 ps [design arithmetic (one program), on the labels of the inputs]", "", "| id | there | verdict | now | where |", "|---|---|---|---|---|"]
o += ["| %s | %s | %s | %s | %s |" % (r["id"], r["severity_there"], r["verdict"], r["now"], r["where"]) for r in R]
o += ["", "Findings that concern lane err alone, not treated here: %s (%d)." % (", ".join(others), len(others)), ""]
open(os.path.join(HERE, "out", "m1_table.md"), "w", encoding="utf-8").write("\n".join(o))

# ------------------------------------------------------------------------------------------------ choices of the unit
co = {(k, t): next(c for c in E["versions"][k]["two_codes"] if c["friction_ps"] == float(t) and c["case"].startswith("arms' own") and "swapped" not in c["case"]) for k in ("D4", "D16") for t in PS}
un = lambda t, dec: next(c for c in E["unequal_arms"]["counted"] if c["friction_ps"] == float(t) and c["K"] == 4 and c["decoding"] == dec)["count"]
best = M["M3_cheapest_tap"]["value"]
bt = lambda t: best["%s ps, trimmed, less than one wrong read per token, a burst per slot" % t]["all"]
w = M["M3_walk"]
wk = lambda t, k: next(x for x in w if x["friction_ps"] == t and x["step"].startswith(k))["J_per_token_supply"]
unit = next(x for x in M["M3_three_forms"]["rows"] if x["form"] == "held" and x["version"] == "D4" and x["friction_ps"] == "0.85" and x["trimmed"] and x["input"] == "back to back")
unit4 = next(x for x in M["M3_three_forms"]["rows"] if x["form"] == "held" and x["version"] == "D4" and x["friction_ps"] == "0.40" and x["trimmed"] and x["input"] == "back to back")
Cc = [
    ("(a) a row is a line", "Every row of 16 is cut into four pieces of 4 cells with a tap each.", "result (field calculation: count wrong by 0.012 steps with 4 cells, 0.46 with 8 on the drawing's strip)", "Taps 6.4 × 10^9 in place of 1.6 × 10^9 rows; own area 5.6 µm² per tap in place of 22 µm² per row"),
    ("(a) the four counts", "Each tap is decoded by itself with its own parity; logic adds the four counts.", "result (arithmetic): %s times less energy than adding the mixers' outputs at base band" % two(lambda t: "%.1f" % (wk(t, "lane physics") / wk(t, "the same, each tap"))), "192 bits per read of a unit in place of 80; 184 full adders per 32 products in place of 72; one stored parity bit per tap (6.4 billion bits, 0.8 GB, for held weights; worked out at every loading for swapped ones). The row of 16 is no longer one read"),
    ("(a) four cells, not one or two", "4 cells per tap.", "judgement: one or two cells per tap cost %s and %s J per token in place of %s, but take 4 and 2 times the mixers and leave all 248 adders" % (two(lambda t: "%.1f" % bt(t)["1"]), two(lambda t: "%.1f" % bt(t)["2"]), two(lambda t: "%.1f" % bt(t)["4"])), "with a load of 2 fF on a tap in place of 0.5 a read of 4 cells takes %s times as long" % two(lambda t: "%.1f" % (M["M3_load_of_a_tap"]["value"]["%s ps, 2.0 fF" % t]["trimmed"] / M["M3_load_of_a_tap"]["value"]["%s ps, 0.5 fF" % t]["trimmed"]))),
    ("(a) room of a read of 4", "Twice the room of a row of 16.", "result (in-model, two codes, recounted): wrong %s at 0.85 ps, %s at 0.40 ps; F %s against %s for 16 cells" % (short(co[("D4", "0.85")]["count"]), short(co[("D4", "0.40")]["count"]), two(lambda t: "%.1f ; %.1f" % tuple(co[("D4", t)]["F"])), two(lambda t: "%.1f ; %.1f" % tuple(co[("D16", t)]["F"]))), "arms 1 %% unequal, no trim: wrong %s at 0.85 ps, %s at 0.40 ps, with the nearest count as with the parity" % (short(un("0.85", "plain")), short(un("0.40", "plain")))),
    ("(b) the length of a read", "%s slots (%s ps) for less than one wrong read per token; %s without the trim." % (s("D4", True, TK), two(lambda t: "%.0f" % (V[("D4", t, True)][TK]["slots"] * 14.49)), s("D4", False, TK)), "result of arithmetic on lane physics' reader; the target itself is a judgement", "Part III's line is met with %s slots, at 520,808 wrong reads per token" % s("D4", True, LN)),
    ("(b) the trim", "Not needed with taps of 4.", "result (arithmetic on lane design's middle budget, one program)", "%s J per token more; 16 GB of settings less" % two(lambda t: "%.1f" % (d4(t, False)["J_per_token_supply"] - d4(t, True)["J_per_token_supply"]))),
    ("(c) the input", "One common burst per nanosecond, as long as the read. The data only choose the sign of each line in the pause: 1 GBd.", "own proposal (design, inferred): no published switch of this kind at 1 THz", "no energy more; a token's matrix steps take 2.1 µs in place of %s if all rows ran at once, far below the 820 µs that the memory takes. Reads back to back would need %s GBd on every line" % (two(lambda t: "%.2f" % (257 * 8 * V[("D4", t, True)][TK]["slots"] * 14.49e-6)), two(lambda t: "%.1f" % (1e3 / (V[("D4", t, True)][TK]["slots"] * 14.49))))),
    ("(d) the source", "0.2 % of the supply, a source of its own in every unit.", "0.2 %: published at 0.86 THz with 0.23 mW, taken for the whole machine (assumption). A source per unit: result (lines lose 1.1 to 8.6 dB per mm, published)", "a unit that reads takes %.0f / %.0f mW at 1 THz, %.0f / %.0f published sources of 2 mW, %.0f / %.0f W of supply" % (1e3 * sum(unit["one_unit_reading_W_at_1_THz"].values()), 1e3 * sum(unit4["one_unit_reading_W_at_1_THz"].values()), unit["published_sources_of_2_mW_per_unit"], unit4["published_sources_of_2_mW_per_unit"], unit["one_unit_reading_W_of_supply"], unit4["one_unit_reading_W_of_supply"])),
    ("kept from lane design and lane physics", "The sign of the burst with the parity; the weight on the inner gate alone, held by a latch.", "results of those lanes", "two bits per slot: %s times the energy of one bit per slot, and never without a trim" % two(lambda t: "%.1f" % X["A2_over_D4_supply"][t])),
]
json.dump([dict(point=a, choice=b, kind=c, numbers=d) for a, b, c, d in Cc], open(os.path.join(HERE, "out", "choices9.json"), "w", encoding="utf-8"), indent=1)
o = ["**Table 1b. The unit as lane physics leaves it, choice by choice** (trimmed unless said; energies are reads and clock from the supply)", "", "| point | the unit now | result or judgement | what it costs or gives |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % q for q in Cc] + [""]
open(os.path.join(HERE, "out", "choices9.md"), "w", encoding="utf-8").write("\n".join(o))
print("\n".join(open(os.path.join(HERE, "out", f), encoding="utf-8").read() for f in ("m1_table.md", "choices9.md")))
