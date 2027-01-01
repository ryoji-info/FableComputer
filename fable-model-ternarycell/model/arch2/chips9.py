# -*- coding: utf-8 -*-
"""chips9.py (lane arch, second sitting, M5): what exists, in one unit.  Published chips that hold their weights beside the arithmetic, chips for ternary networks, the graphics card, Part III's lane and the units of this Part.
Two columns: J per ternary product (one ternary weight times one 8-bit activation) and J per token of 25,598,361,600 such products.
Scaling, written out:
  (a) a macro or chip given in TOPS/W: energy per multiply-accumulate = n / (TOPS/W), n = 1 or 2 operations (2 where the source says so; else both ends).
  (b) digital bit-wise arithmetic: energy goes with weight bits x activation bits; a ternary weight counts as 2 bits (p, n) or as the 1.5 to 1.6 bits that a source names, an activation as 8 bits.
  (c) analogue cells: one pair of devices holds a weight of any value, so nothing is gained from a ternary weight: factor 1.
  (d) a chip that ran a language model: energy per token x 25.6e9 / (weights used per token of that model).  No factor for fewer bits: a chip with 4-bit weights would need less for ternary ones (at most a factor 2 to 2.5; not used).
  (e) token from the product: x 25.6e9: the arithmetic alone, no cache, no data movement, no host.
Label: published work, each with its reference (numbers: sources.md); the scaling is arithmetic of this lane (inferred).
usage: PY_VENV -B -X utf8 chips9.py out\\chips9.json"""
import json
import math
import os
import sys
import time
import reader9 as R

HERE = os.path.dirname(os.path.abspath(__file__))
CEL = 25598361600
rows = []


def macro(name, year, tech, kind, tops, wb, ab, n, measured, src, how, note="", analogue=False):
    f = 1.0 if analogue else (2 * 8) / (wb * ab)
    lo, hi = (min(n) / tops * 1e-12 * f, max(n) / tops * 1e-12 * f)
    rows.append(dict(name=name, year=year, technology=tech, kind=kind, holds_weights_beside_the_arithmetic=True, precision="%s-bit weights x %s-bit activations" % (wb, ab), published="%.4g TOPS/W" % tops, operations_per_mac=list(n), J_per_ternary_product=[lo, hi], J_per_token=[lo * CEL, hi * CEL], covers="arithmetic of the macro alone", evidence=measured, source=src, read=how, note=note, label="published work; scaling inferred"))


def chip(name, year, tech, kind, J_tok, weights, prec, measured, src, how, note="", beside=True, covers="whole chip"):
    a = J_tok if isinstance(J_tok, (list, tuple)) else [J_tok, J_tok]
    rows.append(dict(name=name, year=year, technology=tech, kind=kind, holds_weights_beside_the_arithmetic=beside, precision=prec, published="%.3g mJ per token at %.1f billion weights" % (a[0] * 1e3, weights / 1e9) if a[0] == a[1] else "%.3g to %.3g mJ per token at %.1f billion weights" % (a[0] * 1e3, a[1] * 1e3, weights / 1e9), J_per_ternary_product=[x / weights for x in a], J_per_token=[x / weights * CEL for x in a], covers=covers, evidence=measured,
                     source=src, read=how, note=note, label="published work; scaling inferred"))


