# Physics check, round 3

One subagent (Claude Opus 5.6), started 24 December 2026, 12:10 JST. Processor only.
**Fifth form, 12:51 JST. Some runs are still going on** (named in the table).

Words used here.
- "Hot arm": kinetic calculation (Boltzmann equation of electrons and holes). The electrons take up the clock's power and cool to the lattice (353 K) with a cooling time of 2.5 ps; the range is 1 to 5 ps. Programs `kin_ft.py` (round 2) and `kin3.py` (what round 3 adds).
- "Measured collision law": collision time 0.083 ps x 353 K / T. "Held": 0.083 ps at every temperature. The measured law is the central case.
- "Fluid": the model of the two codes, from the design subagent's table (`..\design\analogue_reference.json`).
- "As to be built": all lengths along the arm times 0.76.
- "Step": distance |y(1) - y(0)| of the outputs of the two bits. "Margin": half of the step; this is the distance of a level from the nearest threshold.
- "F": margin over noise.

## State of the work

| question | state |
|---|---|
| P1 levels between the bits in the hot arm | both friction times done; extra runs (cooling time changed by a tenth, held collision law) to come |
| P2 the strip as the adder of several arms | field calculation, noise, strip resistance done; runs with a strip that is not held are going on |
| P3 a read with several thresholds | done; runs with the cooling time and the clock changed by a tenth and by 3 % to come |
| P4 outer components, `outer_components3.json` | written, last 12:43:25; to be written once more at the end |

## P1. Levels between the bits in the hot arm

Answer.
- With 2.5 ps of cooling the hot arm has almost the fluid's curve u(lambda). The largest difference is 0.011 of the step at 0.85 ps and 0.027 at 0.40 ps.
- The heat mostly turns and scales the whole curve: by -22 degrees and 0.950 at 0.85 ps, by -6 degrees and 0.910 at 0.40 ps (both against the fluid). After the best turn and scale 0.008 and 0.025 of the step are left over.
- It bends the curve only when the electrons cool in 1 ps and the friction time is 0.85 ps: then 0.07 of the step is left over. An arm whose electrons stay at 353 K would differ more (0.13 left over at 0.85 ps, 0.05 at 0.40 ps). So the good agreement at 2.5 ps belongs to this temperature and these lengths; it is no general property of the arm.
- So one table that is measured on the hot arm does the job, bending included, as long as the cooling time and the clock stay as they were when the table was made.
- They must stay. Thresholds set once at 2.5 ps are wrong by 0.4 to 3.5 margins if the cooling time is 1 ps, and by 0.5 to 2.5 margins if it is 5 ps (ladders of several arms, table). More than 1 means a wrong level without any noise.

Evidence (`p1_levels.out`; runs `lev_076_85_p1`, `lev_076_40_p1`, `lev_076_85_iso`, `lev_076_40_iso`; arm A85, lengths times 0.76, clocks 0.185 and 0.255, nine levels, wall read of the last period before 10.6 ps).

| | 0.85 ps: cooling 1 ps | 2.5 ps | 5 ps | 0.40 ps: 1 ps | 2.5 ps | 5 ps |
|---|---|---|---|---|---|---|
| step | 0.587 | 0.579 | 0.534 | 0.450 | 0.391 | 0.348 |
| largest difference of u from the fluid's, in steps | 0.125 | 0.011 | 0.025 | 0.010 | 0.027 | 0.033 |
| rms difference, in steps | 0.080 | 0.007 | 0.015 | 0.006 | 0.016 | 0.020 |
| best map from the fluid: scale, turn | 0.978, -43.5 deg | 0.950, -21.9 | 0.857, -9.1 | 1.064, -21.4 | 0.910, -5.6 | 0.805, +2.9 |
| left over after that map, largest, in steps | 0.073 | 0.008 | 0.017 | 0.011 | 0.025 | 0.033 |
| electrons, mean, over the nine levels | 467 to 525 K | 567 to 650 K | 613 to 712 K | 518 to 578 K | 609 to 706 K | 661 to 766 K |

