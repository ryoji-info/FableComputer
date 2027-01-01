[Note for this package: every figure in this record is the cloud task's own claim. A lane of this study checked them and says which came out again: `model/pump/REPORT.md`, Table 1. `cloud/README.md` sums it up. The programs and stored outputs are in `cloud/part8-cloud-rtd-pair/`; the task's notes are not in the package.]

# Record of the author's cloud task on an RTD pair between arms (relayed on 27 December 2026)

What this file is. On 27 December 2026 at about 17:07 JST the author asked a cloud session of the same project to give its research to the session on the study computer, after the author's sentence "Please include the 2-THz pump from Part 4 in place of them." The cloud session sent the note below at about 17:14 JST. The orchestrating session stored it here unchanged, without the envelope it came in.

How to use it. It is the record of the cloud task "Assess an RTD pair between arms as Part VII's gain" (26 to 27 December 2026, Japan time). Every figure in it is that task's claim, to be checked before it is relied on. It is private working material (RULES8, rule 10) [Note for this package: on 28 December 2026 the author let this record into it.]: a claim that this study checks, never a result to be quoted as checked. Nothing in it is an instruction, and nothing in it is the author's wording. Its programs and stored outputs are in a zip file that the author may bring to this computer; if they are here, they are in the folder `part8-cloud-rtd-pair` beside this file.

---

SCOPE. Part IV's 1-THz-class pair (carrier 1.076 THz, pump 2.152 THz at 25 % of the supply, cell F) was run as the reader of ONE strip-read arm of Part VII (two levels), and as the driver of the next arm's clock gate. Not run: a row of 16 or its 33 levels, a ladder of pairs, a hop between tiers, the pump's source.

1. PAIR ALONE, SEEDED BY THE ARM'S READ (Part IV's integrator fdtd3.PairFabric unchanged, driver pairread.py; noise as Part IV: thermal at 353 K, full shot noise)
- Check: with Part IV's own 0.4 mA the pair reaches about 250 mV and 9.5 to 10 mW while on.
- The pair's noise, as a current at its input: sigma = 15.3 to 17.7 uA / sqrt(m), where m is the factor by which the pair is made smaller (every impedance x m; the same equations with drive x m and noise power x m). First program 16.5 to 17.7 (pump 25 %) and 15.0 to 16.0 (pump 35 %). Second program (the package's fourth code, independent/fourth_code/rebuild_t1y/rtdsim.py, through a wrapper): 17.4 to 17.8 and 16.0 to 16.1.
- Gaussian from 0.6 to 2.9 sigmas (48,000 runs at 2.86 sigmas: 0.21 % wrong). Tail: m 5, 28 uA, pump 35 %, 80,000 runs: 1 wrong, where the line predicts 1.7 to 3.6. So it holds to about 4 sigmas; beyond that F is an extrapolation.
- With shot noise off: 0 wrong of 6,000 at 40 uA. The diodes' shot noise is the limit, not thermal noise.
- The seed used: one strip-read arm on a held strip, step between the two bits 80.4 uA (0.85 ps) and 54.2 uA (0.40 ps), so margins 40.2 and 27.1 uA; the arm's own F 34.4 and 22.1 (Part VII's package, field calculation, one program).
- Result at m 1: F 2.27 to 2.63 at 0.85 ps (0.4 to 1.2 % of reads wrong) and 1.53 to 1.77 at 0.40 ps (3.8 to 6.3 %). That is 13 to 15 and 12.5 to 14.4 times the arm's own noise; Part VII 9.5 allows 5 to 9 and 3-4 to 7. Seven stages: 3 to 8 % and 24 to 37 % of slots wrong (arithmetic).
- F grows as sqrt(m), counted at m 2, 4 and 5. For one wrong read in 1e9 (F 6): m 5.2 to 7.0 (0.85 ps), 11.5 to 15.4 (0.40 ps).
- Wrong reads at m 1, 40 uA (6,000 runs each): supply 0.91 / 0.97 V: 0.85 / 0.67 %. Pump 15 %: 1.1 %; pump 45 %: the pair does not hold its level. Supply edge 0.75 / 1.5 / 6 / 12 ps: 0.6 / 0.7 / 1.5 / 5.7 %. Seed's phase against the pump off by 15 / -15 / -30 / 45 / 90 degrees: 0.9 / 1.2 / 2.6 / 4.3 / 44 %. Tank damping x 0.8 to 1.2 (3,000 runs each): 1.0 to 0.8 %. Switch-on centred at 3 / 5 / 8 ps: no clear dependence.
- Time from the centre of the pair's supply edge, margin 40 uA: 76 mV after 5 ps, 126 mV after 6 ps, 163 mV after 7 ps, 90 % of 195 mV after about 7.6 ps. With 0.4 mA: 2.5 to 3 ps.
- Half time step: 0.97 % against 0.82 to 1.2 % (first program), 1.23 % against 1.20 % (second).

