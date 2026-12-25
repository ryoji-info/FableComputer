# -*- coding: utf-8 -*-
"""The places of Part VI's text that speak about the ends of the cell, the gap between the two codes or the number of conditions (G1), and what the numbers say about each (G4).
Subagent "gap", 23 December 2026.   places_table.py prints the table in Markdown; gap_json.py puts the same list into gap.json.
Every entry: line of part6.md (or file of the package), what it says, verdict, what is wrong or missing, what should stand there."""

R, H, W, O = "right", "half right", "wrong", "open"
P = []


def add(line, says, verdict, wrong, instead):
    P.append(dict(no=len(P) + 1, line=str(line), says=says, verdict=verdict, wrong=wrong, instead=instead))


# ------------------------------------------------------------------------------------------------ abstract and model
add("25 (abstract)", "\"All these runs set one boundary condition too many at the source end of the cell while fluid flows out there.\"", R,
    "Nothing.", "Stays.")
add("25 (abstract)", "\"With the right number the waves and the fluid speeds of the two codes agree to about 2 %, and neither half adder gave a wrong output up to twice thermal noise\"", H,
    "The 2 % is right for the runs behind it. But those runs also moved the second code's density to x = 0, and the sentence names the number alone. With every end put right the gap is at most 1.3 % in the "
    "waves and 0.9 % in the speeds of the final design and the control, and at most 2.1 % over all 32 held states that were run. The half on wrong outputs is right for the rows that were run (Table B10).",
    "\"With the right number, and with every condition set at the end itself, the waves and the fluid speeds of the two codes agree to about 2 %\": the number stays, the half sentence on the place is new. "
    "Whether no output is wrong with every end right is open until today's rows with noise are in.")
add("25 (abstract)", "\"the arms of the final design run at 11 to 17 % below the velocity ceiling at thermal noise\"", H,
    "The 17 % is the second code with its published ends, whose speed comes out 3 to 4 % too low. Table B10 has 11 to 14 % with the right number.",
    "\"11 to 14 %\" (last digit open until the rows with every end right are in).")
add("25 (abstract)", "\"The largest steady density shift that a wave left in a following cell, with the fluid below the velocity ceiling, was 0.126 of the rest density, against the swing of 0.60 that the S gate needs\"", H,
    "0.126 holds if the source end keeps the pressure while fluid flows out. If it keeps the density, that case is over the ceiling, and the largest is 0.115 (line 539).",
    "\"was 0.11 to 0.13 of the rest density\" (0.115 and 0.126), or 0.126 with the condition named.")
add("69, 179, 272, 282, 595, 740", "What the model sets at the two ends (the density at the source end, the current at the drain end), that the source end follows the top gate, and that the half adder works without the drift", R,
    "Nothing. These lines do not count the conditions and do not compare the codes.", "Stay.")
add("75", "\"with ideal boundary conditions at the two ends of each cell\"", R, "Nothing.", "Stays.")
add("106, 399", "The two bit states: 57.6° apart in the second code; its sizes 0.416 and 0.347; its wave for unequal bits 0.3725 (first code: 60.4°, 0.426, 0.352, 0.396).", R,
    "Right as run. The second code's four values carry the errors of its ends.",
    "Values with every end right, density / pressure kept: second code 60.2° / 59.2°, 0.424 / 0.423, 0.355 / 0.348, 0.395 / 0.387; first code 60.0° / 59.7°, 0.429 / 0.425, 0.357 / 0.350, 0.398 / 0.392.")
add("209", "\"At the source end the density is imposed\"; \"At the drain end the current is imposed at the drift value.\"", H,
    "True for the first code. The second code sets both in grid cells whose centres lie half a grid cell outside the ends (0.74 nm of 357.4 nm on 240 cells).",
    "Add: \"The first code sets both at the ends themselves, the second in grid cells whose centres lie half a cell, 0.7 nm, outside them (design).\"")