u(lambda) at 2.5 ps of cooling, lambda = 0, 1/8, ... 1:
- 0.85 ps, hot: -1.000 -0.879 -0.682 -0.416 -0.101 +0.235 +0.558 +0.824 +1.000; fluid: -1.000 -0.881 -0.689 -0.430 -0.119 +0.214 +0.535 +0.807 +1.000.
- 0.40 ps, hot: -1.000 -0.787 -0.543 -0.277 +0.001 +0.278 +0.544 +0.788 +1.000; fluid: -1.000 -0.786 -0.531 -0.249 +0.044 +0.331 +0.594 +0.820 +1.000.
- The curve rises everywhere in all six cases. The middle levels are the hottest (650 K at lambda 0.625, 0.85 ps).

Axis, zero and thresholds set once at 2.5 ps, then another cooling time. Largest shift of a level in margins; in brackets the smallest margin that is left (below 0: a wrong level without noise).

| ladder | 0.85 ps: 1 ps | 0.85 ps: 5 ps | 0.40 ps: 1 ps | 0.40 ps: 5 ps |
|---|---|---|---|---|
| 3 levels, two arms with one bit each | 0.41 (0.59) | 0.51 (0.49) | 1.00 (0.23) | 0.72 (0.28) |
| 4 levels, three arms | 0.61 (0.39) | 0.76 (0.24) | 1.50 (-0.27) | 1.09 (-0.09) |
| 8 levels, seven arms | 1.43 (-0.43) | 1.78 (-0.78) | 3.50 (-2.28) | 2.53 (-1.53) |
| 3 levels in one arm | 1.18 (-0.18) | 0.65 (0.35) | 1.19 (-0.19) | 0.72 (0.28) |
| 4 levels in one arm | 1.73 (-0.73) | 1.06 (-0.06) | 1.84 (-0.84) | 1.09 (-0.09) |
| 8 levels in one arm | 4.19 (-3.19) | 2.50 (-1.50) | 4.28 (-3.28) | 2.54 (-1.54) |

Electrons held at 353 K, against the fluid: largest difference 0.217 (0.85 ps) and 0.089 (0.40 ps) of the step; best map 0.810 at -56.5 degrees and 1.077 at -39.1 degrees; left over 0.126 and 0.052.

What one slot leaves for the next (arithmetic, not run): from the end of the clock to the end of the next read are 13.5 ps. After that 0.5 % of the heat is left with 2.5 ps of cooling and 6.7 % with 5 ps. The two bits differ by 50 to 105 K, so the bits of the slot before change the read by less than 0.02 margins per arm.

## P2. The strip as the adder of several arms
Answer.
- In the field calculation the strip adds the arms exactly and with equal weights. The field equation is linear, so for a fixed number of arms the sum is linear in every arm.
- What each arm gives falls with the number of arms, because every arm brings its own capacitance: 0.186 fF per arm as to be built. Without a load the strip shows the mean of the arms, not their sum.
- A strip that is held at a fixed potential gives a current instead: 0.1447 mA (peak, 1 THz) per unit of density of one arm, the same for every number of arms. The step between two levels is then 0.080 mA (0.85 ps) and 0.054 mA (0.40 ps). "Held" needs an input far below the reactance of the strip, which is 854 ohm divided by the number of arms.
- The thermal noise of the arms is no obstacle up to seven arms: F is 13 at 0.85 ps and 8.4 at 0.40 ps with the hot arms' noise.
- The noise of the receiver is the obstacle. With a published mixer and amplifier behind both strips, three arms reach F = 3.9 to 5.3 at 0.85 ps and 2.6 to 3.6 at 0.40 ps, for loads of 0.5 to 0.2 fF. Behind one strip it is 2.8 to 3.8 and 1.9 to 2.6.

Evidence, field calculation (`p2_field.py`, `p2_field.out`). Strip of 46 nm, slit of 8 nm, 5 nm above the sheet, arms side by side without space. mV on the strip per unit of density of one arm:

| load on the strip | n = 1 | n = 2 | n = 3 | n = 7 |
|---|---|---|---|---|
| none | 123.5 | 61.8 | 41.2 | 17.7 |
| 0.2 fF | 59.6 | 40.2 | 30.3 | 15.3 |
| 0.5 fF | 33.6 | 26.4 | 21.7 | 12.8 |
| 1.0 fF | 19.4 | 16.8 | 14.8 | 10.0 |
| the strip as a source at 1 THz | 854 ohm | 427 ohm | 285 ohm | 122 ohm |