# ---- macros, arithmetic alone
macro("digital compute-in-memory compiler, INT8", 2026, "3 nm", "SRAM, digital", 125, 8, 8, (1, 2), "test chip of the maker, presumed measured (only title and first lines read)", "11", "title and first lines of the abstract", "conditions (voltage, share of bits that switch) not in what I read")
macro("digital compute-in-memory macro, 6163 TOPS/W per bit", 2023, "4 nm", "SRAM, digital", 6163 / 64, 8, 8, (1, 2), "ISSCC paper, presumed measured; excerpt read", "12", "search excerpt", "6163 per bit pair / 64 = 96 TOPS/W at 8 x 8 bits (my division)")
macro("digital compute-in-memory macro, 254 TOPS/W", 2022, "5 nm", "SRAM, digital", 254, 4, 4, (1, 2), "ISSCC paper, presumed measured; excerpt read", "14", "search excerpt; bits and 0.5 V from the table of another paper", "")
macro("analogue SRAM macro (quoted in lane physics' source 22)", 2023, "12 nm", "SRAM, analogue", 70.85, 8, 8, (1, 2), "ISSCC paper, presumed measured; as quoted by another paper", "physics 22", "as quoted there")
macro("resistive memory macro, 8 Mb", 2023, "22 nm", "resistive memory", 21.6, 8, 8, (1, 2), "JSSC paper, presumed measured; excerpt read", "15", "search excerpt")
macro("64-core phase-change memory chip (HERMES)", 2023, "14 nm", "phase-change memory, analogue", 9.76, "about 3 to 4", 8, (2,), "measured", "13", "text through the reader", "one multiply-accumulate counted as two operations there; 4.2 million weights on the chip; digital units left out", analogue=True)
macro("3-D NAND flash bonded to a logic die", 2026, "14 nm logic", "flash, analogue", 4.2, "about 3 to 4", 8, (1, 2), "measured", "16", "text through the reader", "4.8 million weights per mm2: 25.6 x 10^9 weights would take 53 cm2 (my division)", analogue=True)
# ---- ternary chips
macro("Slim-Llama, ternary weights", 2025, "28 nm", "digital, weights streamed", 60.0, 2, 8, (1, 2), "silicon (ISSCC), quoted", "6", "as quoted in another paper", "255.9 TOPS/W at 4-bit activations in another quote; the weights come from an external memory")
rows[-1]["holds_weights_beside_the_arithmetic"] = False
macro("BitROM, ternary weights in read-only memory", 2025, "65 nm", "read-only memory, digital", 5.2, 2, 8, (1, 2), "post-layout simulation", "4", "text through the reader", "20.8 TOPS/W at 4-bit activations")
chip("TOM, ternary weights in read-only memory, 2 x 10^9 weights", 2026, "7 nm", "read-only memory, digital", 5.33 / 3306, 2.0e9, "ternary weights, FP8 activations", "synthesis and simulation, not silicon", "3", "text through the reader", "5.33 W / 3,306 tokens per second (my division)")
chip("VitaLLM, ternary weights streamed, 3 x 10^9 weights", 2026, "16 nm", "digital, weights streamed", 65.97e-3 / 70.70, 3.3e9, "ternary weights, 8-bit activations", "post-layout simulation", "5", "text through the reader", "chip alone; the weights' way from memory adds 0.18 J per token at 4 pJ per bit", beside=False, covers="chip without its external memory")
# ---- chips that hold a language model beside the arithmetic
chip("NorthPole, 16 cards, 3 x 10^9 weights", 2024, "12 nm", "SRAM beside the cores, digital", 672 / 28356, 3.0e9, "4-bit weights and cache", "measured silicon", "7", "text through the reader", "672 W of card power / 28,356 tokens per second for many users", covers="cards, cache on the chip")
chip("NorthPole, 84 cards in 6 servers, 8 x 10^9 weights", 2025, "12 nm", "SRAM beside the cores, digital", 10.0e3 / 10341, 8.0e9, "4-bit weights, 8-bit cache", "measured silicon", "7", "text through the reader", "10.0 kW measured for the servers", covers="whole servers")
chip("Taalas HC1, Llama 3.1 8B fixed in the chip", 2026, "6 nm", "read-only memory, digital", 250 / 17000, 8.0e9, "3- and 6-bit weights", "silicon; speed: maker's claim (a writer measured 15,000 to 16,000); power: two writers", "8", "pages through the reader", "250 W / 17,000 tokens per second for one user", covers="card, cache on the chip")
chip("hard-wired gpt-oss 120B, 16 chips", 2026, "5 nm", "weights in the wiring, digital", 1 / 36.0, 5.1e9, "4-bit weights", "post-layout, not silicon", "9", "two thirds of the text through the reader; 5.1 x 10^9 active weights: search excerpt of the model's maker", "36 tokens per joule for up to 216 users", covers="system with its memory stacks")
chip("resistive memory stacked on logic, LLaMA2-7B", 2026, "55 nm", "resistive memory on logic, digital", 0.12341, 7.0e9, "compressed weights", "chip (ISSCC)", "17", "search excerpt", "123.41 mJ per token with an LPDDR3 interface added by its authors", covers="chip and memory interface")
# ---- yardsticks
fa = 0.007e-12 / 8
rows.append(dict(name="Part III's adder tree in plain logic, 248 full adders per 32 products", year=2021, technology="7 nm", kind="arithmetic on published energies per operation", holds_weights_beside_the_arithmetic=False, precision="ternary x 8 bit", published="INT8 addition 0.007 pJ", J_per_ternary_product=[248 * fa / 32] * 2, J_per_token=[248 * fa / 32 * CEL] * 2, covers="additions alone", evidence="estimate from published energies", source="1", read="table through the reader", note="", label="design arithmetic on published energies"))
rows.append(dict(name="Part III's lane (7 lanes)", year=2026, technology="gain cells nobody has built", kind="model", holds_weights_beside_the_arithmetic=False, precision="ternary x 8 bit", published="29 to 39 fJ per multiply-accumulate at 300 K", J_per_ternary_product=[29e-15, 39e-15], J_per_token=[0.9e-3, 2.0e-3], covers="lanes alone; the weights' way from memory adds 0.18 J", evidence="in-model", source="Part III, Section 4.5 and Table T6", read="text", note="", label="external (Part III)"))
for nm, j, lab in (("graphics card RTX 5090, model of September (Part III)", 1.95, "external (Part III, Section 3.1)"), ("the same card with Ternary Bonsai 2.5, plain decoding, same power", 1.95 * 129.9 / 163, "inferred from the whitepaper's rate, p. 5"), ("the same with the multi-token head, same power", 1.95 * 129.9 / 312, "inferred from the whitepaper's rate, p. 7")):
    rows.append(dict(name=nm, year=2026, technology="graphics processor", kind="graphics processor", holds_weights_beside_the_arithmetic=False, precision="ternary weights", published="%.2f J per token" % j, J_per_ternary_product=[j / CEL] * 2, J_per_token=[j, j], covers="whole board with its memory", evidence="measured board energy" if j == 1.95 else "inferred", source="Part III, 3.1; whitepaper", read="text", note="", label=lab))