add("209", "\"While fluid flows out of the cell there, that is one condition too many; Section 6.11 says how much depends on it.\"", R, "Nothing.", "Stays.")
add("254, 260 to 262 (Table 1), 700", "\"The two codes agree to within 0.5 % on the thresholds and within 0.1 dB on the gains\"; main cell: 0.11950 / 0.11922, +10.93 / +10.85 dB, 18.53 / 18.17", R,
    "Right as run; the statement gets stronger with every end right. The number of conditions plays no part with drift, only in the cell without drift that the gain is counted from.",
    "Main cell with every end right: thresholds 0.11940 / 0.11903 (-0.1 / -0.2 %), answers at 0.7 of them 18.75 / 18.70, gains +10.91 / +10.88 dB (density kept) or +11.03 / +11.01 dB (pressure kept). The other two cells were not run again.")
add("336 to 345 (Table 2)", "Second number of each pair (second code): F of the ten grid points; fluid speeds from 0.273 to 0.363", R,
    "Right as run. In held states the second code's margins (half the wave for unequal bits) are 3 to 7 % too low at every point and its speeds 2 to 4 % too low. As published the codes differ there by 4 to 8 % (wave) and 2 to 4 % "
    "(speed); with every end right by at most 1.2 and 0.9 %.",
    "The first code's column stays. The second code's F is open, because the noise at the output changes with the margin. Its largest speed is expected at 0.373 (point 4; published 0.363; inferred), under the limit of 0.386.")
add("347", "\"Each code, blind to the other's round-2 numbers, chose grid point 9 by the rule\"; \"In the second code point 10 followed point 9 by 0.04 in the smaller F, well inside the scatter of a spread estimated from 128 slots\"", R,
    "Right as run. With every end right the second code's margin grows more at point 10 (8.0 or 4.9 %) than at point 9 (6.0 or 3.8 %; density or pressure kept). Which of the two then leads in F is open.",
    "Stays: it says what was done. If a sentence is wanted: \"With every end put right the second code's margin grows by 8 or 5 % at point 10 and by 6 or 4 % at point 9, so the order of these two is open.\"")
add("349, 389, 480", "Largest speeds of the second code in the final design: 0.355 on the tuning rows, \"14 and 17 % below the ceiling\"; 0.357 at thermal noise, \"margins of 12 and 17 %\"; 0.341 without noise", R,
    "Right as run. These speeds are 3 to 4 % too low.", "Without noise 0.355 (density kept) or 0.351 (pressure kept). With noise Table B10 has 0.371 / 0.364 and 0.374 / 0.368 (13 and 14 % below the ceiling); last digit open.")
add("374; 500", "\"The margins of the two codes differ by about 6 % (Section 6.11).\"; \"0.191 and 0.180 instead of 0.198 and 0.186\"", R,
    "Right as run. The margin is half the wave for unequal bits. With every end right that wave differs by 0.9 % (density kept) or 1.3 % (pressure kept).",
    "Stays; line 374 may get the half sentence \"and by about 1 % once every end is put right (inferred from held states)\". The second code's 0.186 and 0.180 are about 6 or 4 % too low (density or pressure kept; for 0.180 inferred).")
add("397 (and Figure 4)", "\"The unshifted cell gives a drain wave of 0.478 (first code) and 0.462 (second code).\"; \"from −25.8° to +45.1° in the first code and from −25.6° to +42.5° in the second\"; \"at most 6.2° (first code) and 5.4° (second code)\"", R,
    "Right as run. The second code's values carry the errors of its ends.",
    "With every end right, density / pressure kept: unshifted cell 0.482 / 0.475 (first code) and 0.479 / 0.474 (second); from -25.0° to +45.0° / from -25.8° to +44.3° (first) and from -24.8° to +45.2° / from -25.6° to +43.8° (second); drain-side gate at most "
    "6.7° / 6.1° and 6.4° / 5.9°. The first code's 3.8 dB (3.7 with the density kept) and \"about 120° per unit shift\" stay.")
add("401; 633","\"it is +6.5 dB, against +10.9 dB at 0.7 (this paper's arithmetic on two stored values of the first code: an answer of 11.12 at 0.5 of the threshold and 5.264 without drift)\"; \"+10.9 dB\"", R,
    "Right as run. With every end right: 11.18 and 5.340 (density kept) or 5.263 (pressure kept).", "Stays. With every end right +6.4 / +6.4 dB (density kept) or +6.5 / +6.5 dB (pressure kept) at 0.5, first / second code.")
