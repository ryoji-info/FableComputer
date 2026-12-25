# Physics and sources of the contact (final form)

23 December 2026, 09:02 to about 10:00 JST. Written by an AI agent (Claude Opus 5.6), the "physics" subagent of the contact test.
I ran neither of Part VI's codes and no third program. I saw no numbers of the other three subagents.
All calculations here are my own short programs. They are named at each number. References are in `sources.md`.

Words used below:
- **D** is the wave for unequal bits: the size of the difference of the two drain waves, per unit clock.
- **My linear line** is a small fluid line with the cell's lengths, speeds and friction (`p4_noise.py`, `p1_bits.py`). It has no slot and no strong clock.
- **The kinetic cell** solves the Boltzmann equation for the electrons in the same cell (`p1_kinetic.py`, `p1_cell.py`, `p1_bits_kin.py`). It is linear and has no drift.
- All contact values are in ohm um (ohm times micrometre).

## The answer in short

1. The plan's contact law is right. At 1 THz a metal contact to graphene is a plain resistance, within 1 to 3 %.
2. No metal contact on this cell can be better than about 65 at 353 K and the rest density (74 for bit 0, 55 for bit 1). The 57.2 of the plan is the zero-temperature value.
3. Real contacts of the kind this stack needs have 100 to 200. At the cell's own density the measured curve gives 190 to 200.
4. The contact takes most of D. My linear line leaves 9 % at 57.2, 5 % at 100, 3 % at 150 and 2 % at 200. The angle between the two bit waves falls from 40 degrees to 10.5, 7, 5 and 4.
5. Rule B for the noise is right as physics.
6. **From 100 upwards D is a small difference of two nearly equal waves.** It then depends strongly on how the contact follows the density of the bit. With the dependence that I read from the measured curve, D is only about half as large at 150 as with one R for both bits. The kinetic cell confirms this. The plan tests such a law only at 57.2, where it matters least.

## What to change in the plan before the long runs

1. **Run the contact's density law at 57.2, 100, 150 and 200, with the exponents 0.26 and 0.5 (held states, cheap).** R of a bit = R n^(-a). The exponent 0.26 is what I read from the curve of Wang et al.; 0.5 is the plan's law. D changes by this factor against one R for both bits (my linear line, `p1_bits.out`):

   | a | 57.2 | 100 | 150 | 200 |
   |---|---|---|---|---|
   | 0.26 | 0.87 | 0.68 | 0.53 | 0.43 |
   | 0.5 | 0.97 | 0.85 | 0.76 | 0.70 |

   The kinetic cell gives 0.66, 0.53 and 0.41 at 114, 150 and 200 for a = 0.26 (`p1_bits_kin2.out`). So one R for both bits is the friendly end. If the two codes confirm the factor on held states, the noise rows at 100 and 150 should use the R of each bit as well. Otherwise the counts of wrong outputs come out too friendly. Report the sizes and the angle of the two waves next to D. Use the density of the bit level, h_ref(0,t), in this law. Do not use H0(t) with the clock in it: the density next to the contact swings by only 3 to 14 % even at the clock 0.400 (57.2 to 150 ohm um).