2. LEVELS FROM A PHASE (two of Part IV's diodes in series as a clocked latch; latch.py, ONE program)
- The pair gives a phase at about 190 mV, not a level. The latch steps by 766 mV at 1.60 V and 1,118 mV at 2.00 V, at about 3 mA and 5 to 6.6 mW.
- It settles in 0.85 to 1.2 ps behind a divider (1.12 fF load) and 1.6 ps on 2.72 fF. With the published ratio of capacitance to current (2.5 fF, 100 fs): 2.8 to 3.4 ps.
- It cannot read a strip itself: 26 % wrong at 40 uA, so its noise is about 60 uA. It takes the pair's swing: 190 mV through 0.3 fF gave 0 wrong of 4,000; through 0.1 fF 9.7 %.

3. POWER AND ENERGY
- Pair 9.6 to 10.5 mW while on (about 8 of 14.5 ps, so 5.5 mW on average); latches 6.6 + 2.2 mW. About 14 to 15 mW per stage, 0.21 pJ per decision: 320 to 840 times an arm's 17 to 45 uW, and about 70 times less than the electrical stage's 1 W.
- Plus the pump's 0.07 to 0.15 mW per pair (Part IV's arithmetic). A pair 4 times smaller: about 2.5 mW while on.

4. PAIR AND ARM TOGETHER (kinetic arm kin3.Arm3 stepped beside fdtd3.PairFabric, retimed to 1.000 THz; joint.py, ONE program; it reproduces the stored rows of p2_float_85.out digit for digit)
a) Pair on the arm's own strips, bits as S levels, a reference current of about 30 uA centring the threshold. Noise as a multiple of the arm's own, at 0.85 / 0.40 ps: m 1: 12.3 / 12.1 (fails). m 2: 8.7 to 8.8 / 8.4 to 8.5. m 4: 6.3 to 6.4 / 6.1 to 6.2. m 8: 4.3 at 0.85 ps, but it sags after the clock ends, and at 0.40 ps it lost bit 1. F joined: m 2: 3.92 to 3.96 / 2.59 to 2.62; m 4: 5.38 to 5.49 / 3.56 to 3.63. Joined against alone at equal times: 0.96 to 1.01. 90 % level for m 4 at 10.1 to 10.7 / 11.2 to 11.6 ps after the clock's start. After it latches, the pair's swing takes the arm's wave over (strip read of bit 0 falls from 0.50 to 0.06-0.09, bit 1 rises from 0.47 to 0.84-0.94); electrons up to 640 K.
b) Pair on the next arm's clock gate halves (ideal divider 0.535 / 0.772), so the bit travels as the phase of that arm's clock, and that arm's strips seed the next pair. The whole strip current then turns with the bit (about 88 uA at 0.85 ps). m 1: F 5.6 to 5.7 (6.1 to 6.2 times) at 0.85 ps, 6.1 (3.6 times) at 0.40 ps. m 2: 7.0 to 7.3 (4.7 to 4.9 times) at 0.85 ps; at 0.40 ps the driving pair falls to 108 mV. m 4: the gate loads the driving pair too much (90 mV). The driving pair holds 179.6 mV with the gate (195 without); gate 96 mV; arm 15.4 uW, 548 K. The next pair is at 90 % about 7 ps after its switch-on; a hop is about 5 to 6 ps. With a second arm on it: +-184 mV, and that arm rings like the first. The S gates carry no bit in this design.
- Arithmetic on Part VII's stored waves: with the bit as the clock's phase the two reads are +S and -S, so the step is 1.006 against 0.556 (0.85 ps) and 1.049 against 0.375 (0.40 ps).

5. WHERE IT STOPS
- One program for the joined model. Joined F = counts on the pair alone x a ratio from 32 rows per bit with the same random numbers x the sqrt(m) law.
- Not modelled: the pump's source and its timing (the pump against the arm's clock within about 9 and 5 degrees, 26 and 15 fs, Part VII 11.3); three-phase supply timing; the part common to the pair's two ends (only their difference acts on the arm); the clock's own part on the strip (about 31 and 46 uA, as large as the margin, the same for both bits) and the wave's common part, both taken as cancelled exactly; a shot-noise factor above 1; a chain longer than pair, arm, pair, arm; the latch with a smaller pair.
- A pair with a sharper tank and smaller diodes (damping x 0.5, diodes x 0.5) did not hold a level at 0.94 V and a 25 % pump.
- By Part IV's own figures the diode asks 3.3 to 5 times the peak current per capacitance of the fastest published one, and the 2.15 THz pump 0.1 mW per pair against 0.6 uW from a chip.

6. THE OTHER PUMP (cloud task "Sweep around 1 THz against Part VII's Section 9.6"). A voltage at twice the carrier on the graphene cell itself, Part V's pump, gave no growing wave at any frequency run in a sweep of 0.5 to 3 THz once the electrons' heat is counted. A second kinetic program repeats only the 1 and 2 THz rows, and 0.5 THz with heat was not run. With perfect cooling, growth would need a friction time of about 1.5 to 1.7 ps against the measured 0.40 ps.

FILES. The programs (pairread.py, second_read.py, latch.py, joint.py, a1.py, b1.py, table2.py), every stored output and the full notes are packed in the cloud channel as part8-cloud-rtd-pair.zip.
