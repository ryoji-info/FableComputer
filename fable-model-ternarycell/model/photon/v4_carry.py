# -*- coding: utf-8 -*-
"""v4_carry.py (lane photon, Part VIII): V4, light that carries reads which electronics have decided (the cloud record's item 3), against the traffic and the energy by part of lane arch's second sitting.
Label: design arithmetic (one program) on published links and on the lanes' counts.  Bits per token = what would have to be carried ; J = bits x published energy per bit.
written: v4_carry.json ; usage: PY_VENV -B -X utf8 v4_carry.py > v4_carry.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..")
J = lambda *p: json.load(open(os.path.join(MOD, *p), encoding="utf-8"))
A2, W = J("arch2", "result_arch2.json"), J("arch", "out", "work8.json")
PROD = W["totals"]["ternary_macs_per_token"]
OUTS, INS = W["totals"]["output_values"], W["totals"]["input_values_per_matrix_use"]
rows = {r["context"]: r for r in A2["M6"]["rows"]}
say = lambda *a: print(*a)
OUT = dict(what="V4: light for decided reads", made_by="lane photon, v4_carry.py", label="design arithmetic (one program) on published links", time=time.strftime("%Y-%m-%d %H:%M:%S"))
say(OUT["what"], OUT["time"])

bits_row = math.ceil(math.log2(2 * 16 * 128 + 1))                             # one sum of 16 products of a trit and an 8-bit value
STREAM = {
    "results of all taps of 4 cells (3 bits each): the unit as it now stands": PROD * 8 / 4 * 3,
    "results of rows of 16 decided as one count (5 bits each): the record's": PROD * 8 / 16 * 5,
    "one sum per row of 16 and activation (%d bits), behind the unit's own adders" % bits_row: PROD / 16 * bits_row,
    "one sum per output of a matrix (16 bits)": OUTS * 16,
    "the activations into the matrices (8 bits)": INS * 8,
    "between the tiers along the zigzag (0.66 MB)": A2["M7"]["zigzag_MB_per_token"] * 8e6,
    "memory traffic at 32 k, weights held": rows["32k"]["traffic_held_GB"] * 8e9,
    "memory traffic at 32 k, weights swapped": rows["32k"]["traffic_swapped_GB"] * 8e9,
}
LINK = {                                                                      # J per bit, what it is (sources.md)
    "charging the modulator alone, 1.6 to 2 fJ (what the record takes; no link)": (1.6e-15, 2e-15),
    "a measured short link, transmitter and receiver, 0.12 pJ, without laser, tuning, serialiser, clock (no. 7)": (0.12e-12, 0.12e-12),
    "the same with that paper's projections for laser and tuning, 0.24 to 0.57 pJ (no. 7)": ((50 + 70 + 47 + 71) * 1e-15, (50 + 70 + 175 + 274) * 1e-15),
    "1 pJ (the record's estimate)": (1e-12, 1e-12),
    "a complete optical chiplet, 5 pJ (maker's claim, no. 9)": (5e-12, 5e-12),
    "for comparison: a wire, measured link of 1.2 mm on a chip, 0.19 pJ (no. 10)": (0.19e-12, 0.19e-12),
}
tab = []
for s, b in STREAM.items():
    r = dict(stream=s, bits_per_token=b, GB_per_token=b / 8e9, J={k: [x * b for x in v] for k, v in LINK.items()})
    tab.append(r)
    say("- %-78s %.3g bits = %.4g GB per token" % (s, b, b / 8e9))
    for k, v in r["J"].items():
        say("       %-108s %s J" % (k, "%.3g" % v[0] if v[0] == v[1] else "%.3g to %.3g" % tuple(v)))
OUT["table"] = tab
OUT["links_J_per_bit"] = {k: list(v) for k, v in LINK.items()}

# against the second sitting's energy by part
E = [e for e in A2["M3_energy_by_part"]["rows"] if e["version"] == "D4" and e["weights"] == "held" and e["trimmed"] and e["target"].startswith("less")][0]["friction"]
ES = [e for e in A2["M3_energy_by_part"]["rows"] if e["version"] == "D4" and e["weights"] == "swapped" and e["trimmed"] and e["target"].startswith("less")][0]["friction"]
tap = STREAM["results of all taps of 4 cells (3 bits each): the unit as it now stands"]
unit_um = math.sqrt(256 * 1.39102)
wire = 0.19e-12 / 1.2                                                         # J per bit and mm, link included
adders = E["0.85"]["from_the_supply"]["adders"]
cmp_ = dict(sum_J={t: E[t]["sum_supply"] for t in E}, before_the_decision_J={t: E[t]["from_the_supply"]["arms' clock"] + E[t]["from_the_supply"]["oscillators of the mixers"] + E[t]["from_the_supply"]["amplifiers"] + E[t]["from_the_supply"]["converters"] for t in E}, converters_J=E["0.85"]["from_the_supply"]["converters"], adders_J=adders, memory_held_J=E["0.85"]["from_the_supply"]["memory traffic"], memory_swapped_J=ES["0.85"]["from_the_supply"]["memory traffic"],
            tap_results_over_memory_traffic_held=tap / STREAM["memory traffic at 32 k, weights held"], unit_edge_um=unit_um, wire_J_per_bit_mm=wire, tap_results_by_wire_over_one_unit_J=tap * wire * unit_um * 1e-3,
            light_projected_link_over_wire_for_the_tap_results=[x * tap / (tap * wire * unit_um * 1e-3) for x in LINK["the same with that paper's projections for laser and tuning, 0.24 to 0.57 pJ (no. 7)"]],
            distance_from_which_light_pays_mm={"0.12 pJ": 0.12e-12 / wire, "0.24 pJ": 0.238e-12 / wire, "0.57 pJ": 0.569e-12 / wire, "1 pJ": 1e-12 / wire, "5 pJ": 5e-12 / wire})
sums = STREAM["one sum per output of a matrix (16 bits)"] + STREAM["the activations into the matrices (8 bits)"]
tier = 10 * math.sqrt(A2["M7"]["cm2_per_tier"])
cmp_.update(tier_edge_mm=tier, sums_and_activations_bits=sums, by_wire_across_a_tier_J=sums * wire * tier, by_light_J=[sums * x for x in (0.238e-12, 0.569e-12, 5e-12)])
mem_h, mem_s = STREAM["memory traffic at 32 k, weights held"], STREAM["memory traffic at 32 k, weights swapped"]
cmp_["memory_at_most"] = dict(note="upper bound: the whole 4 pJ per bit of the memory replaced by a projected optical link; it cannot be, because reading the memory's cells stays", saved_held_J=mem_h * (4e-12 - 0.238e-12), saved_swapped_J=mem_s * (4e-12 - 0.238e-12), share_of_the_sum_held={t: mem_h * (4e-12 - 0.238e-12) / E[t]["sum_supply"] for t in E}, share_of_the_sum_swapped={t: mem_s * (4e-12 - 0.238e-12) / ES[t]["sum_supply"] for t in E})
OUT["against_the_second_sitting"] = cmp_
say("\nthe second sitting (weights held, trimmed, less than one wrong read per token): sum %.2f / %.2f J ; of it before and in the decision %.2f / %.2f J ; converters %.3f, adders %.5f, memory %.3f (swapped %.3f) J" % (cmp_["sum_J"]["0.85"], cmp_["sum_J"]["0.40"], cmp_["before_the_decision_J"]["0.85"], cmp_["before_the_decision_J"]["0.40"], cmp_["converters_J"], adders, cmp_["memory_held_J"], cmp_["memory_swapped_J"]))
say("the results of the taps are %.1f times the memory traffic of the held version ; a unit is %.1f um wide: by wire inside it %.2g J per token, by a projected optical link %.0f to %.0f times that ; the adders they feed take %.2g J" % (cmp_["tap_results_over_memory_traffic_held"], unit_um, cmp_["tap_results_by_wire_over_one_unit_J"], *cmp_["light_projected_link_over_wire_for_the_tap_results"], adders))
say("light pays from a distance of (wire: %.2f pJ per bit and mm, link included; own division, taken as proportional to the length): %s" % (wire * 1e12, ", ".join("%s per bit: %.1f mm" % x for x in cmp_["distance_from_which_light_pays_mm"].items())))
say("sums and activations between the matrices: %.3g bits ; across a tier of %.0f mm by wire %.2g J, by light %.2g to %.2g J (projected link), %.2g J (5 pJ)" % (sums, tier, cmp_["by_wire_across_a_tier_J"], *cmp_["by_light_J"]))
say("memory's way at most (all of its 4 pJ per bit replaced, which is not possible): saves %.3f J held (%.1f / %.1f %% of the sum), %.3f J swapped (%.1f / %.1f %%)" % (cmp_["memory_at_most"]["saved_held_J"], 100 * cmp_["memory_at_most"]["share_of_the_sum_held"]["0.85"], 100 * cmp_["memory_at_most"]["share_of_the_sum_held"]["0.40"], cmp_["memory_at_most"]["saved_swapped_J"], 100 * cmp_["memory_at_most"]["share_of_the_sum_swapped"]["0.85"], 100 * cmp_["memory_at_most"]["share_of_the_sum_swapped"]["0.40"]))
json.dump(OUT, open(os.path.join(HERE, "v4_carry.json"), "w", encoding="utf-8"), indent=1)
say("\nwritten", time.strftime("%Y-%m-%d %H:%M:%S"))