- With the lengths as modelled (strip 60 nm, slit 10 nm): 145.9 / 73.0 / 48.6 / 20.9 mV without load and 43.2 / 33.3 / 27.1 / 15.6 mV with 0.5 fF. Held: 0.1926 mA per unit of density.
- 200 nm of space between two arms lowers these numbers by 3 to 16 %, because the strip also has capacitance over the space.
- The clock gate beside the strip puts 0.206 of its own voltage on the strip as to be built (0.146 as modelled) without load. This part is the same for all levels.

Evidence, noise (`p2_numbers.py`, `p2_numbers.out`). Step of the hot arms 0.556 (0.85 ps) and 0.375 (0.40 ps), 2.5 ps of cooling. Margin of a level on one strip in mV; F against the arms' own noise; F against arms, mixer (9.25 dB loss, round 2's source 20) and amplifier (0.75 mV in 70 GHz, round 2's Q6), both strips used:

| | n = 1 | n = 2 | n = 3 | n = 7 |
|---|---|---|---|---|
| 0.85 ps, margin with 0.2 / 0.5 / 1 fF | 16.6 / 9.3 / 5.4 mV | 11.2 / 7.3 / 4.7 | 8.4 / 6.0 / 4.1 | 4.3 / 3.5 / 2.8 |
| F, arms only (arms at 353 K / hot) | 44.6 / 34.4 | 31.5 / 24.3 | 25.7 / 19.8 | 16.9 / 13.0 |
| F, with mixer and amplifier, 0.2 / 0.5 / 1 fF | 10.3 / 6.0 / 3.5 | 7.0 / 4.7 / 3.0 | 5.3 / 3.9 / 2.6 | 2.7 / 2.3 / 1.8 |
| 0.40 ps, margin with 0.2 / 0.5 / 1 fF | 11.2 / 6.3 / 3.6 mV | 7.5 / 4.9 / 3.1 | 5.7 / 4.1 / 2.8 | 2.9 / 2.4 / 1.9 |
| F, arms only (arms at 353 K / hot) | 30.6 / 22.1 | 21.6 / 15.6 | 17.7 / 12.8 | 11.6 / 8.4 |
| F, with mixer and amplifier, 0.2 / 0.5 / 1 fF | 6.9 / 4.0 / 2.4 | 4.7 / 3.2 / 2.0 | 3.6 / 2.6 / 1.8 | 1.8 / 1.5 / 1.2 |

- A mixer without loss (2/pi of the wave) in front of the same amplifier gives 1.7 to 1.8 times these F.
- Current read into an input of 50 ohm, one strip: the margin carries 40 nW at 0.85 ps and 18 nW at 0.40 ps. Against the published mixer alone (2660 K, 70 GHz: 2.6 nW) F is 4.0 and 2.7; with the amplifier behind it 1.2 and 0.8.
- The noise of the arms is the plan's (F of the half adder at the nominal clocks, A3), taken per arm and raised by the square root of T / 353 K for the hot arm (inferred).

The same in the plan's unit for the noise of the stage, s_stage (spread of the set's reads at noise scale 1; `p2_stage.out`, arithmetic; both strips read):

| | two arms, 0.2 / 0.5 fF | three arms, 0.2 / 0.5 fF |
|---|---|---|
| published mixer and amplifier, as modelled | 3.5 / 5.2 spreads | 3.9 / 5.2 |
| the same, as to be built | 4.3 / 6.6 | 4.7 / 6.5 |
| F with it, 0.85 ps, hot arms as to be built | 7.0 / 4.7 | 5.3 / 3.9 |
| F with it, 0.40 ps, hot arms as to be built | 4.7 / 3.2 | 3.6 / 2.6 |

(0.40 ps: 4.4 / 6.7 and 4.8 / 6.7 spreads.) The plan runs its loops with 0 and 1 spread. A stage of published parts has four to seven.

The strip's own metal (`p2_line.py`, `p2_line.out`, arithmetic). A strip 46 nm wide and 20 nm thick has about 54 ohm per micrometre (resistivity 5e-8 ohm m, twice the bulk value and a little more, source 32). With a tap at the middle the arms' weights along the read's axis differ by less than 0.1 % for three arms and by up to 1.3 % for seven. With the tap at one end seven arms differ by 8 to 19 %, which moves a level by 0.4 to 0.8 margins. So a strip over seven arms needs its tap at the middle or a thicker metal.

