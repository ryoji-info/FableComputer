# -*- coding: utf-8 -*-
"""paper9.py (lane arch, second sitting, M8): FOR_THE_PAPER.md from the stored numbers, at most 900 words with its table.
usage: PY_VENV -B -X utf8 paper9.py"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda *a: json.load(open(os.path.join(HERE, *a), encoding="utf-8"))
X, M, E, C = J("out", "extra9.json"), J("out", "machine9.json"), J("error_model2.json"), J("out", "chips9.json")
PS = ("0.85", "0.40")
two = lambda f: " / ".join(f(t) for t in PS)
idl = lambda v, w: two(lambda t: "%.2f" % X["ideal_reader"]["%s, %s" % (v, w)][t]["sum_J"])
P = lambda v, w, tr, t: X["published_parts"]["%s, %s, %s, less than one wrong read per token, %s ps" % (v, w, "trimmed" if tr else "no trim", t)]
pj = lambda v, w, tr=True: two(lambda t: "%.1f" % P(v, w, tr, t)["J_per_token"])
ts = lambda v, w, tr=True: two(lambda t: "%.0f" % P(v, w, tr, t)["tokens_per_s_at_253_W"])
fr = {(r["form"], r["version"], r["trimmed"], r["friction_ps"], r["input"]): r for r in M["M3_three_forms"]["rows"]}
ht = lambda w: two(lambda t: "%.0f" % fr[(w, "D4", True, t, "back to back")]["chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2"])
a8 = M["M3_A8"]["value"]
unit = lambda t: P("D4", "held", True, t)
chip = C["for_M4"]["Taalas HC1 (silicon, maker's claim), scaled"], C["for_M4"]["NorthPole, 16 cards (silicon, measured), scaled"]
rd = {(r["friction_ps"], r["trimmed"]): r["targets"]["less than one wrong read per token"]["J_per_token_supply"] for r in M["M3_versions"]["rows"] if r["version"] == "D4"}
saved = 5.668531648e9 * 32e-12
eq = two(lambda t: "%.2f" % (math.sqrt(2 / 3) / 10 ** (42.5 / 20) / {"0.85": 0.0409, "0.40": 0.0480}[t]))
T = f"""# For the paper: the machine in one table (lane arch, second sitting)

Design arithmetic (one program) unless a label says otherwise. Nothing is built, and the language model was not run. Two values with a stroke are for friction times of 0.85 / 0.40 ps. Energies are J per token at 32 k of context, 1-THz power counted at the supply (0.2 %).

