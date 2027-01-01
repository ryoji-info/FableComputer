**Table 2. Part IV's 1-THz-class pair as Part IV has it (U1)** [external, Part IV, with the section; the last two lines are this lane's]

| item | value | where in Part IV |
|---|---|---|
| circuit | two tunnelling diodes on one supply node, each on one end of a centre-tapped inductor with a grounded tap; the ends swing against each other; the phase of the swing is the bit | 5.1, Figure R1 |
| diode, each | peak 6.35 mA, valley 2.85 mA, 0.55 V between them; 0.52 fF; delay 21 fs; contact 12 Ω (delay, contact and shape of the curve assumed) | Tables R3, R21 |
| tank, per half | 3.35 fF, of which 2.83 fF is metal; 5.5 pH; damping 9.3 Ω for a quality factor of 4, on purpose | Tables R3, R21 |
| bias | 0.94 V; without a pump the pair is silent below 0.97 V and rings by itself from 0.97 to 1.14 V | 6.1, Table R4 |
| pump | on the supply, at 2.152 THz, twice the carrier of 1.076 THz; 235 mV = 25 % of the supply; 6.1 mA, almost all of it reactive (0.72 mVA) | 6.3, 11.6 |
| real pump power per pair | 0.07 to 0.15 mW through a resonant feed with a quality factor of 10 to 5 | 2.4, 11.6 (its arithmetic) |
| level; own power | 193 mV per half; 10.5 mA while on; 7.2 mW on the mean with the supply on for 0.75 of a 14.5-ps slot: 0.10 pJ per pair and slot | 6.3, 12.1 |
| settling | on its two phases at most about 10 ps after the seed ends in the 225-GHz design, so about 2 ps in this one (divided by 4.78) | 6.1 |
| seed in its logic | 0.4 mA at the carrier, in line with the pump's axis; how small a seed may be was not asked | Table R3; 14, Table R26 |
| noise | thermal at 353 K and full shot noise, assumed; shot noise up to 6.6 times full was measured at 77 K | 5.5, 9.5 |
| counts | rows, adders and stored bits: at the noise of this cell no wrong addition of 992 at the operating point with a 3 % spread; with nine spreads at once 7 of 256 draws fail | 11.3, Table R22; 8.5 |
| missing: the pump's source | near 2 THz a chip gives 0.6 µW at 2.06 THz and 0.4 µW at 1.92 THz, 170 to 250 times short of 0.1 mW per pair; a multiplier chain off the chip gives 60 µW at 1.95 THz; the laser kind has a wall plug of 0.8 × 10⁻⁶ (at 3.4 THz) | 11.6, 12.1 |
| missing: the effect itself | no tunnelling diode was found that is pumped at twice its frequency and settles on two set phases; no locking data near 1 THz | 1.5, 3, 11.6 |
| missing: the diode | 3.3 to 5 times the peak current per capacitance of the fastest published one; the contact at or beyond the best reported | 11.5 |
| this lane: the released program again | `r1_pair.py` from a copy: 63 of 63 entries equal, the output equal byte for byte (largest difference 0) [in-model, one program] | `u1_r1_rerun.out` |
| this lane: a slip | Section 6.3 says that the pair gives 0.006 mW back to the pump. It was read over 23.67 pump periods, and direct current leaked in. Over whole periods the same run gives 6.26 mA and 0.022 mW taken from the pump [in-model, one program] | `t_pumpread.json` |
