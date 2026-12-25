# Contact test, first part: what a real source contact does to Part VI's cell

23 December 2026. Written by the orchestrating session (Claude Fable 5.2) from the reports of four subagents
(Claude Opus 5.6). Everything here is a result of the cell model. Nothing was built or measured. Nothing is published.

**State.** The first part is done: the signal and the drift gain with a contact, without noise. The second part is
running: the half adder with noise in both codes, with counts of wrong outputs. This page will be replaced by the full
result when the second part is in.

## The answer so far

1. **A real contact takes most of the signal that tells the two bit values apart.** With the best contact that any metal
   can make at this electron density (57.2 ohm um), 12.8 % of that signal is left without drift and 5.8 % with drift.
   With a contact as it is really made (150 ohm um), 5.1 % and 1.7 % are left.
2. **The drift gain is gone.** It falls from 6.3 dB to 0.5 dB at 57.2 ohm um. From 100 ohm um on the drift makes the
   wave slightly weaker, not stronger.
3. **Both of Part VI's codes and an independent third program agree**, within about 1 % at every contact. The estimates
   of 20 December are confirmed.
4. **A stronger clock brings back a part.** Without drift and with 57.2 ohm um, a clock of 0.320 (Part VI used 0.140)
   gives 28 % of Part VI's signal. With 150 ohm um even the strongest clock of the plan gives 14 %.
5. Whether the half adder still gives no wrong output with noise is being counted now. An estimate from the numbers
   above, not a run: at 57.2 ohm um about one or two wrong SUMs in a thousand slots; from 100 ohm um on, wrong outputs
   in any test of a few hundred slots, unless the cell is made wider.

## The numbers

Signal that tells the bits apart ("wave for unequal bits"), as a share of its value without a contact, at Part VI's own
clocks. In each field: first code / second code / third program.

| contact (ohm um) | what it stands for | no drift (clock 0.140) | angle between the two bit waves | with drift (clock 0.060) | drift gain at half the threshold |
|---|---|---|---|---|---|
| 0 | Part VI's ideal source end | 100 % | 31 degrees | 100 % | +6.3 dB |
| 10 | lower than any metal contact can be here | 63.5 / 63.4 / 63.4 % | 24 | 47.1 / 47.2 / 47.0 % | +3.5 dB |
| 20 | the same; near the lowest published value (23, on doped graphene) | 40.2 / 40.1 / 40.1 % | 18 | 24.4 / 24.4 / 24.4 % | +2.3 dB |
| 57.2 | the limit of any metal contact at this density, at zero temperature (about 65 at the cell's 353 K) | 12.9 / 12.8 / 12.8 % | 6.4 | 5.8 / 5.8 / 5.8 % | +0.5 dB |
| 100 | the lowest reported for the kind of contact this stack needs | 7.1 / 7.0 / 7.0 % | 2.5 | 2.7 / 2.7 / 2.7 % | -0.1 dB |
| 150 | a good contact of that kind as made | 5.1 / 5.1 / 5.1 % | 1.0 | 1.7 / 1.7 / 1.7 % | -0.3 dB |
| 200 | the same kind of contact at the cell's own density | 4.3 / 4.3 / 4.3 % | 0.5 | 1.3 / 1.3 / 1.3 % | -0.3 dB |

The single waves fall much less than their difference: at 57.2 ohm um each bit's wave keeps 41 to 50 % of its size
without drift (28 to 29 % with drift). What is lost is the angle between them, on which Part VI's phase control rests.

Strongest clock of the plan's list that keeps the fluid slower than Part VI's speed rule (0.386), without noise. Signal
as a share of Part VI's signal without a contact, first code / second code:

| contact (ohm um) | no drift: clock, signal | with drift: clock, signal |
|---|---|---|
| 20 | 0.200, 53.6 / 53.5 % | 0.140, 48.9 / 49.3 % |
| 57.2 | 0.320, 28.0 / 27.9 % | 0.260, 22.8 / 23.1 % |
| 100 | 0.400 (end of the list), 19.0 / 18.9 % | 0.320 (end of the list), 13.6 / 13.7 % |
| 150 | 0.400 (end of the list), 14.0 / 14.0 % | 0.320 (end of the list), 8.9 / 9.0 % |
| 200 | 0.400 (end of the list), 12.0 / 12.0 % | 0.320 (end of the list), 7.1 / 7.1 % |

Noise. Part VI's noise size is the thermal noise of a cell 0.69 um wide. A contact lowers the thermal noise at the drain
only a little (to 84 % at 57.2 ohm um, 71 % at 150), so the signal falls much more than the noise.

## Why this happens

The cell works as a resonator: the wave runs to the source end, comes back, and builds up. The bit shifts the resonance,
and that turns the phase. An ideal source end sends the whole wave back. A contact takes energy out of the wave at each
return: with 57.2 ohm um about three quarters of the clock's power go into the contact. At about 100 ohm um the contact
matches the wave and sends nothing back, so the resonance is gone, and with it the phase shift and the drift gain.

## What the contact values rest on

The limit of a perfect contact is 57.2 ohm um at 10^12 electrons per cm^2 and zero temperature (two derivations give the
same number); at the cell's 353 K it is about 65. Measured values for the right kind of contact (a one-dimensional edge
contact to graphene between boron nitride): about 150 at high density, "as low as 100" in some devices, and 190 to 200
at the cell's own density, read from a curve of Wang et al., Science 342, 614 (2013),
https://doi.org/10.1126/science.1244358. Values of 20 to 45 exist only for much denser or doped graphene, for example
23 in Park et al., Adv. Mater. 28, 864 (2016), https://doi.org/10.1002/adma.201503715 (read from its abstract). The
subagent found no measured value below 100 at room temperature near this density, in a short search.

## What is not certain

- These are three solutions of one model. Their agreement says that the model was solved correctly, not that the model
  is right.
- The contact is a plain resistance, the same for both bits. A kinetic calculation by one subagent says that this is a
  fair model at 1 THz, within 1 to 3 %. But from 100 ohm um on the signal is a small difference of two nearly equal
  waves, so details shift it strongly, for example how the contact's resistance follows the density under it. At 57.2
  ohm um that changes the signal by +39 % without drift and -9 % with drift. The second part runs this at every contact.
- Strong clocks heat the electrons (estimate: 120 to 210 K at the clock 0.400, good only to a factor of 2 to 3).
- The test was not blind: the plan that the subagents read quotes the estimates of 20 December.

## What I changed in the plan for the second part, and why

Written into `PLAN.md` below a dated line before any run with noise:
65 ohm um added (the real bound at 353 K); 200 ohm um added to the runs with noise; the contact that follows the density
run at every contact; if a case fails with thermal noise, the same test with half and a quarter of the noise (cells 4
and 16 times wider), to say how wide a cell would have to be; one noise table for both codes.

## Files

Plan: `PLAN.md`. Reports: `first\REPORT.md`, `second\REPORT.md`, `ref\REPORT.md`, `physics\REPORT.md` (with
`physics\sources.md`). Part VI's package was not changed (601 files, same hashes as before the test).