| version | exact in the model? | energy, ideal reader | energy, published parts | tokens per second: bound of the memory; at the card's 253 W | area | tiers | missing |
|---|---|---|---|---|---|---|---|
| digital, weights held | yes (a) | {idl("D4", "held")} | {pj("D4", "held")}; without trim {pj("D4", "held", False)} | 1,219; {ts("D4", "held")} | 356 cm², 6.4 billion readers | 64 + 4 | (b) |
| digital, 16 requests per loading | yes (a) | {idl("D4", "in_between")} | {pj("D4", "in_between")} | 1,065; {ts("D4", "in_between")} | {ht("in between (16 requests)")} mm² for cooling | 1 | (b) |
| digital, weights swapped | yes (a) | {idl("D4", "swapped")} | {pj("D4", "swapped")} | 369; {ts("D4", "swapped")} | {ht("swapped")} mm² for cooling | 1 | (b) |
| analogue 2 bit, held | only with a trim | {idl("A2", "held")} | {pj("A2", "held")} | 1,219; {ts("A2", "held")} | as digital | 64 + 4 | (b), a holder of the trim |
| analogue, one slot per activation, held | no: {two(lambda t: "%.0f" % a8[t + " ps, fixed errors alone"]["trimmed"]["dB"])} dB at best | {idl("A8", "held")} | above 1,000 | 1,219; below 1 | as digital | 64 + 4 | (b), arms equal to {eq} % |
| graphics card, whole board | - | - | 1.95 (external); 1.55 and 0.81 for 2.5 (inferred) | 130; 163 and 312 | - | - | - |
| chips that hold their model, scaled | - | - | {chip[0]:.3f} (maker's claim), {chip[1]:.2f} (measured) (published work) | - | - | - | - |

(a) Four cells on one reader: 0 wrong of 4,096 reads in each of two codes at each friction time (in-model, two codes; arms at 353 K, ideal reader). This bounds the rate at 7 in 10,000. By a normal estimate less than one read per token is wrong with hot arms, with lane design's middle tolerances and without a trim.
(b) A 1-THz source that turns {two(lambda t: "%.1f" % (100 * next(r for r in M["M4_against_the_card"]["rows"] if r["against"].startswith("graphics card, 1.95") and r["friction_ps"] == t and r["trimmed"] and r["target"].startswith("less"))["parts"]["efficiency of the 1-THz source"]["alone"]))} % of its supply into waves (published 0.2 %), or mixers {two(lambda t: "%.0f" % next(r for r in M["M4_against_the_card"]["rows"] if r["against"].startswith("graphics card, 1.95") and r["friction_ps"] == t and r["trimmed"] and r["target"].startswith("less"))["parts"]["time per read"]["factor_alone"])} times faster at the same power, to equal the card alone.

## Three sentences

1. Weights can stay in the gates or be swapped, and four cells on one reader count without a wrong read (in-model, two codes).
2. With published parts one token costs {two(lambda t: "%.0f" % unit(t)["times_the_card_1_95"])} times the energy of a graphics card, because the oscillators of the 1-THz mixers take {two(lambda t: "%.0f" % (100 * unit(t)["share_of_the_oscillators"]))} % of it; chips that hold their model already need far less than the card (design arithmetic on published devices; published work).
3. Weights that stay save 5.67 GB of traffic per token, worth {saved:.2f} J, but the reads cost {two(lambda t: "%.0f" % (rd[(t, True)] / saved))} times that; stacking saves area and wires, no read and no joule (design arithmetic).

## Claims

| claim | label | file: key |
|---|---|---|
| energies, slots, tokens per second | design arithmetic on published devices | `result_arch2.json`: M3_energy_by_part, M8_numbers.published_parts |
| ideal reader | design arithmetic | `result_arch2.json`: M8_numbers.ideal_reader |
| 0 of 4,096; F 33.2 ; 34.3 / 24.2 ; 24.5 | in-model, two codes | `error_model2.json`: versions.D4.cases |
| less than one wrong read per token without a trim | normal estimate; kinetic and design program | `error_model2.json`: whole_budget |
| 34 / 33 dB | design arithmetic on lane design's budget | `result_arch2.json`: M3_A8 |
| 356 cm², 6.4 billion readers, 64 + 4 tiers | design arithmetic | `result_arch2.json`: M3_three_forms, M7 |
| heat of 100 W/cm² | assumption | `result_arch2.json`: M3_three_forms |
| 0.2 % at 0.86 THz | published work | `physics\\sources.md`: 31 |
| needed source, faster mixers | design arithmetic | `result_arch2.json`: M4_against_the_card |
| 1.95 J, 130 tokens/s | external | Part III, Section 3.1 |
| 163 and 312 tokens/s | published work | whitepaper, pp. 5, 7 |
| 0.047 and 0.20 J | published work, scaled (inferred) | `result_arch2.json`: M5; `sources.md`: 7, 8 |
| 5.67 GB | external | Part III, Section 3 |

Not to be claimed: that any version is faster, smaller or cheaper than what exists; that "exact" was counted at 10^10 reads.
"""
open(os.path.join(HERE, "FOR_THE_PAPER.md"), "w", encoding="utf-8").write(T)
words = [w for w in re.split(r"\s+", re.sub(r"[|]|-{3,}", " ", T)) if re.search(r"\w", w)]
print(T); print("words:", len(words))