2. **Add R = 65 to the held states, at the end of the list** (index 9, so that all seeds stay as they are). Label: "a perfect contact on this cell at 353 K". Keep 57.2 and call it "the limit of any metal contact at 10^12 per cm^2, reached at zero temperature".
3. **Relabel 10 to 45 as "what if".** They lie below what any metal contact can have at 0.8 to 1.4 x 10^12 per cm^2. Also correct the plan's sentence that 100 to 200 are published "at this density". Only 190 to 200 is. The 150 was measured at 2.5 to 3 x 10^12, and for the 100 no density is given.
4. **Keep the law itself.** It needs no reactance and no dependence on the frequency. Put measured resistances in as they are.
5. **Keep rule B.** Expected A_n(R)/A_n(0) from my linear line: 1.57, 2.52, 3.48 and 4.51 at 20, 57.2, 100 and 150. A code that finds something else by more than 10 to 15 % needs a second look. If the run time is fixed, replace the noise row at R = 20 (a "what if") by one at R = 200 (a real contact).
6. **Add two cheap small-signal rows with more drift**, at 57.2 and 100: drift 0.286 of the Fermi velocity (J = 0.123 in the model's units, about 1.03 times the threshold of the ideal cell). This is the largest drift that Part VI's own rule allows with bit 0 (slowest wave at least the Fermi velocity). A reader will ask why the cell is not driven harder, now that the contact has moved the threshold up. My linear line gives 3.4 and 2.1 dB there, for 4 times the heat of the bias (`p1_drift.out`).
7. **Add to "Limits known beforehand":** the strong clocks heat the electrons (estimate: 120 to 210 K at the clock 0.400); the bias current heats the contact and drops 13 to 45 mV there; the model's wave is 7 % too fast at its own collision time. The ideal drain end stays in the list, but only for the circuit behind it, which must carry no 1-THz current. The metal of the drain itself adds no loss (tested, within 2 %).
8. **Lead with 150**, give 100 and 200 as the range, and always show 57.2 and 65 as the bound next to it. Reasons in P5.

---

## P1. Is the law a fair model?

**Yes.** I solved the Boltzmann equation for electrons that meet a perfect metal at the end of a gated sheet. I used two different methods: an exact formula (Wiener-Hopf) for the case without electron-electron collisions, and a numerical solver with them. They agree within 0.0003 in the reflected wave (`p1_kinetic_tests.out`).

### What the kinetic calculation gives in place of a resistance

At 10^12 per cm^2, friction 0.85 ps, electron-electron time 0.083 ps (`p1_table.out`):

| | zero frequency | 1 THz | 3 THz |
|---|---|---|---|
| perfect contact, zero temperature | 59.6 | 60.0 - 1.2i | 61.4 - 2.1i |
| perfect contact, 353 K | 66.0 | 66.5 - 1.4i | not computed |
| contact with 150 nominal, zero temperature | 153.5 | 155.5 - 4.0i | not computed |
| contact with 200 nominal, zero temperature | 203.8 | 206.7 - 5.6i | not computed |

So the contact is a resistance. The number for the plan's law is 63.3 at zero temperature and 65.5 at 353 K. If the law acts on density and viscous stress together (the "pressure form"), the numbers are 65.1 and 67.4. The choice of form matters by 3 %.

A resistance measured at 353 K goes into the law with its own value. The ratio is 0.994 to 1.000 for contacts from 66 to 203 (`p1_cell.out`, part B).

### Is "63.5 - 5.4i at 1 THz" plausible?

**The number can be reproduced, but its imaginary part is an artefact.** My solver gives the same reflection (`p1_local.out`). The three numbers in the earlier notes are three definitions of one contact:

| definition | value at 1 THz |
|---|---|
| reflected wave times 102.0, the wave impedance of a sheet without loss | 63.5 - 5.4i |
| reflected wave times the true wave impedance 96.0 + 6.2i | 60.0 - 1.2i |
| potential over current in the contact plane itself (earlier notes: 51.6 - 0.2i) | 51.1 + 1.2i |

The second one is what the wave meets. Compare it with these numbers:
- the zero-frequency value for a sheet with friction, 0.8183 x 72.8 = 59.6 (the two-dimensional Milne number, which my solver returns as 0.8183);
- the count of channels, 57.2;
- the resistance that a transfer-length measurement gives for the same contact.

I found no measurement of a contact's impedance for a graphene plasmon near 1 THz. The nearest is at 40 GHz (Graef et al. 2018).

### Test on the whole cell

I put the two bit densities into the kinetic cell and compared D at 1 THz and 353 K with my linear line under the plan's law (`p1_bits_kin.out`):

| contact at 353 K (measured value), same open share for both bits | D kinetic | D, one R for both bits | D, R of each bit |
|---|---|---|---|
| 66 (perfect) | 0.240 | 0.260 (+9 %) | 0.266 (+11 %) |
| 114 | 0.128 | 0.143 (+12 %) | 0.137 (+7 %) |
| 170 | 0.082 | 0.097 (+18 %) | 0.087 (+6 %) |
| 226 | 0.061 | 0.074 (+22 %) | 0.065 (+6 %) |

So here the plan's model is 6 to 22 % too friendly in D. At zero temperature one R for both bits is 23 to 36 % too friendly. With the measured R set by hand for each bit, the fluid line is 6 to 25 % too friendly (`p1_bits_kin2.out`).

Where does this come from? For a single drain wave (one density in the whole cell, 353 K, 1 THz) the model is 5 to 10 % too large. With the wave speed corrected, 3 % remain, and at most 5 % and 5 degrees between 0.5 and 1.4 THz (`p1_cell2.out`). So the contact law itself is good to about 3 %. The rest is the model's wave speed: 1.401 Fermi velocities instead of 1.307 (zero temperature) or 1.264 (353 K). Part VI, Section 8, already says that its wave can be 6 to 8 % too fast. For D, a small difference of two waves, I did not separate the parts: with the corrected speed the fluid line still gives 4 to 16 % more than the kinetic cell.

### D with a contact is a small difference of two waves

One R for both bits, 1 THz, my linear line (`p1_bits.out`, last table):

| R | size of bit 1's wave over bit 0's | angle between them | D against R = 0 | D from the angle alone, against R = 0 |
|---|---|---|---|---|
| 0 | 0.90 | 40.5 deg | 100 % | 99 % |
| 57.2 | 0.88 | 10.5 deg | 8.7 % | 7.1 % |
| 100 | 0.86 | 6.8 deg | 4.7 % | 2.9 % |
| 150 | 0.86 | 4.8 deg | 3.1 % | 1.5 % |
| 200 | 0.85 | 3.7 deg | 2.3 % | 0.9 % |

Without a contact D comes from the angle. With 150 half of it comes from a size difference of 14 %. Anything that changes this balance by 10 to 20 % changes D by up to a factor of 2.4:
- A contact with less resistance for the denser bit makes the sizes equal. At an exponent of about 0.3 only the part from the angle is left.
- The clock is one gate voltage for both bits. The plan turns it into the same density swing for both. With the sheet's own capacitance the denser bit gets 8.6 % more. Without a contact this changes nothing. With one R for both bits it lowers D by 15, 28, 37 and 41 % at 57.2, 100, 150 and 200. Together with the exponent 0.5 it raises D by 13 to 17 % instead.

So the numbers for D at 100 and above are uncertain by about a factor of 2, whatever the codes say to three digits. The part from the angle is the robust part.

### What the law leaves out, one by one

"Better" and "worse" are for the cell, against a pure resistance of the plan's value.

| left out | effect | how much | basis |
|---|---|---|---|
| Limit at 353 K instead of zero temperature | worse | 57.2 becomes 63.3 by counting channels, 66 as the wave meets it. Reflected power 7.9 % becomes 4.8 %. D falls from 8.7 to 7.5 % of the ideal cell | `p2_ballistic.out`, `p1_table.out`, `p1_bits.out` |
| Density next to the metal | bit 0 worse, bit 1 better; D mostly worse | perfect contact at 353 K: 74 at density 0.8 and 55 at 1.4. For a perfect contact the law n^(-1/2) holds within 2 %. A real contact follows the density less: exponent about 0.26 from two points of Wang et al. | `p1_table.out` C, `p1_bits.out`, `p1_bits_kin2.out` |
| Denser graphene under the metal (doping of the right sign) | no help | the thinner side sets the limit. An abrupt step to 3 or 10 times the density gives 64 or 68 instead of 60 | `p1_cell.out` C |
| Doping of the wrong sign, junction of electrons and holes | worse | perfect metal behind a sharp junction 86 to 103, behind a smooth one of 5 or 10 nm 146 or 220. Measured: 2 to 3 times more for holes (Wang et al.) | `p1_cell.out` C |
| Top contact that overlaps the sheet | mixed, see below | at 1 THz 90 to 98 plus a reactance of +11 to +49i (overlap 300 nm or more, 0.10 ps under the metal); 148 + 80i for 0.03 ps | `p1_cell.out` E |
| Inductance of the carriers at the contact | none | -1.2i to -5.6i, at most 3 % of the resistance | `p1_table.out` |
| Gap without gates between metal and first gate edge | small | 10 nm add 1 - 4i, 20 nm add 2 - 8i, 50 nm add 5 - 21i. Below 20 nm it can be ignored | `p1_cell.out` D |
| Near field at the metal edge | small | order of (wave number) x (gate distance) = 0.02. Estimate, not computed | - |
| Change of R within one clock period | small | +-7 % (bit 0) and +-4 % (bit 1) at clock 0.400 and 57.2, less at larger R | `p4_noise.out` 6 |
| Steady drop of the bias current (223 A/m) | none for the wave if the gates are trimmed to the channel; costs heat | 12.8, 22, 34 and 45 mV at 57.2, 100, 150 and 200. This equals 6.6, 11.5, 17 and 23 % of the rest density if the gates are held against the lead. With a perfect contact the two bits differ by 3.5 mV, so one trim cannot fit both | `p2_ballistic.out` |
| Heat of the bias current | worse | at the source contact 1.9, 3.3, 4.9 and 6.5 times the drift heat of the whole cell at 57.2, 100, 150 and 200. The drain contact adds the same again | `p2_ballistic.out` |
| Heat of the clock | worse | see P4 | `p4_noise.out` 6 |
| Loss at the metal of the drain end | none | a drain contact without 1-THz current reflects like the ideal end, within 2 % | `p1_cell.out` F |

**Is there a way below the limit?** For a metal contact I know of one. If the number of channels changes slowly over the length in which electrons collide with each other, the limit can be passed (Stern et al. 2022, theory; Kumar et al. 2022, experiment). That length is 83 nm in this model. The end of the cell is abrupt.

**A tuned end avoids the limit altogether**, because no electron has to enter a metal at 1 THz (`p1_stub.out`). A stretch of sheet of about 340 nm behind the source end, with the cell's own gates and a closed far end, shows 19 at a friction time of 0.85 ps, 35 at 0.40 ps and 63 at 0.20 ps. It is sharp in frequency: 5 % off adds a reactance of 7 to 8. It cannot carry the drift current. With a perfect contact at its far end it shows 129. The middle line of a mirrored cell is the same idea and shows no contact at all.

**Top contacts.** The capacitance of the overlap carries part of the 1-THz current, so a top contact can be better at 1 THz than its steady value: steady 148 becomes 98 + 32i. But it stays near 90 to 100, because the wave then runs under the metal, where graphene is usually poor (I took 0.10 ps). A clean covered stretch of 240 to 250 nm would show about 15. That is the tuned end again. For the encapsulated stack the natural contact is one-dimensional and has none of this.

### What a contact does to the drift gain

From a closed formula for a uniform line (`p1_drift.out`):

| R | drift at threshold (Fermi velocities) | gain at half of the ideal threshold | gain at the largest drift that Part VI's rule allows: 0.29 with bit 0 / 0.40 in the unshifted cell |
|---|---|---|---|
| 0 | 0.27 | 6.3 dB | beyond threshold |
| 20 | 0.53 | 2.7 dB | 7.1 / 12.8 dB |
| 57.2 | 0.86 | 1.4 dB | 3.4 / 5.3 dB |
| 65 | 0.91 | 1.3 dB | 3.1 / 4.9 dB |
| 100 | 1.08, out of reach | 0.8 dB | 2.1 / 3.4 dB |
| 150 | none | 0.3 dB | 0.7 / 1.0 dB |
| 200 | none | 0.3 dB | 0.7 / 1.0 dB |

With any metal contact the threshold lies beyond the drift that Part VI allows. More drift also costs heat: 4 times that of the final design at 0.29 and 8 times at 0.40.

---

## P2. The values

"Read" says what I read. Full references are in `sources.md`.

| source | value | conditions | read | use here |
|---|---|---|---|---|
| Wang et al., Science 342, 614 (2013), doi 10.1126/science.1244358 | about 150 | electrons at high density (2.5 to 3 x 10^12, my reading of Fig. 1D); one-dimensional Cr/Pd/Au edge contact, graphene in hBN; room temperature; transfer-length method; the quantum limit is included | full text, not the supplement | yes: the right kind of contact |
| same | "as low as 100" | "in some devices"; density not given | full text | lower end of the range |
| same, Fig. 1D | 190 to 200 | electrons at 1.0 x 10^12; my reading of a log axis, uncertain by about a tenth | full text | yes: the cell's own density |
| Park et al., Adv. Mater. 28, 864 (2016), doi 10.1002/adma.201503715 | 23 (19 at 100 K) | room temperature; CVD graphene, n-doped by a polymer layer; Ti/Au on a pattern of edges; transfer-length method; density not found | abstract, and the review | no: needs at least 6.2 x 10^12 |
| Passi et al., Adv. Mater. Interfaces 6, 1801285 (2019), doi 10.1002/admi.201801285, arXiv:1807.04772 | 45 | 21 degrees C, in air; Au on CVD graphene with etched holes; back gate -40 V, about 2 x 10^13 holes (my arithmetic) | arXiv text, pages 1 to 12 of 26 | no: holes, 20 times the density |
| Giubileo and Di Bartolomeo, Prog. Surf. Sci. 92, 143 (2017), doi 10.1016/j.progsurf.2017.05.002, arXiv:1705.04025 | table: 23, 20 to 80, 50, 69, 88, 92, 100, 100, 125 | many metals and kinds of graphene; densities mostly not given | arXiv text with the table | review to cite |
| Zhong et al., Nano Res. 8, 1669 (2015), doi 10.1007/s12274-014-0656-z | below 100, lowest 69 | Pd, room temperature; density not in the abstract | abstract | background |
| Xia et al., Nat. Nanotechnol. 6, 179 (2011), doi 10.1038/nnano.2011.6 | 110 +- 20 | Pd top contact at 6 K; two to three times the limit; 75 % of the electrons go over | abstract | background |
| Shetty et al., ACS Appl. Nano Mater. 6, 6292 (2023), doi 10.1021/acsanm.3c00652, arXiv:2206.03839 | 67 (median) | Ti/Au edge contacts, but in the quantum Hall regime at a few kelvin | arXiv text, part | **no: not a room-temperature value in zero field** |

**Newer values.** I found none below 100 at room temperature near 10^12 per cm^2 with the density stated, up to 2026. This rests on about 13 searches. It is not a full review.

**The limit, derived.** A sheet with density n has 4 k_F/pi channels per unit width (spin and valley counted), k_F = (pi n)^(1/2). Two perfect contacts without scattering have (h/4e^2)(pi/k_F). One contact gets half of it:

    R = pi h / (8 e^2 k_F) = 57.19 ohm um at 10^12 per cm^2,  R as n^(-1/2)

The balance of the electrons that cross the contact gives the same 57.19. Corrections:
- **Temperature** (net density fixed): 61.8 at 296 K and 63.3 at 353 K. At 0.8 and 1.4 x 10^12: 71.9 and 52.3 at 353 K.
- **Friction in the sheet:** a transfer-length measurement or a long wave finds 4 % more: 59.6 at zero temperature and 66.0 at 353 K.
- **Warning for the paper:** part of the literature writes the limit as h/(2 e^2 k_F), which is 72.8. Shetty et al. do so. The paper must show its own derivation.

A partly open contact, where a share t of the electrons goes over, has R = 57.2 n^(-1/2) (2 - t)/t. So 100, 150 and 200 mean t = 0.73, 0.55 and 0.44 at 10^12 per cm^2.

---

## P3. Metal contacts and graphene plasmons

**What theory says.**
- Kapralov and Svintsov (2020): electrons carry the wave's energy into the lead. The damping rate is of the order of (Fermi velocity/length) x (share of electrons that go over). They advise long channels and contacts of HIGH resistance. Their formula is first order in (Fermi velocity/wave speed) and does not hold for this cell.
- Bandurin et al. (2018), supplement, Eq. (25): the contacts add the rate (s/L) ln(1/|r_s r_d|) to the friction rate.
- Crabb et al. (2021): finite impedances at the ends lower the growth of the drift instability. Equal ones remove it. They expect a loss at metal leads of the same order as friction, for a channel of 1 um and a faster wave.

**For this cell** (`p1_cell2.out` B; the rule is meant for weak damping, so values near 1 only mean "no resonance"):

| R | reflected power | contact rate (1/ps); friction 1.2 | quality factor |
|---|---|---|---|
| 0 | 100 % | 0 | 4.2 |
| 20 | 45 % | 1.6 | 2.1 |
| 45 | 15 % | 3.7 | 1.2 |
| 57.2 | 7.9 % | 5.0 | 1.0 |
| 65 | 4.9 % | 5.9 | 0.85 |
| 100 | 0.01 % (matched) | 18 | 0.3 |
| 150 | 3.6 %, opposite sign | 6.5 | 0.8 |
| 200 | 10.5 %, opposite sign | 4.4 | 1.1 |

In my kinetic cell the peak is gone at 100 and above.

**What has been measured.**

| work | metal at the ends of the resonator? | temperature, frequency | quality factor |
|---|---|---|---|
| Graef et al. 2018 | source contact behind a separately gated access region | 10 K and 30 K, 40 GHz | about 2 and 1.7 |
| Bandurin et al. 2018 (bilayer, 3 to 6 um) | yes, both ends | 10 K (seen up to 77 K), 2 THz | 4 to 11 |
| same | yes | 10 K, 0.13 THz | 0.2 to 0.7 |
| Caridad et al. 2024 | no, contacts lie outside the gated stretch | 300 K, 4.7 THz | above 6. The same lifetime means at least 1.3 at 1 THz |
| Kipp et al. 2025 | no | 20 K, below 1 THz | 5.7 |
| Soltani et al. 2020 (abstract only) | transistor channel | room temperature, 2 THz | overdamped, 25 to 70 fs |
| Alonso-Gonzalez et al. 2017 | no, etched edges | room temperature, 2.5 and 3.1 THz | lifetime 0.38 to 0.60 ps means 1.2 to 1.9 at 1 THz |
| Barcons Ruiz et al. 2023 (gate 2 nm away) | no, etched edges | room temperature, 1.8 to 4.3 THz | lifetime 0.5 to 1 ps means 1.6 to 3.1 at 1 THz |
| Jadidi et al. 2015 (350 nm between metal strips) | yes | terahertz | resonance seen; low mobility hides the loss at the contacts |

**So:** I found no gated graphene resonator with metal at its ends that shows a quality factor above 1 near 1 THz at room temperature. Without metal at the ends the measured lifetimes mean 1.2 to 3.1.

**One more point for the paper.** Part VI's friction time of 0.85 ps is two to three times longer than the 0.44 and 0.30 ps that Barcons Ruiz et al. report for graphene with a near gate at room temperature.

---

## P4. The noise rules

**Rule B is right.** The total thermal noise of the cell does not depend on the contact. For a line without loss this is an exact sum rule, which I checked to six digits. With friction and viscosity the total between 0 and 2 THz changes by at most 3 % from R = 0 to 200. The contact spreads the noise over a wider band, so the read, which looks at one carrier period, sees less of it (`p4_noise.out`):

| R | thermal noise of the read, against R = 0 | k(R)/k(0) | rule B: A_n(R)/A_n(0) |
|---|---|---|---|
| 20 | 0.927 | 0.589 | 1.57 |
| 57.2 | 0.831 | 0.331 | 2.52 |
| 65 | 0.816 | 0.302 | 2.70 |
| 100 | 0.758 | 0.218 | 3.48 |
| 150 | 0.700 | 0.155 | 4.51 |
| 200 | 0.657 | 0.120 | 5.47 |

For a cell 1 um wide the noise of the read is 0.00845 per quadrature at R = 0 and 0.00702, 0.00641, 0.00591 and 0.00555 at 57.2, 100, 150 and 200. Part VI's size 0.0038 is thermal for a cell 0.65 um wide. The plan expected 0.6 to 0.7.

**Rule A is not physical once there is a contact.** It gives the contact no noise of its own. The noise at the drain would fall as k(R), to 0.33 at 57.2, but the true noise falls only to 0.83. So rule A is 2.5 times too quiet at 57.2 and 3.5 times at 100. Its rows may show the difference, but they must not carry a claim.

**Is a source in series with the contact a fair stand-in?** Yes, in equilibrium.
- About two thirds of the noise at the drain really comes from the contact at 57.2 and above. The plan puts its source there.
- For each bit alone the stand-in is right within 7 %: up to 7 % too much for bit 0 and up to 7 % too little for bit 1.
- The noise current at the source end is right within 5 %.
- One flaw: all noise is packed into the tones within +-25 % of the carrier. At 57.2 only 74 % of the true noise (root mean square) lies there. So the noise close to the carrier is about 1.35 times too strong. The read over one period is right by construction. Any reading that averages over more periods would see too much noise, which is the safe side.

**What it misses with the clock on.**
- **Hot electrons.** With a contact most of the clock's power goes into the contact. My estimate of the mean rise of the electron temperature (linear, cooling time 2.5 ps, good to about a factor of 2):

| clock | R | rise, bit 0 / bit 1 |
|---|---|---|
| 0.140 | 0 | 30 / 21 K |
| 0.140 | 57.2 | 26 / 20 K |
| 0.260 | 57.2 | 89 / 70 K |
| 0.400 | 57.2 | 211 / 166 K |
| 0.400 | 100 | 187 / 148 K |
| 0.400 | 150 | 164 / 130 K |
| 0.400 | 200 | 147 / 116 K |

  Thermal noise grows by 3, 12 and 25 % for 20, 90 and 200 K. The rows with twice thermal noise cover this. The heat also shortens the friction time, which I did not estimate. The heat grows with the square of the clock. So the list rightly ends at 0.400, although the speed rule would allow more at 100 to 200.
- **Extra noise of a partly open contact under voltage:** at the clock 0.400 about 7, 13 and 17 % more noise power of the contact at 100, 150 and 200. None at 57.2.
- **Noise of the clock line.** A 50-ohm line without isolation adds 0.75 times the contact's own noise voltage (57.2, cell 0.65 um wide). Not in the plan.
- Noise that is born inside the cell while the clock changes the density. Not estimated.

**What it misses with drift.**
- The gain of the drift comes from the round trip, which all sources share. So the stand-in is amplified about as the true noise. This is an argument, not a calculation.
- Extra noise power of the contact from the bias: 0 to 1.5 % at 57.2, 1 to 4 % at 100, 4 to 10 % at 150, 10 to 17 % at 200.
- The bias heats the electrons by about 17 K at 57.2 and 57 K at 150.
- Slow (1/f) changes of the contact. Not estimated.

**A simpler rule.** White noise in series with the contact, with the strength 4kT(R + 18 ohm um), tones from 0.25 to 1.75 THz. The 18 stands for friction and viscosity of the whole sheet. It gives 0.90 to 0.97 of the true noise up to R = 57.2, 0.88 at 100, 0.85 at 150 and 0.82 at 200. It needs no run at rest and works the same way in both codes. It is simpler but less exact than rule B. I would keep rule B and use this rule as a check at one row.
**The simplest check of all:** add the noise of the read given above to the reads of a noise-free run. It needs no noise run at all. It cannot show what noise does inside the cell.

---

## P5. Labels, and the value to lead with

| R | plain label | source |
|---|---|---|
| 10 | what if: far below any metal contact at this density | needs 33 x 10^12 per cm^2 |
| 20 | what if: near the lowest published value (23, doped graphene, density not stated) | Park et al. 2016 |
| 30 | what if: no source | needs 3.6 x 10^12 |
| 45 | what if: the lowest published value for gold, on p-type graphene at about 2 x 10^13 holes | Passi et al. 2019 |
| 57.2 | the limit of any metal contact at 10^12 per cm^2, reached at zero temperature | derivation in P2 |
| **65 (missing in the plan)** | **a perfect contact on this cell at 353 K** | `p1_table.out`: 65.5 for the plan's law |
| 100 | the lowest reported for one-dimensional contacts to encapsulated graphene, some devices, density not stated | Wang et al. 2013 |
| 150 | a good one-dimensional contact as made; electrons at 2.5 to 3 x 10^12 | Wang et al. 2013 |
| 200 | the same kind of contact at the cell's own density, read from the curve (190 to 200) | Wang et al. 2013, Fig. 1D |

The rows 20 to 45 have a second use. A tuned end without a metal contact can show such values at the carrier, 19 to 35 for friction times of 0.85 to 0.40 ps.

**Lead with 150.**
- It is measured, at room temperature, for electrons, on graphene in hBN, with the kind of contact that this stack needs.
- It lies in the middle of the real range, 100 to 200.
- The plan has noise rows for it.
- It is still a little friendly: at the cell's own density the same curve gives 190 to 200. The text should say so.

**Always show 57.2 and 65 next to it.** They carry the stronger statement. If the half adder or the drift gain fails there, no metal contact at this density can save it.

**Use electrons in the cell.** Contact metals with a work function below about 5.4 eV dope graphene n-type (Giovannetti et al. 2008), and holes had two to three times the resistance (Wang et al.).

---

## What my linear line expects

Use this only after the three programs have stored their numbers. Same clock for all rows, no drift. First number: one R for both bits. Second number: R of each bit with the exponent 0.26.

| R | D against R = 0 | D over the noise of the read, against R = 0 | the same with the clock 0.400 instead of 0.140 |
|---|---|---|---|
| 20 | 27 % | 30 % | 84 % |
| 57.2 | 8.7 / 7.5 % | 10 / 9 % | 30 / 26 % |
| 65 | 7.5 / 6.2 % | 9 / 8 % | 26 / 22 % |
| 100 | 4.7 / 3.2 % | 6 / 4 % | 18 / 12 % |
| 150 | 3.1 / 1.6 % | 4.4 / 2.3 % | 13 / 7 % |
| 200 | 2.3 / 1.0 % | 3.6 / 1.5 % | 10 / 4 % |

A cell four times wider has half the noise. The speed rule (0.386) may exclude the clock 0.400 at 57.2, and clocks above about 0.20 at R = 20. My line overstates the fluid speed without a contact, so this may be too strict.

**Two by-products.**
- The kinetic mirrored cell (no contact at all, 353 K) has a D of 1.91 at 1 THz and at most 2.61, at 0.90 THz. My linear line with the model's speeds has 3.53 at 1 THz. So the model overstates the mirrored cell, and the cell should be cut about 7 to 10 % shorter. This matters for Part VII.
- The density step at the edge of the bit gate has a resistance of its own, about 2 ohm um. It can be ignored next to a contact.

---

## Tests

| test | result |
|---|---|
| Limit of one contact from two derivations | passed: 57.190 and 57.190 |
| Two kinetic methods against each other (three friction times) | passed: largest difference 0.0003 |
| Kinetic solver at zero frequency against the known Milne number 0.8183 | passed: 0.8183 |
| Convergence with four meshes | passed: no change in four digits |
| The earlier number 63.5 - 5.4i | reproduced; its imaginary part comes from the definition |
| Cell-long kinetic solver against the first solver | passed |
| Cell-long kinetic solver against the fluid line at very frequent collisions, one density | passed: within 0.4 % |
| The same with a density step | **not equal:** 3 % (bit 0) and 11 % (bit 1) lower. I read this as the resistance of the step |
| My prediction for that step, 6.8 and 8.9 ohm um | **failed:** the best fit is 1.6 to 2.7. A corrected formula, written afterwards, gives 2.6 and 4.1, which is still too high |
| First-order loss formula of Kapralov and Svintsov in the limit of a fast wave | **not confirmed:** they have 1.70, I find 2.4 to 3.05, rising to 3.27 (times Fermi velocity/wave speed) |
| Effect of the density law on D, kinetic cell against linear line (exponents 0.26 and 0.5 at 114, 150, 200) | agrees for 0.26: 0.66, 0.53, 0.41 against 0.63, 0.53, 0.43. Less well for 0.5: 0.96, 0.86, 0.77 against 0.82, 0.76, 0.70 |
| Sum rule of the noise | passed: 1.000000 for four contacts |
| All noise sources added against the fluctuation-dissipation theorem | passed: within 0.1 % |
| Closed drift formula against the linear line, no drift | peak 5.22 against 5.32, 2 % off. A first version without memory in the viscosity was 7 % off |
| Heat estimate against Part VI's friction heat (clock 0.140, no contact) | **weak:** I get 73 and 53 MW/m^2, Part VI has 24 and 34. Hence "good to about a factor of 2" (up to 3 for bit 0) |

Errors that I made and corrected on the way: the first version of `p2_ballistic.py` had wrong values at finite temperature, and its table of open shares used a wrong formula. Both were corrected and run again.

## Not done, and not certain

- I did not read the full text of Park et al. and Soltani et al., nor the supplement of Wang et al. Pages behind a robot check were left alone. The density in Park et al. is therefore unknown to me.
- The kinetic work is linear and without drift. A strong clock and a drift current were not treated kinetically.
- The open share t was taken as the same for all angles, and (except in `p1_bits_kin2.py`) for both bits. A share that falls with the angle (cos) gives 83 instead of 60 for t = 1 in the middle.
- The density law of a real contact between 0.8 and 1.4 x 10^12 is not known from a table. I read two points from one curve (195 at 1.0 and 150 at 2.75 x 10^12). With a reading error of a tenth on each, the exponent 0.26 can be anything from about 0.06 to 0.46. This matters for D from 100 upwards.
- Near field of the metal edge, noise born inside the driven cell and slow noise of the contact are estimates or were not done.
- The heat numbers are estimates. The cooling time of 2.5 ps is my choice. With 1 to 5 ps the +211 K becomes +161 to +236 K.
- The search for newer contacts was short.

## Files in this folder

`p1_kinetic.py` (output `p1_kinetic_tests.out`), `p1_table.py`, `p1_local.py`, `p1_cell.py`, `p1_cell2.py`, `p1_bits.py`, `p1_bits_kin.py`, `p1_bits_kin2.py`, `p1_stub.py`, `p1_drift.py`, `p1_step.py` (also `p1_step_first_run.out`, the failed prediction), `p2_ballistic.py`, `p4_noise.py`, each with its `.out` file; `tools\pdftext.py`; `sources.md`.
Run with `python -B -X utf8 <script>`. The longest (`p1_cell.py`) took about 23 minutes on two threads while other jobs ran. No graphics processor was used.