add("828 to 830 (Table B7); 912", "Small-signal answers of the first code at 0.5 of the threshold (11.12 for the unshifted cell); threshold 0.11950 and 0.11922 beside the linear check", R,
    "Right as run; with every end right the first number becomes 11.18 (+0.5 %).", "Stays.")
# ------------------------------------------------------------------------------------------------ Section 6.11
add("437 to 442", "The four differences between the codes (margins 0.198 / 0.186, speed 0.357 / 0.341, two read ends, one count).", R, "Right as run.", "Stays.")
add("444", "\"with four times as many cells in the first code and twice as many in the second ... the largest difference between the codes stays (7.3 % instead of 7.4 %). The wave for unequal bits of the "
    "final design ... still differs by 4.5 %, instead of 6.6 %\"", R, "Confirmed on 199 and 480 cells: 7.4 % and 5.0 %.", "Stays.")
add("444", "\"It comes from the source end of the model.\"", H,
    "Right for the control: 96 to 98 % of the gap in the wave and the speed of bit 0. In the final design the source end makes 66 to 72 % of the gap in the wave for unequal bits; 13 to 15 % comes from the "
    "drain end of the second code, the rest from the grids (means over all orders; on 199 and 480 cells 83, 10 and 7 %).",
    "\"Most of it comes from the source end of the model. In the final design 10 to 15 % of the difference in the wave for unequal bits comes from the drain end, where the second code sets the current half a "
    "grid cell outside.\"")
add("446", "\"There both codes impose two conditions at all times, the density and a source contact free of viscous stress\"", H,
    "Both do, but not in the same way. The second code sets the density half a grid cell outside x = 0. The first keeps the stress at x = 0 small, not at zero.",
    "Add after \"Each scheme settles that in its own way\": \"The second sets the density half a grid cell outside x = 0; the first keeps the stress there small but not at zero.\"")
add("446", "\"one condition is too many\"; \"Each scheme settles that in its own way\"; 7.4 %, 21 %, at most 4.3 %", R,
    "Nothing. The second sentence can now be made exact (row above).", "Stays, with the addition of the row above.")
add("448", "\"The test is to run both codes with the right number of conditions at every moment\"", H,
    "The test changed a second thing in the second code: its density then stands at x = 0 itself. That is said only at the end of line 450.",
    "\"The test runs both codes with the right number of conditions at every moment ... In the second code it also moves the density from half a grid cell outside to x = 0 itself.\"")
add("448", "\"With either choice the two codes agree to about 2 %, in the waves and in the fluid speeds\"", H,
    "Right as a number (at most 2.2 % in the sizes, 1.5 % in the speeds; 2.8 % in the wave for unequal bits with the pressure kept). As a cause it is incomplete: two things were changed. Each alone does most of it in the control.",
    "The new paragraph below (\"Text for Section 6.11\").")
add("448", "\"The phases of the drain waves ... then agree within 1.4°, against up to 3.2°\"", R, "Right. With every end right they agree within 0.6° (0.52° with the density kept, 0.30° with the pressure kept).", "Stays; or \"within 0.6° with every end put right\".")
add("448", "Third program: \"gives the waves and speeds of both codes to about 2 % in either choice. With both conditions at all times it has no settled answer for the control\"", R,
    "Right. In that program the density stands at x = 0 in all three forms. So its missing answer comes from the number alone, not from the place.", "Stays; may get the half sentence \"although its density stands at x = 0 itself in every form\".")
add("448", "\"With both conditions at all times the first code's values lie between those of the two choices, and the second code's below both, by 0.9 to 5.4 % in the waves.\"", R,
    "Right for the published ends. It hides that the second code's place of the density does most of its part: with both conditions set at x = 0 itself its waves lie only 0.1 to 1.2 % below the choice "
    "\"pressure\".", "Add: \"With both conditions set at x = 0 itself the waves of both codes come within 1.2 % of those of the choice 'pressure'.\" (The third program does not: for the control it has no settled answer there.)")
