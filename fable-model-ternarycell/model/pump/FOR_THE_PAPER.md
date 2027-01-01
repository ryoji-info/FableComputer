# For the paper: Part IV's pumped pair in place of the electronic read chain (lane pump)

One program and arithmetic; nothing is built. Two values with a stroke: friction times of 0.85 / 0.40 ps. Energies: J per token, weights held, 32 k of context, less than one wrong read per token (normal estimate), arms trimmed, memory and host included.

| account | taps of 4 cells | taps of 2 cells |
|---|---|---|
| electronic chain, 1-THz source of 0.2 % (published) | 7.1 / 14.4 | 5.4 / 9.4 |
| pumped pairs as clock source and reader, pump source without loss | 0.16 / 0.26 | 0.13 / 0.14 |
| – of it pairs and latches | 0.08 / 0.18 | 0.05 / 0.05 |
| the same, published kind of pump source (0.8 × 10⁻⁶) | 1,110 / 3,880 | 380 / 910 |
| pairs as reader only, published kind of pump source | 450 / 1,350 | 43 / 280 |
| pump source at which a token costs 1.95 J (graphics card) | 0.05 / 0.18 % | 0.017 / 0.04 % |
| slots per read: pairs; electronic chain | 4 / 8; 6 / 12 | 2 / 2; 2 / 4 |

| place of the pair | in the model | missing |
|---|---|---|
| source of the signed bursts | one pair feeds 3 / 2 cells with 1.3 / 1.6 % of its direct power; the data choose its phase with 0.11 mA | step-down, data on the seed at 1 THz |
| reader of a tap | one threshold per decision; damping, supply and pump set for the arms; 0 of 260,000 taps read wrongly | reference waves; 0.2 to 0.6 fF for wires |
| hop between tiers | one sign, yes; a number, no | sum, scale and curve stay electronic |
| all | – | pump source at 2.15 THz (0.01 to 0.18 mW per pair; a chip gives 0.6 µW near 2 THz); a pair that such a pump holds on two phases; its diode |

## Three sentences

1. The pumped version needs a source at 2.15 THz that does not exist, and with the published kind of source a token would cost 70 to 270 times as much as with the electronic chain.
2. With a pump that cost nothing, the pairs would do the work of mixers, oscillators and 1-THz source for 0.13 to 0.26 J per token in place of 5.4 to 14.4; a pump source of 0.017 to 0.18 % would equal the graphics card.
3. The pump does not take the adding out of the electronics: even with a free pump the pairs and latches take 270 to 1,010 times the energy of Part III's adder tree in 7-nm logic.

## Claims

Source file `result_pump.json` unless said; the key is the table's name there.

| claim | label | key |
|---|---|---|
| energies, slots, efficiency for 1.95 J | design arithmetic, one program | U4_table; reader only: U4_places |
| electronic chain | design arithmetic on published devices | `arch2\result_arch2.json`: M3_versions |
| taps read wrongly (counts; bound about 10⁻⁴) | in-model, one program | U3_points_of_the_unit |
| cells per pair, share of direct power | in-model, one program (kinetic arm and pair); ideal step-down | U2_line_with_kinetic_arms_85, _40 |
| 0.11 mA | in-model, one program | U2_pair_as_source_of_a_clock_line |
| pair set for the arms | in-model, one program (kinetic arm and pair) | U2_reader_with_kinetic_arms_85, _40 |
| room for wires | field calculation (physics) and arithmetic | U4_table |
| pump power per pair | Part IV's arithmetic on in-model currents | U4_table, U4_pump_of_line_pairs |
| 0.6 µW; 0.8 × 10⁻⁶ (at 3.4 THz) | published work | Part IV [34], [33] |
| 0.2 % (at 0.86 THz) | published work | `physics\sources.md` 31 |
| 1.95 J | external | Part III, 3.1 |
| pair, pump, missing diode and effect | external | Part IV, 5, 6, 11.5, 1.5 |
| adder tree 0.174 mJ | design arithmetic on published energies | arch2, Table 9 |

Not to be claimed: that a pumped pair exists or was built; that the unit then beats a graphics card; that two models found the counts. Part IV's Section 6.3 (0.006 mW given back to the pump) reads 0.022 mW taken, over whole periods.