## P3. A read with several thresholds

Answer.
- Published converters can tell the 3 and 4 levels of one read, at the margins of `one_read_limits.json`, at 35 to 130 gigasamples per second. Against the converter's own error F is 7 to 16 for 3 levels and 6 to 12 for 4 levels. For 8 levels F is only 3 to 6, and nothing is left for the noise of the receiver and for wrong settings. Converters with 5 effective bits and more at this rate use many slow converters in turn, so their answer comes many slots later (inferred). Inside one slot 8 levels cannot be told with a reserve.
- The reference phase has to be right within 7.5 / 5.0 / 2.2 degrees for 3 / 4 / 8 levels at 0.85 ps and within 4.9 / 3.3 / 1.4 degrees at 0.40 ps (fluid). The hot arms need nearly the same: 9.4 / 6.4 / 2.8 and 5.3 / 3.6 / 1.5 degrees. One degree is 2.8 fs. Jitter that the arms and the reference have in common does not count; the difference between their two paths does.
- The heat turns the direction of the read by 26 degrees (0.85 ps) and 30 degrees (0.40 ps). If this effect changes by a tenth after the calibration, the levels move by 0.11 / 0.16 / 0.37 margins at 0.85 ps and by 0.14 / 0.21 / 0.50 at 0.40 ps (3 / 4 / 8 levels). That is bearable for 3 and 4 levels. For 8 levels at 0.40 ps it uses up all of the half margin that a setting may use.
- A constant wave of the opposite phase makes the reference easy: it may then be wrong by 41 / 34 / 22 degrees. The few degrees do not vanish. They move to the constant wave itself, which has to stay right within about the same angles as the reference before (9.9 / 6.6 / 2.8 and 5.4 / 3.6 / 1.6 degrees). The gain is that this has to hold only between two places on one strip and not over the whole way to the mixer.
- A constant wave from outside does not follow the heat. Constant arms do, if half of their width is held at bit 0 and half at bit 1. A better use of the same number of arms: every arm gets a partner with exchanged clock halves that carries the opposite bit.
- It is a known technique in receivers near 200 GHz, in noise measurements and in circuits that add many cells on one line. I found no publication that does it at 1 THz.

**Converters and comparators.** After a mixer against the clock, n arms give n + 1 values with equal steps. A converter with E effective bits has the rms error (full scale)/(2^E sqrt(12)). With a full scale that just holds the levels (`p3_converter.out`, arithmetic):

| effective bits | 3 levels: F | 4 levels: F | 8 levels: F |
|---|---|---|---|
| 3.7 | 7.5 | 5.6 | 2.8 |
| 4 | 9.2 | 6.9 | 3.5 |
| 5.2 | 21 | 16 | 8.0 |
| needed for F = 5 / F = 7 | 3.1 / 3.6 bits | 3.5 / 4.0 bits | 4.5 / 5.0 bits |