add("448", "\"So most of the difference in the margins and in the fluid speed comes from an ideal source end that leaves the results open to a few percent, and the rest from the grids (inferred).\"", H,
    "The two choices do differ by up to 2.3 % (waves) and 7 % (speeds). But the codes differ because one condition is too many and because each code sets the two in its own way. The rest is not only \"the grids\": "
    "the second code's drain end and the first code's mirror have a part in it.",
    "The new paragraph below.")
add("450", "Counts, margins and speeds of the runs with the right number of conditions (0.199 / 0.196, 0.196 / 0.191; 0, 1; 4, 5, 7; 0.381 / 0.374, 0.374 / 0.368)", O,
    "Right for the rows that were run. In them the drain end, the mirror and the state at the middle of the time step were not yet right. Held states without noise say how much that is: first code -0.6 to -0.1 % "
    "in the waves, second code -0.8 to +0.9 %; speeds -0.7 to +0.7 %.",
    "The numbers stay until today's rows with every end right are in. Expected margins (half the wave of held states, inferred): 0.199 and 0.198 with the density kept, 0.196 and 0.193 with the pressure kept.")
add("450", "\"The second code's density then stands at the source end itself, otherwise half a grid cell outside (design).\"", R, "Right, but it belongs to the start of line 448.", "Move it there.")
add("450", "\"In Part V this move, not the number, closed most of the gap between the codes' onsets (external; Part V, Section 5.9).\"", H,
    "It is what Part V says. Part V's note made the move first and changed the number after it. The other order is not in that note. In the cell of this Part the other order gives the opposite answer.",
    "\"In Part V the move, made first, closed most of the gap between the codes' onsets (external; Part V, Section 5.9); the number alone was not tried there.\" Part V's own sentence should be looked at too.")
add("450", "\"This Part does not separate the two; its runs share the smaller errors named there (open).\"", W,
    "No longer true: the two are separated now, and the smaller errors have been measured.", "The new paragraph below.")
# ------------------------------------------------------------------------------------------------ the control
add("510 to 515 (Table 5)", "Second column of each pair (second code): at 0.120 sizes 0.437, 0.480, wave 0.254, speed 0.292; at 0.140 sizes 0.479, 0.538, wave 0.266, speed 0.318", R,
    "Right as run. The second code's values are too low: at the clocks 0.120 and 0.140 by 5 to 7 % (bit 0), 2 to 4 % (bit 1), 6 to 9 % (unequal bits) and 12 to 20 % (speed); at the clocks 0.060 to 0.100 by 3 to 8 % (unequal bits) and "
    "7 to 15 % (speed).",
    "The first code's column stays. A note under the table: \"The second code's values carry the error of its ends (Section 6.11); with the ends put right its held states at 0.140 are 0.516, 0.563, 31°, 0.292 and "
    "a speed of 0.386 with the density kept, and 0.507, 0.553, 31°, 0.286 and 0.360 with the pressure kept.\" The other clocks stand in the report's table in the layout of Table 5. That F rises with the clock is not touched by it: the "
    "wave for unequal bits rises with the clock in both codes with every end right too.")
add("517", "\"All these rows set both conditions at the source end at all times\"", R, "Nothing.", "Stays; \"what the right number of conditions changes\" becomes \"what the right number of conditions, set at the end itself, changes\".")
add("521, 522", "Wave for unequal bits 0.396 / 0.372 with drift, 0.293 / 0.266 without; angles 60 / 58° and 31 / 30°", R,
    "Right as run; the statement does not change.", "With every end right (held states): 0.398 / 0.395 against 0.294 / 0.292, and 60 / 60° against 31 / 31° (density kept); 0.392 / 0.387 against 0.288 / 0.286, 60 / 59° against 31 / 31° (pressure kept).")
add("524, 530", "Speeds with the right number: 0.374 and 0.376 (pressure), 0.404 and 0.405 (density), 0.362 and 0.356 (0.120); the rule's limit 0.386 lies between; the rule would pick 0.120 if the density is kept", H,
    "Numbers and conclusion are right for the rows run. With every end right the held states change by -0.7 % (first code) and +0.3 % (second). So the limit still lies between the two choices (inferred).",
    "The conclusion stays. The third digits are open until today's rows are in. \"the right number of conditions\" becomes \"the right number of conditions, set at the end itself\".")