# ---- the units of this Part
M = json.load(open(os.path.join(HERE, "out", "machine9.json"), encoding="utf-8"))
clk = {t: 2 * R.P_ARM[t] * R.WIN * 8 for t in R.PS}
rows.append(dict(name="this Part: the arms' clock at the gates, perfect reader, lossless source", kind="model", technology="arms of Part VII", holds_weights_beside_the_arithmetic=True, precision="ternary x 8 bit", published="-", J_per_ternary_product=[clk["0.85"], clk["0.40"]], J_per_token=[clk["0.85"] * CEL, clk["0.40"] * CEL], covers="clock at the gates alone", evidence="kinetic program", source="machine9.py", read="-", note="0.85 ps ; 0.40 ps", label="design arithmetic (one program) on one kinetic program"))
rows.append(dict(name="this Part: the same from the supply of the best published source (0.2 %)", kind="model", technology="arms of Part VII", holds_weights_beside_the_arithmetic=True, precision="ternary x 8 bit", published="-", J_per_ternary_product=[clk["0.85"] / R.ETA, clk["0.40"] / R.ETA], J_per_token=[clk["0.85"] * CEL / R.ETA, clk["0.40"] * CEL / R.ETA], covers="clock alone", evidence="kinetic program and a published source", source="machine9.py", read="-", note="0.85 ps ; 0.40 ps", label="design arithmetic (one program) on published devices"))
g = {(r["friction_ps"], r["trimmed"]): r["targets"] for r in M["M3_versions"]["rows"] if r["version"] == "D4"}
for tr in (True, False):
    for tg in ("less than one wrong read per token", "Part III's line"):
        v = [g[(t, tr)][tg]["J_per_token_supply"] for t in R.PS]
        rows.append(dict(name="this Part: the unit with published parts, taps of 4, %s, %s" % (tg, "trimmed" if tr else "no trim"), kind="model", technology="arms of Part VII, published mixer, source, converter", holds_weights_beside_the_arithmetic=True, precision="ternary x 8 bit", published="-", J_per_ternary_product=[x / CEL for x in v], J_per_token=v, covers="reads and clock from the supply; no memory, no host", evidence="arithmetic", source="machine9.py", read="-", note="0.85 ps ; 0.40 ps", label="design arithmetic (one program) on published devices"))