F = 5 is about 6e-7 wrong decisions per read, F = 7 about 3e-12. The effective bits count the converter's own steps as an error. If a few comparators have their thresholds exactly between the levels, these steps are no error. The published data of sources 2, 3 and 4 then give F = 11 to 16, 8 to 12 and 4 to 6 for 3, 4 and 8 levels. Behind the mixer the signal stands nearly still for several ps, so the jitter of the comparators' own clock does not matter (inferred). If the converter has to hold the whole wave and not only the part along the axis, 0.3 to 0.7 bits more are needed at 0.85 ps and 0.9 to 1.3 bits more at 0.40 ps (hot arms; with the fluid's outputs up to 1.0 and 1.5 bits).

| published | rate | effective bits | input range | power | source |
|---|---|---|---|---|---|
| two 5-bit flash converters in turn, SiGe | 128 GS/s | 4 up to 32 GHz | not seen | 1.25 W | 2 |
| 64 successive converters in turn, CMOS | 90 GS/s | 5.7 at 6 GHz, 5.2 at 20 GHz | not seen | 667 mW | 1 |
| 4-bit flash, SiGe | 35 GS/s | 3.7 at 8 GHz, 3 at 11 GHz | 0.24 V | 4.5 W | 3 |
| 4-bit flash | 36 GS/s | 3.8, 3 at 20 GHz | not seen | not seen | 4 |
| 8-bit, CMOS | 56 GS/s | 5.2 to half the rate | not seen | not seen | 6 |
| sampling front end alone, SiGe | 225 / 240 / 258 GS/s | 5 / 4 / 3 up to 111 GHz | 0.6 V | not seen | 5 |
| sample-and-hold, InP | 50 GS/s | third-order intercept +17 dBm, up to 22 GHz | | not seen | 7 |
| track-and-hold, SiGe | 20 GHz of bandwidth | noise 0.5 mV rms at the output | | 1.3 W | 20 |
| one comparator, CMOS | 20 GHz clock | fit for 4 bits | not seen | 14 mW | 8 |

- The nearest published relatives of the read are receivers for signals with four levels, which have three thresholds. At 28 to 30 gigasymbols per second they make fewer than 1e-10 to 1e-12 errors (sources 17, 18). At 56 to 80 gigasymbols per second about 2e-4 to 5e-4 are published, and a code then corrects them (16, 19). The slot of 14.49 ps is 69 gigasymbols per second; the slot of 22 to 38 ps that round 2 found for a stage of published gates is 26 to 45. So a read with three thresholds is inside published practice at the longer slot and at its edge at 14.49 ps.
- Eight levels have been sent over fibre at 28 and 32 gigasymbols per second (33, 34); I saw no error rate.
- No abstract gives the input noise in mV of a comparator at 50 GHz or more. Asked and not found.
- Voltage: the four levels of three arms span 17 to 23 mV behind a published mixer at 0.85 ps and 11 to 16 mV at 0.40 ps (loads 0.5 and 0.2 fF). To fill 0.24 to 0.6 V a voltage gain of 10 to 53 (20 to 35 dB) is needed in front of the comparators.
- Power: 1.25 W for the 62 comparators of source 2 with their clock and logic is 20 mW for each. Two, three and seven thresholds then take about 40, 60 and 140 mW (inferred). That is less than the 1 W of the whole stage, but 600 to 1,000 times the clock power of the arms.
- The reader does not have to resolve the one period of the model. A mixer with 70 GHz of bandwidth behind it keeps 0.984 (0.85 ps) and 0.997 (0.40 ps) of the step, turns its direction by 1 degree and has 0.2 % of the slot before left. With 35 GHz it keeps 0.87 and 0.90, and 4 % of the slot before is left (`p3_band.out`, hot arms, wave by period).

**The reference phase** (`p3_reader.out`). Largest phase error that uses up half of the margin:

| | 3 levels | 4 levels | 8 levels |
|---|---|---|---|
| fluid, 0.85 ps | 7.5 deg, 20.7 fs | 5.0 deg, 14.0 fs | 2.2 deg, 6.1 fs |
| hot arm A85S, 0.85 ps | 9.4 deg, 26 fs | 6.4 deg, 17.7 fs | 2.8 deg, 7.7 fs |
| fluid, 0.40 ps | 4.9 deg, 13.5 fs | 3.3 deg, 9.1 fs | 1.4 deg, 3.9 fs |
| hot arm A85S, 0.40 ps | 5.3 deg, 14.8 fs | 3.6 deg, 9.9 fs | 1.5 deg, 4.3 fs |

- The fluid's numbers repeat those of `one_read_limits.json`: passed.
- Random jitter between arms and reference that alone leaves F = 7, hot arm A85S: 7.9 / 5.3 / 2.3 fs rms (0.85 ps) and 4.3 / 2.9 / 1.2 fs (0.40 ps).
- Published clocks near 10 to 100 GHz have 33 to 68 fs rms of jitter (sources 23 to 25), which is 12 to 24 degrees at 1 THz. This would be too much between arms and reference. But both come from the same wave, so only what the two paths do not share counts.
- One degree is 0.83 um of path in vacuum and 0.42 um in a line with index 2 (arithmetic). In a published coherent receiver whose reference comes from the same source, a second wave runs through the same paths and shows their drift; 1 to 2 um are left, that is 1.2 to 2.4 degrees at 1 THz (source 31). A line of 0.1 mm on a chip should drift far less than a set-up on a table (not checked; no measurement at 1 THz found).
- The size of the wave (clock amplitude) may be wrong by 23 / 15 / 6.5 % for 3 / 4 / 8 levels.

**The heat's turn, calibrated once, then changed by a tenth** (`p3_drift.out`, arm A85 as to be built). The heat turns bit 0 by 18.2 and bit 1 by 15.1 degrees at 0.85 ps, and by 13.9 and 22.8 degrees at 0.40 ps. Largest shift of a level in margins:

| | 3 levels | 4 levels | 8 levels |
|---|---|---|---|
| 0.85 ps, the whole effect a tenth larger | 0.11 | 0.16 | 0.37 |
| 0.85 ps, only the turn a tenth larger | 0.10 | 0.14 | 0.33 |
| 0.40 ps, the whole effect a tenth larger | 0.14 | 0.21 | 0.50 |
| 0.40 ps, only the turn a tenth larger | 0.22 | 0.33 | 0.76 |
| with arms that have exchanged clock halves, all four cases | up to 0.04 | up to 0.07 | up to 0.15 |

**The constant wave of the opposite phase** (`p3_reader.out`, `p3_constant.out`; hot arms A85S as to be built).
- Most of the read is indeed common to all levels: 0.40 per arm across the axis at 0.85 ps and 0.49 at 0.40 ps, against a margin of 0.28 and 0.19.
- Range: the largest size of the wave over the allowed error falls from 7.2 / 10.9 / 25.4 to 4 / 6 / 14 at 0.85 ps and from 11.3 / 17.0 / 39.7 to the same at 0.40 ps. That is 0.9 and 1.5 bits less for a receiver that holds the whole wave. A receiver that looks only along the axis gains nothing. The voltages are small in any case: at most 48 mV on a strip under three arms with 0.2 fF.
- A constant wave from the clock line: on the strip it has to come 104 degrees (0.85 ps) or 128 degrees (0.40 ps) after the clock voltage of the gate half beside it, so a capacitor alone does not do it. If a tenth of the common part is left (20 dB of cancellation), the reference is already ten times as tolerant. Published cancellers reach 30 to 45 dB (sources 11, 14).
- An arm held at fixed levels gives the opposite phase if the two halves of its clock gate are exchanged. By the mirror symmetry its output is exactly minus that of a normal arm. The clock lines or the strips then have to cross between the arms. The part of the clock that gets onto the strip directly (0.11 of the gate voltage with three arms and 0.5 fF) is cancelled too.

What it costs, for three arms at 0.85 ps with 0.5 fF on the strip (`p3_constant.out`, all cases there):

| form | arms | clock power | noise of the arms | margin on the strip | F with mixer and amplifier | follows the heat |
|---|---|---|---|---|---|---|
| plain | 3 | 62 uW | 1 | 6.0 mV | 3.9 | no |
| constant wave from the clock line | 3 | 62 uW | 1 | 6.0 mV | 3.9 | no |
| constant arms at the middle level, 0.70 per arm | 5.1 | 124 uW | 1.30 | 4.4 mV | 2.8 | no (as bad as plain) |
| constant arms, half at bit 0 and half at bit 1 | 6 | 125 uW | 1.41 | 4.0 mV | 2.5 | yes |
| pairs: every arm with a partner at the opposite bit | 6 | 125 uW | 1.41, step x 2 | 7.9 mV | 5.1 | yes |

- With constant arms held half and half, a cooling time of 1 or 5 ps in place of 2.5 ps moves the levels of three arms by 0.10 and 0.27 margins (A85S, 0.85 ps) and by 0.38 and 0.35 margins (0.40 ps). Plain: 0.61, 0.74, 1.56, 1.09.
- The same finding is published for circuits that add many cells on one line: taking a constant away afterwards leaves every cell with a large current and its error, while pairs of cells double the signal and raise the errors by the square root of 2 only (source 28). A converter of 2026 cancels the common current in front of it and saves two to three bits (source 29).
- Known in receivers: a reference of nearly the same size and the opposite phase makes the carrier 30 to 40 dB smaller before the amplifier (11, 12); a tunable canceller on the chip at 140 to 220 GHz (13); more than 45 dB in a radar (14); radios that send and receive at the same frequency (15). At 88 to 136 GHz differential feeding gives 35 dB and a canceller on the chip 20 dB more, over a bandwidth of 2 GHz (35). The slot of 14.49 ps needs about 70 GHz. A canceller that follows its set point slowly is therefore no pattern for the arms; a constant wave that starts and stops with the same clock and runs an equal path is (inferred).

## P4. The outer components

Answer.
- The strip-read arm needs 104 mV (0.85 ps) and 151 mV (0.40 ps) on each half of its clock gate. That is 1.4 and 1.5 times the voltage of A85. Its clock gate is shorter, so it takes nearly the same power: 17 to 25 uW and 24 to 45 uW per arm.
- As to be built, one strip sees a difference of 33 / 19 mV between the bits at 0.85 ps and of 22 / 13 mV at 0.40 ps, with 0.2 / 0.5 fF of load.
- A gate of three arms takes 62 uW (0.85 ps) or 103 uW (0.40 ps) of clock power with random bits. One level is 17 / 12 mV and 11 / 8 mV on the strip for 0.2 / 0.5 fF.
- A stage that writes back has 2.0 ps between the end of the read and the start of the edge. It needs a voltage gain of 21 to 31 (0.85 ps) or 30 to 46 (0.40 ps) and has to deliver 1.25 fC to the inner S gate within 1.48 ps.
- The arms use about 1 fJ per operation: 0.81 to 1.13 fJ for two arms, 1.22 to 1.69 fJ for three. A stage of published electronics uses 22 to 38 pJ per decision, 13,000 to 47,000 times as much.

`outer_components3.json` holds all keys of round 2's file unchanged and the new ones: arm_A85S_with_strips, strip_over_several_arms, gate_of_three_arms, stage_that_writes_back, energy_per_operation, reader_with_several_thresholds, notes_round_3.

Arm A85S, 2.5 ps of cooling, measured collision law; in brackets the range over 1 to 5 ps and both laws:

| | 0.85 ps, clock 0.260, as to be built | as modelled | 0.40 ps, clock 0.375, as to be built | as modelled |
|---|---|---|---|---|
| clock voltage on each half, peak | 104.4 mV | 104.4 mV | 150.6 mV | 150.6 mV |
| clock power of one arm, bit 0 | 16.7 uW (14.8 to 20.0) | 9.1 | 23.9 (21.9 to 27.9) | 18.1 |
| clock power of one arm, bit 1 | 24.9 uW (19.0 to 27.6) | 29.0 | 44.8 (41.3 to 44.8) | 43.9 |
| electrons, mean, bit 0 / bit 1 | 568 / 619 K | 467 / 607 K | 624 / 726 K | 546 / 685 K |
| electrons, hottest place, bit 0 / bit 1 | 672 / 715 K | 536 / 735 K | 722 / 829 K | 626 / 806 K |
| wave for unequal bits at the strip | 0.556 (0.454 to 0.559) | 0.280 | 0.375 (0.317 to 0.435) | 0.213 |
| difference of the bits, strip not held, 0 / 0.2 / 0.5 / 1 fF | 68.6 / 33.1 / 18.6 / 10.8 mV | 40.9 / 20.9 / 12.1 / 7.1 | 46.3 / 22.3 / 12.6 / 7.3 | 31.1 / 15.9 / 9.2 / 5.4 |
| for comparison A85, as to be built: clock voltage, power | 74.3 mV, 16.7 / 23.7 uW | | 102.4 mV, 21.9 / 39.0 uW | |
| its wave for unequal bits (wall read) | 0.579 | | 0.391 | |

(`p4_components.out`; runs `runs_a85s_*`, `runs_a85_*`.)

Several arms on one read, as to be built, 2.5 ps of cooling, random bits (`outer_components3.json`; arms side by side; step on one strip that is not held, peak):

| | gate of three arms, 0.85 ps | 0.40 ps | accumulator, two arms, 0.85 ps | 0.40 ps |
|---|---|---|---|---|
| clock power (range over the bits) | 62 uW (50 to 75) | 103 uW (72 to 134) | 42 uW (34 to 50) | 69 uW (48 to 90) |
| one level on the strip, 0 / 0.2 / 0.5 / 1 fF | 22.9 / 16.8 / 12.1 / 8.2 mV | 15.4 / 11.4 / 8.2 / 5.5 | 34.3 / 22.3 / 14.7 / 9.3 | 23.1 / 15.1 / 9.9 / 6.3 |
| the same as a current into a held strip | 0.080 mA | 0.054 mA | 0.080 mA | 0.054 mA |
| largest wave on the strip, 0.2 / 0.5 fF | 46 / 33 mV | 48 / 35 mV | 40 / 27 mV | 43 / 28 mV |
| voltage gain up to the step of the inner S gate, 0.2 / 0.5 fF | 27 / 38 | 40 / 56 | 21 / 31 | 30 / 46 |
| energy of the clock / of the S gates / sum | 0.72 / 0.50 / 1.22 fJ | 1.20 / 0.50 / 1.69 fJ | 0.48 / 0.33 / 0.81 fJ | 0.80 / 0.33 / 1.13 fJ |
| power of the arms at one operation per 14.49 ps | 84 uW | 117 uW | 56 uW | 78 uW |

The S gates (sizes and charges of round 2, as to be built):
- One arm that changes its bit: the inner gate moves by 459 mV and takes 1.25 fC; each outer gate moves by 298 mV the other way and takes 0.145 fC. The mean current in the edge of 1.48 ps is 0.85 mA for the inner gate and 0.10 mA for each outer gate. With an edge of cosine form the peak is 1.33 mA and 0.31 mA for the two outer gates together. Energy 0.33 fJ.
- Three arms that all change: 4.62 fC and 3.13 mA (sum of the sizes).
- The stage that writes back sets one arm only, so it has to drive one inner gate (158 or 617 mV above the side contact) and one line for the two outer gates (617 or 319 mV).

Times (from the plan's slot, 1 unit = 0.2472 ps): the read ends at 10.60 ps, the clock goes off at 11.6 ps, the levels start to change at 12.61 ps, the slot ends at 14.49 ps. So 2.01 ps are left for the decision. Round 2 found 9 to 26 ps for a stage of published gates (7 or 8 gate delays). The arm is not what limits the slot; the stage is. With such a stage the slot is 22 to 38 ps.
## What I would change in the plan

I followed the plan as it is. These are proposals, none of them run in the two codes.

1. **Pairs in place of a constant wave from outside** (2.2, 2.3 and the design's D4). Give every arm a partner on the same strip with exchanged clock halves and the opposite bit. The common part and the clock's own share on the strip vanish, the step doubles, and the thresholds follow the heat. Price: twice the arms, the clock power and the S gates, and lines that cross. If the partner cannot get the opposite bit, hold constant arms half at bit 0 and half at bit 1, not at the middle level.
2. **Noise of the stage** (2.3). s_stage = 0 and 1 is quieter than any receiver of published parts that I know. I would add 4 and 7.
3. **The strip's tap** at the middle of the strip for more than three arms.
4. **Eight levels in one read** (K1): the arms can do it, a reader inside the slot cannot, at least not with published converters. I would call seven arms a statement about the arms and three arms the largest gate with a reader.
5. **Thresholds** have to be set on the hot arms in their final use, and set again when the clock or the chip's temperature changes. An arm pair with fixed bits beside the gate could serve as the reference for this (idea, not calculated).

## Checks of what was taken over

- The 16 files copied from round 2 have the same SHA-256 as the originals (12:12:43): passed.
- The program gives round 2's numbers again: A85 x 0.76, 0.85 ps, cooling 1 / 2.5 / 5 ps: step 0.5874 / 0.5794 / 0.5345, equal to round 2 in every printed digit (`runs_a85_076_85_p1.out`): passed. The same at 0.40 ps: 0.450 / 0.391 / 0.348 (`runs_a85_076_40_p1.out`): passed.
- Field calculation, one arm, strip of 60 nm: 145.94 / 74.76 / 43.18 / 25.34 mV, equal to round 2 (`p2_field.out`): passed.
- Electrons held at 353 K, 0.85 ps: 120.6 and 56.9 degrees, as in round 2 (`lev_076_85_iso.out`): passed.

## Not done (so far)

The arms under a strip that is not held; the runs with the cooling time and the clock slightly changed; end checks.

## Rule breaks

None so far.