add("532", "\"At its clock the drain waves reach about half the rest density, 0.48 to 0.56 of it\"", R, "0.48 is the second code with its published ends.", "\"0.51 to 0.56\" with every end right.")
# ------------------------------------------------------------------------------------------------ Section 8
add("538", "\"raises the mean density at the drain by 0.0166 (first code) and 0.0156 (second code) for a clock of 0.0197, and by 0.0351 and 0.0335 for a clock of 0.040\"; \"That is 0.79 to 0.88 of the clock\"", R,
    "Right as run. The second code's two numbers are too low, by 5 to 7 %. With every end right the codes agree.",
    "\"by 0.0166 to 0.0168 for a clock of 0.0197, and by 0.0350 to 0.0354 for a clock of 0.040 (both codes)\"; \"That is 0.84 to 0.89 of the clock\". \"6 to 30 times too small\" stays.")
add("539", "\"The largest steady shift at the drain that stays under the velocity ceiling is 0.126 (amplitude 0.20 at 0.3 of the threshold); every amplitude of 0.40, and 0.20 at 0.5 and 0.7 of the threshold, pass the ceiling.\"; "
    "\"5 times short\"; \"29 mV\"", H,
    "The shift 0.126 is confirmed, but the fluid is faster than the published ends say: 0.423 with the pressure kept, 1 % under the ceiling of 0.429, and 0.459 with the density kept, over it (published 0.385). With the density "
    "kept the amplitude 0.20 passes the ceiling at every bias.",
    "\"The largest steady shift at the drain that stays under the velocity ceiling is 0.126 if the source end keeps the pressure while fluid flows out (amplitude 0.20 at 0.3 of the threshold), and 0.115 if it keeps the density "
    "(0.18 at 0.3).\" \"5 times short\" (4.8 and 5.2) and \"4 times short\" (3.6 and 3.9) stay. \"29 mV\" becomes \"26 to 29 mV\".")
add("540, 544", "The ideal detector (first code's estimate); a wave on the S gate of a next cell drives it 0.58 times as strongly (small signal)", R, "Nothing. The errors of the ends change neither by more than a few per cent (inferred from Table 1's small signal).", "Stays.")
add("542", "\"So in this model a wave cannot set a following S gate\"", R, "Nothing. It holds with every end right as well.", "Stays.")
add("548 (Figure 12)", "\"The largest usable shift, ringed, is 0.126, five times short of the final design's swing (0.60 / 0.1265 = 4.7).\"; \"every amplitude of 0.40, and 0.20 at 0.5 and 0.7 of the threshold\"", H,
    "As line 539. In (a) the points at the amplitudes 0.02 to 0.10 change by -7 to +6 % and those at 0.20 by -5 to +3 %; in (b) the second code's points move up by 5 to 7 %, onto the first code's.",
    "Draw the points with every end right, or add: \"The points are those of the published ends (Section 6.11); with every end right the ringed point stays at 0.126 if the pressure is kept, and the largest usable shift is 0.115 if the "
    "density is kept.\"")
add("559", "\"fluid speeds within 11 to 17 % of the ceiling at thermal noise\"", H, "As line 25: the 17 % is the second code with its published ends.", "\"11 to 14 %\" (last digit open).")
add("564", "\"That is one condition too many while fluid flows out there, and the two codes settle it differently: by a few percent in the final design, and in the control by up to 7 % in the waves and 21 % in the "
    "largest fluid speed. With the right number of conditions they agree to about 2 %\"", H,
    "First half right. In the second half the number alone is named, though the second code's density was moved as well.",
    "\"... and the two codes settle it differently: the second sets the density half a grid cell outside the end, the first keeps the stress there small but not at zero. This makes a few percent in the final design, and "
    "in the control up to 7 % in the waves and 21 % in the largest fluid speed. With the right number of conditions, set at the ends themselves, they agree to about 2 %\" (held states without noise; at most 1.3 % in the two designs).")