get = lambda s: next(r for r in rows if r["name"].startswith(s))
for_m4 = {"NorthPole, 16 cards (silicon, measured), scaled": get("NorthPole, 16 cards")["J_per_token"][0], "Taalas HC1 (silicon, maker's claim), scaled": get("Taalas")["J_per_token"][0], "TOM (7 nm, simulated), scaled": get("TOM")["J_per_token"][0], "digital compute-in-memory macro, 3 nm, arithmetic alone, scaled": get("digital compute-in-memory compiler")["J_per_token"][1]}
unit = g[("0.85", True)]["less than one wrong read per token"]["J_per_token_supply"], g[("0.40", True)]["less than one wrong read per token"]["J_per_token_supply"]
existing = [r for r in rows if r["label"].startswith("published work") and r["evidence"].startswith(("measured", "silicon", "chip", "test chip"))]
OUT = dict(made_by="lane arch, second sitting, chips9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), first_line="Existing chips are better. Per token of 25.6 x 10^9 ternary products chips in silicon that hold a language model beside their arithmetic take %.2f to %.1f J, scaled; the unit with published parts takes %.1f / %.1f J (trimmed, less than one wrong read per token) before memory and host." % (
    min(r["J_per_token"][0] for r in existing if "per token at" in r["published"]), max(r["J_per_token"][1] for r in existing if "per token at" in r["published"]), *unit), scaling=__doc__, rows=rows, for_M4=for_m4, capacity=dict(name="Cerebras WSE-3", GB=44, cm2=462.25, times_the_model=44 / 5.93, source="10", read="search excerpts", note="weights beside the arithmetic on a wafer: exists; this Part's held weights need 205 to 356 cm2 for one model of 5.93 GB"),
           flash_density=dict(weights_per_mm2=4.8e6, cm2_for_the_model=CEL / 4.8e6 / 100, source="16"))
json.dump(OUT, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print(OUT["first_line"])
f = lambda a: ("%.3g" % a[0]) if abs(a[0] / a[1] - 1) < 1e-9 else "%.3g to %.3g" % (min(a), max(a)) if a[0] < a[1] or True else ""
for r in sorted(rows, key=lambda r: r["J_per_ternary_product"][0]):
    print("%-92s | %-14s | %-22s fJ | %-22s J | %s | %s" % (r["name"][:92], r["technology"][:14], f([x * 1e15 for x in r["J_per_ternary_product"]]), f(r["J_per_token"]), r["covers"][:44], r["evidence"][:46]))
print("WSE-3 holds %.1f times the model ; flash: %.0f cm2" % (OUT["capacity"]["times_the_model"], OUT["flash_density"]["cm2_for_the_model"]))
print(json.dumps(for_m4))