add("564", "\"Which condition a real contact keeps while fluid leaves is open.\"", R, "Right for Part VI. Part VII's contact is the answer to it.", "Stays, with a pointer to Part VII if that is wanted.")
add("589", "\"Not run in either code. ... a contact with a finite impedance\"", R, "Nothing for Part VI.", "Stays.")
add("619, 621 (Table 6)", "\"with the right number of conditions at the source end no CARRY and at most 3 SUMs wrong\", \"5.9 to 10.6 %\" (Part V); \"12 % (first code), 17 % (second code); with the right number ... 11 to 14 %\" (Part VI)", R,
    "Right for the rows run. The 17 % belongs to the second code's published ends.", "Stays; last digits of Part VI's 11 to 14 % open until today's rows are in. Part V's numbers were not checked here.")
add("624", "\"It also has more room under the ceiling, except in the first code with the density kept at the source end (11 % in both Parts).\"", R, "Right for the rows run.", "Stays (open in the last digit).")
add("632", "\"by about 30° at a clock of 0.140, with a change of size of about 1 dB (in-model, two codes)\"", R,
    "30° and 1.0 dB are the second code with its published ends; the first code has 31.3° and 0.7 dB.", "\"by about 31° at a clock of 0.140, with a change of size of about 0.75 dB\" (0.74 to 0.76 dB with every end right). The 36° for a small clock was not run again.")
add("643", "\"a source end with a contact of finite impedance, in place of ideal conditions that leave a few percent open\"", R, "Nothing.", "Stays (this is what Part VII takes up).")
# ------------------------------------------------------------------------------------------------ Appendix A and B
add("668 (A.1)", "\"Source, x = 0: h(0, t) = h_ref(0, t) + n(t) ... With viscosity both codes also set Π = 0 at the source end: the second holds it at zero there; the first mirrors it about the end with the opposite sign, "
    "which keeps it small but not exactly zero at the source node. Drain, x = L: q = J\"", H,
    "What it says of the stress is right. It does not say that the second code sets h and q = J half a grid cell outside the ends, nor that the first code mirrors the current evenly about x = 0, which the mass "
    "balance does not allow.",
    "Add: \"The first code sets h at x = 0 and q at x = L themselves; it mirrors the current evenly about x = 0, where the mass balance would give q(-dx) = q(dx) + 2 dx dh/dt. The second code sets h and q in grid cells "
    "whose centres lie half a cell (0.74 nm) outside x = 0 and x = L (design).\"")
add("670 to 674", "The count of the waves; \"At the source end that makes two conditions while fluid flows in (u > 0) and one while it flows out; at the drain end ... one is right at all times.\"", R, "Nothing.", "Stays.")
add("674", "\"The runs of Tables B9 and B10 follow this count. While fluid flows in they set h and Π as above\"", H,
    "Not \"as above\" in the second code: there these runs set h at x = 0 itself. They also take the state at x = 0 at the start of the time step, not at its middle (up to 0.4 % in the waves), an error that "
    "came in with control/source_forms.py and is not in the published rows.",
    "\"While fluid flows in they set h and the stress at x = 0 itself, in both codes\" ... and one sentence on the state at the middle of the step if the tables are made again with it.")
add("725 to 727 (A.7)", "Grids of the three programs; the third program's smoothing \"where the number of conditions is right\"", R, "Nothing.", "Stays.")
add("843 (Table B9, caption)", "\"'Both': the density and a viscous stress of zero at all times, as in all runs of this Part outside this table and Table B10. 'Density' and 'pressure': the same while fluid flows in ...\"", H,
    "In the second code the columns differ in two things: \"both\" has the density half a grid cell outside, \"density\" and \"pressure\" have it at x = 0. The columns cannot be read as the effect of the number alone.",
    "Say so, and add a column \"both, at x = 0\": first / second code 0.426 / 0.420, 0.350 / 0.350, 0.504 / 0.501, 0.553 / 0.553 (waves), 0.353 / 0.348, 0.248 / 0.249, 0.362 / 0.346, 0.291 / 0.290 (speeds).")
add("845 to 854 (Table B9, numbers)", "Waves and speeds of the held states in the three forms", R,
    "The numbers are right for the runs named. With every end right the first code's change by at most 0.7 % and the second's by at most 0.8 %.",
    "New values, first / second code. Density kept: 0.429 / 0.424, 0.357 / 0.355, 0.517 / 0.516, 0.563 / 0.563; speeds 0.358 / 0.355, 0.253 / 0.253, 0.386 / 0.386, 0.298 / 0.298. Pressure kept: 0.425 / 0.423, "
    "0.350 / 0.348, 0.508 / 0.507, 0.554 / 0.553; speeds 0.353 / 0.351, 0.248 / 0.248, 0.361 / 0.360, 0.292 / 0.291.")
add("856", "\"On 399 and 480 grid cells the waves of the form 'density' move by at most 1.9 and 1.0 % ... the two codes then differ by at most 1.0 %.\"", R, "Right (stored rows). With every end right, 199 and 480 cells: at most 1.1 %.", "Stays.")
add("858 to 869 (Table B10)", "Rows with noise in the forms \"both\", \"density\", \"pressure\"", O,
    "Right for the rows run. The rows \"both\" of the second code have its density outside x = 0; the rows \"density\" and \"pressure\" of both codes still have the smaller errors of the ends.",
    "Caption: say the same as in Table B9. The numbers are open until today's rows with every end right are in.")
add("937", "\"That search led to the source end: the model text had never named the second condition there ..., and it is one too many while fluid leaves the cell.\"", R,
    "Right as history. The place of the second code's density was found later.", "Stays; a sentence on this correction (what was found, when, by which runs) belongs after line 943.")
add("939", "\"the text had put the whole difference between the margins of the two codes down to the source end, while about a third of it comes from the grids\"", R,
    "Fits: in the wave for unequal bits 28 to 34 % of the gap is neither the source end's place, number nor stress: 13 to 15 % is the second code's drain end, 14 to 20 % is left with every end right.", "Stays.")
add("7, 941, 943, 954", "History of the checks; the symbol h0 \"density set at the source end\"", R, "Nothing. (Line 460, named in the task, speaks about the tolerance of the length only.)", "Stays.")
# ------------------------------------------------------------------------------------------------ the package
add("MODEL.md 39, 41", "Source end: \"h(0) = h_ref(0) + drive + noise\" (first code), \"H0 = h_s(0) + clock + noise\" (second); drain: \"q(L) = J\", \"Q at the drain = J\"", H,
    "The second code's column does not say that both stand in ghost cells half a grid cell outside the ends.", "Add \"in the ghost cell, whose centre lies half a grid cell outside the end\" to both entries of the second code.")
add("MODEL.md 149", "\"Density and stress together are one condition too many while the fluid flows out of the cell there; each scheme settles that in its own way, and the differences between the two codes come from it: with the right "
    "number of conditions they agree to about 2 %\"", H,
    "First part right. The differences come from the extra condition and from how each code sets the two; control/source_forms.py changed the number and, in the second code, the place.",
    "\"... each scheme settles that in its own way: the second code sets the density half a grid cell outside x = 0, the first keeps the stress there small but not at zero. Most of the difference between the two codes comes from "
    "this. With the right number of conditions, set at the ends themselves, they agree to about 2 %\".")
add("README.md 168; control/README.md 4 and 5", "\"the differences between the two codes come from the source end of the model\"", H, "In the final design 10 to 15 % of the gap in the wave for unequal bits comes from the drain end of the second code.",
    "\"most of the difference between the two codes comes from the source end of the model\".")
add("README.md 261", "As line 564 of the paper", H, "As there.", "As there.")
add("control/README.md 43 to 51", "\"Both codes impose the density and a viscous stress of zero at the source end at all times.\"; \"These files run both codes with the right number of conditions\"", H,
    "source_forms.py also moves the second code's density to x = 0 and takes the state there at the start of the time step.", "One more sentence that says so.")


def markdown():
    out = ["| no. | line | what it says | verdict | what is wrong or missing | what should stand there |", "|---|---|---|---|---|---|"]
    return out + ["| %d | %s | %s | **%s** | %s | %s |" % (p["no"], p["line"], p["says"], p["verdict"], p["wrong"], p["instead"]) for p in P]


if __name__ == "__main__":
    print("\n".join(markdown())); print({v: sum(p["verdict"] == v for p in P) for v in (R, H, W, O)}, len(P))