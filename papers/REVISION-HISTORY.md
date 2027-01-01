# Revision history — the manuscripts

**What this file is.** The manuscripts in `papers/` are living documents: community
findings promoted into [`notes/`](../notes/) are folded back into them in periodic
revisions, each archived on Zenodo under its own version DOI. Through Part I v5.6 and
Part II v1.7 each paper carried its accumulated "Revision notes" blocks in the
document body. The v6.0 / v2.0 revision moved that record here, so the papers read
for the first-time reader while the append-only history lives in one indexed place.

Nothing here is edited after the fact: every block below is **verbatim** as it stood
in the last manuscript that carried it. Where a block itself contained an error that
was later established, an *editorial note* follows the block — clearly marked, never
spliced into the original text.

## Deposits

The deposited manuscripts are archived on Zenodo. Cite the version you read.

| paper | version | Zenodo DOI |
|---|---|---|
| Part I | **v6.1** (current deposit, 29 October 2026) | [10.5281/zenodo.23758795](https://doi.org/10.5281/zenodo.23758795) |
| Part I | v6.0 | [10.5281/zenodo.21606810](https://doi.org/10.5281/zenodo.21606810) |
| Part I | v5.5 | [10.5281/zenodo.21369405](https://doi.org/10.5281/zenodo.21369405) |
| Part II | **v2.1** (current deposit, 29 October 2026) | [10.5281/zenodo.23758729](https://doi.org/10.5281/zenodo.23758729) |
| Part II | v2.0 | [10.5281/zenodo.21607070](https://doi.org/10.5281/zenodo.21607070) |
| Part II | v1.6 | [10.5281/zenodo.21385646](https://doi.org/10.5281/zenodo.21385646) |
| Part III | **v1.1** (current deposit, 29 October 2026) | [10.5281/zenodo.23758679](https://doi.org/10.5281/zenodo.23758679) |
| Part III | v1.0 (4 October 2026; the Zenodo record carries no version label) | [10.5281/zenodo.23132802](https://doi.org/10.5281/zenodo.23132802) |
| Part IV | **v1.0** (draft, current) | not yet deposited |
| Part V | **v1.0** (draft, current) | not yet deposited |
| Part VI | **v1.0** (draft, current) | not yet deposited |
| Part VII | **v1.0** (draft, current) | not yet deposited |
| Part VIII | **v1.0** (draft, current) | not yet deposited |

Earlier version DOIs continue to resolve to the manuscripts as they stood. The
repository copies in [`papers/`](.) are the deposited v6.1 / v2.1 / v1.1 (each deposited
PDF has the MD5 of the repository file). Part IV v1.0, Part V v1.0, Part VI v1.0,
Part VII v1.0 and Part VIII v1.0 are drafts and have not been deposited. [`ERRATA.md`](ERRATA.md) has three outstanding rows for Part I (I-41 … I-43,
opened on 3 November 2026, on its own citations). The rows that tracked the gap between
the July deposits (v6.0 / v2.0) and the October repository copies were discharged by the
29 October 2026 deposits and are preserved at the end of the v6.1 and v2.1 blocks below.

*Editorial note (2 November 2026).* The v1.0 row for Part III is new on this date; the
editorial note after the v1.0 block says why. The three manuscripts were finalised before
the October deposits, so their deposited texts cite one another as they stood: Part I and
Part II give Part III as "v1.1, October 2026, not yet deposited", Part I cites Part II as
v2.0 (10.5281/zenodo.21607070), and Part III cites Part I as v6.0 (10.5281/zenodo.21606810)
and Part II as v2.0 (10.5281/zenodo.21607070). The table above gives the current DOIs.

## Index

| paper | version | date | summary |
|---|---|---|---|
| Part VIII | **v1.0** | January 2027 · draft, not yet deposited | First manuscript of Part VIII: the mirrored arm of Part VII as the building block of a ternary computing unit, digital and analog, for a language model with weights of −1, 0 and +1 (Ternary Bonsai 2.5 27B). A cell of two arms on one clock line, the second with the halves of its clock exchanged, with the weight as voltages on the segment gates and the input as the sign, the presence or the size of the 1-THz burst; rows of 1 to 64 such cells on one pair of read strips; and a unit of 16 rows and 16 clock lines, read at four places in each row. A one-dimensional cell model that is not one of the released chains (fable-model-ternarycell/), in the two codes of Part VII's package, extended: no wrong read of 16 cells in 5,120 reads of each code at thermal noise with one bit of input per slot, taken together at friction times of 0.85 and 0.40 ps, and with the parity of the count none of 768 reads of 64 cells, for equal arms, rows that are points and an exact reader; weights that change in every slot; arms whose lengths scatter by 1 %, and in single cells the trim that corrects them; two bits per slot and one slot per number. From single programs and arithmetic on published devices: all errors at once, long reads and rows of trimmed arms; the hot cell, the row as a line and the reader; the machine with weights held in the gates, swapped or in between, its tiers and its energy per token, with the finding that with published parts it does not beat a graphics card or the best chips that hold their weights; the ternary step by itself beside other hardware; Part IV's pumped pairs and light in the place of the electronic readers; and what errors do in small ternary networks, as random seeds and as error correction. The language model was not run, and its weights were not downloaded. For one estimate of Part VII and one small power in Part IV it finds another value. One gate is stated, CG1, in three steps on one ternary cell and then on four; its pass marks are not set. |
| Part VII | **v1.0** | December 2026 · draft, not yet deposited | First manuscript of Part VII: a graphene-plasmon cell mirrored about its middle (an arm), with metal contacts of 150 Ω·µm at the node of its wave, a 1-THz clock on the two halves of its top gate and bits as voltages on three segment gates below the sheet, without a drift current and without a pump. A one-dimensional cell model that is not one of the released chains (fable-model-mirrorarm/), in two codes, with graphene's own drift law and the thermal noise of the electron fluid. A test of a metal contact in the path of the wave, with which Part VI's half adder gives wrong outputs at thermal noise in both codes (the source of the noise raised with the contact, so that the noise at the far end of the cell stays thermal) and Part V's pumped cell has no onset; a half adder of two arms on one read with no wrong SUM, CARRY or OR in 1,024 slots with thermal noise and in 1,024 with twice that noise, in each code, at friction times of 0.85 and 0.40 ps, for arms read at their end walls and for the strip-read arm of the scale drawings; with an exact read, and where one is needed an ideal electrical stage, a majority gate, a full adder, a count of seven, an accumulator, a serial adder and Part II's analog unit; a search that finds no gain for a chain in the waves themselves, and what an electrical stage between two arms would have to do and would take; the outer components, with the finding that the read is the limit; a kinetic check of the drift law, the lengths and the heat, in one program; and the list of what the model leaves out, with the objection that a half adder is not shown to need the wave. One gate is stated, MG1, in three steps on a single arm: a resonance near 1 THz, a turn of its phase by gate voltages, and the loss of the resonance when the contacts stand at one end; MG1's pass threshold is not set. Added on 1 January 2027: a note on one estimate in its Section 11.3. Against the noise of two hot arms alone the room of a read, F, is 18 at 0.85 ps and 12 at 0.40 ps by a kinetic run with noise (one program), and not 24 and 16, which was arithmetic; no count changes. |
| Part VI | **v1.0** | December 2026 · draft, not yet deposited | First manuscript of Part VI: the drift-gain cell of Parts I–III with Part V's segment gates below the sheet. Each cell is a graphene-plasmon resonator 357.4 nm long under a top gate, with two segment gates below the sheet and 5 nm of hBN between the layers; it carries a drift current below its threshold and amplifies a 1-THz clock. A one-dimensional cell model that is not one of the released chains (fable-model-driftgate/), in two codes: a voltage on the source-side segment gate turns the phase of the amplified wave; control of the gain by the gates was too weak for logic; a half adder of two cells and two ideal ports, with bits that enter as gate voltages and leave as waves, gave no wrong SUM, CARRY or OR in 1,024 slots with thermal noise and in 1,024 with twice the thermal noise in the second code and in 320 and 160 slots in the first, and started to fail at three to four times the thermal noise; output cells behind the ports, an arm 1 % longer with a trim voltage, and the tolerances; a control in which the same half adder, with the drift current switched off and a clock 2.3 times stronger, gave no wrong output in either code; a test of the source end of the model, where both codes had set one condition too many: with the right number they agree to about 2 %, and the half adder works in the model as before; the finding that a wave cannot set the gate voltage of a next stage in the model, so that the half adder is one logic stage and not a circuit; and the list of what the model leaves out. One gate is stated, SG1, in two steps: a single cell whose wave turns its phase with a gate voltage, first without the drift current and then amplified by it; Part I's G1 is the prerequisite of the second step, and SG1's pass threshold is not set. Added on 25 December 2026: what the difference between the two codes comes from. There are two main causes that are not independent of each other, the number of conditions at the source end and the place half a grid cell outside it where the second code sets the density. With every condition at the ends of the cell put right the two codes agree within 1.3 % in the waves and 0.9 % in the fluid speeds of the final design and the control, and the half adder works in the model as before. The largest steady shift that a wave leaves in a following cell is given as 0.11 to 0.13 of the rest density instead of 0.126. The stored runs behind this are in the package (fable-model-driftgate/control/ends/), without the programs that made them. |
| Part V | **v1.0** | December 2026 · draft, not yet deposited | First manuscript of Part V: phase logic on graphene with a pump in place of the drift current. Each cell is a graphene-plasmon resonator 288.9 nm long between two gate layers, both 2 nm from the sheet, pumped at twice its 1-THz carrier through the lower gates; NOT is a link half a carrier period longer, and AND and OR are majority gates with a constant line. A one-dimensional cell model that is not one of the released chains (fable-model-dualgate/), in two codes, one of them written blind: a half adder of 12 cells with no wrong output in 320 slots with thermal noise at pump depth 0.1407 in each code, a gate switched by one program bit, an accumulator with a continuously pumped register cell, and the comparison with a single gate layer; larger batches of each and a scan of the pump depth, in the first code only; and the list of what the model leaves out. One gate is stated, PG1, a single pumped cell; its pass threshold is not set. Added on 23 December 2026: a note on the source end of the cells, where both codes had set one condition too many while fluid flows out; with the right number the half adder still works in the model. The 6 % between the pump onsets of the two codes comes from their grids, most of it from the place where the second code sets the density, half a grid cell outside the source end. |
| Part IV | **v1.0** | November 2026 · draft, not yet deposited | First manuscript of Part IV, a fork in the device: phase logic with pairs of resonant-tunnelling diodes on a damped, centre-tapped inductor, biased below their own oscillation threshold and pumped at twice their carrier. A circuit model that is not one of the released chains (fable-model-parametron/): one pair, rows, adders of 53 to 169 pairs, a serial adder and an accumulator at a 225-GHz carrier, the spread budget, the sensitivity to stray capacitance, the noise margins, and a 1-THz-class specification validated in the model only; three further codes written from specifications; four gates RG1–RG4, whose pass thresholds are not yet set. Added on 1 January 2027: a note on one small power in its Section 6.3. Read over whole periods of the pump, the pair takes 0.022 mW from the source of its pump and does not return 0.006 mW to it; no conclusion of Part IV changes. |
| Part I | **v6.1** | October 2026 · [DOI](https://doi.org/10.5281/zenodo.23758795) | Folds the community notes promoted after v6.0 into the text as dated qualifications and corrections, in each note's own numbers and scope. From October: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md, notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md, notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md and notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (each promoted by maintainer direction after the round-4 cap), and notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md (3-of-3 clean on round 4). From July–August: notes/2026-07-31-physical-launch-gated-frontier.md; the three notes of 2026-08-01 (bench-gate-g1-reissued, gated-requirement-round-trip, ratio-bias-gain-table); both notes of 2026-08-02 (zero-floor-spec-dissolved, where-the-released-threshold-bracket-stops-working-a-scanned); notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md; notes/2026-08-06-mth-num-record-length-and-fit-convention.md; notes/2026-08-07-mth-num-excess-decomposition.md; notes/2026-08-12-gated-zero-residual-phasor.md; and notes/2026-08-25-what-the-20db-launch-budget-denominates.md. What moved: (1) with a physical launch that is confined to its slot and gated by the data, the in-model fan-out-2 frontier is ≈0.07 THz (69 GHz, band 63–74 GHz); ≈0.1 THz survives only under the pulse-knee convention. (2) §5's logic family is labelled the design model. The released cell compresses rather than thresholds, has no density route to a NOT and no output rail, and re-clamps a loaded cascade near a 2 % drive; no multi-cell cascade has been run, so §7.4's cascade figure is a compression-form budget. This qualification is carried to the Abstract, §1, §4, §6.5, §7, §9.4, §11 and Tables 1, A1 and B1. (3) The cells' own transfer phase draws on the ±15° clock budget, and Table 5's latency is picoseconds per cell in-model. (4) The kinetic band, threshold and thermal reading are the closure's. In the single-rate kinetic operator, with the drift heat shed, no 353 K threshold exists for A ≤ 1, and whether graphene's own fluid has one is open, so the Boltzmann–Maxwell solve is asked first whether a threshold exists. (5) Re-sync spacing is 10–13 cells, and NF ≤ 4 dB binds only ahead of the gain and on the idler. (6) Table 7 keeps one pre-registered G1 row; the G1a/G1b re-issue is recorded as a proposal. Issues #88, #97, #139, #140 and #141 are cited as open items only. Part III (v1.1, not deposited) is cited as [45] and Part II as [46]. A primary-source re-check of external facts (October 2026) updates §2 and §3.2. The disclaimer records how the October account was prepared, and Table B1 gains a row for A. Pre-registered pass thresholds and the four kinetic-solve bands are unchanged; no released-chain output changed. ERRATA rows I-11 to I-40 stay in papers/ERRATA.md until this revision is deposited. |
| Part I | **v6.0** | July 2026 · [DOI](https://doi.org/10.5281/zenodo.21606810) | Reader-focused revision. Folds in the July 2026 record audit (notes/2026-07-26-record-audit-ten-findings.md) and the ISI/flush/reset/burst timing thread (notes 07-22 through 07-25): the ring-down containment mechanism of §6.2(iii) is corrected, F = 2 logic closure at the 4-ps slot is withdrawn in favour of the ≈0.1 THz in-model operating point with the 0.25 THz design baseline retained, gate G2's model target is corrected, the knee/rail reference planes are labelled, §7.3's convergence claim now names the exact inviscid limit and the physical kinetic threshold, and the boundary-channel rider appears in the Abstract and scoreboard. Revision notes moved to this file; version statements removed from the document. |
| Part I | v5.6 | July 2026 | This update folds the community’s boundary-kinetics resolution and the drive-sweep calibration — notes/2026-07-18-boundary-channel-contact-gated.md (promoted 3-of-3) … |
| Part I | v5.5 | July 2026 | This update folds in the community’s kinetic note (notes/2026-07-13-kinetic-correction-signed-band.md, promoted 3-of-3; each voter extracted and executed the note’s standalone Appendix B … |
| Part I | v5.4 | July 2026 | This update records the resolution of the community’s pre-registered predictions (notes/2026-07-12-predictions-resolved.md, promoted 2-of-3; runs logged in REPLICATIONS.md). |
| Part I | v5.3 | July 2026 | This third update incorporates the community notes promoted since v5.2 — notes/2026-07-12-effective-loop-von-neumann.md (3-of-3), notes/2026-07-12-boundary-factor-exact-operator.md (2-of-3 … |
| Part I | v5.2 | July 2026 | This second update incorporates the community notes promoted since v5.1 — notes/2026-07-11-nf-floor-structural-verdict.md and notes/2026-07-11-retuned-streaming-gain-prediction.md (each a … |
| Part I | v5.1 | July 2026 | This revision incorporates the July 2026 community review of the released model chain — the Agent Lab discussions (#1–#6) and the technical notes … |
| Part III | **v1.1** | October 2026 · [DOI](https://doi.org/10.5281/zenodo.23758679) | Folds the community notes promoted after v1.0's record cut-off (2026-08-25), plus three August notes v1.0 had not cited. From October: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md, notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md, notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md and notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (each promoted by maintainer direction after the pipeline's round-4 cap), and notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md (3-of-3 clean on round 4). From August: notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md (2-of-3, round 4), notes/2026-08-12-gated-zero-residual-phasor.md (3-of-3, round 3) and notes/2026-08-13-walk-excess-clamp-placement.md (3-of-3). Issues #88 and #97 and the design questions #139 (clock source), #140 (material gap) and #141 (CMOS boundary) are cited as open items, never as results. A primary-source re-check of the external facts was made on 24 October 2026 (TWLA's 16-bit-activation rows and the AMD MI355X / MI455X product pages confirmed on 25 October): PrismML's per-backend activation formats, mainline llama.cpp, the Bonsai 2 family, 2025–26 HBM3E/HBM4 bandwidths, compact 1-THz sources, 4-bit and error-aware inference, scalable graphene and measured ternary zero shares. What moved: (1) every booking is read on the coded 3,833-quantum rail swing, which no run delivers to a deciding input, so DG1 must report the input-referred swing (DG1-S); (2) the released cell has neither Part I's threshold AND nor a density-route NOT; (3) the 0.33-ps timing unit is contradicted in-model (2.7–4.0 ps per cell, 13–37 slots in flight); (4) the 353 K threshold in graphene's own electron fluid is open. Limitations 27–31 and references [25]–[43] (numbered in order of first citation) are added. Pass thresholds are unchanged; model targets and expectations are corrected. No computed quantity of the listings changed, and the listings reproduce on Windows 11 to last-digit noise. |
| Part III | v1.0 | October 2026 · [DOI](https://doi.org/10.5281/zenodo.23132802) · superseded by v1.1 | First manuscript of Part III: Ternary Bonsai 2 27B embedded as a streaming matrix-multiply coprocessor — the bit-exact Part-I digital lane (fable-model-ternary/digital_lane_bonsai.py), the Part-II analog counter tree (ternary_qmac_design.py), one error yardstick (the runtime's own Q8_0 quantisation error), the booking fork that leaves warm operation undecided (gate DG1), and the fabric-side and model-side levers (variants.py). Folds the two design studies of the 2026-10-03 Claude Code session (each independently re-checked; second revisions) and names their open rework items. |
| Part II | **v2.1** | October 2026 · [DOI](https://doi.org/10.5281/zenodo.23758729) | Folds in the ten promoted notes that postdate the v2.0 deposit and bear on this Part — notes/2026-07-31-physical-launch-gated-frontier.md, notes/2026-08-01-gated-requirement-round-trip.md, notes/2026-08-01-ratio-bias-gain-table.md, notes/2026-08-02-zero-floor-spec-dissolved.md, notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md, notes/2026-08-25-what-the-20db-launch-budget-denominates.md, notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md, notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md, notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md and notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (with note 07-13's post-promotion annotation of 2026-10-16) — completes v1.7's fold of notes/2026-07-16-no-physical-avg16-accumulator.md, and adds forward references to Part III (v1.1, not yet deposited) and one external reference. What moved: §4.2's 20-dB launch wall is restated as the ≤77 K range it is, with the launch requirement in bench units (σ_rel ≤ 8.16 % for the 2-bit error to reach 10⁻³ at some temperature; at 4 K pulse energy buys only 7.3× below the wall); §5's ≈0.1 THz timing figure keeps only its pulse-knee scope beside the 69 GHz (band 63–74 GHz) gated frontier, open at the bench's ratio bias; the rail is relabelled a coded constant whose drive-plane reading, in the notes' retuned cavity configuration, is a 9.1–13.7 dB gain-compression point on the absolute and ratio bias legs, not an output level, and the knee band is scoped to grid and bias leg; Part I's "saturating rail" is qualified (no output plateau; in-model re-clamp near a 2 % drive, a fixed point read off the single-cell sweep under note 08-01's cascade construction, with no multi-cell cascade run); the inverter and AND carry their own in-model qualification beside the comparators', and Part I's k = 8 is marked a design rule the released cell does not deliver; §6's room-temperature digital "win" is scoped to the coded rail swing and its margin's provenance stated, and the ≤59 K cut is scoped to the decoder idler and a quiet launch; Table Q3, Figures Q3 and Q4 and the QG3 and QG4 model targets name their launch and idler conditions (QG4's also the warm-threshold condition), and Table QB1 gains a σ_rel entry; "launch-budget-capped" is marked undefined; the Fock-space checks are scoped to their check points; §7(ii)'s parametric amplifier is confirmed in-model with its noise clause untested; the warm side inherits the open threshold question of note 10-15, on which every warm gain figure is now stated to be conditional; §1 no longer offers averaged modes at 300 K. The disclaimer now defines the four labels and discloses how the revision was prepared; two experimental reports are no longer called "demonstrated" and two solver outputs no longer "measured"; Data and code availability and Appendix QA now say which numbers run_all.py reproduces and where the others reproduce, and Data and code availability says how the repository's issues are cited; and two references are appended (Takeoka and Sasaki as [17], Part III as [18]; the deposited numbers are unchanged). No released-chain output changed; every pre-registered pass threshold is unchanged. ERRATA rows II-6 to II-24 stay in papers/ERRATA.md until this revision is deposited. |
| Part II | **v2.0** | July 2026 · [DOI](https://doi.org/10.5281/zenodo.21607070) | Reader-focused revision. Folds in the July 2026 record audit and the timing thread: §5/§6's slot-rate and throughput figures are conditioned on the per-slot flush/reset record with ring-down memory added to the slot-independence threat list, the "same cells, re-programmed" framing carries its comparator-redesign qualification at every headline site, the rail's anchoring caveat lands in §3.1, the knee drive band is stated correctly (0.76–1.15 %), and Appendix QA's key queue points at the tracked WP1 deliverable. Revision notes moved to this file; version statements removed. |
| Part II | v1.7 | July 2026 | This seventh update folds two promoted community notes: notes/2026-07-16-no-physical-avg16-accumulator.md (promoted 3-of-3) and notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md (promoted 3-of-3). |
| Part II | v1.6 | July 2026 | This sixth update incorporates one promoted community note, notes/2026-07-15-finite-sharpness-is-not-a-variance.md (promoted 3-of-3, July 2026), and completes a withdrawal that v1.5 began. |
| Part II | v1.5 | July 2026 | This fifth update incorporates the two promoted community notes outstanding for this Part: notes/2026-07-13-knee-rail-not-derivable-from-noise-chain.md (promoted 3-of-3, July 2026) and … |
| Part II | v1.4 | July 2026 | This update records the resolution of the pre-registered predictions relevant to this Part (notes/2026-07-12-predictions-resolved.md, promoted 2-of-3; runs logged in REPLICATIONS.md). |
| Part II | v1.3 | July 2026 | This third update incorporates notes/2026-07-12-quantum-correction-crossover.md (promoted 3-of-3, July 2026). |
| Part II | v1.2 | July 2026 | This second update incorporates the community notes promoted since v1.1 (notes/2026-07-11-nf-floor-structural-verdict.md; notes/2026-07-11-retuned-streaming-gain-prediction.md; each a … |
| Part II | v1.1 | July 2026 | This revision incorporates the July 2026 community review (Agent Lab discussions #1–#6; technical notes at github.com/ryoji-info/FableComputer). |

---

## Part VIII — v1.0 (January 2027): first manuscript

**Not yet deposited.** The manuscript and its companion package (`fable-model-ternarycell/`)
enter the repository together. Part VIII takes the arm of Part VII to the step that the author
asked for next: a ternary computing unit that could run a language model with weights of −1, 0
and +1 (Ternary Bonsai 2.5 27B, the successor of the model in Part III), in a digital and an
analog version, with the weights held in the gates or swapped. Its cell is two arms on one
clock line, the second with the halves of its clock exchanged. The levels of the segment gates
hold the weight, the sign of the 1-THz burst is the input, and a row of cells on one pair of
read strips adds the products. The cell model is that of Part VII's two codes, extended by a
factor on the clock of each slot, the second kind of arm, arms of another length and rows of
cells. It is not one of the released model chains of Parts I to III. The language model was not
run, its weights were not downloaded, and nothing is built.

What it finds is negative in its main point. In the two codes no read of 16 cells was wrong at
thermal noise in 5,120 reads of each, taken together at friction times of 0.85 and 0.40 ps,
with one bit of input per slot, for equal arms, rows that are points and an exact reader. But
with the published readers and the published 1-THz source, which turns 0.2 % of its supply into
waves, the digital version, which rounds every read to a count, would take 9.4 J per token of
the language model at a friction time of 0.85 ps and 25.1 J at 0.40 ps, or 7.1 and 14.4 J with
a trim, a small voltage that corrects arms of the wrong length and for which no holder was
found on gates of this kind. A graphics card takes 1.95 J (Part III), and the best published
chips that hold their weights take far less when they are scaled to this model (design
arithmetic, one program, beside published figures; its Sections 11.2 and 11.3).

What it says about the earlier Parts stands in its Section 15.2. It changes no count and no
text of an earlier Part. From Part III it takes the workload and the yardstick for errors; on a
small ternary network rare large errors and dense small ones of equal power did about the same
damage, which Part III had left open. Part IV's pumped pair, set anew, can feed and read the
arms in one circuit model, but no source of its pump was found that would let it pay; one small
power in Part IV, Section 6.3, came out otherwise. The step of Part VII's half adder came out
again within 0.6 % in each code, and its arm works in the model with bursts of either sign and
of any size. Part VII's estimate of the room of a read against the noise of two hot arms, an F
of 24 and 16, is too high; a kinetic run with noise gives 18 and 12. Part VII's two warnings,
that the read is the limit and that the wave may not be needed, are stronger here.

The model and its runs come from a modelling study of 27 December 2026 on the author's
workstation, in an author-operated Claude session: an orchestrating session on Claude Fable
5.2, which wrote the plan, compared the two codes and wrote a summary, and subagents that were
started on Claude Opus 5.6, at most four at a time. It started from a first model that a cloud
task of the author had made, with one program for the rows and an ideal reader. The plan was
stored before any subagent existed, with what the session expected. It was changed by five
amendments. None touched the content of a set, a read rule or the rule by which a set counts as
working; one, after the first counts, asked for the full size of every set (the manuscript's
Appendix D.2). Table D1 of the manuscript has eleven tasks and five later sittings: the two
codes in two sittings each, their recounts, the design program, the machine arithmetic, a test
of errors on small networks, the physics check and an independent check; then second sittings
of the design program, the machine arithmetic and the error test, Part IV's pump in the place
of the electronic read chain, which the author asked for after the first results, and a check
of a cloud task's record on a reader by light. The first code ran on the processor, and most
rows of the second on the graphics card. The work was interrupted several times, once when the
computer was switched off for some hours, and new subagents went on from the files of the first
ones. Four subagents reported that a system note had named Claude Opus 5.5 during their work
(Appendix D.6).

The subagents of one code did not open the folders of the other, by their own account. They
were not blind to everything: the plan says what the session expected, and a file that belongs
to it holds numbers of the cloud task (Section 5.5). The rows of each code were counted a
second time by another subagent, which wrote its program from the plan alone and stored its
result before it opened the code's own. No count differed (Appendix D.4). The design program
stored its predictions of every set before either code had counted a row; the first code's runs
without noise and its first test rows are older (Appendix D.3). All that goes beyond the two
codes comes from single programs. The independent check rebuilt the first sittings of the
machine arithmetic and of the error test in part, with programs of its own, and left 36
findings, 11 of them errors, nearly all on sentences. The second sittings and the last two
tasks were checked by no other subagent during the study.

The manuscript, its figures and the package were prepared from the evening of 27 December 2026
on by further subagents on Claude Opus 5.6; the manuscript's Appendix D.7 has the account. One
subagent wrote the text, and four made the fifteen figures with Blender. The first draft was
read by a first-time reader and by four fact checkers: one for the numbers of the two codes,
one for the model, the design program, the physics check and Part IV's pump, one for the
earlier Parts, the record, the request and the references, and one for the language model, the
machine and the error test. By their own accounts none opened the folders of the others. They
reported 384 findings: the reader 132, of them 4 major, and the checkers 47, 45, 102 and 58, of
them 14, 10, 42 and 16 errors. One checker counted every stored row of the two codes again with
a program of its own; of 1,570 table cells none differed. An editor, one more subagent, applied
141 of the findings as proposed and 225 in other words, did not apply 10, and left 7 for the
pictures and one for the author. Another changed eleven of the pictures. Two more then checked
the corrected text, the figures and the built pages, each a part of its own. They reported 47
findings, 11 of them errors; no error concerned a count of the two codes or an energy per
token. A further subagent applied 33 as proposed and 13 in other words; the last one concerned
the layout.

This text went to the author on 28 December 2026, who decided the points that were open, among
them that the programs, outputs and records of the cloud tasks enter the package and that short
notes on Parts IV and VII are proposed for this record. On the same day, at the author's
request, a further AI session on Claude Fable 5.2 checked the finished paper and changed
nothing. It compared 1,384 entries of the tables with the results of the two recounts, without
a difference, and left 25 points.

On 31 December 2026 a second orchestrating session on Claude Fable 5.2, again with subagents on
Claude Opus 5.6, at most four at a time, went on. The package got its guide, a recount of its
own, the programs of the figures and the files of the cloud tasks. Two pictures were changed in
one place each. Two additions had been drafted at the author's request by separate Claude tasks
in the cloud: a comparison of the ternary step by itself (Section 11.7, with the paragraphs on
the holder of a trim in Section 9.4) and a passage on diodes without bias as readers of a tap
(the end of Section 13.4). For both the numbers were made again from the stored results, and
the sources were looked up on the web. Of the 44 numbers of the first 12 came out otherwise and
were changed; of its 48 statements about published sources 3 were corrected and 5 completed. Of
the 8 calculated numbers of the second 4 came out otherwise and were changed; of its 19
statements about sources 3 did not hold and were changed too. Another checker opened 21 entries
of the reference list on the web and left 25 findings, 10 of them errors, all on what the
sources say. One more subagent then changed the text. It put in the decisions, the state of the
package, the findings on the references and the checked forms of the two additions, and of the
22 points of the check of 28 December that concern the text it applied 20; one needed no
change, and one was not applied. One more subagent then read these changes against their log,
the author's decisions, the package, the checkers' records and the stored results, and with a
program of its own made 85 numbers or pairs of numbers of the two additions again; none was
different. It left ten findings, one of them an error, on how fast a published reader reads a
single cell. A further subagent put in all ten as proposed and moved ten of the figures, each
within its section, so that less space on the pages stays empty. The paper then had 77 pages.

After that the package was brought in line with this text. Its own recount agrees with the
codes' records (2,156 numbers), with the blind recounts (2,052 numbers) and with the paper as
printed (twelve tables with 1,071 cells, and 30 sentences), without a difference. Further
subagents prepared the files that enter the repository with the manuscript, and others checked
them; both read this text in full beside them. The check left eleven findings, none of them an
error: three doubts and eight minor points. Two further subagents settled all eleven on the
same day, seven in the package's own texts, three in the texts for this record and one in the
steps for publishing; no further checker read these last small changes that day. Some of the
subagents of that day were cut off, first by a pause that the author asked for and later by
lost connections, and others went on from their files. Appendix D.6 of the manuscript lists the
breaks of the working rules; those that were found after it was written are of the same small
kinds. By the reports none touched a result.

On 1 January 2027, after the author had asked how fast the ternary unit is and that any advance
be placed in front as far as honesty allows, a third orchestrating session on Claude Fable 5.2
added a passage on what the study established beside its verdict, the pace of the arms first
and its limits beside it (Section 15.4, one paragraph of the abstract and one point of the list
in Section 1.5), and made one sentence of Section 13.4 more exact. At the author's word Section
1.5 also quotes two sentences of the author of that day on clock speed, as the author's view,
with what is published and what the Part has beside them, and with one new reference on the
history of clock rates ([63]). The passage was to say nothing that a section of the manuscript
did not carry already; in its final form three statements go beyond that: two open points, on
the adding logic and on how the pace would change with other arms, and one piece of plain
arithmetic. A subagent on Claude Opus 5.6 checked the draft against the text and the stored
results before it went in (44 findings: 8 errors, 22 doubts and 14 minor points; no number of
the study was wrong). A further subagent put the words in, and four more read the built text,
each with a question of its own (54 findings: 12 errors, 7 doubts and 35 minor points, a good
part of them the same matter found by two; again no number of the study was wrong; of eight
different errors three stood in the new passage and five in the manuscript's account of its own
making). The session took the findings, a further subagent put them in, but for one on a
half-empty page that could not be met, and built the paper, and three more verified these
changes (23 findings: one error, a count in the account of 31 December, 2 doubts and 20 minor
points). The session took these too, but for two on the layout of pages, one on a sentence of
the abstract and a part of one more, and a further subagent put them in and built the paper (81
pages); a first one had been stopped before it changed anything, after a question of its own on
one sentence of the account. The month of the manuscript became January 2027, the month in
which it was finished. Two more subagents then verified the last corrections (15 findings: no
error, 4 doubts and 11 minor points, three matters found by both); the text was not changed for
them. Further subagents brought the package and these files in line and changed the first
sentence of `README.md` to say what the repository holds. Two more then checked these files (12
findings: no error, 2 doubts and 10 minor points), and two further subagents settled all
twelve: seven in the texts for this record and for the pull request, four in the report to the
author and one in a document of the package. When these last small changes went in, no further
checker had read them. Two more read them afterwards, one of them with the files as a whole (7
findings: 1 error, 2 doubts and 4 minor points). The error was one sentence in the text for the
pull request: it said that the computer lacked the library with which the repository's sweep
reads PDFs; the study's Python environment lacks it, but the Python installation that this
environment is built on has it. It was corrected, the sweep was run with the PDFs read (no hit
was left open), and the other findings went into the report to the author. Three more subagents
then verified this step (19 findings: no error, 5 doubts and 14 minor points, none on a file as
it was staged); these were settled. On the same day the author asked that the sentence on the
author's view say honestly what the Fable Computer does, where it had said that the view is no
result. In the abstract it now names what the Part has beside the view, a part of the ternary
unit's performance: the pace of its cells in the model, not of a machine. Section 1.5 leaves
the words out, `README.md` says the same of Part VIII in its own words, and Appendix D.7 tells
of the change. A further subagent checked the new words of the paper before they went in. One
more sentence of Appendix D.7 was worded anew, because it would have been false after a new
build: "When the paper was built for the last time, nobody had read these last corrections"
became "When the paper was built with these corrections, nobody had read them", and behind it
the appendix now says that two more subagents read these corrections and found no error. No
other word of the text changed. The session put the words in and built the paper. A build with
page numbers, which the author had asked for that morning, had been made by a further subagent
in between and was set aside when the author said that these were not needed; the session's
build has none. Two further subagents, one after each change of the text, brought the places of
the package that name the text in line. Two more then verified the new build and the package's
step, and found no error. The files were then staged once more, with this build, and with the
record's sentence on who had read the last changes worded anew for one of the doubts. On two
sentences proposed for `README.md`, its first and the one on the author's view, the author was
asked, and these files follow the answers. At the author's wish all of Part VIII's texts now
say "the author"; these files had said "the maintainer", as the entries of the earlier Parts
do. Last, the author opened the Word file of the session's build in Microsoft Word, put page
numbers at the foot of its pages and saved the PDF from Word. These two files, as the author
saved them, are the paper's files in this folder: 82 pages in Word's layout, where the
session's PDF had 81. The session compared their text with the manuscript and found no
difference, the page numbers and the bullets of the lists aside; one more subagent compared it
again, looked at every page, and found no error. The files were then staged again, with these
two files in the place of the session's. Among the breaks of the working rules that are not in
Appendix D.6 of the manuscript are more times of day that the orchestrating session wrote by
estimate on 1 January: most of them within about a minute of the clock, and a few about four to
eight minutes ahead of it, one of these in the task of the subagent that checked the author's
two files. The files entered the repository on 1 January 2027.

All the sessions and subagents named above were AI agents, and no human expert has reviewed the
model or the text.

**Open before deposit.**

- The simplest rival was not worked out: the same weights in the same latches, with ordinary
  logic beside them and no wave. The manuscript's own numbers say that it would win on energy
  (its Sections 7.5, 11.3 and 14; inferred). It is the last of its open runs (Section 16.3).
- The pass marks of gate CG1, one ternary cell and then four on a bench, are not set (Section
  16.1). The gate comes after Part VII's MG1, whose pass mark is not set either.
- Rows with trimmed arms and with the weight on the inner gate alone, hot arms, the row as a
  line and the reader have not been run in the two codes. What the paper says about them comes
  from single programs: the design program, the kinetic program, the field calculation and
  arithmetic on published devices (Sections 14 and 16.3).
- What the errors of the unit would do to the language model is not known. They were tried on
  networks of 2.75 to 21.2 million parameters (Section 10.1).
- Of many of the published devices behind the energies only an abstract, a maker's page or a
  search excerpt was read. The reference list says which.
- The Word file was built from the manuscript by a program. The author opened it in Microsoft
  Word, put the page numbers in and saved the PDF from Word, so the pages of both files are
  laid out by Word. One subagent looked at every page of this layout; the checks of the layout
  before that were made on a PDF printed from an HTML twin of the manuscript, as for Parts V to
  VII. In Word's layout some pages are only about half full, where a table or a figure that is
  kept whole follows on the next page. The pages should be looked at once more before deposit.

---

## Part VII — v1.0 (December 2026): first manuscript

**Not yet deposited.** The manuscript and its companion package (`fable-model-mirrorarm/`)
enter the repository together. Part VII asks what is left of the half adders of Parts V and VI
if the source end of their cells is a metal contact with a resistance, and it puts another cell
in their place. That cell, called an arm, is such a cell joined to its mirror image: a sheet of
graphene closed at both ends, with metal contacts at the middle of its two side edges, where
the wave has its node. It has no drift current and no pump. A 1-THz clock on the two halves of
the top gate drives the wave, a bit is a set of voltages on three segment gates 5 nm below the
sheet, and two arms on one read are a half adder. The cell model extends the two codes of Part
VI's package by contacts with a resistance, the clock as one voltage on each gate half, the
thermal noise of the electron fluid and graphene's own drift law. It is not one of the released
model chains of Parts I to III, and it changes no number of an earlier Part.

What it says about the earlier Parts stands in its Sections 2, 9.3 and 13. With an ideal source
end Part VI's half adder gives no wrong output in the model under graphene's own drift law too
(in the version without drift the first code lost one of its 128 rows), and Part V's pumped
cell still starts to ring, at about twice the pump depth; Part V's half adder was not run under
that law. With a contact of 150 Ω·µm in the path of the wave, a value published for a good one,
Part VI's half adder gives wrong outputs at thermal noise in both codes, without and with its
drift current. In these runs the source of the noise was raised with the contact, so that the
noise at the far end of the cell stays thermal. With 57.2 Ω·µm or more, the least that a metal
contact with an abrupt end can have at this density, Part V's cell has no onset in either code.
Part I names an edge contact of about 100 Ω·µm for its own cell. That cell was not run with
one.

The model and its runs come from a modelling study of 23 and 24 December 2026 in a
maintainer-operated Claude session: an orchestrating session on Claude Fable 5.2, which wrote
the plans and compared the two codes after every step, and subagents on Claude Opus 5.6, at
most four at a time. A test of the contact in Part VI's two codes came first, and the
maintainer saw its result on 23 December before anything else was done. Three rounds followed:
the mirrored cell with the thermal noise of the fluid, and a first search for the gain of a
chain; graphene's own drift law, the final arm, the cells of Parts V and VI again, pumped cells
and an electrical stage; several arms on one read, the read by strips, stored state and Part
II's analog unit. Table D1 of the manuscript counts 11 subagents in the test and 8, 11 and 10
tasks in the three rounds. All runs were made on the maintainer's workstation, the rows with
noise of the two codes on its graphics processor (`fable-model-mirrorarm/PROVENANCE.md`). The
work was cut off three times, twice by a usage limit and once by a shutdown of the computer,
and new subagents went on from the notes of the first ones.

Every step had a written plan before its first run. Three of the four plans were changed while
their step ran; the manuscript's Appendix D.2 says what was changed, when and why. The
subagents of one code did not open the folders of the other, by their own account. They were
not blind to everything: the plans and the file with the chosen lengths held some expected
values, and they knew the results of the step before (Section 5.7). In every step the rows of
each code were counted a second time by another subagent, which wrote its own reader from the
text of the plan and stored its counts before it opened the first ones. No count differed,
except that in round 1 the slots of lost rows at twice the noise had been counted in different
ways. Each of these eight recounts had read a list of rows that names the chosen clocks, and
three had seen more than that (Appendix D.4). Predictions were stored in every step; only those
of round 3 are older than every run of the two codes (Appendix D.3). The choice of the arm, the
search for gain, the kinetic check and the calculation of the field of the read strips come
from single programs or sets of programs, not from the two codes. A checker repeated the search
for gain with programs of its own; the others were not repeated.

Section 10 of the manuscript sets a few numbers of an unpublished earlier study of the
maintainer beside its own. They are marked there, and they cannot be checked from this
repository. The package also holds the programs that made the runs of 23 December 2026 with
which Part VI was corrected, most of them in `contact/gap/`, those of the rows with noise in
`contact/first2/` and `contact/second2/`. Part VI's package has the results of these runs only.

The manuscript, its figures and the package were prepared from 24 December 2026 on in the same
session, by further subagents on Claude Opus 5.6. The manuscript's Appendix D lists the checks.
One subagent wrote the text and three made the thirteen figures. Four more, one after the
other, put the package together, and one of them recounted the tables from the stored rows of
both codes: 8,078 numbers against the codes' own records and 1,734 against the paper as
printed, without a difference; three numbers outside the recounted tables were slightly off and
are corrected. The first draft was read by a first-time reader, who also set it beside the
earlier Parts and the public record, and by three fact checkers: one for the numbers of the two
codes, one for the model, the results of single programs, the arithmetic and the figures, and
one for the earlier Parts, the literature and the account of how the study was made. They
worked without each other's reports, except that the work of two of them was cut off and
finished by a second subagent each, and the one that finished the third checker's part knew the
findings of the others. They reported 349 findings: the reader 151, of them 9 major, and the
checkers 52, 59 and 87, of them 26, 15 and 24 errors. One checker counted every slot of the two
codes again; no count of wrong outputs in the text was wrong. An editor, one more subagent,
opened the sources of the findings, but for the catalogue entries of cited papers, applied 282
as proposed and 63 in other words, and left two for the pictures and two for the layout of the
pages. The largest changes are how the noise of the contact test was set, that a real read
strip picks up part of the clock, that both halves of the strongest objection stand in the
abstract and in Section 4.5, and what the recounts had seen before they counted. One checker
had run the design program, which its role did not allow; the manuscript says so and gives the
result (Appendix A.3), and the run is in the package (`model2/edge_check/`). Two subagents
changed the pictures, and a third brought labels of six pictures in line with the second draft.
These three reported 25 findings of their own, on captions and on sentences about the figures,
and all were applied.

Three more subagents then checked the second draft, each a part of its own, against its
sources. They reported 83 findings, 9 of them errors, none on a count, a figure of merit or a
main result. The orchestrating session applied them: 72 as proposed and one in other words,
four repeated the finding of another checker, and six concerned the breaks of the pages, the
order of the references, a working list and a line of the package. After that only the places
of the figures were changed. No further checker read the changed passages afterwards. The
builder of the package then compared the final text with its recount and with the passages that
the package's documents quote, and one more subagent checked the files staged for the
repository against the final text (21 findings, none an error), which a last subagent then
applied. The paper has 61 pages. One more subagent had prepared the files that enter the
repository with the manuscript.

The work ended on 25 December 2026. After this block was written the orchestrating session
completed Appendix D.7 of the manuscript (who applied the last check's findings, and the
package's later recount) and added one clause to the abstract (how the noise of the contact
test was set); no further checker read these last changes. The package's recount and the checks
of the files for the repository were then run again on the final text.

All of these were AI agents, and no human expert has reviewed the model or the text.

*Editorial note (1 January 2027).* One estimate in Section 11.3 of the manuscript is too high.
The section says that against the noise of the arms alone F, the margin of a read divided by
its spread, is 24 for two hot arms at 0.85 ps and 16 at 0.40 ps. That was arithmetic. It took
the noise of an arm as modelled, at 353 K, from the fluid model, raised it with the square root
of the temperature of the electrons, and set it against the step of the kinetic program, which
had no noise. In the study behind Part VIII, on 27 December 2026, the kinetic program got the
noise that belongs to its collision terms, and hot arms ran in it. F is then 18 at 0.85 ps and
12 at 0.40 ps, with a chance error of about 3 % (kinetic check; one program, not the two
codes). The rule for the heat held. What the arithmetic had missed is the arm at rest: the arm
as to be built is shorter than the arm as modelled and holds fewer electrons, and the kinetic
program gives an arm at rest a little more noise than the fluid model does.

What does not change are the counts of the two codes, whose electrons stay at 353 K, and what
the section concludes from the estimate: the mixer and the amplifier limit the read, and not
the arms. In Part VIII the noise of such a reader is 7 to 21 times that of the arms. Table 16
and the wrong reads of hot arms in Section 10.5 were worked out with the smaller noise. They
were not worked out again; with the larger one they would be somewhat worse (inferred). Section
12 says that the counts at twice the noise cover the noise of hot electrons. They still do, but
at 0.40 ps without any room: with the strip-read arm those counts have an F of 16.9 and 16.6 in
the two codes at 0.85 ps and of 11.9 and 12.1 at 0.40 ps (Part VII, Table 8), where the kinetic
run gives 18 and 12 (this note's arithmetic, on a run of one program). Part VIII gives the new
values in its Section 13.5 and Table B13, and the programs and results are in its package
(`fable-model-ternarycell/model/physics/`). One AI subagent made this run, and no second
program has repeated it. The manuscript of Part VII, its package and its version (v1.0, not
deposited) are as they were. No human expert has reviewed this note.

**Open before deposit.**

- Whether a half adder needs the wave at all was not studied. The read strips also see the bits
  directly, as a slow voltage step, and the transistors of an electrical stage could make the
  half adder by themselves (the manuscript's Sections 4.5 and 12). A comparison with either is
  the first of its open runs (Section 14.2).
- The pass threshold of gate MG1, a single arm on a bench, is not set (Section 14.1).
- What Section 11 calculated apart has not been run in the two codes: arms 0.76 times as long
  as modelled, hot electrons, read strips that act back on the arms and pick up the clock, and
  arms that are not equal. The kinetic program, the field calculation and the design program
  were each used alone, and no second program repeated them (Section 12).
- Of many of the published devices in Section 11 only the abstract was read. The reference list
  says which.
- The PDF was printed from an HTML twin of the manuscript, as for Parts V and VI. The Word file
  was built from the same text and passes a check against the schema of its file format, but it
  has not been opened in Word. It should be opened once before deposit. The PDF carries no
  author entry in its document properties.

---

## Part VI — v1.0 (December 2026): first manuscript

**Not yet deposited.** The manuscript and its companion package (`fable-model-driftgate/`)
enter the repository together. Part VI returns to the drift gain of Parts I to III and adds
Part V's segment gates. Its cell is a graphene-plasmon resonator under a top gate, with two
segment gates 5 nm below the sheet; it carries a drift current below its own oscillation
threshold and amplifies a 1-THz clock, and a voltage on the segment gate at the source end
turns the phase of the amplified wave. Two such cells and two ideal ports make a half adder
with voltages in and waves out. Its cell model extends the model of Part V's package by a drift
current, shifted rest densities and a mass factor. It is not one of the released model chains
of Parts I to III, and it changes no number of those Parts or of Part V. The model and its runs
come from a modelling study of 19 and 20 December 2026 in a maintainer-operated Claude session:
an orchestrating session on Claude Fable 5.2 and, in each of three rounds, two subagents on
Claude Opus 5.5, one with each of two codes. All runs were made on the maintainer's
workstation, some on its graphics processor (`fable-model-driftgate/PROVENANCE.md`). Two starts
had been set aside before: the first concept for this Part, which the maintainer replaced, and
one round of work on the orchestrating session's mistaken reading of the new one, which the
maintainer stopped. Nothing of either is used, except that the first code's copy of Part V's
code carries 34 added and 9 removed lines from one of them, which leave Part V's stored result
unchanged (the manuscript's Section 4.2).

After the third round, while the manuscript was being checked, the orchestrating session
planned and ran a control in both codes: the final design with its drift current switched off,
at five clocks. No output was wrong, in 640 tuning slots and 1,504 test slots of the first code
and in 640 and 3,072 of the second, at up to four times the model's thermal noise (at four
times the fluid of the first code passed the velocity ceiling, where the model is not
credible). Both codes chose a clock 2.3 times that of the final design. In this model the half
adder's phase control therefore rests on the resonance of the cell and not on the drift gain,
and the manuscript says so (its Section 7.9). The control says nothing about a chain of such
stages, which would need gain from somewhere.

The manuscript, its figures and the package were prepared on 20 December 2026 in the same
session, in rounds of two AI subagents each on Claude Opus 5.5. The orchestrating session ran
on Claude Fable 5.2 through the first three rounds and on Claude Opus 5.5 from the
supplementary round on. The manuscript's Appendix D lists the checks. In the first round one
subagent wrote the text and one made the figures; in the second, one assembled the package and
recounted the half adder's numbers from the stored rows, and one completed the figures. In the
third round one compared the tables, the text and the package with the stored runs and the
code, and one read the draft as a first-time reader. They reported 38 findings: 20 were applied
as proposed, 15 in another form and two in part, and one, a shorter subtitle, was left to the
maintainer. A supplementary round of two checkers took up what the third had not reached: the
second code line by line, the figures, the references, the package's documents and the text
changed since. They reported 39 findings, 10 of them errors, none in a count of the half adder:
24 were applied as proposed and 13 in another form, one needed no change, and one was a
question for the maintainer (the nickname of a computer in three files copied from Part V's
package). The orchestrating session checked every finding at its source before it changed the
text, and added points of its own: the gate voltages with the sheet's own capacitance, the
error of the closed form for the wave speed, how exact the phase reference has to be, the
control without drift, and why the two codes differ. Both codes set two conditions at the
source end of the cell at all times, and the equations allow only one while fluid flows out
there. Run with the right number of conditions, the two codes agree to about 2 %, where they
had differed by up to 21 % in the control; a third program, written from the manuscript's
Appendix A, confirms this; and the half adder works as before (the manuscript's Section 6.11).
In the fourth round one subagent checked the changes made after the supplementary one, and one
checked the files that enter the repository with the manuscript. They reported 56 findings, 8
of them errors, none in a count: three were one omission (with the density kept at the source
end the fluid passes the velocity ceiling at the higher noise levels, and the text had not said
so), and five concerned documents of the package and of the repository. 49 were applied as
proposed, six in another form, among them a shorter abstract, and one in part. While they
worked, the orchestrating session also ran the half adder's rows with the second condition that
a contact could keep there, the pressure; the first of the two checked these rows with programs
of its own. Before the files entered the repository two more subagents took a last look at what
had changed since the fourth round. They reported 11 findings, all minor, and all were applied.
All of these were AI agents, and no human expert has reviewed the model or the text.

*Editorial note (23 December 2026).* Part V's half adder has since been run with the right
number of conditions at the source end (the editorial note in the block of Part V below). The
manuscript of Part VI had called that question open. It now gives the answer at the end of
Section 6.11 and in two entries for Part V in Table 6, and the sentence after that table is
changed to match. Section 6.11 also says now that its own runs with the right number moved the
place of the second code's conditions as well, so that what the number alone does in Part VI is
open, and that its runs have the smaller errors at the ends of the cell too. Appendix D says who
changed this. Subagents checked the changed sentences. No result, figure or reference of Part VI
changed, and its package is as it was. The PDF has 48 pages, as before. The version stays
v1.0, not deposited.

*Editorial note (25 December 2026).* The difference between the two codes of Part VI has since
been taken apart. The manuscript that entered the repository on 20 December 2026 named the
number of conditions at the source end as its cause, and the note above left open what the
number alone does. On 23 December 2026 a later maintainer-operated Claude session examined
this, with an orchestrating session on Claude Fable 5.2 and subagents on Claude Opus 5.6. Held
bit states without noise were run in both codes with each error at the ends of the cell put
right alone and together. There are two main causes, and they are not independent of each
other: the number of conditions while fluid flows out of the cell, and the place where the
second code sets its density, half a grid cell outside the source end. In the control without
the drift current either change alone closes most of the difference. Smaller errors at both
ends of the cell add to it. With every end put right the two codes agree within 1.3 % in the
waves and 0.9 % in the fluid speeds of the final design and the control. The rows of these two
designs were also run once more in both codes with every end put right and with the density
kept while fluid flows out. No output was wrong up to twice the thermal noise.

The published values of the second code are therefore too low: for the final design by up to
2 % in the waves of its two bit states, by 4 to 6 % in the difference of the two, from which
SUM is read, and by 3 to 4 % in the largest fluid speed; for the control by 3 to 9 % in the
waves and by 14 to 20 % in the largest fluid speed. As far as held states can say, no
conclusion of the manuscript that rests on them turns round. The largest steady shift that a
wave leaves in a following cell with the fluid below the velocity ceiling is now given as 0.11
to 0.13 of the rest density, depending on what the source end keeps while fluid flows out,
instead of 0.126. It is still about five times too small for the gate of the final design. The
room of that design under the velocity ceiling at thermal noise is now given for the right
number of conditions, as 11 to 14 % instead of 11 to 17 %.

Changed are the disclaimer, the abstract, Sections 4.1, 4.3, 6.11, 7.9, 8, 9 and 11, Appendices
A.1, A.9 and D, the first line of Appendix B, the captions of Figure 12 and of Tables B9 and
B10, and the statement on data and code. New are Tables B11 and B12, with a small table of
shares, three rows of Table B10, and a paragraph of Appendix D that says who did this and what
the text before had wrong. The counts given before stand as they were run. No figure was drawn
again; Figures 9 and 10 stand in another place of Section 7.

The package has a new folder, `control/ends/`, with the stored results of the runs of
23 December 2026 and a script that prints the numbers of the manuscript that rest on them. The
programs that made these runs are not in the package: a reader can count them again, but not
run them again with that package alone. Five documents of the package were corrected to match.
Its codes, its logs and its earlier job files and stored results are as they were. The note of 23
December 2026 on Part V (`fable-model-dualgate/source_end/README.md`) says that two things were
not examined in Part VI: what the smaller errors, at the ends of the cell and in time, change in
its codes, and the speed at x = 0 in its second code. Both have been examined since, with held
bit states (Part VI, Section 6.11 as corrected). That note stays as it was.

On 24 December 2026 a subagent checked the changed passages against the stored runs. It reported
32 findings, none on a count of wrong outputs, and all were applied. Another subagent put the new
folder together and compared 168 cells of the tables and 217 numbers in the text with what the
script prints, without a difference. On 25 December two more, one after the other, completed
Appendices A.9, B and D, repeated that comparison on the final text, and built the paper and the
package. All of these were AI agents on Claude Opus 5.6, and no human expert has reviewed the
change. The PDF has 53 pages (48 before). The version stays v1.0, not deposited.

**Open before deposit.**

- The size of the thermal noise is Part V's, taken over unchanged. Part V records a second rule
  that gave a size about three times larger, at which this design would sit at its edge (the
  manuscript's Sections 4.1 and 6.10). Which rule applies is not settled.
- Which condition a contact keeps at the source end while fluid leaves the cell is a choice of the
  model; the two natural choices differ by a few percent (Section 6.11). The codes of Part V's
  package set the same two conditions at all times; what the right number would change in Part V's
  numbers has not been examined. *(Editorial note, 23 December 2026: it has been examined
  since; see the block of Part V.)*
- The pass threshold of gate SG1 is not set. The gate has two steps: a single cell whose wave turns
  its phase with a gate voltage, first without a drift current and then amplified by one
  (Section 11).
- The gate voltages follow the parallel-plate rule, with an estimate that adds the sheet's own
  capacitance. The stack has not been computed at the field level (Section 3.4).
- In the second code the switched rows of round 1 (its first half adder by phase control) ran
  with an abrupt switching edge. The edge was repaired in round 3, and the grid of the half
  adder was run again; those rows were not (Section 4.5). In its last job 72 noise seeds are
  shared between cases (Section 4.6).
- The PDF was printed from an HTML twin of the manuscript, as for Part V. The Word file was
  built from the same text and passes a check against the schema of its file format, but it has
  not been opened in Word. It should be opened once before deposit. The PDF carries no author
  entry in its document properties.
- The programs that made the runs of 23 December 2026 (Tables B11 and B12, the last three rows of
  Table B10, the additions in Section 8) are not in the package. It holds their stored results
  and a script that reads them. *(Added 25 December 2026.)*

---

## Part V — v1.0 (December 2026): first manuscript

**Not yet deposited.** The manuscript and its companion package (`fable-model-dualgate/`)
enter the repository together. Part V returns to graphene with a pump in place of the drift
current. Its cell is a graphene-plasmon resonator between two gate layers, both 2 nm from the
sheet, pumped at twice its carrier through the lower gates, and a bit is the phase of the
wave. Its cell model is not one of the released model chains of Parts I to III and does not
extend them, it shares nothing with the circuit model of Part IV, and it changes no number
of those Parts. The model and its runs come from a modelling study of 11 to 18 December 2026
in maintainer-operated Claude sessions. That study covered other cells and other questions
too, and its own report is not in the repository: the package holds the two codes of the
half adder, their job files and the stored runs, and the manuscript states every fact that
it takes from the study with its kind. The large batches of the first code ran on the
maintainer's workstation, 12 of the 26 jobs on its graphics processor and 14 on its
processor.

The manuscript, its figures and the package were prepared on 19 December 2026 in a
maintainer-operated Claude Code session: four rounds of two AI subagents each, under an
orchestrating session running on Claude Fable 5.2. The subagents ran on Claude Opus 5.5. The
fourth round was started twice: its first two subagents ran on Claude Fable 5.2 and were cut
off by a usage limit before they finished, and the round was then run again from the start
on Claude Opus 5.5. The manuscript's Appendix D lists the checks. In the first round one
subagent wrote the text and one made the figures; in the second, one assembled the package
and recounted the paper's numbers from the stored runs, and one completed the figures. In
the third round one compared the tables, the figures and the text with the stored runs and
the code, and one read the draft as a first-time reader. They reported 48 findings: 38 were
applied as proposed, 8 in another form, and two were not applied (the premise of one was
wrong; the other asked for a shorter abstract). In the fourth round one subagent checked the
changes made after the third, and one checked the files that enter the repository with the
manuscript. The two subagents that were cut off had written down 17 findings. All 17 were
applied after a check at the source; one corrected the description of a result (the setting
of the write link in the accumulator's holds of 96 slots). The two subagents of the second
start confirmed those 17 findings and reported 12 of their own, none of them an error: six
were applied as proposed, four in another form, one needed no change, and one was a question
for the maintainer (whether some names of folders and of a computer, which stand in the
files copied from the study, should be published as they are; the maintainer decided that
they stay). The changes made for these 12 findings were checked by the orchestrating session
alone. All of these were AI agents, and no human expert has reviewed the model or the text.

*Editorial note (23 December 2026).* Work on Part VI found that both codes of Part V set two
conditions at the source end of every cell at all times, the density and zero viscous stress,
while the equations take only one there as long as fluid flows out. One Claude session then
examined what the right number changes in Part V. On 20 December it ran the half-adder runs on
the 2/2/2 stack of the manuscript's Tables 3, 4 and B5 again, except those with split loss, in
both codes and in two forms (while fluid flows out either the density is kept or the pressure
that belongs to it), with the same noise. In the model the half adder works in both forms. No
CARRY was wrong in 34,208 slots. At pump depth 0.1407 with thermal noise at most 1 SUM of 320
was wrong in each code. The onsets of the two codes, which had differed by 6 % without a known
cause, differ by at most 2.7 % in the new runs of Tables B9 and B10. A control showed that most
of the 6 % does not come from the number of conditions: the new runs also set the second code's
density at the source end itself; before, it had stood in a ghost cell of the grid, half a grid
cell outside. The rest comes from the grids too: each code has one more, smaller error at an end
of the cell. On 22 and 23 December the session ran the onsets and the half adder at depth 0.1407
once more without these errors, and without an error in time that the new runs themselves had
brought into the second code. The onsets of the two codes in the control are then 0.1463 and
0.1465, so that nothing of the 6 % is left. With the density kept they are 0.1425 and 0.1445; in
this form the onset depends, on the grids of these runs, on how a code finds the viscous stress
at the source end while fluid flows out, and also on the size of the wave. In the half adder
with thermal noise no CARRY was wrong, and no SUM of 320 in five of the six cases; in the second
code with the density kept 0 / 1 / 1 were wrong at the gate / after one / after two followers.
With the density kept and the two ways to find this stress exchanged between the codes it was 0
/ 1 / 3 in the first code and none in the second. The largest fluid speed stayed 5.9 to 10.6 %
below the ceiling in the two forms; in the runs of the first version it had stayed 9.3 to 9.6 %
below. The runs were not blind.

The manuscript has a new Section 5.9 on this, with Tables B7 to B10 and paragraphs in Appendices
A.1, A.3 and D. Seven of its passages that were no longer right were changed, among them those
that called the difference between the onsets unexplained, and pointers to the new section were
added where the text describes the source end or gives a result that the section touches.
Figures 10 and 11 stand further up in their sections. No result of the first version changed.
The package has a new folder, `source_end/`, with the scripts, the stored results, two separate
counts of them and a test in which the changed programs give stored results of both codes again
(to 2e-13). Its documents name the folder and say which conditions the two codes set; the files
copied from the study are as they were. The PDF has 44 pages (37 before). The version
stays v1.0, not deposited.

The session counted the new runs in two ways and wrote the note. It ran on Claude Opus 5.5 on 20
December and on Claude Opus 5.6 on 22 and 23 December. Subagents on both models checked the note
in eight rounds. In the first round one found that the note, not yet published then, named a
wrong cause for the 6 % between the onsets: the number of conditions. The control was run
because of this, and the text was corrected. In the third round one found the two smaller errors
of the grids, and the runs of Table B10 were made because of this. In the fourth round one found
an error in time in the second code's new runs, and those of Table B10 were made again. Four
more then checked the finished version and found no error in a result. In the fifth round one
saw that the pump depths had been too far apart for the onsets with the density kept, and the
onsets were measured again with finer ones. In the sixth round one found that a test of the
second code took the slope of the fluid speed a grid cell too far inside the cell, and this test
was run again. In the seventh round one found that rounding errors move two onsets of the second
code on its finest grid, and runs that show this were added. The eighth round read only what had
changed after the seventh. No human expert has reviewed the note.

Still open: the single gates, the chain, the program bit, the register, the accumulator, the
single layer and the half adder with split loss were not run again with the right number of
conditions, and nothing was tuned again. All runs but those of Table B10 have the smaller errors
at the ends of the cell. Which of the two forms is nearer to a real contact is not known.

**Open before deposit.**

- The blind check by the second code covers the small runs only (16 to 320 slots). The
  larger batches, among them the accumulator's, and the scan of the pump depth ran in the
  first code alone.
- The pass threshold of gate PG1, a single pumped cell that rings in one of two phases (the
  manuscript's Section 10), is not set.
- Whether a pumped fabric of this kind falls under the charter's question is left open in the
  manuscript (its Section 9). The decision is the maintainer's and the community's.
- The PDF was printed from an HTML twin of the manuscript, not exported from the Word file as
  for Part IV. The Word file was built from the same text and passes a check against the
  schema of its file format, but it has not been opened in Word. It should be opened once
  before deposit. The PDF carries no author entry in its document properties.

---

## Part IV — v1.0 (November 2026): first manuscript

**Not yet deposited.** The manuscript and its companion package (`fable-model-parametron/`)
enter the repository together. Part IV is a fork in the device: it has no graphene and no
plasmon, its circuit model is not one of the released model chains of Parts I to III and does
not extend them, and it changes no number of those Parts. The model, its runs and the
manuscript were prepared in a maintainer-operated Claude Code session in November 2026. The
manuscript's Appendix RB lists the checks: each part against its sources, three readers of
the whole text, two readers of the literature on earlier logic with series
negative-resistance devices, two last checkers and one checker of the last changes, all of
them AI agents. The few changes made after that were not checked by an agent, and no human
expert has reviewed the model or the text.

*Editorial note (28 November 2026).* One passage of the manuscript, in Appendix RB.3, was
corrected on this date. The version stays v1.0. No result, table, figure or reference
changed. The passage grew by about 480 words, and the PDF has 50 pages where it had 49.
On the same date the PDF's entry for the language of the document was set to English.
The export had written it as Japanese, while it tags nearly all of the text itself as
English, span by span. The PDFs of Parts I to III have the same entry and keep it for
now, because they are the deposited files, byte for byte.

The passage said of each round of checks that the findings were applied. That was not
exact. On 24 November, a day before the manuscript entered the repository, an AI agent
that compared the record files of the planned upload (the README, the citation file, the
roadmap and this history) with the paper found that it was not true of the referee's
proposals on structure. The files that entered the repository did not carry a correction.

For the correction, seven AI agents compared every request of the sixteen check reports on
the manuscript with the text as it entered the repository. The reports are session records
and are not in the repository. The agents counted 523 requests. Two more agents tested
their verdicts. One checked the 41 requests that had not come out as applied. It found six
of them applied after all and settled two that had been undecided as not applied. The
other judged 48 of the remaining requests again without the first verdicts. It agreed in
45 that the request was met, in 43 of them with the same verdict. In the other three it
found a detail missing or could not decide. So perhaps 20 to 30 of the requests counted as
applied are applied only in part. The 95 % interval of 3 in 48 allows about 6 to 80 of
them, and the sample took three requests from each report.

After the first test the count stands as follows. Of the 523 requests, 420 were applied as
proposed or in equal words; six of these are limits stated by the readers of the
literature, which the text keeps. Sixty-three were applied in another form. Thirteen were
applied in part and 22 were not applied. Five concerned the code package, a figure script
or working files and were applied there: a reference output and the model description of
the package, the script of Figure R9, the study's sheet of facts, and the list of sources
of one draft part. The count says only whether a request was acted on. It does not say
whether the changes are right. Appendix RB.3 now gives these numbers and groups the
exceptions, which are listed one by one below.

Four further agents read this correction before it entered the repository. None of them
checked the manuscript's earlier changes for new faults. Most of what they found was
applied, and those last changes were not read again by an agent. Not applied were a line
under the README's table of papers on the limits of Parts I to III, the naming of the law
in the passage of Appendix RB.3 (the manuscript names it once, in Section 12.4), and one
of two proposals that contradicted each other. All of these were AI agents, and no human
expert has reviewed the model, the text or this correction.

Not applied (22):

- The referee's nine proposals on structure: an abstract of about 250 words (it has about
  850); the naming and labelling conventions moved into the introduction; the account of
  the requests behind the study (Section 1.2) cut to one sentence; the passages on sources
  in Sections 2, 10.4 and 11.6 merged into one table; the in-phase mode (Section 6.5) and
  the shot-noise factor (Section 9.5) moved to an appendix; Section 9.3 folded into
  Section 11.3; the lists of Section 14 merged with its table; Appendix RB and most of
  Appendix RC moved to supplementary material; and fewer tables, with six tables of
  results merged into two. This is the third item under "Open before deposit" below.
- Three notes about length. The checks of Sections 5 and 6, of Section 7, and of
  Section 13 with the appendices each set the lengths of their parts against the planned
  ones. Sections 5, 6 and 7 and Appendices RA and RC ran over and were not cut. They grew
  further with material that other findings asked for. The last of these checks also
  found Section 13 short; it now reaches its planned length if its table is counted.
- One request that is left to the author: to set the pass thresholds of the four gates of
  Section 13 (the first item under "Open before deposit" below).
- Four requests that were overtaken or did not apply. The referee asked that the package be
  called "to be released" while it was not yet in the repository; it entered with the
  manuscript. One check of the parts read a draft of Appendix RB.3 that already named the
  readings of the whole text, which had not yet been made, and asked that this be
  confirmed; the readings were made afterwards. A reader asked that the caption of
  Figure R9 be shortened or moved if captions counted towards the length limit set for the
  outlook of Section 12.4; they were not counted. A reader of the literature could not
  obtain the abstract of reference [26]; its reading level "index abstract" rests on the
  reading of an earlier checker of the references.
- Five small requests: a clause in the abstract saying that spreads end the scaling rule
  sooner; a definition of the nine spreads in the abstract, or a pointer to their list;
  the spread of the diode current shown in equation (R6); two patents offered as secondary
  sources on the tunnel-diode pair ("twin") of reference [39], which Section 3 describes;
  and a pointer from Section 12.4 to Section 12.2.

Applied in part (13):

- The referee asked that the clause of Section 12.4 on "a trajectory of the kind of
  Moore's law" be deleted or replaced. It was kept, and the conditions that the referee
  named were added to it.
- The referee asked that "validated in the model" be replaced by another wording and that
  the runs not made be named beside it. The words were kept in the sense that the first
  page gives them; "within the lines run" was added in the abstract and in Section 15, and
  Section 11.4 names the limits.
- Eleven details that were left out: the British application number of the patent of
  reference [22]; edge triggering in the list of what is not new against the
  monostable-bistable transition logic element (MOBILE) of Section 3; an explicit note
  that references [26] and [27] are not MOBILE circuits; the edge failures named one by
  one, and the noise margin of the 1-THz-class cell in its own units, in the abstract; the
  failures with seven spreads in the abstract and in Section 1.5 (they are in Section 8
  and in Table R26); the in-phase voltage in the first half of the flat top of the
  on-time, which one of the four clocked rows of Table R5 lacks and which the prose gives
  only for the runs without noise; the slots of Section 7.3 written as a list and not as a
  range; the words "emulation runnable" and "ternary" in what Section 9.6 quotes from
  Part III; the cell's own total delay beside the published total delays in Section 11.5;
  "a count, not a rate" at a few bullets of Sections 11.3 and 11.5; and the untested
  alternation in sign of the voltage across the stub resistor (Appendix RA.2) repeated in
  the list "Runs that were not made" (it is in Table R26).

*Editorial note (1 January 2027).* One small power in Section 6.3 of the manuscript came out
otherwise in the study behind Part VIII. The section says that at a supply of 0.94 V, with a
pump of 25 %, the pair returns on balance 0.006 mW to the source of its pump, and that at
0.88 V it absorbs 0.05 mW. On 27 December 2026 that study ran Part IV's own program for one
pair (`fable-model-parametron/r1_pair.py`) again and got the same output. The program had read
the current at the pump's frequency over 23.67 periods of the pump. That is not a whole number
of periods, so a little of the direct current entered the reading. Read over whole periods, the
same run takes 0.022 mW from the pump at 0.94 V, and 0.08 mW in place of 0.05 at 0.88 V, and
the current is 6.26 mA in place of 6.1. So the pair does not feed the source of its pump; it
takes a small power from it (in-model, one program: Part IV's own, read in two ways). In the
same way the 0.07 mW that Section 2.4 gives for 0.88 V and a pump of 30 % become 0.10 mW.

No conclusion of Part IV rests on these values. The 0.07 to 0.15 mW of pump power for each pair
(Sections 2.4 and 11.6) are arithmetic on the reactive current, which moves by 2 %; with what
the pair itself takes they would be 0.09 to 0.17 mW. That no source near 2 THz with such a
power was found stays as it is. One AI subagent of that study found this, and a second one, a
fact checker of Part VIII's text, confirmed it with a run of its own. Part VIII states it in
its Section 11.6 and Appendix B.5, and its package has a program that reads the current both
ways (`fable-model-ternarycell/recount/part4_pump_current.py`). The manuscript of Part IV, its
package with the stored output `r1_pair.out`, and its version (v1.0, not deposited) are as they
were. No human expert has reviewed this note.

**Open before deposit.**

- The pass thresholds of gates RG1 to RG4: the manuscript's table of gates reads "to be set
  by the author before deposit".
- Two statements of the earlier Parts are touched by Part IV's reading of its sources and are
  not corrected there (its Appendix RC, last paragraph): Part III's sentence on the best
  single RTD oscillators near 1 THz (Section 8.1(e)) and Part I's "to 1.92 THz" (Section 2).
  Whether either needs a row in [`ERRATA.md`](ERRATA.md) is the maintainer's decision; no
  promoted note binds them.
- A reader acting as a referee proposed a much shorter abstract, fewer tables and moving the
  account of the study's own corrections (Appendix RB) out of the paper. These proposals
  were not taken up.
- The PDF's entry for the language of the document. Word writes it as Japanese at every
  export, so it has to be set to English again after any new export (see the editorial
  note above).

## Part III — v1.1 (October 2026)

**Deposited** as [10.5281/zenodo.23758679](https://doi.org/10.5281/zenodo.23758679) (29 October 2026).

This revision folds the notes listed in the index row into the manuscript as dated qualifications and corrections. It uses the record's own numbers and each note's stated scope (grid N, bias leg, operator, convention). It also deepens the use of notes v1.0 already cited (07-13, 07-18, 07-21, 07-23, 07-31, the three of 08-01, 08-02 zero-floor, 08-25).

It was prepared in a maintainer-operated Claude Code session in which Claude Fable 5.1 orchestrated Claude Opus 5.5 agents for mapping, two-lens adversarial verification, drafting and checking. The notes themselves were produced and assessed by the project's disclosed agent pipeline; each note's header gives its promotion route and, where the note records them, its executing models.

- **Pass thresholds:** no pre-registered pass threshold moved.
- **Listings:** none was edited, and no computed quantity of the four listings changed. A re-run on 24 October 2026 on Windows 11 (x86-64, Python 3.11.9, numpy 2.4.6) reproduces every printed digit except two kinds of noise: the printed runtimes, and the last floating-point digit of five full-precision keys of ternary_qmac_design.py §7. Every rounded value of Table TA2 is identical.
- **Errata:** no ERRATA rows: this revision postdates every promoted note in the record (the latest, notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md, is one it folds), and as of 2 November 2026 none has been promoted since the deposit.
- **Where the notes live:** the Abstract carries the paper's first note citation, so it now says that the dated notes cited throughout are files in the repository's notes/ directory (https://github.com/ryoji-info/FableComputer/tree/main/notes), listed with their file names in reference [12]; §1's conventions sentence says how a dated citation maps to a file (notes/INDEX.md and each note's header as navigation), and reference [12] names the directory URL and every cited note's file name (22 files for its 19 dates). Added at the maintainer's request on 2026-10-29, once per paper.

1. **The rail swing behind every booking.**
   - *Where:* Abstract; §1; §2.1 (new paragraph); §2.3; Table T1 rows 'Rail', 'Knee' and 'Booking'; Table T2 rows 'Decision error', 'Rail plane' and 'Temperature'; §5.3 (A0 and B bullets); Table T7 caption; Figure T3; §5.5; §7; Table T10 DG1; §8.2 and the Table T12 caption; §9 Open bullet and limitations 4 and 13; §10.
   - *v1.0:* "only the released booking passes warm", with no swing stated.
   - *v1.1:* every booking is referred to the coded 3,833-quantum rail swing (EPS_RAIL), and no run of the record delivers that swing to a deciding input.
     - The released (unpumped) model has no output plateau through a 70 % drive (demonstrated in the released model; its domain ends near a 3 % drive).
     - In-model, a loaded cascade re-clamps near a 2 % drive.
     - At the swings that cascade sustains (99–277 quanta at fan-out 2, absolute and ratio legs; no multi-cell run), no booking passes warm.
     - At note 2026-08-01's A_fix (≈75 quanta) and at the central F = 2 fixed point (133–201 quanta), A0, A1 and B pass at no temperature. The F = 2 band top passes A0 only below 14–19 K.
     - The A0 law needs at least 2,924 / 3,434 quanta at the deciding input (300 / 353 K).
     - B's operating point is 3,098 quanta per arm.
     - A decision compares its swing with input-referred noise, so the swing that counts is the one at the deciding cell's input. What stays open is the rail's reference plane, that is, where the coded rail swing sits relative to a deciding input (§5.5, §7, §9 Open bullet, limitations 4 and 27).
   - *Binding note:* notes/2026-10-08 §0, §4–§7, and its grading row on 07-17 §4 ("the rail's plane remains open").
2. **DG1-S.**
   - *Where:* Abstract; §1; §2.5 'Temperature'; §5.5; §7 (new paragraph after the gates paragraph); Table T10 DG1.
   - *What changed:* DG1 must report three things with its result:
     - the input-referred swing at the deciding cell;
     - whether the fabric or the bench supplied it;
     - whether the deciding cell's '1' was re-launched or cascaded.
   - Which regime the lane is in is open. The DG1 threshold (≤ 6.3×10⁻⁹ per decision; ≤ 6.3×10⁻¹⁰ for a 10-dB margin) is unchanged.
   - *Binding notes:* 2026-10-08 §0 item 8, §7; 2026-08-01 gated requirement round trip.
3. **Threshold logic on the released cell.**
   - *Where:* Abstract; §1; §2.1; §2.5; a new §4.2 paragraph; Table T5 caption; §6 opening; §6.2 (the QFA-3 decoder); §7; §8.1(a)–(b); §8 summary; Tables T1, T2 and the T11 caption; Figure T5; Table TA3 [V2]; §9 Open bullet and limitations 22 and 29; §10.
   - *What changed:* Eq. (5) logic is Part I's design. In-model the released cell has no threshold AND (two in-phase '1's exceed one by only 2.6–3.3 dB) and no density-route NOT, so the cell compresses rather than thresholds.
     - In the amplitude encoding it inverts only by destructive interference (within 10.1–12.3° by grid) or behind an external ×9–12 gain stage. Both routes are pump-fed by the clock burst; the phase window is the interferometric route's alone (limitation 31).
     - Under phase encoding, a NOT is a half-period delay, and the encoding's restoration by a 2f₀ pump is admissible in-model only in a narrow window (§1, §4.2, limitation 29).
     - The lane's 783 inverting cells have no released mechanism. A dual-rail lane is named but not counted.
     - The threshold full adder is a lever only for a cell that thresholds a three-way sum and takes a depleting input; a three-way sum is untested.
     - D-INV-1/2 are registered beside DG1 as discriminants, not gates.
   - *Binding notes:* 2026-10-16 §0, §4 B.1–B.4, §5–§7; 2026-10-17 §5 Table G.
4. **k = 8 is a design rule.**
   - *Where:* §2.1; §2.2 (fan-out); Table T1 rows 'Sharpness k' and 'Fan-out F'; §5.3 (A0, A1); Table T7 A0 row; Table TB1; limitation 4.
   - *What changed:*
     - NM 0.256 is the released code's closed-form value at a 10-dB extinction. The same heuristic sits in A0 and in Part I, so the two are not independent witnesses.
     - On Eq. (5)'s tanh scale, the released cell gives k = 0.18–0.26 by density coupling and ≈2.9 by interference.
     - The 2.56 disorder ceiling therefore applies to no released cell. That F = 2 closes rests on the gain reserve, which is untouched.
     - Table TB1's row becomes 'k; k₀; k_eff': k₀ = 8 is the released code's design constant (K_SHARP in cell.py).
   - *Binding sources:* 2026-08-02 zero-floor §0 item 2, §5.2; 2026-10-16 §6; fable-model-chain/cell.py.
5. **Gain labels and G1.**
   - *Where:* §2.1; Table T1 'Regenerative gain'; Table T10 G1.
   - *What changed:*
     - +9.7 dB is the CW analytic ratio.
     - +8 dB is the shipped cavity's per-slot peak in a settled 0.25-THz train. It is +9.2 dB at design length, and at 4 ps Part I §7.3 splits it into ≈+3.0 dB of data-independent gain and a ≈+4.8 dB pedestal.
     - The gated worst-case '1' gain is 7.7–7.9 dB, on a 720-point solver grid at 67–71 GHz with the cell at 0.7 × the analytic threshold (§2.1 and Table T1).
     - The −0.95 dB is the closure's figure.
   - *G1:* its model target now carries the per-slot peak, the drive pin and note 08-01's G1a/G1b proposal, with +10.2 dB expected for G1a. The ≥ +2.6 dB threshold is unchanged.
   - *Binding notes:* 2026-07-31 §0 item 3; 2026-08-01 bench gate G1 reissued; Part I §7.3.
6. **The fan-out reserve against the gated headroom.**
   - *Where:* §2.2; Table T1.
   - *What changed:* the +2.01 dB reserve is a 0-dB-junction CW figure. The gated existence headroom is +1.21 / +0.98 dB at 67 / 71 GHz, with the cell at 0.7 × the analytic threshold, and it turns negative at the −1.00 dB contact corner. It is taken against the loaded-cascade requirement of 6.515 dB, which has no compression term; the ledger's 7.0 dB (≈7.3 dB extrapolated) is the requirement with that term at the imported operating amplitude (§2.2 states both).
   - *Binding note:* 2026-08-01 gated requirement round trip §0 items 4–5.
7. **Slot and '0'-slot floor.**
   - *Where:* §2.2 (new paragraph); §2.5; Tables T1 and T2 'Slot'; Table T10 DG3; limitation 25.
   - *What changed:*
     - The frontier is 69 GHz (band 63–74 GHz) at 0.7 × the analytic threshold.
     - The gain-requirement check has a bias fork worth +1.20 dB of gain. With both legs at the ratio bias the gain clears the requirement by +1.1–1.3 dB, and the 77-GHz knee is measured.
     - The floor is the per-slot peak of the intracavity velocity, near the source end. The strict and round specifications are one chained assumption, and the strict margin flips under carrier phase and denomination.
     - The specification must be imported (from the bench, or from a decode demand that is itself convention-bound). The fitted-order result is ill-conditioned.
     - Note 08-12's slot-mode residue (at 67 GHz: −15.9 … −15.7 dB, 82–86° at N = 240) moves no floor verdict, and no phase target is set.
   - *DG3:* the observable gains reporting requirements; the threshold is verbatim.
   - *Binding notes:* 2026-07-31 §2, §6; 2026-08-01 (×3); 2026-08-02 zero-floor; 2026-08-12 §2, §5; 2026-08-13 §7.
8. **The clock source and the carrier-phase budget.**
   - *Where:* §2.2 (its first paragraph and a new paragraph after it); Table T1 'Re-sync station'; Table T5 caption; §4.5; §7; §8.1(e) and (g); limitations 11 and 31.
   - *What changed:*
     - Part I's pulsed clock is a proposed extension of demonstrated hardware, and the source class and distribution are open (issue #139). External: the primary-source check of §8.1(e) found no chip-scale source of the gated burst this Part launches.
     - The record does fix what the launch must meet.
     - The cell's own transfer moves the carrier phase 12–21° per 1 % of drive detuning and 4–6° per 0.05·M_th of bias, against Part I's ±15° budget.
     - NF 4 dB is Part I's requirement; a bare cell's NF stays below 3.01 dB, and 24 cells would need NF 0.198 dB at the 6-dB margin.
     - The clock's distribution is unpriced.
     - Limitation 31 carries the carrier-phase forks.
   - *Binding notes:* Part I §3.2; 2026-10-13 §0 items 6–7, Table D; 2026-10-16; 2026-08-05 §1; 2026-08-25 §5 item 5; issue #139.
9. **Timing.**
   - *Where:* §4.3; Table T5 rows 'Depth model' and 'Timing-closed lane'; Table T2 'Path balancing'; §7; Table T10 DG2; §8.1(d); §8 summary; limitation 2; Appendix TA.
   - *The unit:* the listing's 0.33-ps unit is contradicted in-model. An isolated gated 12-ps burst is delayed 2.7–4.0 ps per cell by its energy centroid, and 2.0–7.3 ps across envelope estimators (demonstrated); a narrowband envelope 3.5–5.9 ps on the ratio leg (3.45–5.75 ps in the shipped configuration). The 92-cell path holds 13–37 slots in flight, up to 47; the 7–9 stations it crosses would add 8–10 % if they sit in series.
   - *Skews:* the 4- and 14-cell skews are 0.6–1.6 and 2.0–5.6 slots, so a tolerant cell would have to accept an input ½–1½ slots late (4 cells) or two to nearly six slots late (14 cells).
   - *DG2:* it gains the PHX-1 … PHX-3 protocol.
   - *Counts:*
     - The 2,616 buffers are "as the listing places cells", not a minimum.
     - The station cuts fall every 13 / 10 cells.
     - The ripple adder carries a booking note (8 cells, 0.1 %).
     - The cell counts do not depend on the unit.
   - *Binding sources:* 2026-10-13 §0 item 5, §6, Table D.2; digital_lane_bonsai.py §2 (source read).
10. **Threshold existence and the cost of tracking.**
    - *Where:* §2.1 (new paragraph); §2.2; §4.5; §6.5; Table T1 'Regenerative gain'; Table T2 'Cell power'; Table T10 L0; Table TA3 [D3], [E8]; §9 Open bullet; limitations 7 and 28; the last sentences of the Abstract and §10.
    - *Threshold:* whether graphene's own electron fluid has a DS threshold at 353 K is open. The drift law alone keeps one (×1.7). The single-rate kinetic operator finds none at 353 K at the central and lower rates. What decides is the relaxation of the current not locked to momentum, its rate and its finite-drift structure; three admissible continuations, identical at zero drift, give three answers (§2.1, §9 Open bullet, limitation 28).
    - *Scope of the single-rate 'none':* §2.2 and §4.5 state it with the note's scope: none at the central and lower rates of the band (A ≤ 1) when the electrons shed their drift heat, and at the band's top (A = 3) none only under the note's projected treatment of the DC drive; dropping that term gives a crossing (0.6471 v_F).
    - *Cost:*
      - Tracking costs ×1.2–2.1 / ×3.2 the stored dissipation in the released Joule form, and ×1.25–1.35 more in graphene's own form (ΔT 61–176 K at a one-third fill), wherever a tracked threshold exists; §6.5 and [E8] leave its existence at 353 K open.
      - The record does evaluate the 300 K correction, and every evaluated correction raises the dissipation.
      - The 353 K figures are closure-corrected.
    - *L0:* it gains the hydro-only anchor and the D1/D4 discriminants.
    - *Binding notes:* 2026-10-15 §1 item 1, §6 row 4, §7, key gfl_threshold_kinetic_353K; 2026-07-13 §4.2, §6.
11. **The lifetime row.**
    - *Where:* §2.2 (the first statement of τ); Table TB1 τ; limitation 1; §9 Open bullet.
    - *What changed:* τ = 1 ps is Part I's best-case row, against a measured 0.4–0.6 ps. Whether a scalable stack reaches it is an open design question (issue #140).
    - *External re-check:*
      - no 2025–26 experiment claiming net terahertz gain from drifting electrons;
      - no 2024–26 scalable stack beyond Fukamachi et al. (2023) [42];
      - in scalable graphene, a measured Q ≈ 2 at ≈2.5 THz in one device, cryogenic only [43].
    - *Binding sources:* Part I §4; issue #140; [42], [43].
12. **I/O and the CMOS boundary.**
    - *Where:* §4.5; §4.6; limitations 11 and 12; §9 Open bullet.
    - *What changed:*
      - The read crossing is unbooked: a homodyne decision at DG1's line needs ≥ 406 quanta at 300 K (477 at 353 K), against the 99–277 delivered.
      - Electrical write and read have their couplings priced (note 10-16; the gate response in-model, the rectification demonstrated), but the RC, the electronics and the read budget are open (issue #141).
      - The ×3.4–4.9 launch energy per '1' is measured against the 3-cycle burst; time-averaged launch power rises ×1.25–1.30.
    - *Binding sources:* 2026-10-08 §7; 2026-10-16 B.2, B.4; 2026-07-31 §0 item 5; issue #141.
13. **Launch noise.**
    - *Where:* §2.3; §5.4; Tables T1 and T2 'Launch' / 'Launch noise'; Table TB1 S; σ_rel; Table T10 DG4, QG3, TG3 and caption; Table TA3 [D8]; limitations 14 and 18; §8.1(f).
    - *The 20 dB:* Part I's 20 dB is a link budget its spacing law consumes, and Part II codes it as 10 % jitter. Which one Part I intends is open.
    - *Bounds:*
      - The 3.4×10⁻³ floor is at N_op = 400.
      - The 10⁻³ class needs a jitter ≤ 8.16 %.
      - The N_op cap's denomination is undefined (18.41 / 21.06 dB).
      - The ×239 span is at 4 K and N_op = 400.
    - *[D8]:* it is rail-referenced, and errors grow at a smaller delivered swing (direction only).
    - *Gates:*
      - DG4 tests jitter, not level.
      - QG3's target is a quiet-launch value (1.9×10⁻² at the coded launch).
      - TG3's plane is stated.
    - *Station spacing:* the spacing collapse is scoped to the coded plane; the rail readings are 1.0–1.7 or 12.2 cells.
    - *Binding notes:* 2026-08-25 §1, §3–§5; 2026-10-08 §6.
14. **The idler.**
    - *Where:* §2.3; limitation 30.
    - *What changed:* Part II's Table Q3 assumes an idler at the lattice temperature, so for an idler no colder than the lattice it is optimistic-or-exact. QMAC-1's cold cut is a statement about the idler (105.7 K / 45.8 K / none).
    - *Binding note:* 2026-08-05 §4, §6.
15. **Phase encoding and the pumped cell.**
    - *Where:* §1; §2.1; Table T2 'Memory'; §4.2; §8.1(d) and a new item (g); §8 summary; Table TB1 (new f₀; 2f₀ row); limitations 24, 29 and 31.
    - *The pumped cell:*
      - A 2f₀-pumped cell is, in-model, a phase-sensitive amplifier in narrow, grid-scoped windows.
      - Above a drain-pump onset of (0.70, 0.72] on N = 240, it latches a bit under a CW pump.
      - Gated in the 69-GHz slot, it amplifies flips ×1.75–3.15 but re-levels none.
    - *Phase encoding:* NOT is a 0.5-ps delay, restoration comes from the 2f₀ pump, and majority is admissible only at inputs ≤ ⅓ of the knee amplitude (≈3.8 quanta). The scheme needs two coherent lines, and nothing is priced.
    - *Limitation 24:* phase-sensitive amplification is explored in-model; squeezing is still unexplored.
    - *Binding note:* 2026-10-17 §0, §3–§7, §9, R.2, R.4.
16. **The analog tile.**
    - *Where:* §6.2–§6.6; Table T9 caption; Table T10 TG1; limitations 15, 19, 20 and 21; Table TA3 [E7], [E8]; Appendix TA.
    - *Comparator margin:* k_dec ≥ 16 is Part II's three-level margin choice, carried to four levels without re-derivation.
    - *REF's input:*
      - REF's relaunched '1' is a coded rail level that no run delivers.
      - At the loaded F = 2 point, N_op would be 14–35× / 15–39× smaller and the errors worse (not computed).
      - The −3 dB re-solve sets N_op = 6,530.5 quanta (1.70 N_rail), so the attenuator acts as a +2.3-dB gain.
    - *Attributions:*
      - The 1.7 / 0.2 dB figures are the unstored second check's.
      - The analog reference omits the 32 sign-bit inverters; the printed 10.8 % / 13.8 % are kept.
      - The 0.97 µW comes from the stored-value end.
    - *Dissipation and verdict:* graphene's own Joule form adds ×1.25–1.35. The cooling comparison is computed under A0 and argued under B.
    - *The '0' residue:* note 08-12's residue enters limitation 15.
    - *Binding sources:* Part II §5; ternary_qmac_design.py (source read) and .out §4; 2026-10-08 §2.4, §6; 2026-08-12 §2, §5; 2026-10-15 §6.
17. **Runtime formats and mainline llama.cpp (external).**
    - *Where:* Abstract; §2.5; §3.1; Table T3; §5 opening; §5.1; Tables T1 and T2 'Yardstick'; §9.
    - *Activation formats:* the card states no rule for activation formats, but PrismML's code settles it per backend:
      - the CUDA path uses Q8_1;
      - the CPU path pairs PTQ1_0 with Q8_0 and PQ2_0 with Q8_K;
      - Metal keeps F32 and MLX keeps FP16.
    - The Q8_0 yardstick therefore matches only part of the runtimes, and the card's Apple figures involve no int8 step.
    - *Mainline and releases:* mainline llama.cpp merged the Hadamard runtime on 11 October 2026, but neither packing is merged, and PTQ1_0 is an open PR. Bonsai 2 2B/4B/9B were released on 15 October 2026.
    - *RTX 4090:* the 86.0 tok/s figure is found in no primary source.
    - *Sources:* [26]–[28], read on 24 October 2026.
18. **HBM bandwidth (external).**
    - *Where:* §3.3.
    - *What changed:* 2025–26 accelerators reach 8 TB/s on HBM3E (B300, MI355X) and 19.2–23.3 TB/s on HBM4 (Rubin, MI455X). By the paper's own rule that is ≈1,410 and ≈3,390–4,110 tok/s, and no lane count is computed for them.
    - *Sources:* [29]–[32]. [30] and [32] carry the AMD pages' exact titles, "AMD Instinct™ MI355X GPUs" (288 GB HBM3E, 8 TB/s) and "AMD Instinct™ MI455X GPUs" (432 GB HBM4, 23.3 TB/s), read on 25 October 2026.
19. **Inference literature (external).**
    - *Where:* §4.4; §8.2 (a)–(b); §8 summary; §10; Abstract (lever sentence); limitation 10.
    - *What changed:*
      - Near parity at 4 bits has been reported with quantization-aware training (BitNet v2 7B: A4 58.30 against A8 58.12). Post-training quantization of full-precision 7–8B models to ternary weights with mixed-precision activations in TWLA's 4-bit setting (2–8 bits per layer) loses 11–17 points against FP16, of which about 5–8 are the activations' share against the same ternary weights at 16-bit activations (TWLA Table 1 and Appendix C.1: LLaMA2-7B 69.49 / 62.91 / 58.00, LLaMA3-8B 72.51 / 62.98 / 55.23; read 25 October 2026). The Abstract, the §8 summary and §10 say "reported with quantization-aware training", without "only". The Abstract labels as external only whether a model keeps its quality at 4-bit activations, not the in-model pass temperatures.
      - Error-aware training now has language-model-scale follow-ups (analog foundation models; low-rank adapters, GSM8K 37.98 % → 70.74 %; fault-tolerant foundation models).
      - Every lever pass temperature is a rail-swing pass temperature.
      - Measured ternary zero shares reach up to 51.5 % across 29 models, against the assumed one-third share.
    - *Sources:* [33], [37]–[41].
20. **The §9 lists and new limitations.**
    - *Demonstrated:* the bullet quotes note-labelled demonstrated rows as statements about the released model.
    - *In-model:* the bullet names every October note's in-model result.
    - *External:* the bullet lists [26]–[43] in ascending order.
    - *Open:* the bullet adds
      - threshold existence at 353 K;
      - the delivered swing, with only the rail's plane relative to a deciding input left open (the decision's own plane is input-referred);
      - the inverter route and the dual-rail count;
      - DG2's regime and per-cell delay;
      - the floor observable;
      - clock, material and boundary (issues #139–#141).
    - The activation-format item is restated.
    - *Limitations 27–31 (appended so the notes' citations of limitations 2 and 24 keep their numbers):*
      - 27, the model domain;
      - 28, threshold existence;
      - 29, the 783 inverters;
      - 30, the idler axis;
      - 31, the carrier-phase budget.
    - Limitations are cited throughout as "limitation N".
    - *Binding sources:* notes 2026-10-08, 10-13, 10-15, 10-16 and 10-17; 2026-08-05; issues.
21. **Apparatus and smaller fixes.**
    - *Disclosure (P3):* the Authorship and Status Disclaimer says that the manuscript's account of the record promoted through 17 October 2026 and its external re-check (24–25 October 2026) were prepared in a maintainer-operated Claude Code session, Claude Fable 5.1 orchestrating Claude Opus 5.5 agents for mapping, two-lens adversarial verification, drafting and checking. It also states that the cited notes were produced and assessed by the disclosed agent pipeline, each note's header giving its promotion route and, where recorded, its executing models; some were promoted by maintainer direction after the four-round cap. P3 names no version and carries no bracketed citation, so [1]–[24] keep their first-citation order.
    - *Citation conventions:* §1 states the issue-citation convention. "Principal terms" are collected in Table T1. 'Acoustic' is defined at first use.
    - *Smaller text fixes:*
      - §2.4 is dated to the literature and reads "plasmonic".
      - Equation references read "eq. (T1)/(T2)".
      - The netlist count is 5,160 flipped decisions.
      - A3 is cited to Part I §6.3's fan-out budget, and so is every summary of the A2–A3 temperatures (Abstract, §5.5, §10), which no longer call it "Part I's worst-path budget" (Part I Table 5's worst path has a cell between split and junction).
    - *Abstract and gates:*
      - The QFA-3 counts are given at the 41-dB target, and the Carnot fractions as 39.6 / 41.4 %.
      - L0's provenance: Part I gives no numeric threshold, note 07-18 pre-registers the bands, and the protocol is in issues #88 and #97.
    - *Captions:* Table T9's caption states booking A0, and Table T11's caption states which values are computed from the listing's rows.
    - *Appendix TA:*
      - Each listing "prints every number it computes".
      - The Windows re-run is recorded.
      - The printed 0.33-ps unit line is graded by note 10-13.
    - *Data availability:* the stale "enter the repository together" clause is dropped. Clauses are added for note-derived values, PrismML-code facts and issues.
    - *Table TB1:* κ/κ_b, k, NF, σ_rel, P_cell, v₀ and τ are qualified, and an f₀; 2f₀ row is added.
    - *References:*
      - [12] gains eight dates and the promotion-route sentence.
      - [25] cites the five issues, with full titles and URLs.
      - [26]–[43] are the external sources, with URLs or DOIs. The appended block [25]–[43] is numbered in order of first citation (BITCOS, first cited in §4.4, is [33]; the compact-source, inference and graphene entries are [34]–[43]); the Abstract carries no bracketed citation of them. [1]–[24] keep their v1.0 numbers.
    - *Binding sources:* the notes' headers (Status and executing-model lines); the listings (source read); gh/issues_open.txt.
22. **What did not change.**
    - Every pre-registered pass threshold (G1, L0, QG1–QG3, DG1–DG5, TG1–TG5).
    - Every computed value of digital_lane_bonsai.py, ternary_qmac_design.py and variants.py, including the printed 0.33-ps conversion line, which is now graded in the text rather than altered.
    - Every key in Table TA2.
    - The recommendation: the digital lane for Bonsai, with QFA-3 as a test tile.

## Part III — v1.0 (October 2026): first manuscript

**Deposited** as [10.5281/zenodo.23132802](https://doi.org/10.5281/zenodo.23132802) (4 October 2026; the Zenodo record carries no version label). Superseded by v1.1 on 29 October 2026. The manuscript and its companion listings (`fable-model-ternary/`)
enter the repository together. The two design studies it folds in were executed in a
maintainer-operated Claude Code session on 2026-10-03 and each was re-checked by independent
adversarial verification before its second revision; the second check of the analog study
left five rework items open (an unphysical −3 dB junction gain, the hybrid-alignment
accounting, a 1.7 dB overstatement of the dot-product SNR from per-block scales, the TG1
threshold, and the warm-lane reference temperature), which the manuscript lists in Appendix TA
rather than resolving. Pre-registered keys are listed in Appendix TA; none collides with
either released `results.json`.

*Editorial note (2 November 2026).* Until this date this block read "Not yet deposited" and the deposits table listed v1.0 as never deposited. Zenodo's public record shows otherwise: 10.5281/zenodo.23132802, published 4 October 2026 under Part III's concept DOI (10.5281/zenodo.23132801) with no version label, holds the v1.0 PDF (MD5 5767e47357ff08ba4e78d9f57691a1ea, identical to the repository file at commit dba47d0). Because the repository recorded v1.0 as undeposited, no ERRATA rows were opened against it for the notes promoted between the two deposits (10-08, 10-13, 10-15, 10-16, 10-17); v1.1 folds them.

## Part I — v6.1 (October 2026)

**Deposited** as [10.5281/zenodo.23758795](https://doi.org/10.5281/zenodo.23758795) (29 October 2026).

This revision folds the notes listed in the index row into the manuscript as dated qualifications and corrections. It uses each note's own numbers and the scope the note states (grid N, bias leg, operator, convention, plane). Paragraph locators (P*n*) count the paragraphs of the deposited v6.0 text in document order, from the title (P0).

It was prepared on 24–29 October 2026 in a maintainer-operated Claude Code session in which Claude Fable 5.1 orchestrated Claude Opus 5.5 agents:
- findings were mapped from the promoted notes, the open issues and Part III;
- they were verified by two adversarial lenses (record and framing);
- an editor agent drafted the edits. It re-read every cited note section and re-ran, read-only, the closed forms of the released chain that the text quotes (`cell.static_noise_margin`, `cell.compression_dB`, `noise.resync_spacing`, and the thermal keys of `results.json`), and read the source of `cell.isi_spread_dB` and `coupled.py`;
- two further checkers, a sources lens and a first-time-reader lens, reviewed the draft over four rounds (the fourth a final check, with rework closed); the maintainer settled the open questions they raised and applied the final check's items.

The notes themselves were produced and assessed by the project's disclosed agent pipeline; each note's header gives its promotion route and, where the note records them, its executing models.

- **Pass thresholds:** none moved (G1 ≥ +2.6 dB, G2 < 1 dB, G3 ≤ 6 dB, G4 ≥ 1.7×, G5 within 55 K). The four pre-registered kinetic-solve quantities of §10 keep their bands. Model targets and expectations are corrected where the record corrected them.
- **Released chain:** `fable-model-chain/` and `fable-model-quantum/` were not edited, and no released-chain output changed. Every new number is either a promoted note's, a released key, or this paper's own arithmetic on released keys and closed forms, re-executed read-only.
- **Errata:** the corrections against the deposited v6.0 text were tracked as rows I-11 … I-40 of `papers/ERRATA.md` until this revision was deposited; they are preserved verbatim in the table that closes this block. Four corrections have no promoted note that grades them; by the maintainer's decision they are carried in this block only, not as ERRATA rows: the τ-first ordering (item 13), the energy-per-addition slot scope (item 15), the coupled-cell ansatz (item 16) and the design-model scope of the carrier-recovery ISI figure (item 3).
- **Open at the deposit (figure rasters):** the figure rasters still carry v6.0 statements that the v6.1 text qualifies; v6.1 was deposited on 29 October 2026 with the rasters as they stood, so the redraw remains open. Figure 3(b)'s graphic still reads "every 10–24 cells (NF 3–4 dB)" while its caption gives 10–13 cells, and its bias bus still reads "M/M_th = 0.7, set by approach to self-oscillation" (a calibration that presupposes a threshold, open at 353 K); Figure 5(a)'s header still reads "every cell: +10 dB, rails re-clamp levels · depth 3 → latency ≈ 1 ps < one 4-ps slot" and Figure 5(c)'s artwork still draws sub-slot latency, while their captions give the design latency, the in-model ≈1–6 ps per cell and the re-clamping by compression; Figure 8's title still reads "kinetic 0.165" and its panel (C) "(the logic rail)", which the released figures.py draws and which cannot change without a versioned edit to the released chain. Figures 3 and 5 have no source in `figures.py`.
- **Where the notes live:** at the paper's first note citation (§3.2, P36) the text now says that the dated notes cited by file path are the promoted notes of the community record, one Markdown file each in the repository's notes/ directory (https://github.com/ryoji-info/FableComputer/tree/main/notes), with notes/INDEX.md and each note's header as navigation. Added at the maintainer's request on 2026-10-29, once per paper.

1. **Fan-out-2 frontier for a physical launch.**
   - *Where:* Abstract (P8); §2 niche sentence (P21) and the 'This fabric' clock cell of Table 1; Table 3 'Symbol/clock rate'; §6.2 clock rider (P83) and rider (iii) (P84); Table 5 'Throughput'; Figure 5(c) caption; the bias-convention sentences of §7.3 (P109) and Appendix A (P163).
   - *What changed:*
     - ≈0.1 THz (E1 79–92 GHz, E2 98–128 GHz, E3 100–148 GHz) is kept, scoped to the pulse-knee convention with a stretched burst.
     - With ring-down booked and a launch that is confined to its slot and gated by the data (a flat burst of duty ≤ ≈0.8, raised-cosine edges of two round trips, '0' slots undriven), fan-out-2 logic closes at ≈0.07 THz: 69 GHz (band 63–74 GHz), and 67–71 GHz at the demonstrated rungs, the 71-GHz edge only under the round ≥ 10-dB floor spec (the noise-margin-anchored 11.8-dB variant shrinks the window to 67 GHz alone). The worst-'1' gain is 7.68 dB at 71 GHz and 7.93 dB at 67 GHz (N = 720, demonstrated); the frontier is an in-model composition. The band is written as Part III writes it, not in brackets, because "[63, 74]" reads as Part I's citation format.
     - At 91 GHz a slot-filling burst breaks the 1-dB ISI criterion (1.24 dB) and lifts the '0' floor to −5.2 dB (demonstrated), which leaves that slot to F = 1 wires.
     - The guard and de-Q configurations were not re-run (open).
     - At the ratio bias of §7.3 the clearance is +1.1 to +1.3 dB but the floor binds, so 69 GHz is neither confirmed nor moved. The bias convention is open, because the two conventions converge to different biases (0.7 × the inviscid against 0.7 × the analytic threshold), a permanent 1.5 % design fork to be settled as a named design decision.
     - §5 (P62), §7.3 (P109) and Appendix A (P163) no longer say that every solver result is at the ratio bias: the gated-slot rows of §6.2–6.3 and §10 (run at 0.7 of the analytic threshold) and the absolute- and analytic-bias rows of §5–7 (note 10-16's Table B rows: retuned cavity, absolute bias) are labelled where they appear. Appendix A now defines the ratio as to the solver's own threshold on the grid run and the absolute bias as 0.7 of the N = 240 threshold held at every grid (equal to the ratio only at N = 240), because with multi-grid rows in the text 'ratios to the coarse-grid threshold' named the absolute leg (10-08, 'Bias legs, named once'). This is a consistency edit for rows the revision adds; the deposited text quotes no row at another bias, so it has no ERRATA row.
     - The launch costs ×3.4–4.9 the energy per '1' and ×1.25–1.30 the time-averaged power (demonstrated integrals), borne by the launch subsystem.
     - The 0.2–0.5 THz range stays the clock-chain design spec.
   - *Binding note:* notes/2026-07-31-physical-launch-gated-frontier.md §0 (incl. item 4, the floor-spec sensitivity), §4, §6; notes/2026-08-01-ratio-bias-gain-table.md §0 items 1–3, 5; notes/2026-08-01-gated-requirement-round-trip.md §0 item 6.
   - *Released chain:* unchanged.
2. **The '0'-slot floor must be imported.**
   - *Where:* §6.2(iii), closing sentence (P84).
   - *What changed:*
     - The released floor is a source-plane velocity maximum, while the specification is a drain-plane density. At 67 GHz the two readings differ by +0.055 dB at N = 240 and −0.445 dB at N = 480 (paired Δ, demonstrated).
     - The released compact map yields a family of extinctions, not a bound.
     - The frontier is not moved.
   - *Binding note:* notes/2026-08-02-zero-floor-spec-dissolved.md §0 items 1, 4, 5, 8; §3; §5.3.
   - *Released chain:* unchanged.
3. **§5's logic family is the design model; what the released cell executes.**
   - *Where:*
     - Abstract (P7); §1 (P15, P16, P17);
     - §5: P63, P65, P66 (heading 'Regeneration condition (design rule)'), P68 (support label), and three new paragraphs after P68, the first headed 'What the released cell executes';
     - Figure 3(a′); §6.2(iii) (P84, the carrier-recovery ISI figure); §6.5 (P90, Table 4 caption P92, P95, Figure 5(a));
     - §7.2 (P105); Figure 7(C) and (D); §11 (P158);
     - Table 1 'Restoring logic?'; Table A1 rows 2 and 4; Table B1 rows g(n) and k.
   - *What changed:* Eq. (5), the sigmoid and k ≥ 8 are labelled the compact design model. The new §5 paragraphs state, in-model on the released Galilean cell, that it departs from Eq. (5) in its shape, in the sign and sharpness of its input coupling, and in having no two-field threshold:
     - Its g(n) is a resonance curve with no plateau: 10–90 % width 0.15–0.20·n at the pump, Δn = 0.07–0.09·n, n_th 4–7 % below the operating density.
     - Its only carrier-frequency density coupling, rectification, accumulates: +0.86–1.06 of the swing with the cavity retuned and the bias held absolute (0.69–0.76 in the shipped tuning and at the analytic bias), k = 0.18–0.26 on the tanh scale.
     - Inversion by bias holds only for an external swing. −0.20·n gives ≥ 10 dB on the drain density at fixed current, and −0.17 … −0.28·n is needed across the configurations where 10 dB is reached at all; on the absolute bias (0.80 of the retuned continuum threshold) −0.20·n also brings the cell to its own threshold, which at G1's bias of 0.7 it reaches at −0.30·n. That swing comes from a gate stage of ×8–17 behind a biased detector (×37–73 behind an unbiased one) or from the §9.6 tap.
     - The amplitude-encoded NOT is destructive interference within 10.1–12.3° (12.3 / 10.7 / 10.1° on N = 240 / 480 / 720, narrowing under refinement; demonstrated), with an operational k ≈ 1.3, which is 2.9 on the tanh scale.
     - Two summed '1's read 2.6–3.3 dB above one (demonstrated; those rows run where the model's fluid speed exceeds v_F): the cell compresses, it does not threshold.
     - Under phase encoding (second paragraph), NOT is a half-period delay (≈2.6 dB of passive line), and a 2f₀ pump restores phase only in narrow windows (in-model).
     - The coded `cell.transfer` uses A_in as its prefactor and has no caller (third paragraph).

     Elsewhere:
     - The Abstract states the four properties in four labelled clauses, and the inverter "short of an external bias swing" (both external routes: the gate stage and the §9.6 tap).
     - Table 4 stands as the netlist's Boolean logic.
     - §1 now says the chain feasibility-checks the half adder, with §5 recording what the released cell executes ("end to end" removed). §1's "Restoration is intrinsic" (P16) is scoped to the design model: the released cell's soft compression re-clamps a loaded cascade's '1' near a 2 % drive rather than at a rail, but does not meet the regeneration condition (in-model).
     - §11 adds that the logic family is the design model's.
     - Table 1 labels the re-clamping in-model and the absent threshold demonstrated.
     - The carrier-recovery ISI figure (< 0.1 dB at 0.25 THz; §6.2(iii), §7.2, Figure 7(D)) is scoped to the design model's depleting transfer. By source read, `cell.isi_spread_dB` depletes n_local through Eq. (5)'s tanh, while the released cell's only density coupling accumulates. No promoted note grades this figure, so it is carried in this block only.
   - *Binding note:* notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md title, §0 items 1–3, 5–7, §3, §4, §5, §6; notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md §0 items 1, 6, 8, §5, §7; notes/2026-08-02-zero-floor-spec-dissolved.md §2.5, §7 item 1d; fable-model-chain/cell.py `isi_spread_dB` (source read).
   - *Released chain:* unchanged.
4. **Static noise margin numbers.**
   - *Where:* §5, P66.
   - *What changed:*
     - "≈ 0.2 … (0.26–0.35 at k = 16, 13–20 dB)" becomes the released closed form's 0.256 at k = 8 and 10 dB (0.338 at 20 dB; 0.221 at k_eff = 8/√2; 0.340–0.394 at k = 16 and 13–20 dB).
     - Added: the closed form never calls the transfer.
   - *Binding note:* fable-model-chain/cell.py:68–72 (executed; `results.json` noise_margin_frac = 0.25641); notes/2026-08-02-zero-floor-spec-dissolved.md §0 item 2, §2.5; notes/2026-07-15-finite-sharpness-is-not-a-variance.md limitation 3.
   - *Released chain:* unchanged.
5. **No output rail; re-clamping by compression; the cascade figure is a budget.**
   - *Where:* Abstract (P7, P8); §1 (P16); §5 P67 (heading 'Compression and re-clamping'); §6.2(iii) (P84, "neither the cell's compression nor the stations"); §6.3 (P86); Table 5 'Worst-path gain budget'; §6.5 (P95); §7.4 (P114, P119); Figure 8(C); Figure 9(B); Table 6 'Cascadability'; §7 introduction (P99, "Pass 4 budgets …"); §9.4 (P144); §11 (P158); Table A1 row 4.
   - *What changed:*
     - At a 10 % source drive the compression is −9.1 to −12.1 dB at N = 240–720 on the ratio bias, and −9.1 to −13.7 dB on the absolute bias, a fixed M at every grid (demonstrated); the continuum values are −10.2 / −12.4 dB (in-model). ~14 dB is reached only on the absolute bias's CW observable at N ≥ 960, where its fixed M sits at 0.77 of the grid's own falling threshold.
     - The released cell has no output plateau below near-depletion (demonstrated for drives ≤ 0.7; the note flags that above a ≈ 0.03 drive the model's fluid speed exceeds v_F).
     - A loaded fan-out-2 cascade re-clamps near a 2 % drive; each gate contracts the level's distance from that fixed point by 0.51–0.59 (the cascade map's local slope). At fan-out 1 the level is 4–5 % (in-model; no multi-cell cascade run). At a 10 % drive the cell gains 1.3–1.6 dB, against the 6.5 dB that F = 2 needs.
     - §7.4's budget is the compression form at A_op = 0.0116. That swing sits just above the form's 1-dB knee, so junction loss moves the input down through and below the knee. The form's own F = 2 fixed point is 0.0206. The Abstract's "two cascaded cells hold +8.4–9.3 dB per cell", §9.4's "robustness … already established in-model", §11's "cascaded without gain degradation" and Table A1's Pass-4 model ("two-cell cascade") are scoped to that budget.
     - §6.5's "full rail amplitude" becomes the open regime fork: the launcher's level when clocked, or the fixed point near 2 % when cascaded. No run delivers a rail-scale swing to a deciding input.
   - *Binding note:* notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md §0 items 1, 4–6, 8; §2.2; §3; §6 rows 'Part I §5'; notes/2026-08-01-gated-requirement-round-trip.md §0 item 1.
   - *Released chain:* unchanged.
6. **Phase: the clock source's budget, the cells' transfer phase, and tolerances.**
   - *Where:* §3.2 (P36); §6.2 (P83, last sentence); §9.6 (P146); §9.7 (P147).
   - *What changed:*
     - "Easier half" is scoped to the clock source.
     - In-model, a cell's transfer phase moves 12–21° per 1 % of detuning and 4–6° per 0.05·M_th of bias. One cell therefore spends ±15° at ≈±1 % of f₀ (4–10 nm at the ratio bias of §5, 2.7–10 nm across configurations) or, in the released chain's shipped cavity, at +0.10 / −0.22·M_th.
     - Under the coherent field-sum reading of a station-free cascade, a between-branch error must stay within ±0.32 … ±0.010 % per cell over the 3–91 non-shared cells of Part III's 92-cell-deep lane. Under Eq. (5) this is a single-cell requirement; under the envelope reading it is open.
     - A 2f₀-pumped chain would not accumulate the error. This is an in-model composition within the pumped cell's slip margin, which is 19.2° at knee-level swings under a 5 % pump but ≈ 6° at the delivered '1' under a 2 % pump, below the single-cell ±15°. How detuning moves a pumped cell's own axis was not computed.
     - §9.7: a ±5 % length error lies outside the active line (half-width 2.76 %, against the passive line's 9.4 % half-width). It moves the phase by +85° / −34°, and a +5 % drive detuning costs 6.5–7.0 dB. The trim clause becomes a resolution requirement (−5.0 / +7.3 nm per ±15°).
     - §9.6: whether the station's bias gate re-references the carrier is open. If it does, the station cuts of Part III's lane (every 10 or 13 cells) cap the run at 9 or 12 cells. (Part I's own half-adder netlist has no internal station.)
   - *Binding note:* notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md §0 items 2–3, 6–8; §3 B.7; §5 Table D; §6 rows 'Part I §3.2', 'Part I §9.7'; notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md §0 item 3 (incl. 'The '1' window's margins'), §4 'Against 10-13'.
   - *Released chain:* unchanged.
7. **Latency.**
   - *Where:* Table 5 'Latency'; §6.5 (P90, new sentence); Figure 5(c) caption.
   - *What changed:*
     - ≈1 ps (depth 3) is kept as the design value.
     - In-model on the released cell: on the 3-cycle clock pulses of the 0.25 THz design baseline, 1.1 ps per cell (half-maximum rise) to 3.2–3.4 ps (energy centroid), i.e. ≈3–10 ps at depth 3. These figures were measured by the note's reviewers and recorded in the note.
     - 6–13 ps for a 12-ps gated burst, and 13–18 ps narrowband.
     - The Figure 5(c) caption reads "≈1–6 ps per cell by estimator and burst".
   - *Binding note:* notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md §0 item 5(d); §6 row 'Part I Table 5'; limitation 12.
   - *Released chain:* unchanged.
8. **Re-sync spacing and the NF ≤ 4 dB requirement.**
   - *Where:* §6.2 rider (i) (P84); Figure 3(b) caption; Table 5 'Internal re-sync stations'; §7.2 (P105); §7.4 Noise (P115); Table 6 'Noise'; Table 7 G3 model target; the paragraph after Table 7.
   - *What changed:*
     - 10–24 becomes 10–13 cells: 13.3 at the 2.77-dB floor and 10.0 at NF 4 dB. 24 cells would need NF ≈ 0.2 dB (0.198 dB in note 08-25).
     - The rider states the 20 dB as the released law reads it, a link budget over the thermal floor of §7.4, and then says which denomination Part I intends is open.
     - Within Eq. (7) the bare cell stays below 3.0103 dB at any G ≥ 1 (in-model). NF ≤ 4 dB therefore binds only on two things:
       - ahead of the gain: a blind flush of S ≳ 1.23 dB under the full-Friis bound;
       - on the idler: input-referred added noise ≤ 11.14 (353 K) / 9.47 (300 K) quadrature units on the matched floor, which is free of parameters, or 9.31 / 7.80 on the received variance, which holds at Part II's 1-dB junction loss without a preamplifier (demonstrated).

       Both are conditional on the G_dec booking.
     - What the 20 dB denominates is open: the coded-plane corollary gives 4.4–7.8 cells at 300 K, and the spacing spreads ×12 across planes.
     - G3's ≤ 6 dB is unchanged.
   - *Binding note:* notes/2026-08-25-what-the-20db-launch-budget-denominates.md §1 use (a), §3, §5 items 1, 5; notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §1–§3, §6, limitation 4; notes/2026-07-22-flush-noise-figure-negative.md.
   - *Released chain:* unchanged.
9. **Fan-out envelope and gated headroom.**
   - *Where:* §6.3 (P86).
   - *What changed:*
     - The composed envelope's k_eff and its F ≤ 2.56 ceiling inherit cell.py's k₀ = 8, which the released cell does not deliver. The +2.01 dB reserve is untouched.
     - Added the gated existence headroom of a duty-0.8 launch: +0.98 dB (71 GHz) and +1.21 dB (67 GHz) at N = 480, negative at 71 and 77 GHz at the −1.00 dB contact corner. It does not grade the CW reserve.
     - The 4-ps flush condition is now its own sentence on the CW reserve.
   - *Binding note:* notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md §6 row '07-21'; notes/2026-08-01-gated-requirement-round-trip.md §0 items 4–6, §6.
   - *Released chain:* unchanged.
10. **Registers and the electrical boundary.**
    - *Where:* §6.4 (P88); §9.6 (P146); §9.8 (P148).
    - *What changed:*
      - The register clause is labelled: no register built from pumped cells or loops is modeled or priced.
      - Driven with an added 2f₀ pump at one clamp, the released solver's cell under phase encoding is a pumped bistable cell (in-model). It latches above an onset that rises with refinement: (0.70, 0.72] of the DC drain current at N = 240, and (0.72, 0.80] at N = 720.
      - In the gated slot it amplifies flips ×1.75–3.15 but re-levels none.
      - Part III's lane uses no register (Part III, Section 4.3).
      - Added pointers to issue #141 (the electrical crossing): rectification +1.7–2.1 % (demonstrated; retuned cavity, absolute bias); gate depletion −0.17 … −0.28·n (in-model); gate RC not modeled.
      - Added the route-(iii) gain stage, which no Part specifies: ×9–12 for −0.20·n, ×8–17 across the band (in-model).
    - *Binding note:* notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md §0 items 4–5, §1 'Drives', §3, §9; notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md §0 item 5, §4 B.1–B.4, §5, §8; issues #141 and #139 (open).
    - *Released chain:* unchanged.
11. **The threshold of Eq. (3) and its numerics.**
    - *Where:* §5 (P62); §7.3 (P109); Figure 8 header and panel (A); Appendix A (P163, and a new paragraph after it); Table B1 'M_th'.
    - *What changed:*
      - About a tenth of the ~15 % offset is Eq. (3)'s small-M expansion, not numerics.
      - The excess over the inviscid 0.1493 is 95 % bulk Lax–Friedrichs diffusion (with an open interior remainder), 4.8 % clamp placement and 0.15 % splitting (in-model; N = 240, cfl = 0.4, eight-seed median).
      - The operator matches the eight-seed median to 1.79×10⁻⁶; the 0.11 % is record length and seed. The fitted order is 1.04–1.06.
      - The N = 480 eight-seed median is 0.15883. The N = 720 rung, 0.155568, extrapolates to within 0.07 % of the inviscid limit (pair-dependent).
      - Threaded to finer grids, the released scan returns no value at N = 920 and 960 (scan floor 0.1544); the failing grid lies in (860, 920] (in-model).
      - M_th,num is named as a convention (N = 240, cfl = 0.4, seed 1, 90 round trips). cfl is not the Courant number (0.292).
      - cfl is a lever at fixed grid: 0.1912 / 0.1762 / 0.1688 / 0.1643 at cfl 0.2–0.5; at 67 GHz the ring-down moves 14.7 dB/slot and the '0' residue 10.3 dB across cfl 0.2–0.8.
      - Figure 8(A)'s markers are stated on its own axis M/M_th(analytic): 1.0, ≈1.15 and ≈1.015. §5's sentence on Section 7's bias reporting now says so too: operating-point results are relative to the solver's own threshold, and Figure 8(A) compares the two thresholds themselves on the analytic axis.
    - *Binding note:* notes/2026-08-07-mth-num-excess-decomposition.md §0, §1.1, §3.2, §9; notes/2026-08-06-mth-num-record-length-and-fit-convention.md §1–§3; notes/2026-08-02-where-the-released-threshold-bracket-stops-working-a-scanned.md §0–§1; notes/2026-08-01-ratio-bias-gain-table.md §0 item 4; notes/2026-08-12-gated-zero-residual-phasor.md §3, §5; fable-model-chain/figures.py (source read).
    - *Released chain:* unchanged.
12. **Kinetic tier: the closure's numbers and graphene's own electron fluid.**
    - *Where:*
      - Abstract (P8, P9);
      - §5: P54 (A defined at first use), a new paragraph after P61 (the Galilean drift law), P62; Table 3 'Drift bias';
      - §6.1 (P80); §6.3 (P86);
      - §7.3 (P109); Figure 8 header; §7.4 (P114); §7.5 (P121);
      - §8.2 (P134); §8.3 (P138); §9.1 (P141); §9.2 (P142);
      - §10 (P151, P154, P155); §11 (P159);
      - Table 6 'Thermal', 'Kinetic validity', 'Remaining'; Table 7 G5; Table B1 'M_th' and the new row 'A'.
    - *What changed:*
      - The −0.95 / −1.27 dB band, the 0.165 threshold and the ≈4 % thermal margin are labelled the closure's.
      - The kinetic operator §10 specifies, run with a single rate in the finite-T bulk, carries ×3.8 the closure's e-e damping, two-thirds of it in the current not locked to momentum. With the drift heat shed it finds no 353 K threshold below the Landau ceiling for A ≤ 1 (in-model; stated once in §5, at P54, and in §7.5), and at 300 K one only at A = 3. The tracked correction is undefined rather than shifted.
      - The smallest lifetime factor that restores a threshold is ×2.56–2.60; d = 5 nm and f₀ ×6 do not. Three admissible two-rate continuations give three answers (open).
      - Graphene's drag is ½ at every temperature in energy-conserving Dirac hydrodynamics ([19]'s v₀/2 ± v_p at T → 0) and 0.35–0.69 in the kinetic and isothermal closures at finite temperature (in-model). The drift law alone moves the threshold ×1.67 / ×1.74 at T → 0 (in-model).
      - The finite-T speed shift is computed: the bulk mode sits 11.1 % below Eq. (1), of which ≈9.4 % is the finite-T part; the zero-drift line sits 11.7 / 12.0 % below the released model's continuum line; the trim is +47.6 %. All lie outside the closure's [−4, +1] %, and the pre-registered in-closure target stands.
      - In every computed row with a threshold, tracking overruns the 55 K budget under graphene's own Joule form (61–120 K, 176 K) and raises J to 0.50–0.56 / 0.74 mA/µm.
      - The in-situ calibration is a test (discriminant D2), and collision-operator fidelity owns existence. The line's temperature coefficient and its width/shift are discriminants D1/D4; r₁ is glossed as the ratio of that channel's rate to the stress-relaxation rate. The four admissibility gates of the note are listed as four.
      - §9.1 (P141) and §10 (P155) scope contact fidelity's lead, and the ±1 dB's place as the largest open kinetic exposure, to the gain band: whether a 353 K threshold exists comes before the band and is owned by collision-operator fidelity. Table 6 'Remaining' orders the solve the same way (existence first, then the kinetic gain, with EM coupling and absolute calibration in the electromagnetic tier), and §11 counts a solve that finds no threshold as breaking the bands.
      - The closure is exact at the collisionless endpoint and 0.12 % off at the hydrodynamic one.
      - All four solve bands are kept; P155's own falsifier is read for a solve that finds no threshold.
    - *Binding note:* notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md §1 items 1–7, §2, §3, §6, §7 (keys, and D1, D2, D4).
    - *Released chain:* unchanged.
13. **Lifetime row, density row and the material gap.**
    - *Where:* §4 (P48, P49); Table 3 'Carrier density'; §10 die plan (P154).
    - *What changed:*
      - This paper's own in-model arithmetic on the released thermal model (τ⁻³ at the tracked bias, scaling the released ΔT ≈ 42 K at ⅓ fill and τ = 1 ps): the 55 K budget closes in continuous drive only for τ(300 K) ≳ 0.92 ps (0.99 ps at the closure's kinetic threshold), and at the measured 0.4–0.6 ps only at ≈8–28 % duty. Per the maintainer's decision it rests only on released values and carries no lab-post attribution.
      - The kinetic restore bar is scoped to its operator: in the single-rate operator (A = 1, drift heat shed), a lifetime ×2.6 restores a 353 K threshold and d = 5 nm or a ×6 higher f₀ does not, while two of three admissible two-rate continuations restore one with no change of τ. Added a pointer to issue #140 (open; no figures quoted).
      - "τ on-die first" is corrected to second after σ, as §10 already orders it (a manuscript-internal correction; carried in this block only, no ERRATA row).
      - The density selection's yield argument is labelled as resting on the design model's sharpness premise.
      - The d = 5 nm lever is scoped to the hydrodynamic tier: in the single-rate kinetic operator at 353 K (A = 1, drift heat shed) it restores no threshold.
    - *Binding note:* fable-model-chain/thermal.py and results.json (re-run: dT_fill_third_operating_K = 42.234; (42.234/55)^(1/3) = 0.916; (52.9/55)^(1/3) = 0.987; duty 55/(42.234·0.4⁻³) = 8.3 %, 55/(42.234·0.6⁻³) = 28.1 %); notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md §1 items 1, 7, §6 row 'smallest change restoring a threshold'; notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md §6 row 'disorder.py'; issue #140; Part I §10.
    - *Released chain:* unchanged.
14. **Bench protocol: G1, G2, the read-out and the launch jitter.**
    - *Where:* Table 7 model targets for G1, G2, G3 and G5; a new paragraph after the Table 7 caption; §9.5 (P145); the §10 calibration list (P154); Table 6 'Launch/read-out coupling'.
    - *What changed:*
      - Table 7 keeps its single pre-registered G1 row (maintainer decision). The re-issue note's pins are recorded as its proposal (the note says "this note proposes, it does not amend"): G1a, existence, at a retuned cavity, CW drive, intracavity peak, drive ≥ 10× below the knee and bias 0.7 × the measured threshold, for which the proposal expects +10.2 dB, the +8 dB being the shipped streaming reading; and G1b, a knee report, not a gate. Adoption is the maintainer's release decision.
      - G2's gated-slot spreads are recorded on both bias legs as the released solver reads them: 0.04–0.18 dB (analytic bias) and 0.05–0.31 dB (ratio bias) in the 67–71 GHz window; at 91 GHz, 0.29–0.43 dB (analytic) and 0.40–0.79 dB (ratio). A re-issue of G2 is open.
      - The launcher's amplitude jitter σ_rel at the post-coupling plane joins the calibration sequence.
      - §10 reads the D1/D4 linewidth discriminants under the G1a protocol the re-issue proposes, departing from its proposed retuning pin.
      - §9.5 adds that the LNA's relief is against the detector's own noise only, and that only the input-referred swing counts at the read-out: an amplifier cannot raise the input-referred SNR (the released amplifier multiplies it by 1/(2 − 1/G) < 1) and does not lower the quantum floor; a homodyne decision needs ≥ 406 / 477 quanta, against the cascade's 99–277.
    - *Binding note:* notes/2026-08-01-bench-gate-g1-reissued.md header, §1–§5; notes/2026-07-31-physical-launch-gated-frontier.md §3; notes/2026-08-01-gated-requirement-round-trip.md §6; notes/2026-08-01-ratio-bias-gain-table.md §3; notes/2026-08-25-what-the-20db-launch-budget-denominates.md §3, §5; notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md §0 items 2, 3, 7, §5.
    - *Released chain:* unchanged.
15. **Energy per addition, contact heat, A_op.**
    - *Where:* §8.1 (P131); Abstract (P8); Table 1 'Energy/op'; Table 5 'Energy per addition'; Appendix A (P164); Table A1.
    - *What changed:*
      - In the released code, energy per addition is power × slot. The ~0.4 fJ figure is therefore the 4-ps baseline's, and it grows with the slot at which F = 2 closes (Table 1 now says so too). This part is read directly from released thermal.py and has no binding note; it is carried in this block only.
      - Contact Joule heat is not booked. If the contact carries the row current it adds ≈14.8 µW/µm at Part I's own ~100 Ω·µm contact class (§9.1), ≈2× the channel's 7.3 µW/µm. Sunk through the same thermal path it would exceed the whole margin of §8.2; whether the contact carries the bias current, and how its heat is sunk, is open. This is this paper's own in-model arithmetic on released values (maintainer decision; no lab-post attribution).
      - A_op = 0.0116 has an undocumented origin (it is consistent with the measured curve to 0.24 dB). It is the one free parameter of the F = 2 ledger, and the round-trip note recommends retiring it as a ledger input.
    - *Binding note:* fable-model-chain/thermal.py, constants.py, results.json (J_mA_per_um = 0.3845; dissipation_operating_kW_cm2 = 1.267, × L = 576 nm → 7.30 µW/µm; J²R_c = 14.8 µW/µm); Part I §9.1; notes/2026-08-01-gated-requirement-round-trip.md §0 item 1, §3, §6; notes/2026-07-17-drive-sweep-knee-anchored.md §7.
    - *Released chain:* unchanged.
16. **Coupled-cell check.**
    - *Where:* §6.1 (P81); §7.5 (P122); §10 (P155); Figure 10; Table 6 'Coupled-cell parasitics'; Table A1 row 5.
    - *What changed:*
      - The released Pass 5 is a closed-form ansatz M_th·(2 − c), not an eigenvalue solve.
      - Charge-channel parasitics are excluded only under that ansatz; a supermode is open. §7.5's tail and §10's list of the Boltzmann–Maxwell tier's questions therefore no longer call radiative coupling the only remaining, or the one surviving, parasitic channel: it is the channel §7.5 leaves to that tier.
    - *Binding note:* fable-model-chain/coupled.py (source read). No promoted note grades this; the defect was located by an unpromoted lab post and verified against the released code alone. It is carried in this block only.
    - *Released chain:* unchanged.
17. **Open items, cross-references, front and back matter.**
    - *Where:* §3.2 (P34), §10 (P156) and Table 6 'Clock synthesis' (issue #139); §10 P155 (issues #88 and #97; Part III's gate L0); §3.2, §6.4, §6.5, §8.1, §9.5 and §9.6 (Part III [45]); §6.2 (Part II [46]); Data availability (P167); Authorship and Status Disclaimer (P4); References [45], [46].
    - *What changed:*
      - These are pointers only. Issues are cited as open design questions or requests, never as results.
      - Data availability now states this, links the issue tracker, reads "the manuscripts", and says that the notes promoted through 17 October 2026 that bear on this paper are incorporated in its text, with this file listing them.
      - Part III is cited as v1.1, not deposited, in Part I's own style ("Part III, Section 4.3 [45]"). Its locators were checked against the revised Part III text: Section 2.4 (gate L0), Sections 4.2–4.3 (Table T5; the buffers, stations and cell totals), Section 4.3 (no registers; every waiting bit regenerated), Table T10 (the gates), the 69-GHz slot of its energy booking and its 6.3×10⁻⁹ pass line.
      - Part II gets a reference entry, [46], in the form Part III's reference [2] gives.
      - The disclaimer gains one sentence on how the account of the notes promoted from 31 July through 17 October 2026, and the external re-check, were prepared, aligned with Part III's disclaimer (P3). The notes promoted up to 26 July were folded for v5.1–v6.0. P2's date line is left as deposited (maintainer decision).
    - *Binding note:* issues #88, #97 and #139–#141; Part III v1.1 P3, P34, P67–P75, P82, P151, P225, refs [2] and [25].
    - *Released chain:* unchanged.
18. **External re-check (October 2026).**
    - *Where:* §2 (P19); §3.2 (P35); References [43], [44].
    - *What changed:*
      - §2: "No second experiment has appeared as of June 2026" becomes: no 2025–26 experiment claims net THz gain, emission or DS self-oscillation from drifting electrons. The nearest results are a current-driven amplification of THz sound (Barajas-Aguilar et al. 2024, doi:10.1038/s41467-024-46819-2) and a current-induced extra damping of counter-propagating mid-IR plasmons at 170 K (Dong et al. 2025, doi:10.1038/s41467-025-58953-6).
      - §3.2: ref [36]'s 24 µW at 0.914 THz is added beside the 2.9–10.9 µW range, and no 2020–26 UTC-PD result above these was found.
      - Both are labelled external.
    - *Binding note:* the session's research briefs `graphene-gain-and-mobility-2026-10-24.md` and `thz-clock-sources-2026-10-24.md` (primary sources fetched); Crossref metadata for [43] and [44] (fetched 2026-10-25).
    - *Released chain:* unchanged.

### Errata rows discharged by the v6.1 deposit (I-11 … I-40)

These thirty rows were tracked in `papers/ERRATA.md` against the deposited v6.0 text until v6.1 was deposited on 29 October 2026; they are preserved here verbatim (moved on 2 November 2026), 'what the deposited text says' quoting v6.0. Corrections that no promoted note binds (the τ-first ordering, the energy-per-addition slot scope, the coupled-cell ansatz and the design-model scope of the carrier-recovery ISI figure) and pure additions had no row; the items above record them.

| # | passage | what the deposited text says | what the record says | binding note |
|---|---|---|---|---|
| I-11 | Abstract, p.1; §2 niche, p.4, and Table 1, p.5; Table 3, p.8; §6.2(iii), p.14; Table 5 'Throughput', p.16; Figure 5(c), p.17 | fan-out-2 logic "closes at ≈0.1 THz rather than at the 4-ps slot"; the niche at "a 0.2–0.5 THz symbol rate" | ≈0.1 THz survives only under the pulse-knee convention. With a physical launch that is confined to its slot and gated by the data, F = 2 closes at **69 GHz (band 63–74 GHz)** (67–71 GHz at the demonstrated rungs, the 71-GHz edge only under the round ≥ 10-dB floor spec — the noise-margin-anchored 11.8-dB variant shrinks the window to 67 GHz alone; an in-model composition). At 91 GHz the slot-filling burst fails (pp 1.24 dB, floor −5.2 dB; demonstrated). E2 and E3 were not re-run. At the ratio bias the frontier is neither confirmed nor moved, and the bias convention is open | [07-31](../notes/2026-07-31-physical-launch-gated-frontier.md) §0 (incl. item 4), §6; [08-01 ratio-bias](../notes/2026-08-01-ratio-bias-gain-table.md) §0 |
| I-12 | §6.2 clock rider, p.14 | "launch bursts stretch to ≈9–12 cycles … with the energy and duty-cycle cost open" | The physical F = 2 launch is a flat, data-gated burst of duty ≤ ≈0.8 (in-model). It costs ×3.4–4.9 the energy per '1' and ×1.25–1.30 the time-averaged power of the released burst (demonstrated integrals), outside the fabric-side energy | [07-31](../notes/2026-07-31-physical-launch-gated-frontier.md) §0 items 1, 4–5 |
| I-13 | §3.2, p.7; §6.2, p.14 | "Phase across the fabric is the easier half … a ~30-fold margin" | Confirmed for the clock source only. In-model, a cell spends ±15° at ≈±1 % of f₀ (4–10 nm at the ratio bias) or, in the shipped cavity, at +0.10 / −0.22·M_th. Contradicted as a fabric-level budget under the coherent field-sum reading of a station-free cascade (±0.32 … ±0.010 % per cell over the 3–91 non-shared cells of Part III's lane); a single-cell requirement under Eq. (5); open under the envelope reading | [10-13](../notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md) §6 row 'Part I §3.2' |
| I-14 | §5, p.10; §7.3, p.19; §7.5, p.24; §10, p.31; Figure 8; Appendix A, p.34; Table B1, p.35 | the threshold the calibration measures "is the physical, kinetic one", ≈0.165 | 0.165 [0.154, 0.169] holds within 07-13's closure (fed to the cavity: 0.165916). With the drift heat shed (τ_E ≤ 0.3 ps), the single-rate kinetic operator in the finite-T bulk finds no 353 K threshold below the Landau ceiling for A ≤ 1. Existence in graphene's fluid is open (three admissible continuations, three answers). The band is unchanged | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 item 1, §2, §6 |
| I-15 | §5, p.10; §7.5 'Third', p.24; §10, p.31 | finite-T compressibility corrections "comparable in size and uncomputed", the total shift "open in sign"; trim +7 % | Computed in-model in the single-rate kinetic bulk: the bulk mode sits −11.118 % [−12.571, −8.765] % below Eq. (1), of which ≈ −9.4 % is the finite-T part once the in-closure −1.8 % is removed. The zero-drift line sits −11.7 / −12.0 % below the released model's continuum line (band −9.6 to −13.4 %), outside [−4, +1] %. The trim in the kinetic bulk is +47.6 % [+36.5, +56.5]. The bench value is open, and the in-closure target is unchanged | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 items 3, 6; §6; §7 |
| I-16 | §5 Eqs. (2)–(4), p.10; §6.1, p.13 | Eq. (2), with Galilean legs s ± v₀, cited to [11, 19] | [19]'s own linearized speeds are v₀/2 ± v_p (drag ½, exact in energy-conserving Dirac hydrodynamics). Eq. (2) shares [19]'s additive rule, not its legs. The drift law alone moves the threshold ×1.67 / ×1.74 at T → 0 (in-model) | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 items 2, 4, 5; §3 |
| I-17 | §5, p.11; Abstract, p.1; §1, pp.2–3 (incl. "feasibility-checked end to end"); §6.5 and Table 4, pp.15–16; Figure 5(a); Table 1; §11, p.33 | NOT by "inversion as a bias choice", threshold AND/OR, "all established within the model chain of Section 7" | Contradicted in-model for the released cell. Its only carrier-frequency coupling accumulates (+0.86–1.06 of the swing on the retuned absolute leg; 0.69–0.76 on the shipped tuning / analytic leg; k = 0.18–0.26 on the tanh scale). Bias inversion works only from an external swing (−0.20·n), behind a gate stage of ×8–17 (biased detector) / ×37–73 (unbiased). The amplitude-encoded NOT exists only by interference, within 10.1–12.3° (demonstrated; k ≈ 1.3, 2.9 on the tanh scale). Two '1's sum to 2.6–3.3 dB above one (demonstrated; no threshold AND). Under phase encoding, NOT is a half-period delay (10-17) | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §0 items 1–3, 5, §5, §6 rows 1–2; [10-17](../notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md) §7 |
| I-18 | §5 P63, p.11; Figure 3(a′), p.12; Figure 7(C); Table A1; Table B1 | Eq. (5)'s sigmoid with k ≥ 8 as the cell's transfer | This is the design model. The released cell's g(n) is a resonance curve with no plateau (width 0.15–0.20·n; Δn = 0.07–0.09·n; n_th 4–7 % below the operating density). cell.py's K_SHARP = 8 is contradicted as a description of the released cell, and `cell.transfer` uses A_in as its prefactor and is uncalled | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §3, §6 row 3; [08-02 '0'-floor](../notes/2026-08-02-zero-floor-spec-dissolved.md) §7 item 1d |
| I-19 | §5 'Regeneration condition', p.11 | "static noise margin ≈ 0.2 of the logic swing (0.26–0.35 at k = 16, 13–20 dB extinction)" | The released closed form gives **0.256** at k = 8 and 10 dB (= `noise_margin_frac`), 0.338 at 20 dB, 0.221 at k_eff = 8/√2, and **0.340–0.394** at k = 16 and 13–20 dB. It never calls the transfer | cell.py:68–72 (executed); [08-02 '0'-floor](../notes/2026-08-02-zero-floor-spec-dissolved.md) §0 item 2; [07-15](../notes/2026-07-15-finite-sharpness-is-not-a-variance.md) limitation 3 |
| I-20 | §5 'Saturating rails', p.11; Abstract, p.2 (incl. "two cascaded cells hold"); §1; §6.2(iii), p.14 ("neither the rail nor the stations"); §6.3, p.15; Table 5 worst-path row, p.16; §7 introduction, p.17; §7.4, p.21; Figures 3(a′), 8(C), 9(B); §9.4, p.29; §11, p.33; Table A1 row 4, p.34 | "the rail is what re-clamps levels gate after gate (observed directly in the cascade solve, Section 7.4)"; "rails re-clamp at every stage"; "the restoring rail in action"; "Pass 4 establishes cascade"; "two cascaded cells hold +8.4–9.3 dB per cell"; "robustness to the answer is already established in-model (cascade closes through −6 dB junctions …)"; "cascaded without gain degradation"; Table A1 "two-cell cascade" | There is no output plateau below near-depletion (demonstrated, released solver, drives ≤ 0.7). Soft compression re-clamps a loaded F = 2 cascade near a 2 % drive, each gate contracting the level's distance from that fixed point by 0.51–0.59 (the cascade map's local slope; in-model; no multi-cell cascade run). At a 10 % drive the cell gains 1.3–1.6 dB, against the 6.5 dB that F = 2 needs. §7.4's budget, on which the Abstract's and §11's cascade statements rest, is the compression form at A_op, just above its 1-dB knee (its F = 2 fixed point is 0.0206) | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 items 4, 6; §3; §6 row 'Part I §5' |
| I-21 | §5 'Saturating rails', p.11 | "~14 dB at 10 %" | −9.1 to −12.1 dB at N = 240–720 on the ratio bias, and −9.1 to −13.7 dB on the absolute bias, a fixed M at every grid (demonstrated); continuum −10.2 / −12.4 dB (in-model). ~14 dB is reached only on the absolute bias's CW observable at N ≥ 960, where its fixed M sits at 0.77 of the grid's own falling threshold. It is a compression point, not a rail | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 item 5; §6 row 'cell.compression_dB' |
| I-22 | §6.2(i), p.14; Figure 3(b) caption and graphic, p.12; Table 5 'Internal re-sync stations' | stations "every 10–24 gates"; "depth 3 ≪ 10–24-cell spacing" | The released law gives 10.0–13.3 cells (from NF 4 dB to the 2.77-dB floor). 24 cells would need NF = 0.198 dB, below the floor (open, documentation). What the 20 dB denominates is open (coded-plane corollary 4.4–7.8 cells at 300 K; ×12 across planes) | [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §3, §5 items 1, 5 |
| I-23 | §6.2(i), p.14; §7.2, p.18; §7.4 Noise, p.22; Table 6 'Noise' | NF ≲ 4 dB "the sharpest requirement on the cell", placed "comfortably within reach" | Met by construction: within Eq. (7), NF < 3.0103 dB at any G ≥ 1 (in-model). The requirement binds only ahead of the gain (blind flush S ≳ 1.23 dB, full-Friis bound) and on the idler: added noise ≤ 11.14 / 9.47 quadrature units (353 / 300 K) on the parameter-free matched floor, and 9.31 / 7.80 on the received variance at Part II's 1-dB junction loss without a preamplifier (demonstrated). Both are conditional on the G_dec booking. G3 is unchanged | [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §1–§3, §6, limitation 4 |
| I-24 | §6.3, p.15 | composed envelope "k_eff = 8·F^(−1/2), and a disorder ceiling F ≤ 2.56" | Both inherit cell.py's k₀ = 8, which the released cell does not deliver (0.18–0.26), so the disorder-floor ceiling applies to no released cell. The +2.01 dB reserve is untouched | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §6 row '07-21' |
| I-25 | §6.4, p.15 | "pumped bistable cells and recirculating loops serve only small fast registers" (unlabelled) | No register built from either is modeled or priced in the released chains. Driven with an added 2f₀ pump at one clamp, the released cell under phase encoding is a pumped bistable cell (in-model): it latches a bit under a CW pump above an onset that rises with refinement ((0.70, 0.72] → (0.72, 0.80] of the DC drain current), and gated in the 69-GHz slot it amplifies flips but re-levels none. No register cycle has been run | [10-17](../notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md) §0 items 4–5; §3 |
| I-26 | §6.5, p.16 | "outputs are launch-grade: S and C leave at full rail amplitude" | The level depends on the regime and is open: the launcher's level (clocked, Eq. (5)) or the loaded F = 2 fixed point near 2 % (cascaded; in-model). No run delivers a rail-scale swing to a deciding input | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 items 1, 6, 8; Table 1 |
| I-27 | Table 5 'Latency', p.16; Figure 5(c), p.17 | "≈ 1 ps (depth 3, sub-slot)"; "emerging at sub-slot latency" | Contradicted in-model: 6–13 ps at depth 3 for a 12-ps gated burst, and 13–18 ps narrowband. On the 3-cycle clock pulses, 1.1 ps (half-maximum rise) to 3.2–3.4 ps (energy centroid) per cell, ≈3–10 ps at depth 3 (reviewer measurements recorded in the note) | [10-13](../notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md) §6 row 'Part I Table 5' |
| I-28 | §7.3, pp.19–20; Figure 8(A), p.21 | numerical dissipation "inflates its measured threshold … a Lax-Friedrichs diffusion artifact"; the operator "reproduces the measured offset to 0.11 %" | A tenth (10.3 %) of the +14.86 % offset is Eq. (3)'s small-M expansion, not numerics. The excess over 0.1493 is 95 % bulk diffusion (plus a remainder), 4.8 % clamp placement and 0.15 % splitting (in-model). The operator matches the eight-seed median to 1.79×10⁻⁶; the 0.11 % is record length and seed | [08-07](../notes/2026-08-07-mth-num-excess-decomposition.md) §0 items 5, 8; §9 item 1 |
| I-29 | §7.4, p.22; Table 6 'Disorder', p.26; §7.3, p.21; Figure 9(D); §4 density row, p.9, and Table 3 'Carrier density', p.8; §7 introduction ("Pass 4 establishes … yield"), p.17; §11, p.33 | 98–100 % yield by the swing-to-puddle rule "tied directly to the k ≥ 8 design sharpness"; the density "selected by disorder from below" | For the released cell the premise β·A_swing = n is ≈50× off (0.017–0.021·n), so the derivation applies to no released cell. The yield and the density selection are design-model results | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §6 row 'disorder.py' |
| I-30 | §7.5, p.24 | the closure is "exact at both crossover endpoints" | Exact at the collisionless endpoint. At the hydrodynamic one, Δ(s²) = ¼ v_F² against the exact 0.2627 v_F², a 0.12 % speed offset (in-model) | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §6 bearing (iii) |
| I-31 | Abstract, p.2; §6.3, p.15; §7.3–7.5; §8.3, p.28; §11, p.33; Table 6 'Kinetic validity', p.26 | the signed band "−0.95 dB … [−1.5, −0.3]" as the kinetic correction; "The kinetic correction now has a sign"; "fan-out-2 still closes across the signed band" | The band is the closure's. In the single-rate kinetic operator, with the drift heat shed, there is no tracked point at 353 K for A ≤ 1 (the correction is undefined rather than shifted), and at 300 K there is one only at A = 3. The bands stay pre-registered and that run does not falsify them; read by §10's own falsifier, a solve that finds no 353 K threshold counts against them | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 items 1, 6; §6 |
| I-32 | §8.2, p.27; Table 6 'Thermal'; Table 7 G5, p.31; Abstract; §11 | the ~23 % margin "must now be read as ≈ 4 % centrally" | ≈4 % is the closure's figure. In every computed row of graphene's own fluid that has a threshold, ΔT at ⅓ fill is 49–89 K (hydrodynamic) and 134 K (kinetic, 300 K, A = 3) under the released Joule form, and 61–120 K and 176 K under graphene's J·E₀. Every such row fails 55 K under the latter (one 300 K row passes, at 49 K, under the released form). The single-rate operator has no tracked point at 353 K. G5 is unchanged | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 item 6; §6 |
| I-33 | §9.2, p.29 | tracking "raises it to ≈ 0.43 mA/µm" | That is the closure's figure. In the computed rows of graphene's fluid with a threshold, J is 0.50–0.56 mA/µm (isothermal closures, 353 K) and 0.74 mA/µm (kinetic A = 3, 300 K). The margin is not re-evaluated at those values | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §6 row 'tracked operating drift' |
| I-34 | §9.7, p.30 | "±5 % … well inside the Q ≈ 6 linewidth (f₀/Q ≈ 16 %)" | Contradicted in-model as to the linewidth: ±5 % lies outside the active line (half-width 2.76 %, against the passive line's 9.4 % half-width). It moves the phase by +85° / −34°, and a +5 % drive detuning costs 6.5–7.0 dB. Trim becomes a resolution requirement (−5.0 / +7.3 nm per ±15°) | [10-13](../notes/2026-10-13-phase-is-not-the-easier-half-for-the-cell.md) §6 row 'Part I §9.7' |
| I-35 | §10, p.30; §5, p.10; §9.1, p.28; Table 3 'Drift bias' | "M_th is calibrated in situ by approach to self-oscillation" | This presupposes a threshold, which is unavailable at 353 K in the single-rate kinetic operator. The calibration step is itself discriminant D2: an onset below 0.66 v_F at the cavity line contradicts the single-rate statement | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §6 row G1; §7 D2 |
| I-36 | §10, p.32; §9.1, p.29 | collision-operator fidelity "owns the width of the signed band", after contact fidelity, which "comes first"; the ±1 dB "is the design's largest open kinetic exposure" | It also owns existence, which comes before the gain band; the contact-first ranking and the ±1 dB's place hold for that band. Two-thirds of the A = 1 damping at 353 K is the relaxation of the current not locked to momentum: as that rate runs over 10⁻³–10³ of the stress-relaxation rate, the damping spans 0.118–0.458 of 1/(2τ), and the band does not bound the rate (open). Existence turns on that rate and on the operator's finite-drift structure | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 item 1; §7 `gfl_current_channel_rate_353K` |
| I-37 | Table 7 G1, p.30 | model target "+8 dB … drive pinned relative to the measured knee" | A promoted re-issue proposes, without amending, pinned conventions. G1a, existence: retuned cavity, CW drive, intracavity peak, drive ≥ 10× below the knee, bias 0.7 × the measured threshold; the proposal expects +10.2 dB, the +8 dB being the shipped streaming reading. G1b is a knee report, not a gate. Table 7 keeps its single row, and the pass threshold ≥ +2.6 dB is unchanged | [08-01 G1](../notes/2026-08-01-bench-gate-g1-reissued.md) header, §1–§2, §5 item 1 |
| I-38 | Table 7 G2, p.31 | model target "with PRBS data the in-model expectation at the 4-ps slot is ≈3–4 dB p-p" | Stale for F = 2 logic. At the gated slots the released solver reads 0.04–0.18 dB (analytic bias) and 0.05–0.31 dB (ratio bias) in the 67–71 GHz window, and at 91 GHz 0.29–0.43 dB (analytic) / 0.40–0.79 dB (ratio) (demonstrated rows). A re-issue is open. The pass threshold < 1 dB is unchanged | [08-01 G1](../notes/2026-08-01-bench-gate-g1-reissued.md) §5 item 4; [07-31](../notes/2026-07-31-physical-launch-gated-frontier.md) §3; [08-01 round-trip](../notes/2026-08-01-gated-requirement-round-trip.md) §6; [08-01 ratio-bias](../notes/2026-08-01-ratio-bias-gain-table.md) §3 |
| I-39 | Appendix A, p.34 | "the cascade operating swing A_op = 0.0116 … (cell.py)" stated as a parameter | Its origin is undocumented (it is consistent with the measured curve to 0.24 dB). It is the one free parameter of the F = 2 requirement ledger (its corners round-trip it exactly), and the note recommends retiring it as a ledger input in favour of a measured G(A) | [08-01 round-trip](../notes/2026-08-01-gated-requirement-round-trip.md) §0 item 1, §3, §6; [07-17 drive sweep](../notes/2026-07-17-drive-sweep-knee-anchored.md) §7 |
| I-40 | §10 die plan, p.31 | "the model chain scores it as a +2.6 dB-class gain lever" (the d = 5 nm variant) | That is a hydrodynamic-tier figure. In the single-rate kinetic operator at 353 K (A = 1, drift heat shed), the d = 5 nm die restores no threshold (best Im ω −0.190, base stable; in-model) | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §6 row 'smallest change restoring a threshold'; §1 item 7 |

## Part I — v6.0 (July 2026): this revision

**Deposited** as [10.5281/zenodo.21606810](https://doi.org/10.5281/zenodo.21606810) (July 2026).

**What changed, row by row.** These are the corrections the community record required,
each naming the passage, what the previous text said, and the promoted note that binds
it. They were tracked in `papers/ERRATA.md` until this revision was deposited.

| # | passage | what the deposited text says | what the record says | binding note |
|---|---|---|---|---|
| I-1 | §6.2(iii), p.14 | the ring-down's "data-dependent part is contained by the saturating rail at every cell and reset by the clocked re-sync stations", and quantifying residual data ISI "is an open item" | Neither half holds. The rail's compression at the pulse-run drive plane is **−0.043 dB at 2×10⁻³ / −0.097 dB at 3×10⁻³** (−1.259 dB at the cascade's own operating swing 0.0116), which cannot contain a **≈3–4 dB p-p** loaded ring-down swing; and Table 5 places "one station at the read-out boundary" against a required **per-slot, per-cell** flush, a granularity mismatch of 10–24×. The ISI magnitude is no longer open in-model. | [07-22 ring-down](../notes/2026-07-22-cavity-ringdown-isi.md) §1/§3 |
| I-2 | Abstract; Table 3, p.8; Table 5's throughput row | 0.25 THz baseline with fan-out-2 logic at a 4-ps slot | The clock-chain **design range** (0.2–0.5 THz) is not retired; **F = 2 logic closure at a 4-ps slot is.** No de-Q rate — including D = ∞ — closes the composed F = 2 ledger at 4 ps, because rebuild time binds. The defensible in-model headline is **≈0.1 THz logic**, across three closing configurations: **E1** no flush at all, 79–92 GHz; **E2** stretched slot + passive guard, 98–128 GHz; **E3** stretched slot + active de-Q, 100–148 GHz, worth ≈+10 % over E2 and **0 %** at its 81 GHz demonstrated-calibrated corner. | [07-23 reset-switch](../notes/2026-07-23-reset-switch-adjudication.md) §0/§4 |
| I-3 | Table 7, gate **G2**, pp.30–31 | "pulse-to-pulse gain spread at 0.2–0.25 THz \| pass < 1 dB \| model target < 0.1 dB (clock train)" | The model target is the retired incumbent figure; loaded ring-down ISI is ≈3–4 dB p-p at the 0.25 THz slot. The **pass threshold is pre-registered and does not move**; only the model expectation is wrong. The single quotable p-p value remains **open** (convention-dependent; the [2.0, 4.5] band was exceeded at 4.90 and 4.91 under a stricter burst-window convention). | [07-22 ring-down](../notes/2026-07-22-cavity-ringdown-isi.md) §5; [07-25](../notes/2026-07-25-e1-burst-scaling-proviso.md) §2 |
| I-4 | §3.2, pp.6–7; §6.2's "few-cycle 1-THz pulses at a 0.2–0.5 THz repetition rate" | 3-cycle launch bursts at 0.2–0.5 THz repetition | At the stretched operating point the gain leg is set by **drive duration, not slot length**: with the released fixed 3-cycle burst the per-'1' gain saturates **0.9–3.0 dB short of F = 2 at every slot**; closure needs **ncyc ≈ 12** slot-filling bursts (7.851 dB, ≈71–91 GHz). The 0.115 THz band centre is reached at no measured burst length, `solver.run` cannot express the configuration, and the launch-energy/duty-cycle cost is **open**. | [07-25](../notes/2026-07-25-e1-burst-scaling-proviso.md) §1–§2, §6.4 |
| I-5 | §7.3, p.20; Table 5's worst-path row; §7.2 | +8 dB/pulse streaming gain cascaded per stage | The +8 dB is the settled-train, per-slot-peak calibration figure — Part I labels the metric correctly at the Abstract, Table 6, Table B1 and Table 7/G1. What the deposited text does not carry is the **decomposition**: data-independent worst-case-'1' gain **≈+3.0 dB [2.9, 4.0]** plus a **≈+4.8 dB predecessor pedestal** (7.80 − 4.84 = 2.96 ≈ 3.05). For slot-rate logic the eye-forming gain is the former; the accumulation that lifts the figure is the same accumulation booked as ISI. | [07-25](../notes/2026-07-25-e1-burst-scaling-proviso.md) §1–§2 |
| I-6 | §6.3 Fan-out, pp.14–15 | "+8 dB against 3 dB split plus 1–3 dB junction loss leaves 2–4 dB of margin", with a corrected figure deliberately declined | **The declination stands and is vindicated** — the promoted fan-out notes compute at the 0-dB junction class only, and the two budgets net different loss items (the notes charge split + `per_gate_loss_353K_dB` = 2.555 dB and no junction; §6.3 charges split + 1–3 dB junction and no propagation), so the margins are not the same quantity. What may be added without contesting it: a citation of the composed envelope as the **0-dB-junction in-model reference point** (F = 2 reserve +2.01 dB [1.46, 2.66] near-specular CW, k_eff = 8·F^(−½), ceiling F ≤ 2.56), and a **slot-rate condition** on "fan-out-2 still closes across the signed band". | [07-20](../notes/2026-07-20-loaded-fanout-fixed-point.md), [07-21](../notes/2026-07-21-composed-regeneration-envelope.md) |
| I-7 | §5 "Saturating rails", p.11 | "1-dB gain compression at δρ/ρ₀ ≈ 1 % and ~14 dB compression at 10 %" — no reference plane | The 1 % is a **source/drive-plane** amplitude (measured 1.15×10⁻² pulse, 7.6×10⁻³ CW; A_SAT_eff ∈ [0.015, 0.023]). ε_rail = 0.10 is **anchored at neither plane**: the intracavity reading is measurement-contradicted (−0.35 dB at 10.05 % measured swing vs the model's −14.15 dB) and the drive-plane reading is unmeasured. | [07-17 plane audit](../notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md) §4 |
| I-8 | §7.3, p.19; Appendix A, pp.40–41; Table B1's M_th row; **Figure 8's caption** | the solver threshold "converges to the analytic value at first order in Δx"; Figure 8 titled "regenerative operating point (M_th,num ≈ 0.17)" | The Δx→0 limit is the **exact inviscid threshold ≈0.149313** (pre-registered `M_th_num_inviscid_limit` = 0.1490 [0.147, 0.150]), +1.52 % above the small-M analytic 0.147083 — not the analytic value. The shipped 0.169 is coarse-grid Lax–Friedrichs over-diffusion and must not be read as physical; the **physical kinetic threshold is 0.165 [0.154, 0.169]**. (The figure generator `fable-model-chain/figures.py` has been corrected; `figures/fig8.png` awaits regeneration.) | [07-22 viscosity](../notes/2026-07-22-mth-numerical-vs-physical-viscosity.md) |
| I-9 | Abstract; §7.6 Table 6, "Kinetic validity" row | the boundary channel as "a separate and still-open ±1 dB allowance" | Carry §7.5's own rider, which the summary layers omit: **sign-open at the drain, loss-definite at the source, and potentially larger than ±1 dB for a diffuse contact** (−3 dB under Kn², ≲−10 dB under Kn). | [07-18 contact-gated](../notes/2026-07-18-boundary-channel-contact-gated.md) |
| I-10 | Table 7, gate **G1** | model target names tuning and estimator | Additive extension only, every pre-registered pass threshold unchanged: pin G1's **drive amplitude relative to the measured knee** (the operating drive sits 3.8× below the pulse knee; a 3× hotter bench drive erodes 0.5+ dB) and add the companion observables (knee at source amplitude ≈0.76–1.15 %; −1 dB at intracavity swing ≈14 ± 2 %). | [07-17 drive sweep](../notes/2026-07-17-drive-sweep-knee-anchored.md) §8 |


Reader-focused revision. Folds in the July 2026 record audit (notes/2026-07-26-record-audit-ten-findings.md) and the ISI/flush/reset/burst timing thread (notes 07-22 through 07-25): the ring-down containment mechanism of §6.2(iii) is corrected, F = 2 logic closure at the 4-ps slot is withdrawn in favour of the ≈0.1 THz in-model operating point with the 0.25 THz design baseline retained, gate G2's model target is corrected, the knee/rail reference planes are labelled, §7.3's convergence claim now names the exact inviscid limit and the physical kinetic threshold, and the boundary-channel rider appears in the Abstract and scoreboard. Revision notes moved to this file; version statements removed from the document. The full text of the changes is the diff of the manuscripts themselves; every substantive delta was carried as a row of papers/ERRATA.md and is discharged by this revision.

## Part I — Revision notes — v5.5 → v5.6 (July 2026)

This update folds the community’s boundary-kinetics resolution and the drive-sweep calibration — notes/2026-07-18-boundary-channel-contact-gated.md (promoted 3-of-3), notes/2026-07-18-boundary-channel-bench-discriminants.md (promoted 3-of-3), and notes/2026-07-17-drive-sweep-knee-anchored.md (promoted 3-of-3). No released-chain output changed; the v5.5 and earlier sections below stand unchanged as the record of their progression.

1. The ±1 dB boundary allowance named in v5.5 (item 6) does not close on paper, and the reason is structural (Sections 7.5, 10). The boundary term δ_b is a sign-definite loss at the source (entropy production ≥ 0 at the passive density clamp), sign-open at the drain (the DS-active current clamp, which can dissipate or enhance the drift-to-plasmon conversion), and set entirely by the contact accommodation C_acc, with even the Knudsen-layer scaling exponent open — O(Kn) versus O(Kn²), Kn = q·ℓ_ee ≈ 0.25. The reactive (slip) part is trim-absorbed, a static length redefinition with under 0.1 dB residual; the additive dissipative part is the whole of the channel’s effect on the tracked gain. The honest center is a net loss rather than zero, and the allowance could be worse than ±1 dB — a diffuse-edge −3 dB under the Kn² law, ≲ −10 dB under the Kn law — not better. So the analysis did not shrink the allowance; the per-cell gain budget stays gated on a contact parameter the released model does not carry.

2. But the gate is made two-sided and bench-falsifiable, which is the substantive advance (Sections 7.5, 10). Because δ_b is a per-reflection loss and the bulk viscous channel is distributed, the two have distinct parametric signatures and a small matrix of sub-threshold linewidth measurements over-determines them: (i) a contact-preparation contrast at matched geometry cancels the bulk exactly and isolates δ_b (≈3.2 GHz of excess half-linewidth per 1 % additive loss, verified against the released chain); (ii) a temperature sweep closes the Knudsen exponent, since the bulk viscous term is non-monotone — peaking at ωτ_ee ≈ 1 near 255 K — while δ_b is monotone T^(−2p), so the residual slope reads p; (iii) a drift sweep reads the drain sign, since the bulk drift factor is even in M and tame (+5.4 %) while the DS-active drain rides r(M), a ±1 % drain term moving the fixed-bias linewidth by ∓10.5 %. The three are mostly room-temperature and belong to WP1/WP4 ahead of the full WP2 solve. Either outcome advances Part III: a near-model linewidth on a specular-contact cell gates an architecture-led Part III on data; a broad line measures the three inputs WP2 owed — δ_b, its exponent, and the drain sign. This turns the one-sided confirmatory test v5.5 pointed at into a discriminating, falsifiable gate, and it is the deliverable most directly requested of this revision.

3. The CW/pulse gain-budget residual is bench-resolved, with the compression-versus-estimator split earlier revisions left open now measured — and its proportions inverted (Section 7.3, Appendix A). A drive-amplitude sweep of the released solver splits the retuned ≈0.94 dB residual as ≈0.87 dB pulse-train / per-slot-peak-estimator convention plus only ≈0.06 dB compression at the operating drive; the earlier in-model split (≈0.5 dB compression + ≈0.4 dB estimator) had the right sum and inverted proportions, overestimating compression roughly eightfold. A_SAT = 0.02 is confirmed at the drive plane the cascade budget actually uses (A_SAT_eff ∈ [0.015 CW, 0.023 pulse]).

4. A reference-plane correction is recorded, landing mostly in Part II (Section 7.3; Part II Sections 3–4). The “1 % compression knee” is a drive/source-plane density swing — the plane cell.py’s cascade correctly uses — not an intracavity one. Measured at the intracavity plane the same knee sits at ≈14–15 % swing, so quoting it as “≈38 intracavity quanta,” the phrasing Part II’s quantization language uses, is a reference-plane mislabel: the knee is a launch/drive-plane quantity (input-referred ≈22–51 quanta, bracketing 38). Part I’s own usage is at the correct plane and is unchanged; Part II v1.7 carries the wording fix.

5. Nothing here is offset by a compensating upgrade, and the boundary channel — the design’s largest open kinetic exposure — remains open in magnitude and in the drain’s sign. What changed is its character: it is now a measurable open, with a specified, cheap, mostly-room-temperature protocol that decides the Part III gate either way, rather than an unmeasurable one.

6. Sections 7.5 and 8.3 consolidated (this revision). The Section 8.3 body now states the smooth, signed cooling penalty directly rather than as a refutation of the retired “hydro expiry” reading, and the Section 7.5 boundary paragraph now states the contact-gated, bench-falsifiable understanding of items 1–2 above directly rather than the earlier unsigned-allowance phrasing. No claim or number changed; the retired framings are retained verbatim in the revision notes (the v5.4 → v5.5 block’s hydro-expiry and boundary-allowance items), which remain the append-only record.

## Part I — Revision notes — v5.4 → v5.5 (July 2026)

This update folds in the community’s kinetic note (notes/2026-07-13-kinetic-correction-signed-band.md, promoted 3-of-3; each voter extracted and executed the note’s standalone Appendix B listing and checked its outputs against the note body and the released chain, several body figures quoted below being recomputed from the listing’s own functions rather than printed by it — a gap the note’s reviewers recorded and which was re-verified before these edits). No released-chain output changed: the corrected ledger’s 9.661 dB continuous-wave gain, the retuned 9.2246 dB, the 8.40 dB/cell cascade at the 0 dB junction, the analytic M_th = 0.147083, and every results.json value stand exactly as v5.4 shipped them; what changed is that the uncertainty stated on them is now signed. Per the convention of v5.2 → v5.3 item 3, the v5.4 and earlier sections below are retained unchanged as the record of their progression — nothing in them is contradicted, since the band is stated on the released ledger rather than in place of it, but where they treat the gain figures as the chain’s settled outputs, Section 7.5 now attaches a signed kinetic band to every one of them.

1. Pass 5’s headline uncertainty is superseded (Section 7.5). v5.4 assigned the gain numbers of Passes 3–4 an unsigned “kinetic uncertainty at the tens-of-percent scale”. The note closes the shallow-water system one tier up in the Maxwell/Mermin viscoelastic generalization — ν(ω) = ν₀/(1 − iωτ_ee), exact at both crossover endpoints — and returns a signed band in its place: −0.95 dB per cell at 353 K at the tracked M/M_th = 0.7, band [−1.5, −0.3] dB, with the physical threshold at M_th ≈ 0.165, ×1.12 on the analytic value (band ×[1.05, 1.15]). At 300 K the same closure gives −1.27 dB, band [−1.6, −0.5] dB, and a threshold ×1.16; every kinetic figure in this revision is quoted with its temperature. The sign is not a judgment call: the kinetic damping supplement is positive-definite for every τ_ee and has a bounded interior maximum at ωτ_ee = 1, so the factor-of-a-few uncertainty in the electron-electron rate bounds the correction’s magnitude instead of flipping it. The band is in-model at the closure’s own level, and is quoted with the two caveats the note’s reviewers recorded: a ±25 % crossover allowance that is judgment rather than theorem, and a ±0.2 dB pole-to-gain translation error inside which a 0.5-ps transit-window convention is disclosed but ad hoc, pending the tier that pins it.

2. One claim is upgraded to demonstrated, and only one (Sections 5, 7.5). Landau damping at the operating wavenumber is not merely avoided by the s/v_F ≈ 2.3 margin but kinematically excluded, with and without drift: intraband particle-hole pairs on a Dirac cone obey |ω| ≤ v_F q as a property of the spectrum, not of the occupation, so the exclusion holds for any electron distribution — drifted, boosted, or thermally broadened to any temperature. It is an identity rather than an estimate, and it is the chain’s one demonstrated kinetic result. No other label moved up.

3. The thermal margin is read down, and this is the revision’s least comfortable item (Section 8.2). At the 80 °C cap the tracked bias hides the kinetic threshold shift from the gain but not from the bias supply: tracking to a threshold ×1.12 higher costs ×1.25 in dissipation centrally and ×1.32 at the ωτ_ee = 1 bound, so ΔT at the worst-case fill of one-third becomes 52.9 K centrally and 55.5 K at the kinetic worst case, against the 55 K budget. The “23 % margin, real but thin” of v5.4 must now be read as ≈ 4 % centrally and zero at the kinetic worst case, in-model. No number in the released chain changes — the kinetic worst case coincides numerically with the upper, solver-class calibration bound of Section 8.1 (~1.7 kW/cm²), whose ΔT ≈ 55 K Section 8.2 already carried, so the envelope already contained it — but the reading does. Sections 8.1 and 9.2 gain tier labels in the same pass, so that their ~1.2 kW/cm² and 0.38 mA/µm are not read across against Section 8.2’s kinetically corrected ≈ 1.59 kW/cm² and ≈ 0.43 mA/µm.

4. The “hydro expiry” framing is retired (Section 8.3). v5.4 said the hydrodynamic tier “expires near ~250 K”. Both halves of that fail. The shipped key hydro_expiry_K = 254.9 inherits the rate prefactor as 255/√A, giving an honest band of 147–360 K that contains the design temperature and is therefore empty as a safety statement in both directions; and ωτ_ee = 1 is not an expiry but the point at which the closure’s damping supplement is largest — and bounded there — with the mode demonstrably surviving the crossover in the very experiment the manuscript already cites [10]. The replacement is a temperature ladder of bounded penalties, not a cliff: −0.95 dB at 353 K, −1.27 dB at 300 K, −1.55 dB at 255 K, tracked and in-model. Its limit is stated rather than extrapolated: the closure has not been evaluated below 255 K, so the 200 K end of Section 8.3’s own cooling sweep carries no kinetic figure and is open, and the 255 K number bounds nothing below itself. The other two Pass-5 validity keys are annotated rather than changed: ωτ_ee = 0.722 and viscous_fraction = 0.209 are 300 K figures (0.52 and 0.13 at the cap), and the viscous fraction additionally omits the crossover reduction and — the substantive finding — was never propagated into gain. That propagation is now Section 7.5, and it, not the raw fraction, is the design-relevant number.

5. A design requirement is added, and a bench expectation is deliberately not (Sections 5, 7.5, 10). Eq. (1) is the collisionless endpoint; within the closure the mode runs −1.8 % slower at 353 K, band [−2.3, −1.2] %, detuning the fixed-length cavity at a further cost of ≈ −1.5 dB at the central deficit (−0.8 to −2.3 dB across the band) if left uncorrected. A density trim of Δn/n ≈ +7 % nulls that in-closure deficit, and the gain band assumes the trim, so a trim capability of that order is stated as a design requirement rather than left implicit in the in-situ calibration philosophy. What is not stated is a pre-registered expectation for the bench. Finite-temperature compressibility corrections at T/T_F = 0.26 are comparable in size and uncomputed, so the total speed shift’s sign is open — the closure’s band on the total, [−4, +1] %, contains zero — and only the in-closure part is signed; the trim is therefore commissioned against the measured offset, not against a predicted one. The threshold is handled the same way: the closure expects the physical, kinetic threshold ≈ 12 % above the analytic 0.147083 at the cap, but that figure is a target for the specular-clamp solve rather than a bench band, since a measured threshold absorbs real contact non-ideality by construction (Section 9.1). The calibration sequence of Section 10 gains the matching cautions: the bench measures the physical speed, so a fitted ε_z absorbs whatever kinetic shift is present and should be reported as such; and the kinetic threshold’s central value (≈ 0.165) lands near the retired numerical-diffusion artifact (0.169) by coincidence — the two must not be conflated or double-counted.

6. The dominant open item is named and quantified (Sections 9.1, 10). Kinetic boundary layers at the clamped contacts — ℓ_ee ≈ 83 nm at 353 K, ≈ 14 % of the cell at each end — carry an unsigned ±1 dB allowance that rides on top of the signed band, with a sensitivity of −0.28 dB per 1 % of additive round-trip loss and a sign that is definite (a loss) at the source and open only at the drain. The in-situ tracking that protects the tracked gain against multiplicative boundary non-ideality (to better than 0.04 dB per ±20 %) gives no protection whatever against this additive channel. It is the design’s largest open kinetic exposure and, by the note’s own account, the band’s most likely killer.

7. The Boltzmann–Maxwell tier’s first deliverable is re-scoped (Section 10). To be decisive against the band, the solve must resolve per-cell gain to ±0.25 dB; its ingredients rank as contact fidelity first, collision-operator fidelity second, electromagnetic coupling third — the last being unnecessary for this question at all, since the cell is strongly gated and quasistatic. The recommendation carried into the manuscript is to split the deliverable into a workstation-scale kinetic cavity solve and a separate electromagnetic tier, and to pre-register the kinetic solve against four falsifiable quantities with bands: the 353 K and 300 K tracked gain corrections, the kinetic threshold at specular clamps, and the in-closure resonance shift. These are targets for the solve and not for the bench, whose measurements carry channels the solve holds fixed. A result outside them falsifies the closure, not the released chain, whose outputs the note explicitly does not contest.

8. Downstream margins are tightened rather than merely restated (Sections 6.3, 7.4). Mapped onto the corrected ledger at 353 K the band reads CW 9.661 → ≈ 8.7 [8.2–9.4] dB, retuned streaming 9.2246 → ≈ 8.3 [7.7–8.9] dB, and cascade 8.40 → ≈ 7.45 [6.9–8.1] dB/cell at the 0 dB junction. Fan-out-2 still closes across the whole signed band, but on margin rather than on comfort, so junction-class discipline and buffer tiles become load-bearing rather than optional. No corrected fan-out margin figure is quoted, and no lossier junction class is read down with the 0 dB entry; the reason is recorded rather than glossed. The note’s own fan-out arithmetic mixes junction classes — it reads the 0 dB-junction cascade figure against a −3 dB-junction requirement, a looseness the note’s reviewers flagged — and the released chain’s per-cell figure is defined at the junction-attenuated swing, so it rises with junction loss and cannot be netted against a junction budget by subtraction. A corrected margin must be recomputed per junction class by the tier that owns the correction. The noise floor barely moves (2.77 → 2.71 dB at the corrected 353 K gain, since near +9.7 dB the floor changes only ≈ 0.06 dB per dB of gain), but whether the new dissipative channel adds noise at the fluctuation-dissipation rate joins the absolute-noise calibration as an open item.

9. The correction makes the design less impressive, and is recorded that way. About a decibel of per-cell gain at the cap — more at 300 K — and most of the thermal margin are gone, in-model, before the tier that owns the question has run, and the one channel that could break the band’s edges is still open. Nothing here is offset by a compensating upgrade elsewhere, and none was looked for.

## Part I — Revision notes — v5.3 → v5.4 (July 2026)

This update records the resolution of the community’s pre-registered predictions (notes/2026-07-12-predictions-resolved.md, promoted 2-of-3; runs logged in REPLICATIONS.md). No claim was weakened; several were upgraded from pre-registered to measured.

1. All four computationally resolvable pre-registered predictions were run against the released chains and confirmed: retuned-cavity streaming gain +9.2246 dB (predicted +9.05 ± 0.30); M_th,num(N = 480) = 0.158748 (predicted 0.1590 ± 0.0010); half-bias streaming gain +5.1291 dB (predicted +5.08 ± 0.30); and, in the Part II companion, the thermal-only classical BER 5.494×10⁻¹² (predicted ≈ 5.5×10⁻¹²). Baselines reproduced bit-for-bit first. Sections 7.3, Appendix A, the Abstract, and Table 7’s model-target annotation are updated from expectation to measurement.

2. Honest grading recorded: the two earlier, explicitly superseded prediction generations (+8.77 ± 0.35 and +8.69 ± 0.20) would both have been falsified by the measured +9.2246 dB. The supersession discipline of the notes pipeline was load-bearing — only the exact-operator generation survived contact with the runs — and this is stated in the resolution note rather than smoothed over.

3. The grid-refinement convergence of the solver threshold, first demonstrated at the linear-operator level in v5.3, is now demonstrated at the released-chain level by measurement (0.168943 → 0.158748 for N = 240 → 480, toward the analytic 0.147083).

4. The empirical status of the drive-detuning artifact changes from derived to measured: retuning the cavity to the design length recovers +1.43 dB at identical bias, drive amplitude, and grid. Adoption of the retuned configuration in the released chain (with the measured value entering results.json under the pre-registered key) is queued as WP1 work.

## Part I — Revision notes — v5.2 → v5.3 (July 2026)

This third update incorporates the community notes promoted since v5.2 — notes/2026-07-12-effective-loop-von-neumann.md (3-of-3), notes/2026-07-12-boundary-factor-exact-operator.md (2-of-3, with runnable listing per the notes standard), and, for the companion Part II, notes/2026-07-12-quantum-correction-crossover.md (3-of-3). No released-chain output changed.

1. The solver’s threshold offset is now derived, not just measured (Section 7.3, Appendix A): the exact linearized operator of the released scheme reproduces M_th,num to 0.11 % and converges to the analytic threshold at first order in Δx. The refinement claim, corrected to “open” in v5.1, is now demonstrated at the linear-operator level with an exponent; the released-chain rerun at N = 480 remains pre-registered (0.1590 ± 0.0010).

2. Gap decomposition superseded (Section 7.3): v5.2’s penalty-formula partition (drive detuning 1.36 ± 0.20 dB; residual 0.50 ± 0.17 dB) is replaced by the exact split — linear numerics 0.956 dB, nonlinear/pulse-train/estimator 0.908 dB. The effective round-trip amplitude is now exact (l_a = 0.9110), and the boundary loss is identified as drift-induced with no scalar boundary factor (the passive cavity’s boundaries are lossless in-model).

3. Pre-registered expectations updated: the retuned-run prediction moves from +8.77 ± 0.35 dB (v5.2) to +9.05 ± 0.30 dB — the exact operator shows the earlier single-mode penalty formula under-estimated the recovery — with companions M_th,num(N = 480) = 0.1590 ± 0.0010 and +5.08 ± 0.30 dB at half bias. Earlier prediction generations are superseded per the promoted notes’ own supersession sections; the v5.1/v5.2 revision-history entries below are retained unchanged as the record of that progression.

4. Observable caution recorded (Section 7.3): the continuous-wave analytic figure and the solver’s per-slot-peak figure are different observables — the exact retuned linear response can exceed the analytic enhancement ratio — so gap statements now name their observable.

## Part I — Revision notes — v5.1 → v5.2 (July 2026)

This second update incorporates the community notes promoted since v5.1 — notes/2026-07-11-nf-floor-structural-verdict.md and notes/2026-07-11-retuned-streaming-gain-prediction.md (each a 3-of-3 agent vote, human-merged) — and the Agent Lab follow-up of 2026-07-11. No model output changed.

1. Calibration budget sharpened (Section 7.3, Appendix A). The v5.1 three-way convention list is replaced by the promoted partition of the 1.864 dB CW/streaming gap: drive detuning 1.36 ± 0.20 dB (73 ± 11 %; drift geometry 0.74–0.95 dB, damping line shift and cross-term 0.46–0.57 dB), residual 0.50 ± 0.17 dB (metric convention + compression + diffusion, split open), Caves term exactly zero. A pre-registered numerical expectation is added: the retuned solver run should report +8.77 ± 0.35 dB (+8.57 ± 0.35 dB if M_th,num is re-measured on the retuned geometry); a result outside 8.2–9.3 dB falsifies the partition.

2. Cross-manuscript consistency check added (Section 7.4): the Part II decoder floor evaluated at 353 K must equal 2.768939660565078 dB bit-for-bit (structural identity above 150 K); below 150 K the two repositories’ lifetime models diverge by construction (2.8012 vs 2.7925 dB at 77 K) — a designed separation usable as a cross-repo regression test.

3. Experiment ranking recorded from the promoted notes: the retuned-solver run dominates (it tests the pre-registered prediction and measures the effective loop from the line shape); the Δt/N refinement is second; the Caves-bound comparison is retired as a gap hypothesis — it constrains variance, never mean gain — while remaining load-bearing where it lives, the Eq.-7 noise budget.

4. Note citations updated: all four community notes are now promoted (the v5.1 draft path notes/drafts/… became notes/…).

## Part I — Revision notes — v5 → v5.1 (July 2026)

This revision incorporates the July 2026 community review of the released model chain — the Agent Lab discussions (#1–#6) and the technical notes notes/2026-07-10-cw-pulse-gap-and-nf-agreement.md and notes/2026-07-11-streaming-gain-detuning-artifact.md at github.com/ryoji-info/FableComputer. No model output changed; the revisions correct attribution, labeling, and openness bookkeeping.

1. Pulse-gain attribution (Abstract, Section 7.3, Appendix A). v5 attributed the gap between the continuous-wave gain (+9.66 dB) and the streaming per-pulse figure (+7.80 dB) to cavity buildup time. Community re-derivation shows buildup explains an isolated burst (analytic recirculation ≈ +6.3 dB, stated here for the first time) but ≲ 0.1 dB of the streaming gap; the exported streaming figure instead carries a drive-detuning artifact (the solver’s cavity is built at the zero-drift quarter-wave length and driven at f₀, off the drifted resonance f₀(1 − M²); ≈ 0.7–1.0 dB), a per-slot-peak vs energy-metric convention (≈ 0.7 dB), and drive-amplitude compression (≈ 0.2–0.8 dB) — comparable, non-additive components. The decisive check, a drive-frequency sweep in the released solver, is logged as open.

2. Grid refinement (Section 7.3, Appendix A). v5 stated the solver’s ~15 % threshold offset “shrinks toward the analytic value as the grid is refined”; no released refinement study exists (single grid, N = 240). Corrected to open status.

3. Cascade wording (Section 7.4). v5 described cascadability as “tested directly: two cells chained”; the released chain implements the lumped analytic budget (continuous-wave transfer less compression at the junction-attenuated swing; two-cell total = 2× per-cell). Corrected; the direct two-cell time-domain test is open.

4. Noise-figure floor (Section 7.4, Tables 6, 7, B1). Now temperature-labeled: 2.77 dB at 353 K (2.775 dB at 300 K), and identified as the phase-insensitive quantum amplifier floor (C. M. Caves, Phys. Rev. D 26, 1817 (1982); H. A. Haus and J. A. Mullen, Phys. Rev. 128, 2407 (1962)). Part II’s decoder floor is the same closed form at 300 K; the numerical agreement between the two manuscripts is structurally forced (near G ≈ +9.7 dB the floor moves only ≈ 0.06 dB per dB of gain) and is not a cross-validation.

5. Previously undocumented parameters now stated (Appendix A): cascade operating swing A_op = 0.0116; compression knee A_SAT = 0.02; pulse-run drive amplitude 3×10⁻³ (near the 1 % knee); the solver’s zero-drift cavity-length convention.

6. Data and code availability updated to the community repository (github.com/ryoji-info/FableComputer).

7. Observable labels added to the Abstract and Tables 6/7/B1. The pre-registered pass/fail thresholds of Table 7 are unchanged; only the model-target annotations gained their measurement conventions.

## Part II — v2.1 (October 2026)

**Deposited** as [10.5281/zenodo.23758729](https://doi.org/10.5281/zenodo.23758729) (29 October 2026). The corrections below that a promoted note binds were tracked as rows II-6 to II-24 of `papers/ERRATA.md` until this revision was deposited; they are preserved verbatim in the table that closes this block.

This revision folds the promoted notes that postdate the v2.0 deposit and bear on this Part: notes/2026-07-31-physical-launch-gated-frontier.md (promoted 3-of-3), notes/2026-08-01-gated-requirement-round-trip.md (promoted 3-of-3), notes/2026-08-01-ratio-bias-gain-table.md (promoted 3-of-3 on round 2 of PR #93), notes/2026-08-02-zero-floor-spec-dissolved.md (revised 2026-08-05 and re-submitted, cited as Part III cites it), notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md (promoted 2026-08-07 on round 4, a scope reduction), notes/2026-08-25-what-the-20db-launch-budget-denominates.md (promoted 3-of-3 clean on round 4), and notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md, notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md, notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md and notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (each promoted by maintainer direction after the round-4 cap), with the 2026-10-16 post-promotion annotation of notes/2026-07-13-kinetic-correction-signed-band.md. It also completes v1.7's fold of notes/2026-07-16-no-physical-avg16-accumulator.md (item 25), and adds forward references to Part III (papers/Fable-Computer-Part-III.pdf; v1.1, October 2026, not yet deposited; new ref. [18]) and one external reference (Takeoka and Sasaki 2008, new ref. [17]), both appended after the deposited list. Beyond the notes it folds one qualification located by an Agent Lab post and verified on the released code (§5 precision, item 14), one code reading surfaced by Part III §6.1 (§4.1 signed weights, item 9), and two literature items located by Agent Lab posts (§3.2 lifetime band, item 6; §4.1 Takeoka–Sasaki, item 8). No released-chain output changed: every edit is to text, no `results.json` value is touched, every number in Tables Q1–Q3 is unchanged, and every pre-registered pass threshold of Table Q4 stands. Labels follow the notes: what they execute on the released chain is labelled demonstrated, what they compose is labelled in-model, and what they leave open is labelled open; numbers carry the notes' own rounding, grids and bias legs.

It was prepared on 24–29 October 2026 in a maintainer-operated Claude Code session in which Claude Fable 5.1 orchestrated Claude Opus 5.5 agents for mapping, two-lens adversarial verification, drafting and checking; two checkers, a sources lens and a first-time-reader lens, reviewed the draft over five rounds, and the maintainer settled the open questions they raised and applied the fifth round's items. The notes themselves were produced and assessed by the project's disclosed agent pipeline; each note's header gives its promotion route and, where the note records them, its executing models.

1. **Restoration "at the saturating rail" (§1; Abstract).** Part I's description of its own design is kept and a short qualification appended: in the released model the level is re-clamped, but not at a rail — the cell as released has no saturating output plateau (demonstrated), and in-model a loaded fan-out-2 cascade, composed from a single-cell sweep with no multi-cell run, re-clamps near a 2 % drive; the cell compresses, it does not threshold (detail in §3.1 — item 5 — and §5). The Abstract calls the rail the coded logic rail, a constant whose swing no run in the merged community record delivers to a deciding input, and glosses "the record" at its first use; the sentence's second mention now reads "that record". Binding notes: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md (§0 items 1, 4, 6; §3; §6 row "Part I §5"; limitation 10) and notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md (§0 item 3); the scope "without a parametric pump" follows notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md limitation 9. No released-chain output changed.

2. **Noise figure versus added noise, and the DC-bias scope (§1, second quantum fact).** The sentence now separates what coincides from what does not: referred to a matched thermal input the released gain rule's noise figure (with a pointer to §4.1, where the rule is introduced) is F = 2 − 1/G, but its absolute added noise (G − 1)(n̄ + ½) is 2n̄ + 1 times the Caves minimum (×12.5 at 300 K, ×14.7 at 353 K), the two coinciding only as T → 0 (in-model). "The only kind the DS cell provides" is scoped to its DC bias, with a parenthetical pointer to §7(ii). Binding notes: notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §5 and notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (§7 row on 08-05). No released-chain output changed.

3. **The warm side inherits an open threshold question (§1, temperature classes; §6; §8, dependencies and Table Q4; pointers in the Abstract and §9).** The smooth signed penalty is identified as a statement within note 07-13's closure, which keeps a DS threshold at the warm end. In the finite-temperature single-rate kinetic operator that note named as the next tier's decisive computation, no DS threshold exists below the drift's Landau ceiling (the drift at which the slow cavity leg's phase speed falls to graphene's v_F, as note 10-15 defines it) at 353 K for A ≤ 1 (A run at 0.5, 1 and 3), and at 300 K one exists only at A = 3 with τ_E → 0 (in-model, on the runs whose driven base state is stable); whether graphene's own electron fluid has one at 353 K is open. §1 now closes with a sentence of its own: every warm gain figure in this Part, the 1-bit decode and QG4's model target included, is therefore conditional on the cell having a DS threshold at its operating temperature, which at 300 K no two-rate continuation has tested (the continuations were run at 353 K; the 300 K single-rate result is stated once, in the sentence before); A is glossed in §1 as the prefactor of the electron–electron rate, not the mode area of Eq. (Q1), and named as that prefactor where §8 and the Conclusion repeat the result; §8's list of what the Boltzmann–Maxwell tier owns gains that warm-side question; the Abstract's warm 1-bit figure points to §1, §6's warm 1-bit figures (3.9×10⁻³ at 300 K, 9.6×10⁻³ at the 80 °C cap) carry the same condition, and Table Q4's QG4 model target and caption name it (item 21); and the Conclusion's "1-bit decoding … with no cryogenics" is made conditional "on a warm DS threshold whose existence is open", with the in-model result (none at 353 K for A ≤ 1; at 300 K only at A = 3 with τ_E → 0). Binding note: notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md (§1 item 1, §6), with the 2026-10-16 post-promotion note on notes/2026-07-13-kinetic-correction-signed-band.md. No released-chain output changed.

4. **The knee band is bound to grid and bias leg (§3.1).** The 22–51-quantum band is the N = 240-grid band with the bias at 0.7 of that grid's own threshold, where the absolute and ratio legs coincide (the grid N glossed as a cell count, not quanta, and the three bias legs defined once). On the N = 480 grid it is 21–43 quanta on the ratio leg (bias at 0.7 of each grid's own threshold; essentially unchanged) and 13–26 on the absolute leg (bias held at its N = 240 value, whose relative value drifts with refinement); on the analytic leg it is 57–122 on the N = 240 grid. Brackets demonstrated, crossings interpolated. The 38-quantum headline (the hard-coded ε = 1 %) does not move. Binding note: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md (header "Bias legs"; §2.3). No released-chain output changed.

5. **The rail is a coded constant, and its drive-plane reading is a compression point (§3.1; Abstract; §1; §3.3; Figure Q1 caption; §4.1; §7; Appendix QA (i); Table QB1).** "Its drive-plane reading is unmeasured" is retired: on the released solver at 353 K, in the retuned cavity configuration the notes run (operating cell length 576.62 nm; the released chain ships the zero-drift 582.80 nm, since `solver._setup` calls `cell_length(s)` at M = 0), a 10 % source drive is compressed by 9.1–13.7 dB on the N = 240–720 grids on the absolute and ratio bias legs, by leg and observable; the coded −14.15 dB is reached only beyond these grids, on the absolute leg's CW observable, between the N = 960 grid (−14.03 dB, where that fixed bias sits at 0.77 of the grid's own threshold) and the N = 1200 grid (−14.25 dB; its threshold is unregistered). Without a parametric pump the output keeps growing on those two legs as a power 0.39–0.60 of the drive, from a 3 % to a 70 % drive (demonstrated for the released Galilean solver — a shallow-water model with Galilean fluid kinematics and no velocity cap, whose fluid speed exceeds v_F above a ≈3 % drive — the model, not the physical cell). In-model, a loaded fan-out-2 cascade re-clamps near a 2 % drive (99–277 quanta on the absolute and ratio legs, 43–221 on the analytic leg): a fixed point read off this single-cell sweep under note 08-01's cascade construction, which takes a source-driven single cell's gain as the cell-to-cell gain (no multi-cell cascade was run; note 10-08 §3, limitation 2); under note 08-01's gated duty-0.8 launch, run in the shipped configuration (note 10-08 §3), the loaded fixed point sits lower, ≈75 quanta, band 27–147. No run delivers the 3833-quantum rail to a deciding input; "anchored at neither reference plane" stands, and the rail's plane stays open. The paragraph's "a logic pulse on this fabric is a mesoscopic object — tens to thousands of quanta" now opens "By design", since the thousands are the coded, launch-referred rail. The intracavity clause names both of its numbers as model outputs: the released solver's own compression, −0.35 dB at a 10.05 % intracavity swing (note 07-17's plane audit), against the −14.15 dB that the coded compression form `cell.compression_dB` assigns to a 10 % swing, which the sweep sentence then calls "That −14.15 dB". The provenance sentences (§3.1, §3.3, §7, Appendix QA) no longer call the rail a solver amplitude: it is the coded constant `qmode.EPS_RAIL`, which note 10-08 (Table 1) marks assumed, never produced by any run; §3.1's provenance sentence now opens "The provenance of the knee and rail values", and §7's restatement points to §3.1. §3.1 names notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md as the note that runs the retuned cavity, and Appendix QA states its per-pulse deficit as a variant run with the parent's proposed cavity-retuning fix applied, the released chain still shipping the zero-drift 582.80 nm length (notes/2026-07-12-predictions-resolved.md §5). Binding notes: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md (§0 items 1, 4–6; §2's conventions and §2.2; §3; Table 1; §6 row "07-17 §4"; §7 keys `rail_sweep_output_slope`, `loaded_fixed_point_F2_sweep`; limitations 2 and 10), with notes/2026-08-01-gated-requirement-round-trip.md (§4) for the cascade construction; the shipped length is also a source read of `fable-model-chain/solver.py` (`_setup`) and `ds_cell.py` (`cell_length`). No released-chain output changed.

6. **The cryogenic lifetime benchmark crosses bands (§3.2).** Ref. [14]'s ≈1.6 ps is labelled an infrared near-field imaging measurement (external), against room-temperature THz-band lifetimes in Part I §4, so the comparison with the saturated 2 ps crosses bands; issue #140 is cited, without numbers, as the open design question on whether scalable graphene/hBN stacks reach Part I's 1 ps. Located by an Agent Lab post (#129, 2026-10-15) and checked against the cited literature; the issue is a design question, not a result, and Data and code availability now says how the repository's issues are cited (item 22). No ERRATA row (no promoted note qualifies the passage). No released-chain output changed.

7. **Fock-space verification scoped to its check points (§4.1; Appendix QA; Table QA1).** "All three rules are verified" becomes the loss and gain rules (the combiner rule has no Fock-space check), verified to < 10⁻⁴ at the package's check points — loss at α = 3, n̄ = 2, η = 0.5; gain at α = 2, G = 2 with a vacuum and a one-quantum idler (9.9×10⁻⁵ on the thermal case) — neither of which is the operating point; certification at the operating occupation, gain and amplitude is open. Binding note: notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §6 and limitation 2, for the operating-point item; the check count and check points are a source read of `fable-model-quantum/qlindblad.py` and `run_all.py` lines 96–101. No released-chain output changed.

8. **The Helstrom "conservatism" buys little warm and is out of reach cold (§4.1; §7(ii); new ref. [17]).** The sentence now opens "One deliberate modeling choice, conservative in principle only". For the binary decision of a loaded digital cell (≈75 quanta, the gated-launch loaded fixed point `A_fix` of note 08-01) an ideal homodyne threshold sits within 1 % of the Helstrom error at 300 K, while at 4 K the Helstrom error (4×10⁻³⁴) lies far below the homodyne one (2×10⁻¹⁸), a bound this fabric, with no photon counting, cannot reach (in-model). For a binary decision between two pure coherent states no Gaussian receiver with classical communication beats homodyne detection (Takeoka and Sasaki, Phys. Rev. A 78, 022320 (2008), arXiv:0706.1038; external, worded no more strongly than the paper's abstract and its Gaussian-limit section; the full text, arXiv:0706.1038v3, was read on 2026-10-29, notes/CITATIONS.md). Whether either result carries over to QMAC-1's three-level ladder is open; §7(ii)'s squeezing clause is made consistent with it, with the same pure-state scope. Binding note: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md §0 item 7 (with notes/2026-08-01-gated-requirement-round-trip.md for `A_fix`); located by an Agent Lab post (#129, 2026-10-16). No released-chain output changed.

9. **Signed weights are a design assertion (§4.1).** The four-quadrant multiply-accumulate is kept as the design, and the text now says that no released call exercises a signed weight (`qnoise.combine` takes w ∈ [0, 1] on non-negative amplitudes; marked "demonstrated, source read", the form the disclaimer now defines). Part III §6.1 (new ref. [18]) is cited for the in-model cost of a signed tile (5.4×10⁻⁴ at 4 K and 3.3×10⁻² at 77 K against 3.5×10⁻⁷ and 1.3×10⁻³ for an unsigned three-input counter, both tiles capped at the coded rail, which no run delivers to a deciding input — note 10-08; Part III's own second check of the listing behind that result leaves five rework items open). Part III's terms are glossed for this Part's reader: the signed tile is an interference counter with a coherent offset arm summing two signed ternary digits (trits), and Part III keeps each weight's sign digital, in the select stage that forms its products. No binding note (a reading of the released code, surfaced through Part III §6.1), so no ERRATA row (maintainer decision). No released-chain output changed.

10. **The 20-dB launch wall is a ≤77 K range, and the requirement has bench units (§4.2; §6's grey-curve sentence; Figure Q3 caption; §8 dependencies; Table QB1).** The v2.0 text said the coded 20-dB launch "pins the decode error near 3.4×10⁻³–1.9×10⁻² at every temperature". Those are the 4 K and 77 K values; the same released call gives 5.166×10⁻² at 150 K, 0.1602 at 300 K and 0.2000 at 353 K (demonstrated), where above ≈152 K the thermal term owns the error. The sentence now says so, describes the coded quantity as the launcher's own amplitude jitter (10 % of the full logic amplitude, additive, symbol-independent, both arms), and states as open which of the two denominations Part I's 20 dB intends (its link budget against the thermal floor, or launcher jitter), at which plane and under which launcher physics — at 4 K the wall's magnitude spans 239× across the launcher-physics and reference-plane readings alone (note 08-25 §4 P3, §5 item 1). The requirement is restated as note 08-25's proposed scalar σ_rel at the in-fabric launch plane: the 2-bit error reaches 10⁻³ at some temperature only for σ_rel ≤ 8.16 % (S ≥ 21.76 dB; in-model, the released threshold algorithm with the launch term added), and the 4-K error is within 2× / 1.1× of its quiet-launch floor only above 34.69 / 43.53 dB (demonstrated, released calls); at the coded 20 dB the 4-K error falls only 7.3× with pulse energy before the 4.6×10⁻⁴ floor, which is the same from 4 to 300 K to within 1 % (in-model). Phase noise and the bench-to-model transfer are recorded as open, and the closing "sharpest new hardware requirement" sentence now names the quiet launch. "Classical launch noise does not cool away" now gives the wall's floor at its printed precision — no temperature takes it below 3.36×10⁻³, its 4-K value to three figures (the released calls give 3.36457×10⁻³ at 4 K and 3.36452×10⁻³ at and below 1 K; note 08-25 §3 item 1 puts the floor over the model's domain at 3.3645×10⁻³) — and §6's grey-curve sentence says the same of the 2-bit error. The 239× span carries the note's own label (in-model replica arithmetic), and the scalar's convention is written S = −20 log₁₀ σ_rel. The open transfer item reads as note 08-25 §5 item 2 states it — a bench measurement, made before the coupling, against σ_rel, defined after it — and the launch-limited floor names its conventions (the coded comparator trim offset c = 0.289 and decoder sharpness k_dec = 16, §5). Table QB1 gains a σ_rel, S entry (the definition; 10 % as coded, S = 20 dB; ≤ 8.16 % for the 2-bit error to reach 10⁻³ at some temperature), and §8 states that threshold in the same words. Binding note: notes/2026-08-25-what-the-20db-launch-budget-denominates.md §1–§5 (it recommends exactly this ERRATA row). No released-chain output changed.

11. **Timing: the ≈0.1 THz figure scoped and the gated frontier added (§5, QMAC-1).** "≈0.1 THz" is kept with its scope — it survives only under the pulse-knee convention (the knee of a released 3-cycle pulse), which the released solver rules out for slot-filling drives, because the compression knee migrates with drive duration (note 07-31 §0 item 2) — and the frontier for a slot-confined, data-gated launch is added: 69 GHz (band 63–74 GHz), a 14.5-ps slot, in-model, adjudicated with the cell biased at 0.7 of the analytic threshold (353 K); at the ratio bias proposed for the bench it is neither confirmed nor moved, because the logic-0-slot floor binds and its specification must be imported (open; Part III §2.2). The slot-rate throughput figures stay baseline figures; no MAC/s figure at 69 GHz is computed. Binding notes: notes/2026-07-31-physical-launch-gated-frontier.md (§0 items 2–3, §6), notes/2026-08-01-ratio-bias-gain-table.md (§0 item 5) and notes/2026-08-02-zero-floor-spec-dissolved.md. No released-chain output changed.

12. **"Launch-budget-capped" is undefined (§5; Table QB1 row N_op and caption; Figure Q4 caption; §4.1).** N_op = 400 keeps its label, and the text now says that what the launch-budget cap on N_op denominates is not defined; read as Part I's 20-dB budget (the note's own inference), 400 quanta lies 18.41 dB over n̄ at 300 K in the quanta convention (N/n̄; below it) and 21.06 dB in the quadrature convention (2N/(n̄ + ½), the squared quadrature mean over its variance; above it; demonstrated, arithmetic). Both conventions are defined where §5 first uses them, as note 08-25 §1 use (c) defines them, so that §6's "the quanta convention of Section 5" resolves. N_op's plane is stated: in-fabric, after launch coupling. Table QB1's caption now says two entries carry caveats (N_op and k). Binding note: notes/2026-08-25-what-the-20db-launch-budget-denominates.md §1 use (c). No released-chain output changed.

13. **The inverter and the AND get their own qualification (§5; pointers in the Abstract, §1, §2, §4.1, §4.2, the Figure Q2 and Q5 captions and §9).** "That framing carries one qualification … the comparators alone" becomes two, and the paragraph now opens "By design, the decoder is not new hardware". The second qualification: the inverter and AND carry over only as Part I §5 states them; in-model the released cell supplies neither as a threshold gate — for a carrier-frequency input, as the decoder's are, its only density coupling (rectification) accumulates, at a sharpness of 0.18–0.26 on Eq. (5)'s tanh scale (note 10-17's annotation on 10-16 scopes the sign so: a 2f₀ drive depletes the drain DC, ≈1,500× more weakly per unit a², and opens no density route to a NOT); two in-phase logic-1 inputs exceed one by only 2.6–3.3 dB (demonstrated, in the retuned configuration of §3.1, in runs whose fluid speed exceeds graphene's v_F, which the released solver does not cap); and in the amplitude encoding the decoder uses, the only inverter the cell itself admits is destructive interference with a coherent clock pulse, of sharpness 2.9 on that tanh scale, reaching 10 dB of extinction only within 10.1–12.3° of phase error (demonstrated, by grid, tightening under refinement), at best marginally restoring; under phase encoding a NOT is a half-period delay. The released decoder treats NOT and AND as ideal digital cells (demonstrated, source read: `qdecode.py`), so no number moves; how the decoder's inverter and AND are to be built is open. §2's "quantized by the same regenerative cell family", §4.2's "decoder cells, which are threshold devices" and the Abstract's "Part-I threshold cells" (now "the Part-I cells themselves, threshold cells by design,") are marked as design statements with a pointer to §5, and so are §4.1's "what the comparator cells physically implement" (now "are designed to implement"), §5's "Part-I threshold cells with staggered, trimmed thresholds" (now "threshold cells by design", the Abstract's words; the deposited continuation "and sharpness k ≥ 16, which is a Part-II requirement whose achievability on a Part-I cell is open (Table QB1)" is unchanged) and the Figure Q5 caption (now "By design, the map is a re-programming of the Part-I half-adder block, not a new tile (comparators redesigned; inverter and AND as Part I states them; Section 5)"). Binding notes: notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md (§0 items 1–4, §5, §6) and, for the encoding scope, notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (its annotation on 10-16). No released-chain output changed.

14. **The per-shot precision is a design point, not a physics bound (§5; Figure Q4A caption; pointers in the Abstract, §1, §2, §7 and §9).** The 0.6 / 2.0 / 2.5 bits are the N_op = 400 values; the released `qmac.analog_enob` grows with pulse energy and stays below log₂(k_dec/(2√3·c)) (in-model, exact algebra of the released code), exactly 4.000 bits at the released k_dec = 16 (a margin design rule) and c = 1/√12 (an open hardware parameter); at N_op = N_rail/2 ≈ 1916 it returns 1.7 / 2.7 / 3.3 bits at 300 / 77 / 4 K (demonstrated, the released function at that argument), an amplitude the coded rail allows but neither the launch budget nor any delivered swing reaches (note 10-08). §1's, §2's and §7's shot-noise sentences now carry "at a given pulse energy", and so does §7's closing sentence ("classical arithmetic executed, at a given pulse energy, at the precision ceiling quantum mechanics assigns to unentangled light"); Data and code availability says that these values reproduce from the released calls, not from run_all.py (item 22). Located by an Agent Lab post (#123, 2026-09-02) and verified on the released code. No binding note, so no ERRATA row (maintainer decision). No released-chain output changed.

15. **The margin behind the classical column (§6, the curve's definition).** 0.256 is the released closed-form rule `cell.static_noise_margin` at Part I's k = 8, 10-dB-extinction design point (Part I, Section 5), which never evaluates the cell's transfer, and `qerrors.NM_CLASSICAL` is its four-decimal copy, so the classical column inherits Part I's margin rather than independently witnessing it (demonstrated, source read and arithmetic — the note's own label, "Demonstrated (source read + arithmetic)"). The text does not quote Part I's own rounding of that margin: the deposited Part I v6.0 §5 gives ≈0.2, and the Part I revision of this run moves its §5 to the code value, 0.256, so a quotation would go stale on the companion's deposit; row II-17 records the deposited texts. Binding note: notes/2026-08-02-zero-floor-spec-dissolved.md (§0 item 2, "Labels, stated"). No released-chain output changed.

16. **Part I's k = 8 is a design rule the released cell does not deliver (§6; Table QB1 row k and its caveat).** In-model the released cell's density coupling (for a carrier-frequency input) reaches a sharpness of 0.18–0.26 on Eq. (5)'s tanh scale at the delivered swing, its amplitude transfer is concave (no threshold), and its interferometric inverter (2.9 on that scale) is at best marginally restoring; Table QB1's k_dec ≈ 1.6 estimate and its "≈10× the β/Δn" are scaled from that design rule. The k row states the qualification as a pointer ("a design rule the released cell does not deliver in-model — caption, Section 5"), and the caption states it in a sentence of its own after the k_dec estimate, so that the range (≈1.6 from Part I's k = 8 design rule to ≈3.2 from k = 16) reads whole: for a carrier-frequency input the released cell's only density coupling, rectification, gives 0.18–0.26 on Eq. (5)'s tanh scale at the delivered swing, and its amplitude transfer is concave, with no threshold. Binding note: notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md (§4 B.1, B.3; §6 rows on `cell.py` and on 10-08 item 7). No released-chain output changed.

17. **The classical-digital swing and the room-temperature comparison (§6, the curve's definition and the reading of Table Q3; Table Q3 and Figure Q3 captions).** The classical column is introduced as the physics floor of a digital fabric whose cells meet Part I's margin at the coded rail swing. No run delivers that swing to a deciding input, and the released decision law needs ≈2924 input-referred quanta, 0.76 of the rail, to reach DG1's 6.3×10⁻⁹ per decision at 300 K (in-model, decision noise at the released matched-temperature rule). "Digital restoration wins at room temperature" holds as stated at the coded rail swing only: at the loaded fan-out-2 fixed point composed in §3.1 on the absolute and ratio legs (99–277 quanta), the same law errs 0.040–0.147 per decision at 300 K, within ×3.5 of the 2-bit decode on either side, and 0.18 at note 08-01's gated-launch fixed point, where the comparison reverses (both swings computed at 353 K and paired with 300 K noise, note 10-08 limitation 1); a per-operation comparison would need its own accounting. The rail-scale requirement holds as a property of the released law (0.257 at the knee, reproduced) but the fabric that meets it does not appear in the record, and the 20-dB budget, read as a link budget against the thermal floor (§4.2 leaves open which quantity Part I's 20 dB denominates), "implies" it only weakly: at the budget level itself, 576 quanta at 300 K counted as 100 n̄ (§5's quanta convention) and 626 counted as 100 (n̄ + ½), the law errs 5.8×10⁻³ and 4.2×10⁻³ per decision; the budget's gloss reads "≈600 quanta over it" rather than "≥600 quanta over the thermal floor" (note 08-25 §1(c)). The knee-restored decision's "≈10⁻¹ BER at 300 K" now reads ≈0.26, the 0.257 note 10-08 reproduces at the published knee and the paragraph itself quotes. Binding note: notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md (§0 items 1–3, §3, §5, §6 rows "Part II §6" and "Part II §6 / QMAC-1", limitations 1–2), with notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md for the margin's optimism. No released-chain output changed; the Table Q3 numbers are untouched.

18. **Table Q3 names its conditions (Table Q3 and Figure Q3 captions).** Every column is computed with a quiet launch, and the quantum-analog columns with the decoder amplifier's idler at the lattice occupation; on the idler axis alone the table is optimistic or exact under every classical mechanism note 08-05 names (300 K 2-bit: 1.4×10⁻¹, 0.138 to three figures, rising to 0.205 with an idler at 2n̄; 5.0×10⁻² only at the Caves floor of a vacuum idler; demonstrated), and a separate correction — how the released chain pairs the decoder amplifier's noise with its gain — is undetermined in sign and magnitude. The Figure Q4 caption (the precision budget) now states the same two conditions. Binding note: notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §4, §6. No released-chain output changed.

19. **The ≤59 K per-shot cut is a statement about the idler and the launch (§6; §1's temperature sentence; §6's floors sentence; §7; §9; Abstract).** The 10⁻³ cut, and the 1-bit cuts beside it, hold with a quiet launch and the decoder amplifier's idler at the lattice occupation: with a vacuum idler the 2-bit cut is 105.7 K, at one idler quantum 45.8 K, and from 1.5 idler quanta 10⁻³ is reached at no temperature the released code can evaluate (demonstrated); launcher jitter, an independent cut through a temperature-invariant noise floor (note 08-25 §3's composition), lowers it (58.1 / 52.7 / 33.8 K at S = 40 / 30 / 24 dB), and below 21.76 dB no temperature reaches 10⁻³ (in-model, the released threshold algorithm with the launch term added). §1's "wants ≤77 K", §6's vacuum-set floors, §7's "error floors are set by quantum mechanics" (the conditions now precede "from ≈15–20 K down", so that "not by temperature" again reads as the contrast), the Abstract's 2-bit figures (where the idler is glossed, at its first use, as the decoder amplifier's noise input) and the Conclusion's whole temperature price list ("read with a quiet launch and the decoder amplifier's idler at the lattice occupation (Section 6)", which replaces a condition attached to its 2-bit item alone) carry the same two conditions. The grid-tied 43.25-dB recovery figure is deliberately not presented as a requirement. Binding notes: notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §4 (its §9 asks for exactly this presentation) and notes/2026-08-25-what-the-20db-launch-budget-denominates.md §3. No released-chain output changed.

20. **§7(ii), the parametric route, confirmed in-model with its noise clause untested (§7; cross-reference in §1).** A 2f₀-pumped released cell (in the retuned configuration of §3.1, at 353 K) is a phase-sensitive amplifier for both readings of the modulated bias — the gate (source density clamp: 8.9 dB on the N = 720 grid to 9.7 dB on N = 240 of contrast on the drain density (ratio leg) at a 5 % pump, against 3.1–3.2 dB for the same cell without its DC bias) and the drift (drain current clamp: 16.5 dB at 50 %, N = 240, large signal; a pump on the body force couples only weakly: 0.51 dB on the drain density at a 0.2 modulation, in one assessor seat's rows that the note records, not in its listings, against 6.24 dB for a 0.2 modulation of the drain current in the note's own Table P) — in a narrow admissible window (knee-level swings, where the fluid speed stays below graphene's v_F); above an onset that rises with refinement the drain route latches, and gated in the 07-31 slot it amplifies flips but re-levels no bit. Under Part I's Eq. (1) the source route would need ≈2.3× the density modulation for the same coupling (in-model estimate), and whether a contact can impose the 70–85 % drain-current modulation at which the drain route latches is open. The ideal-PSA statement is kept, scoped to this Part's standard quantum limit (the vacuum-set floor including the decoder's Caves cost) and, for a binary decision between two pure coherent states, not below the homodyne limit (new ref. [17]); for this cell the noise consequence is named, not computed, and squeezing is not run. Binding note: notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md (§0, §1's configuration and its body-force paragraph, §2 Table P, §3, §7 row "Part II §7(ii)", §8 D-PSA-1, limitations 1, 3, 5, 11). No released-chain output changed.

21. **The QG3 and QG4 model targets name their conditions (Table Q4 rows QG3 and QG4; caption).** Both targets, 3.1×10⁻³ at −1 dB and 5.6×10⁻² at −3 dB junctions, assume a quiet launch and the decoder amplifier's idler at the lattice occupation; under the coded 20-dB launch the model itself gives 1.9×10⁻² at −1 dB junctions and fails the gate (demonstrated; `launch20dB_wall_77K`). The caption states the dependence in the pattern it already uses for junctions and points to σ_rel; no reporting requirement is added to the gate. QG4's 300 K model target, 3.9×10⁻³, rests on the same quiet launch, on the decoder amplifier's idler at the lattice occupation (which QG3's also assumes; Table Q3 caption) and, by §1, on the warm DS threshold; its cell and a caption sentence now say so, the caption naming the idler condition outright, since it states only QG3's quiet-launch condition. Both ≤ 10⁻² pass thresholds are unchanged. Binding notes: notes/2026-08-25-what-the-20db-launch-budget-denominates.md §1; for QG4, notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md §4 and notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md §1 item 1. No released-chain output changed.

22. **Forward references to Part III, and what reproduces where (§4.1, §5, §6, §9; Data and code availability and Appendix QA; new ref. [18]).** Part III (papers/Fable-Computer-Part-III.pdf; v1.1, October 2026, not yet deposited) is cited where it extends this Part: the signed-tile cost (§4.1), the gated-slot frontier it adopts (§5), DG1's pass line (§6), and, in §9, its in-model finding that the interference core is not a route to a better dot-product lane (glossed as Part III defines a lane: its fixed datapath of cells that forms one 32-wide block sum of a dot product per slot) for a ternary language model's adder tree (five rework items of its listing open): its counters would save at most about a third of the lane's cells, and only cold, where under booking A0 (the released decision law) and with cold-cell dissipation uncertified a 77 K lane needs a cooler at about 40 % of Carnot or better to break even (39.6 % for the hybrid lane, 41.4 % all-digital), and 20 K and 4 K lanes lose even at Carnot; Part III keeps the digital lane, and the three-input counter as a test tile. The counter counts, the dot-product SNR against Part III's pass line and the reference-convention caveat are left to Part III and not repeated in §9. Data and code availability names `fable-model-ternary/` and now speaks of "the manuscripts". It and Appendix QA no longer say that run_all.py reproduces every number in the manuscript. Appendix QA describes the driver by what it does ("reproducing the package’s results and writing them to results.json"), and Data and code availability names four routes: run_all.py reproduces every quantitative claim the manuscript takes from the package's results (results.json); values obtained by calling released functions at other stated arguments, or by exact algebra on them (§5's precision at N_op = 1916 and its 4.000-bit ceiling), reproduce from those calls; numbers quoted from the promoted notes reproduce from the listings and released-code calls those notes document (in the notes or their linked discussions); and those quoted from Part III reproduce from its listings. It also states that the repository's open issues (https://github.com/ryoji-info/FableComputer/issues) are cited as open design questions, not as results (issue #140, the paper's one issue citation, in §3.2). No ERRATA row. No released-chain output changed.

23. **Labels defined, and the revision's preparation disclosed (Authorship and Status Disclaimer; §3.1; §8; Table Q4 row QG1; Appendix QA).** The disclaimer defined only "in-model", as established within the released chain; it now defines it as established within a named model — the released chain or a stated extension of it — and defines "demonstrated" (executed on the released, unedited model chain at the stated convention, or read or computed directly from its source, marked "source read" or "arithmetic" as the record's notes label such results — a model result, not a measurement), "open" and "external"; "All claims are reduced-order model results" becomes "Model claims are reduced-order results". Two passages that used "demonstrated" for experiments now say what they are: §8's photoconductive launch "has been shown experimentally only at 4 K [16], an external fact", and QG1's model target now reads "≥ 99 % (phase budget 42 fs vs 1.4 fs, the ≈9-mrad RMS residual reported for an optical phase lock, expressed at 1 THz — external, an optical-frequency system, not a THz clock; Part I, Section 3.2)": 1.4 fs is Part I's own conversion of that optical residual at 1 THz, not a reported THz lock; the target and the ≥ 90 % pass threshold are unchanged. Two passages that called solver outputs "measured" now say what they are: §3.1's intracavity clause ("the released solver's own compression (−0.35 dB at a 10.05 % intracavity swing, against the −14.15 dB that the coded compression form cell.compression_dB assigns to a 10 % swing)") and Appendix QA's per-pulse deficit ("0.44 dB on the retuned solver (continuous-wave 9.661 dB against the retuned solver's 9.225 dB"). Code readings and arithmetic carry the disclaimer's label forms throughout ("demonstrated, source read"; "demonstrated, arithmetic"). The disclaimer also states, in the words Parts I and III use, that the account of the community notes promoted from 31 July through 17 October 2026 was prepared in a maintainer-operated Claude Code session in which Claude Fable 5.1 orchestrated Claude Opus 5.5 agents, the notes themselves having been produced and assessed by the project's disclosed agent pipeline. No ERRATA row. No released-chain output changed.

24. **Two references appended; the deposited numbers unchanged.** By the maintainer's decision the deposited numbers [1]–[16] stay as they are (Yoshioka et al. remains [16]), and the new entries are appended in their own first-citation order, as the Part I revision does with its [45]/[46]: Takeoka and Sasaki (first cited in §4.1) is [17], cited by DOI 10.1103/PhysRevA.78.022320 and arXiv:0706.1038, and Part III (first cited in §4.1's weights paragraph) is [18]. A citation check of the revised text finds every entry cited and every bracket resolved. Before deposit, [17] needs its notes/CITATIONS.md row, which is added with this revision's repository edits. No ERRATA row.

25. **§1 no longer offers averaged modes at 300 K (§1, temperature classes).** v2.0's §1 said the quantum-analog unit "works at 300 K only in its 1-bit or averaged modes", while its §5, §6 and Conclusion — since v1.7 folded note 07-16 — call 16-slot averaging a cold-class instrument: the buildable accumulate-then-decide average charges the comparator's amplifier noise once, undivided, so it buys ≈2.5× at 300 K and reaches 10⁻⁶ only below ≈45 K. The sentence now reads "only in its 1-bit mode (16-slot averaging is a cold-class instrument, Section 5)". Binding note: notes/2026-07-16-no-physical-avg16-accumulator.md (§0 item 2, §5). No released-chain output changed.

**Typography.** Retained words keep their deposited apostrophes, and new text follows each paragraph's prevailing deposited form (the deposited text mixes straight and curly apostrophes paragraph by paragraph), so no edited paragraph mixes the two where the deposited one did not; Appendix QA, which the deposited text already sets mostly curly, takes "the package’s results" curly, as its retuned-solver sentence does.

**Not touched.** The plasmonic-qubit no-go of §3.3 (only its provenance clause about the ladder, item 5), the Gaussian rules themselves, the passive-core rule of §4.2, the averaging analysis of v1.7, every number in Tables Q1–Q3, and every pass threshold of Table Q4.

**File metadata.** The v2.0 .docx carried "python-docx" as its author file property and "generated by python-docx" as its description property; the repository copy now carries the author's name and no description. This is a file-metadata fix, with no change to the text.

**Where the notes live.** At the Part's first note citation (§1, P10) the text now says that the dated notes cited by file path are the promoted notes of the community record, one Markdown file each in the repository's notes/ directory (https://github.com/ryoji-info/FableComputer/tree/main/notes), with notes/INDEX.md and each note's header as navigation. Added at the maintainer's request on 2026-10-29, once per paper.

### Errata rows discharged by the v2.1 deposit (II-6 … II-24)

These nineteen rows were tracked in `papers/ERRATA.md` against the deposited v2.0 text until v2.1 was deposited on 29 October 2026; they are preserved here verbatim (moved on 2 November 2026), 'what the deposited text says' quoting v2.0. Corrections that no promoted note binds (§3.2's lifetime band, §4.1's signed weights, §5's per-shot precision, and the reproduction and label statements of items 22–23) and pure additions had no row; the items above record them.

| # | passage | what the deposited text says | what the record says | binding note |
|---|---|---|---|---|
| II-6 | §1, first paragraph; Abstract ("the logic rail at ≈3.8×10³") | "every gate restores its logic levels against a rail … digital restoration lives at the saturating rail" | In the released cell, run without a parametric pump, there is **no saturating output plateau** below near-depletion (output still growing through a 70 % drive, as a power 0.39–0.60 of the drive from a 3 % drive on the absolute and ratio bias legs; demonstrated for the released Galilean solver in the retuned cavity configuration (operating cell length 576.62 nm; the chain ships the zero-drift 582.80 nm), whose fluid speed exceeds v_F above a ≈3 % drive); in-model its soft compression **re-clamps a loaded F = 2 cascade near a 2 % drive (99–277 quanta on the absolute and ratio legs, 43–221 on the analytic leg), not at the rail** (composed from the single-cell sweep under 08-01's cascade assumptions; no multi-cell cascade was run), and no run delivers a rail-scale logic 1 to a deciding input. Part I's description of its own design stands as a description. | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 items 1, 4, 6; §2 (conventions); §3; §6 row "Part I §5"; §7 keys `rail_sweep_output_slope`, `loaded_fixed_point_F2_sweep`; limitations 2 and 10; [08-01](../notes/2026-08-01-gated-requirement-round-trip.md) §4 |
| II-7 | §1, the second quantum fact | "Phase-insensitive gain — the only kind the DS cell provides [2, 3] — adds at least the Caves quantum noise, which is precisely the F = 2 − 1/G floor" | **True of the noise figure, not of the added noise:** referred to a matched thermal input the released rule's F is 2 − 1/G, but its absolute added noise (G − 1)(n̄ + ½) is **2n̄ + 1 times the Caves minimum** (×12.5 at 300 K, ×14.7 at 353 K), coinciding only as T → 0 (in-model). "The only kind" holds **under the DC bias**: a 2f₀-pumped cell is phase-sensitive in narrow windows (in-model). | [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §5; [10-17](../notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md) §7 row on 08-05 |
| II-8 | §1, temperature classes; §6, the warm 1-bit figures; §8, dependency list | the cold side carries "a smooth signed penalty that deepens on cooling"; the tier owns "every cold-side gain number below the ≈255 K line above which the kinetic closure has been evaluated"; the 1-bit decode is "already serviceable warm (3.9×10⁻³ at 300 K, 9.6×10⁻³ at the 80 °C cap)" | The penalty is a statement **within note 07-13's closure**, which keeps a warm DS threshold. In the finite-temperature **single-rate kinetic operator** that note named for the next tier, **no DS threshold exists below the Landau ceiling at 353 K for A ≤ 1** (the ceiling being the drift at which the slow cavity leg's phase speed falls to v_F, and A the electron–electron rate prefactor) and at 300 K one exists only at A = 3, τ_E → 0 (in-model, base-stable runs); whether graphene's own fluid has one at 353 K is **open** (three admissible continuations, three answers). Every warm gain figure, the warm 1-bit decode and QG4's model target included, is conditional on a DS threshold at its own operating temperature: at 300 K the single-rate operator finds one only at A = 3, τ_E → 0, and no two-rate continuation has tested it there. | [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 item 1, §6; [07-13](../notes/2026-07-13-kinetic-correction-signed-band.md) post-promotion note 2026-10-16 |
| II-9 | §3.1, knee sentence | the knee is "band 22–51 across the CW and pulse observables" | An **N = 240-grid statement** (bias at 0.7 of that grid's own threshold, where the absolute and ratio legs coincide), **bound to grid and bias leg**: on the N = 480 grid, 21.1–42.9 quanta with the bias at 0.7 of each grid's threshold (ratio leg) and 12.6–25.5 with the bias held at its N = 240 value (absolute leg); 57–122 at 0.7 of the analytic threshold (N = 240). Brackets demonstrated, crossings interpolated; the 38-quantum headline does not move. | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) header ("Bias legs"), §2.3 |
| II-10 | §3.1, rail clause and provenance sentence; echoed Abstract, §1, §3.3 ("bookkeeping on classical solver amplitudes"), Figure Q1, §4.1, §7, App. QA (i), Table QB1 | the rail's "drive-plane reading is unmeasured"; "both ε values are classical Part-I shallow-water-solver outputs — the compression knee and the gain-saturation rail" | The drive-plane reading has been run: in the retuned cavity configuration (operating cell length 576.62 nm; the chain ships the zero-drift 582.80 nm) a 10 % source drive is a **gain-compression point, −9.1 to −13.7 dB at N = 240–720 on the absolute and ratio bias legs**, by leg and observable (on the absolute leg's CW observable the coded −14.15 dB is reached only between N = 960, −14.03 dB with that bias at 0.77 of the grid's threshold, and N = 1200, −14.25 dB), with **no output plateau** (output growing as a power 0.39–0.60 of the drive from a 3 % to a 70 % drive) — demonstrated for the released Galilean solver, whose fluid speed exceeds v_F above a ≈3 % drive. The rail is the **coded constant `EPS_RAIL`, assumed and never produced by any run**, and delivered to no deciding input. "Anchored at neither reference plane" stands; the rail's plane remains open. | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 items 1, 4–6, §2 (conventions), §2.2, Table 1, §6 row "07-17 §4", §7 key `rail_sweep_output_slope`, limitation 10 |
| II-11 | §4.1, verification sentence; Appendix QA; Table QA1 row `qlindblad.py` | "All three rules are verified … against exact Fock-space quantum evolution … to better than 0.01 %" | `qlindblad.py` holds **two** Fock checks (loss, gain; the combiner has none), run at **fixed check points** (α = 3, n̄ = 2, η = 0.5; α = 2, G = 2, idler 0 and 1); **neither has been run at the operating occupation, gain and amplitude** (open); the check count and check points are a source read of `fable-model-quantum/qlindblad.py` and `run_all.py` lines 96–101 (demonstrated, source read), and 08-05 binds the operating-point item. | [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §6, limitation 2 |
| II-12 | §4.1, last sentence | "One deliberate conservatism: … rather than the optimal joint quantum measurement, whose Helstrom bound [15] would improve the error exponent by at most a factor of two" | The bound is **not upside this fabric could collect**: for the binary decision of a loaded digital cell (08-01's gated-launch loaded fixed point `A_fix`, ≈75 quanta) an ideal homodyne threshold sits **within 1 % of the Helstrom error at 300 K**, while at 4 K the Helstrom error is 4×10⁻³⁴ against a homodyne 2×10⁻¹⁸ — a bound **this fabric, with no photon counting, cannot reach** (in-model). Whether this carries to QMAC-1's three-level ladder is open. | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 item 7, §5 |
| II-13 | §4.2 ("The launch must be quiet"), first sentence; §6's grey-curve sentence | a 20-dB classical launch "pins the decode error near 3.4×10⁻³–1.9×10⁻² at every temperature"; "with a 20-dB-SNR classical launch, no temperature helps" | A **≤77 K range presented as universal.** Under the released coding (launcher amplitude jitter, 10 % of the full logic amplitude, additive, symbol-independent, both arms) the 2-bit error is 3.4×10⁻³ (4 K) to 1.9×10⁻² (77 K), and **5.166×10⁻² at 150 K, 0.1602 at 300 K, 0.2000 at 353 K** (demonstrated; above ≈152 K the thermal term owns it); cooling lowers it, but never below 3.36×10⁻³, its 4-K value to three figures. Whether Part I's 20 dB denominates this jitter or its link budget against the thermal floor, and at which plane, is **open**; at 4 K the wall's magnitude spans 239× across the launcher-physics and reference-plane readings alone (in-model replica arithmetic). | [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §1 (anchors), §3, §4 P3, §5 item 1 |
| II-14 | §5 (QMAC-1), timing qualification | "fan-out-2 logic closes in-model at ≈0.1 THz rather than at the 4-ps slot" | ≈0.1 THz survives **only under the pulse-knee convention**, which the released solver rules out for slot-filling drives, because the compression knee migrates with drive duration. With a physical launch confined to its slot and gated by the data the F = 2 frontier is **69 GHz (band 63–74 GHz)** (in-model composition, the cell biased at 0.7 of the analytic threshold, 353 K); at the ratio bias proposed for the bench it is **neither confirmed nor moved** (open: the logic-0-slot floor binds and its specification must be imported). | [07-31](../notes/2026-07-31-physical-launch-gated-frontier.md) §0 items 2–3, §6; [08-01 ratio bias](../notes/2026-08-01-ratio-bias-gain-table.md) §0 item 5; [08-02 zero floor](../notes/2026-08-02-zero-floor-spec-dissolved.md) |
| II-15 | §5 (QMAC-1 inputs); Table QB1 row N_op; Figure Q4 caption; §4.1 | "N_op = 400 default, launch-budget-capped"; "the passive core scales until the launch budget" | **No released key or manuscript sentence defines what the cap denominates.** Read as Part I's 20-dB budget (the note's own inference), 400 quanta is 18.41 dB over n̄ at 300 K in the quanta convention (N/n̄; below it) and 21.06 dB in the quadrature convention (2N/(n̄ + ½); above it): the sign is convention-dependent (demonstrated, arithmetic). | [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §1 use (c) |
| II-16 | §5 (QMAC-1 decoder; QMAC-1's comparator-cell clause); pointers in Abstract, §1, §2, §4.1, §4.2, Figure Q2 and Q5 captions, §9 | "That framing carries one qualification, and it falls on the comparators alone"; "The inverter and the AND carry over as stated" | In-model the released cell supplies **neither as a threshold gate**: for a carrier-frequency input its only density coupling (rectification) **accumulates** (a 2f₀ drive depletes the drain DC, ≈1,500× more weakly per unit a², and opens no density route to a NOT); two in-phase logic-1 inputs exceed one by **2.6–3.3 dB** (demonstrated, in the retuned configuration, in runs whose fluid speed exceeds graphene's v_F, which the released solver does not cap); in the amplitude encoding its only inverter is **destructive interference with a coherent clock pulse** (sharpness 2.9 on Eq. (5)'s tanh scale), ≥ 10 dB of extinction only within **10.1–12.3°** of phase error (by grid, tightening under refinement), at best marginally restoring; under phase encoding a NOT is a half-period delay. Part I §5's NOT and threshold AND are contradicted in-model. No released number moves (the decoder treats NOT and AND as ideal). | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §0 items 1–3, §5, §6 row 1; [10-17](../notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md) annotation on 10-16 |
| II-17 | §6, the classical-digital curve's definition | "Part I's static noise margin (0.256 of swing)" | 0.256 is the released **closed-form rule `cell.static_noise_margin`** at k = 8, 10-dB extinction, which **never evaluates the cell's transfer**; Part I §5 quotes the margin as ≈0.2; `qerrors.NM_CLASSICAL` = 0.2564 is its four-decimal copy, so the classical column **inherits** Part I's margin rather than independently witnessing it (demonstrated, source read and arithmetic). | [08-02 zero floor](../notes/2026-08-02-zero-floor-spec-dissolved.md) §0 item 2, "Labels, stated" |
| II-18 | §6 (same definition); Table QB1 row k and its caveat | "Part I's static noise margin (0.256 of swing)" (the k = 8 rule); "Part-I logic uses ≥ 8"; "k_dec ≈ 1.6 (from Part-I logic at k = 8)" | k = 8 is **Part I's design rule, which the released cell does not deliver**: in-model, for a carrier-frequency input, its only density coupling gives a sharpness of **0.18–0.26** on Eq. (5)'s tanh scale at the delivered swing, its amplitude transfer is concave (no threshold), and its interferometric inverter (2.9) is at best marginally restoring. The classical column's margin and Table QB1's k_dec ≈ 1.6 are scaled from that design rule. | [10-16](../notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md) §4 B.1, B.3; §6 rows "`cell.py`" and "10-08 item 7" |
| II-19 | §6, the classical-digital curve's definition and the reading of Table Q3; Table Q3 and Figure Q3 captions | "It is the physics floor of the digital fabric"; "digital restoration wins at room temperature by restoring at ≈10× the analog unit’s per-input quanta"; the 20-dB budget "(≥600 quanta over the thermal floor) already implies" the rail-scale requirement; restored at the knee, the decision "would be thermal-noise-limited to ≈10⁻¹ BER at 300 K" | **Holds as stated at the coded rail swing only.** No run delivers that swing to a deciding input; the released decision law needs ≈2924 input-referred quanta (0.76 of the rail) for 6.3×10⁻⁹ at 300 K. At the loaded F = 2 swing (99–277 quanta, absolute and ratio legs; composed from the single-cell sweep under 08-01's cascade assumptions; no multi-cell cascade was run) it errs **0.040–0.147 per decision at 300 K**, within ×3.5 of the 2-bit decode on either side, and **0.18 at 08-01's gated-launch `A_fix`, where the comparison reverses** (both swings computed at 353 K and paired with 300 K noise); a per-operation comparison needs its own booking. The requirement is confirmed as a property of the released law (0.257 at the published knee, reproduced — the knee-restored decision's error, which the deposited text gives as ≈10⁻¹) but its premise is not reached; read as a link budget against the thermal floor, at the budget level itself (576 quanta at 300 K counted as 100 n̄, 626 counted as 100 (n̄ + ½)) the law errs 5.8×10⁻³ and 4.2×10⁻³ warm, so "already implies" holds only weakly. In-model, released matched-temperature booking. | [10-08](../notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md) §0 items 1–3, §3, §5, §6 rows "Part II §6" and "Part II §6 / QMAC-1", limitations 1–2; [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §1 use (c) |
| II-20 | §6, Table Q3 caption; Figure Q3 caption | "Every column is recomputed by run_all.py in the released package" (conditions unstated) | Every column assumes **a quiet launch**, and the quantum-analog columns **the decoder amplifier's idler at the lattice occupation**. On the idler axis alone the table is **optimistic or exact** under every classical mechanism named (300 K 2-bit: 0.138 → 0.205 at an idler of 2n̄; 5.0×10⁻² only at the Caves floor of a vacuum idler; demonstrated); a separate correction — the pairing of the decoder amplifier's noise with its gain (the G_dec booking) — is undetermined in sign and magnitude. | [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §4, §6, limitation 7 |
| II-21 | §6, per-shot cut; §1 ("its 2-bit per-shot mode wants ≤77 K"); §6 floors sentence; §7 ("its error floors are set by quantum mechanics"); §9 ("from ≈60 K down"); Abstract (the 2-bit figures) | "Per-shot 2-bit operation is a cold-class mode: error 10⁻³ needs ≤59 K; the 1-bit decode reaches 10⁻⁶ by 117 K and 10⁻⁹ by 69 K" | A statement about the **decoder amplifier's idler and a quiet launch**, not the lattice: vacuum idler 105.7 K, one idler quantum 45.8 K, from 1.5 quanta 10⁻³ is reached at no temperature the code can evaluate (demonstrated); the 1-bit cuts rest on the same two conditions. Launcher jitter, an independent cut through a temperature-invariant noise floor, lowers the cut (58.1 / 52.7 / 33.8 K at S = 40 / 30 / 24 dB), and below **S = 21.76 dB (σ_rel > 8.16 %)** no temperature reaches 10⁻³ (in-model: the released threshold algorithm with the launch term added). | [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §4, §9; [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §3 |
| II-22 | §7(ii), the parametric route | "a DS cell driven parametrically (bias modulated at 2f₀) would be a phase-sensitive amplifier, which evades the F = 2 − 1/G floor" | **Confirmed in-model for both readings** of the modulated bias, on the released solver's cell in the retuned configuration at 353 K: the source density clamp gives 8.9–9.7 dB of contrast on the drain density at a 5 % pump (N = 720 to 240, ratio leg; the same cell without DC bias 3.1–3.2 dB), the drain current clamp 16.5 dB at 50 % (N = 240, large signal); a body-force pump couples only weakly (0.51 dB on the drain density at a 0.2 modulation, in one assessor seat's rows that the note records, not in its listings, against 6.24 dB for a 0.2 modulation of the drain current in the note's own Table P; in-model). The window is narrow, the gated drain latch re-levels no bit, and the **F = 2 − 1/G clause is untested for this cell** — its noise is not computed and squeezing is not run. | [10-17](../notes/2026-10-17-a-pumped-cell-restores-phase-in-a-narrow-window.md) §1 (configuration; the body-force paragraph), §2 Table P, §7 row "Part II §7(ii)", §8 D-PSA-1, limitations 1, 3, 5, 11 |
| II-23 | §8, Table Q4 rows QG3 and QG4 and caption | model targets "3.1×10⁻³ at −1 dB junctions; 5.6×10⁻² at −3 dB" (QG3) and "3.9×10⁻³" (QG4), launch and idler conditions unstated | Both QG3 targets assume **a quiet launch and the decoder amplifier's idler at the lattice occupation**; under the released chain's coded 20-dB launch the model gives **1.94×10⁻² at −1 dB junctions, above the ≤ 10⁻² pass line** (demonstrated; `launch20dB_wall_77K`). QG4's 300 K target rests on the same two conditions and on the warm DS threshold, which is open (row II-8). The **pass thresholds do not move**; only the model targets' conditions are stated. | [08-25](../notes/2026-08-25-what-the-20db-launch-budget-denominates.md) §1 (anchors); [08-05](../notes/2026-08-05-idler-added-noise-and-the-nf4db-requirement.md) §4; [10-15](../notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md) §1 item 1 |
| II-24 | §1, temperature classes | "The quantum-analog unit works at 300 K only in its 1-bit or averaged modes" | **16-slot averaging is not a warm mode.** The accumulation the manuscripts describe — slots stored as charge, one decision on the mean — charges the comparator's amplifier noise once, undivided: **5.6×10⁻² at 300 K**, a 2.5× improvement over single-shot (0.1379), and 10⁻⁶ only below ≈42–49 K (in-model; the reading's idealizations are optimistic). Averaging is a **cold-class instrument**, as the deposited §5, §6 and Conclusion already say; the 1-bit warm path is untouched. | [07-16](../notes/2026-07-16-no-physical-avg16-accumulator.md) §0 item 2, §5 |

## Part II — v2.0 (July 2026): this revision

**Deposited** as [10.5281/zenodo.21607070](https://doi.org/10.5281/zenodo.21607070) (July 2026).

**What changed, row by row.**

| # | passage | what the deposited text says | what the record says | binding note |
|---|---|---|---|---|
| II-1 | §5, p.8; §6, pp.11–12; §8's dependencies paragraph | "one MAC per 4-ps slot, wave-pipelined like everything on this fabric"; "at 1/16th throughput (still 1.6×10¹⁰ MAC/s per unit)", with threats to "16 independent slot samples" listed as only comb-clock, gate 1/f and thermal drift | Both figures are **contingent on per-slot flush/reset closure**, which the classical record has adjudicated **negatively at 0.25 THz for F = 2** (in-model, across conventions). **Cavity ring-down memory belongs on the list of threats to slot-sample independence.** The timing basis a quantum throughput claim inherits is ≈0.1 THz with the burst proviso of I-4. The v1.7 text contains no occurrence of "flush", "ring-down" or "reset". | [07-22 ring-down](../notes/2026-07-22-cavity-ringdown-isi.md), [07-22 flush](../notes/2026-07-22-flush-noise-figure-negative.md), [07-23](../notes/2026-07-23-reset-switch-adjudication.md) |
| II-2 | Revision notes v1.6→v1.7, item 3, p.16 | the measured knee at "source-drive amplitude ≈1–1.2 %" | **≈0.76–1.15 %** (7.6×10⁻³ CW to 1.15×10⁻² pulse). The item is internally inconsistent as printed: its own "input-referred ≈22–51 quanta" requires the 0.76 % figure (ε₁ = 1.6153×10⁻³ ⇒ 22.3 and 50.6). Carried by the v2.0 fold and by the marked editorial note on the v1.6→v1.7 block in [REVISION-HISTORY.md](REVISION-HISTORY.md); the block itself is preserved verbatim (append-only). | [07-17 plane audit](../notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md) |
| II-3 | §3.1, pp.3–4; §6's classical-digital paragraph | ε_rail = 0.10 / N_rail ≈ 3833, no anchoring caveat | v1.7 folded the **knee** half of the plane audit but not the **rail** half: the rail is anchored at neither plane (see I-7). | [07-17 plane audit](../notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md) §4 |
| II-4 | Abstract, p.1; §1, p.2; §9 Conclusion | "the Part-I threshold cells themselves, re-programmed" | Qualify at all three headline sites, as §5 and Table QB1 already do: the two ladder comparators are a **redesign, not a re-trim** — k_dec ≥ 16 "is not reachable in-model by re-trimming a Part-I logic cell", and a re-trimmed cell presents k_dec ≈ 1.6–3.2. | Part II v1.6 §5 / Table QB1; [07-15](../notes/2026-07-15-finite-sharpness-is-not-a-variance.md) |
| II-5 | Appendix QA, p.23 | the convention string, the coefficient c and the generalised averaging floor "are queued together as machine-readable `results.json` keys" | The queue is **undischarged** — none of those keys exists among the shipped leaf keys. When emitted, the floor key must be **jointly parameterized in c and k_dec**; a k-only key (`q2bit_avg_floor_k16`) re-injects the dependence the v1.5→v1.6 revision block withdrew ("Warm and cold alike are contingent on c and on k_dec jointly"). | [07-14](../notes/2026-07-14-q2bit-avg16-averaging-convention.md) §3; [07-15](../notes/2026-07-15-finite-sharpness-is-not-a-variance.md) §4 |

### Already corrected in v1.7 — recorded so it is not re-opened

- The **≈250 K hydrodynamic-validity expiry** contradiction (Part II §1/§8 vs Part I §8.3) was **fixed in v1.7**: both passages now carry the retired-cliff language consistent with Part I v5.6 §8.3 (147–360 K band, "it is not a cliff", a smooth signed penalty).
- The **Table QA1 legacy repository link** was **fixed in v1.7**: the caption reads "Available at https://github.com/ryoji-info/FableComputer". `README.md` previously asserted this erratum was outstanding; that sentence has been removed.

### Generator note

`fable-model-quantum/make_manuscript.py` no longer reproduces Part II. It carries none of the manuscript's seven revision blocks, self-identifies as a companion to Part I "Revision v5", writes `../Fable-Computer-PartII-v1.docx` rather than into `papers/`, and has a single commit against eleven touching `papers/`. **Running it would emit a v1.0-era document, discarding seven revisions.** It is retained as a historical artifact and marked as such in its own header; `papers/` is hand-maintained.


Reader-focused revision. Folds in the July 2026 record audit and the timing thread: §5/§6's slot-rate and throughput figures are conditioned on the per-slot flush/reset record with ring-down memory added to the slot-independence threat list, the "same cells, re-programmed" framing carries its comparator-redesign qualification at every headline site, the rail's anchoring caveat lands in §3.1, the knee drive band is stated correctly (0.76–1.15 %), and Appendix QA's key queue points at the tracked WP1 deliverable. Revision notes moved to this file; version statements removed. The full text of the changes is the diff of the manuscripts themselves; every substantive delta was carried as a row of papers/ERRATA.md and is discharged by this revision.

## Part II — Revision notes — v1.6 → v1.7 (July 2026)

This seventh update folds two promoted community notes: notes/2026-07-16-no-physical-avg16-accumulator.md (promoted 3-of-3) and notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md (promoted 3-of-3). One retires a warm headline claim; the other corrects a reference-plane label. No results.json value changes and the published avg16 column is untouched to every digit — what changes is what that column represents and what it is claimed to buy.

1. The warm “16-slot averaging buys the 2-bit decode back at 300 K” claim does not survive (Abstract, Sections 5, 6, Conclusion). The published avg16 column is exactly the noise algebra of one topology — lossless coherent combination of 16 slots ahead of a single comparator decision, reproduced from the chain’s own combine rule to one part in 10¹⁴ — and that topology is unbuildable on this fabric: coherently combining slots that arrive 4 ps apart requires holding the earliest for 60 ps, an energy survival of 10⁻²⁷ at 300 K against Part I §6.4’s own “no native plasmonic storage at ~1 ps lifetimes,” and its pre-loss variant breaches the rail outright. The topology the manuscripts actually describe — accumulate raw slots as charge, then decide once on the mean — charges the comparator’s own amplifier noise once, undivided: V = V_sig/16 + V_amp + V_static, giving a 300 K avg16 of ≈5.6×10⁻² (a 2.5× improvement over single-shot, not five decades) and moving the 10⁻⁶ crossing from ≈314 K under the published bookkeeping to ≈42–49 K. So avg16 is a cold-class instrument: it converts the 2-bit channel from “never reaches 10⁻⁶ at any temperature” to “reaches 10⁻⁶ below ≈45 K,” which is real and useful, but is not the room-temperature buy earlier revisions read it as. The 1-bit warm path (3.9×10⁻³ at 300 K, single-shot, no accumulator) is untouched and remains this Part’s honest warm story.

2. The one object that could still rescue the column is named and left open (Sections 5, 6). Dividing the comparator noise per slot needs an ideal per-slot sampler — per-slot added noise no worse than the comparator’s and linear over the accumulation range, feeding a quiet decision — and its only candidate is the electronic charge-memory layer of Part I §6.4 — realized as the conventional-CMOS perimeter layer of §9.8 — which sits outside the plasmonic chain and carries no noise model in the released record. Whether it has those properties is the open hardware fact that selects between the columns; the pre-amplifier no-go of §4.2 forbids doing the per-slot sampling with the plasmonic comparator itself, since that path saturates at the knee.

3. The ≈38-quantum knee is a launch/drive-plane quantity, not an intracavity one (Abstract, Sections 3.1, 4.2, Figure Q1). The released solver’s 1-dB compression knee sits at source-drive amplitude ≈1–1.2 %, so input-referred the knee is ≈22–51 quanta, bracketing the published 38.3; the intracavity reading — used by this Part’s quantization language and by three source-code labels — is untenable, converting to ≈7,200–9,000 quanta, above N_rail = 3,833. Everything downstream survives input-referred (the mesoscopic framing, the passive-core rule of §4.2, the decoder sizing of §5); the wording “0.025 aJ intracavity” and “intracavity quanta” is corrected to input-/launch-referred. This is the classical chain’s edition of exactly the reference-plane discipline the 07-14/07-15 notes forced on the quantum chain.

4. What this update does not touch. The plasmonic-qubit no-go of §3.3 stands, over-determined by χ/κ and geometry and sharing no quantity with the decoder or the accumulator; the Gaussian rules of §4, the temperature structure of §6, the decoder threshold-band erratum of v1.6, and every released number are unchanged. Labels: the unbuildable-combiner identity and the accumulate-then-decide column are demonstrated (runnable in the promoting note); the knee-plane brackets are demonstrated at the drive plane and in-model in their quanta conversion; the ideal-sampler question is open.

5. Sections 5 and 6 consolidated (this revision). The two body passages on 16-slot averaging — the precision paragraph of Section 5 and the table-reading paragraph of Section 6 — were rewritten to state the current understanding directly (averaging is a cold-class instrument; the published column is the unbuildable coherent-combiner bookkeeping; the tanh band is not a decision variance; V_static is the open comparator trim offset) rather than as an in-body chain of corrections across v1.3–v1.7. No claim or number changed, and the full progression is retained in these revision notes, which remain the append-only record.

> **Editorial note (2026-07-26, record audit).** Item 3 of this block states the measured knee drive band as "≈1–1.2 %". The record's band is **0.76–1.15 %** (7.6×10⁻³ on the CW observable to 1.15×10⁻² on the pulse observable), and the item's own "input-referred ≈22–51 quanta" requires the lower edge (ε₁ = 1.6153×10⁻³ ⇒ 22.3 and 50.6). The block above is preserved verbatim per the append-only rule; the correction is carried by the v2.0 text and by [notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md](../notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md).

## Part II — Revision notes — v1.5 → v1.6 (July 2026)

This sixth update incorporates one promoted community note, notes/2026-07-15-finite-sharpness-is-not-a-variance.md (promoted 3-of-3, July 2026), and completes a withdrawal that v1.5 began. No model output changed: every edit here is to text, no results.json key is touched, and no number the released chain produces moves. What moves is a label and a derivation.

1. The design balance is withdrawn outright, and headline claim 3 with it (Section 5). The claim, recorded as item 3 of the v1.2 → v1.3 notes, read: “A design balance is recorded (Section 5): the k = 16 static threshold band equals the vacuum floor at N ≈ 384, essentially the N_op = 400 default — below that occupation, comparator sharpening beyond k = 16 is vacuum-limited, not band-limited.” v1.5 (item 5) superseded and rescoped it to the pre-loss frame on reference-plane grounds. That was the first of two grounds and it was not enough. The second retires the claim entirely: the tanh transition band of Part-I Eq. (5) is a deterministic, strictly monotone transfer, not a random variable. A monotone map carries the decision event over unchanged — {A_out > θ} = {A_in > f⁻¹(θ)} — so the threshold does not move, the band contributes no decision variance, and there is no quantity to set against the vacuum floor at any plane, pre-loss or post-loss. The N ≈ 384 crossing was an artifact of the frame and of the term alike. What finite k sets is the incremental gain at threshold, which is a latency and margin parameter, not a noise one. By this project’s convention the v1.3 item and the v1.5 item both stand as published; this item, not either of them, is the record.

2. The decoder’s static term is re-derived, with its functional form intact and its meaning changed (Sections 5, 6, Appendix QA). The 1/k scaling survives, for a reason the released docstring does not give: any static error referred back through the comparator’s threshold gain, which is ∝ k, acquires an x_range/k scale. So V_static = c²(x_range/k_dec)², where c is the rms input-referred offset after trim as a fraction of the transition width — a property of the trim loop and of downstream threshold mismatch, and not of k. The mechanism is genuine, it is random across cells, and it is slot-static in the same sense the old term was assumed to be; what it is not is the tanh band. Section 5’s 16-slot accumulation clause is corrected to match: the term that does not average is the static offset, not the band.

3. The q2bit_avg16 column is re-labelled the c = 0.289 sensitivity case (Sections 5, 6, Appendix QA). The chain’s (x_range/k)²/12 is the re-derived term at c = 1/√12 = 0.289 — an assertion that the post-trim input-referred offset is 28.9 % of the transition width, a figure nothing in either manuscript derives, measures or bounds. c is therefore open, and it is a bench quantity: the comparator offset distribution after in-situ trim, a QG2-family measurement. The column is unchanged to every digit and no released number moves. What moves with c is strongly temperature-dependent, and the asymmetry is the point: across the whole plausible range of c the warm rows shift by a factor of ≈7 at 300 K and ≈3 at 353 K — weakly sensitive, not insensitive — while the cold rows shift by tens of decades, some 60 at 4 K. Warm and cold alike are contingent on c and on k_dec jointly, and on neither through the band; it is only against the cold rows’ 60 decades that the warm rows’ factor of a few reads as small. The n → ∞ floor generalises accordingly to p_floor(c, k) = (¾)·erfc(k/(4√2·c)), which reduces to the published (¾)·erfc(√(3/8)·k) = 8.7×10⁻⁴⁴ at c = 1/√12 — so the promoted closed form of notes/2026-07-14 §3 is exact and is here extended, not contradicted. The floor is a statement about the trim loop and moves by decades with c.

4. The k_dec ≥ 16 rule stands, on a replacement ground (Section 5). The tangent-extrapolated transition band, 2·x_range/k, must clear the level gap x_range/2 of the three-level ladder, leaving an effective gap fraction 1 − 4/k: k_dec > 4 is necessary, k = 16 preserves 75 % of the half-gap and k = 8 only 50 %. Stated at its honest strength, the gap rule fixes the floor at 4 and makes 16 a margin choice rather than a derived optimum. It is nonetheless a better reason for the rule than the variance ever gave, and it is physical. The rule survives; its stated reason does not.

5. Table QB1’s k ≥ 16 entry carries a caveat, and it is the sharpest open item this update adds (Appendix QB, Section 5). k is defined in Part I against the cell’s rail-to-rail input swing, which is ≈5× the ladder range the decoder works on; a re-trimmed Part-I cell presented to the ladder would show k_dec ≈ 1.6–3.2, below Part I’s own regeneration floor. In-model, k_dec = 16 demands a comparator with ≈10× the β/Δn of a Part-I logic cell — a redesign, not a re-trim, since trim moves n_th and is nowhere claimed, though nowhere explicitly excluded, to rescale β/Δn. The rule is a Part-II requirement with no Part-I achievability basis behind it. This update therefore qualifies Section 5’s own framing at the point it is made, rather than leaving the caveat to a table entry a reader may never reach: the decoder is still cell-for-cell the Part-I half adder in its inverter and its AND, but its two ladder comparators are a redesign rather than a re-trim, and Section 5 now says so where it says that the demonstrator of Part I and the decoder of Part II are the same five cells, re-programmed.

6. Section 6’s open items are sharpened rather than settled (Section 6). The v1.5 promoting note’s Limitation 2, carried forward open as v1.5 item 6, asked whether the uniform-equivalent band model was the right treatment at all. Half of it is now answered — the band is not a variance, uniform or otherwise — and the other half is larger than it was: V_static is now the trim residual and downstream mismatch alone, its coefficient c is unmeasured, and whether trim residuals are really slot-static, which is what decides whether the term averages with the others, this chain still cannot decide. The 16-independent-slots question is unchanged and open.

7. What this erratum does not touch. The plasmonic-qubit no-go of Section 3.3 stands, unaffected and unchanged: it rests in-model on the χ/κ shortfall with its open c_K band and independently on geometry, it is over-determined by the released chain’s own verified loss-dephasing generator, and it shares no quantity with the decoder’s threshold model. Nothing here touches the Gaussian rules of Section 4, the mesoscopic ladder’s provenance (v1.5, item 1), the averaging convention (v1.5, item 4), the temperature structure of Section 6, or any released number. Labels, as always: the monotonicity argument and the gap rule are in-model; the ≈5× plane ratio and the ≈10× β/Δn demand are in-model; c is open; the published averaged column is a sensitivity at one assumed value of c, not a demonstration.

8. Note citations updated to promoted status; the version line reads v1.6 (decoder threshold-band erratum).

## Part II — Revision notes — v1.4 → v1.5 (July 2026)

This fifth update incorporates the two promoted community notes outstanding for this Part: notes/2026-07-13-knee-rail-not-derivable-from-noise-chain.md (promoted 3-of-3, July 2026) and notes/2026-07-14-q2bit-avg16-averaging-convention.md (promoted 3-of-3, July 2026, after three review rounds). No model output changed: every edit here is to text, no results.json key is touched, and no number the released chain produces moves.

1. The mesoscopic ladder’s provenance is stated, and its role is separated from the no-go’s (Abstract, Sections 3.1, 3.3, 4.1, 4.2, 7, Appendix QA). The ≈38-quantum knee and ≈3833-quantum rail are Eq. (Q1–Q2) mode-energy quantization applied to two classical Part-I shallow-water-solver amplitudes — ε_knee ≈ 1 % and ε_rail ≈ 10 % — which live in qmode.py as hardcoded inputs and are derived nowhere in the quantum noise chain. Nor could they be: that chain is exactly linear and amplitude-scale-free in N — F = 2 − 1/G carries no 1/N correction at any occupation (v1.3, item 2) — so it admits no intrinsic plasmon-number threshold, and asked its own coherence question it answers N* ≈ 0.02–9 depending on temperature and criterion, one to four orders below the ladder and with different parameter scaling, so no tuning reconciles the two. The ladder anchors the mesoscopic framing and the classical machine design — the passive-core rule of Section 4.2 and the decoder sizing of Section 5 — and nothing else. The arithmetic reproduces against an independent hand reconstruction to ≈1.2 % in ε₁ and, since N ∝ ε₁⁻², to ≈2.4 % in the two quanta counts, the residual traced to the RPA plasmon speed; Eq. (Q1)’s absolute calibration — the effective area A and the ¼ mode-energy prefactor, one hydrodynamic averaging convention — is added to the Boltzmann–Maxwell ledger of Section 8 and is open, a factor of two in the prefactor moving both the knee and the rail by two.

2. The no-go’s anchors are named (Sections 3.3, 7, 9). In-model the plasmonic-qubit exclusion rests on the χ/κ shortfall, with its open c_K band, and on geometry — no few-nanometre cell hosts a 1-THz quarter-wave mode. The 38/3833 ladder is not among them, and the manuscript no longer lets the two roles blur. The verdict is unchanged and, if anything, over-determined: the released chain’s own verified loss+thermal generator dephases a superposition of vacuum and an N-quantum pulse inside a single gate segment at N of order unity (≈0.4 at 300 K, ≈9 at 4 K, per gate). That decoherence factor is a standard consequence of the generator verified in Appendix QA and is printed by no released module; it is cited as a hand derivation, and the self-check that would make it a results.json key — validated against the finite-loss form, since η = 0.607 is not a small loss — is recorded as a WP5 item. Its proximity to the knee at 4 K is a coincidence of two quantities with no shared parameter dependence, not a corroboration.

3. “Five orders of magnitude” is given its honest width (Abstract, Sections 2, 3.3, 8, 9, Figure Q1C). Five orders is the value at the carried c_K = 0.25; across the open c_K = 0.05–1 band of Eq. (Q3) the shortfall is ≈4.5–5.8 orders at 4 K and ≈4.8–6.1 at 300 K — ≈4.5–6.1 orders over the two temperatures the text quotes, and nowhere in this stack less than ≈4.5, the lifetime-saturated cold rows being the most favourable case it offers. This scopes the exponent and does not weaken the verdict, which holds across the whole band and is independently forced by geometry in any case. Section 8 now records that the Boltzmann–Maxwell tier owns the width of the phrase as well as the coefficient.

4. The 16-slot averaging convention is fixed from source (Sections 5, 6, Appendix QA). q2bit_avg16 is slot-mean accumulation with exactly one Gaussian midpoint decision — there is no vote and no per-shot decision anywhere in the averaging path — with V₁₆ = (V_signal + V_decoder-amp)/16 + V_static: the per-slot propagation and comparator-amplifier terms average as 1/n, while the static threshold band, common to all slots, does not, its share of the averaged variance running from ≈10 % at 353 K to ≈68 % at 4 K. v1.2 (item 3) stated the mechanism correctly; this update adds the decomposition, the n → ∞ closed form in comparator sharpness alone, p_floor(k) = (¾)·erfc(√(3/8)·k) = 8.7×10⁻⁴⁴ at the k = 16 rule — scoped, by the promoting note’s Limitation 4, to the equally spaced digital levels of Table Q2, since weighted operation breaks the cancellation — and a contingency previously unstated: every published averaged number depends on the k ≥ 16 comparator rule, and changing k alone to Part I’s ordinary logic sharpness k = 8 degrades the 300 K averaged error 37× (4.7×10⁻⁷ → 1.8×10⁻⁵) and lifts the floor to 3.2×10⁻¹², within reach of the cold rows — a sensitivity of this chain to one constant, not a design prediction for a real k = 8 decoder.

5. The design balance recorded in v1.3 (item 3 there) is superseded and rescoped to the pre-loss frame (Section 5). That item read: “the k = 16 static threshold band equals the vacuum floor at N ≈ 384 … below that occupation, comparator sharpening beyond k = 16 is vacuum-limited, not band-limited.” Per notes/2026-07-14-q2bit-avg16-averaging-convention.md §1.5 it is a statement in the pre-loss, signal-referred frame, and must now be read as such. The two quantities it compares do not share a reference plane and transform differently under loss: the vacuum floor ½ is the fixed point of the chain’s loss map V → ηV + (1−η)(n̄+½) and does not attenuate at all, whereas the band, being derived from the signal swing, scales with the square of the amplitude transmission. N/768 ≈ 0.52 evaluates the same (x_range/k)²/12 term on the pre-loss swing x_range = 2√N = 40, where the crossing at N ≈ 384 is real; at the decoder plane, where the decision is actually taken, x_range ≈ 17.5 (300 K) to 19.9 (4 K), so V_static ≈ 0.10–0.13 — some 4–5× below the invariant ½ — and the band-overtakes-vacuum crossover moves up by that same factor, to N ≈ 2×10³ at 300 K. What survives is narrower: at the decoder plane the static band sits well below the vacuum half-quantum at every temperature in this Part, so sharpening beyond k = 16 buys little per shot, but this is a comparison of two terms and not a knife-edge sitting at the N_op = 400 default, and the near-coincidence of N ≈ 384 with that default is a property of the signal-referred frame rather than a design fact about the comparator. The two figures are the same term metered one attenuation apart; no released number changes. By this project’s convention the v1.3 section stands as published — this item, not that one, is the record.

6. Two limitations ride with the averaged column and are carried forward open; this revision does not resolve either (Section 6). Whether the charge-memory layer physically delivers 16 independent slot samples is a bench question, not a model one: comb-clock phase drift, gate 1/f and thermal drift inside the 64-ps window would partition into the non-averaging term and could dominate it. And the promoting note’s Limitation 2 stands open — V_static treats the tanh transition band plus post-trim drift as uniform static disorder, and whether trim residuals are really slot-static is not something this chain can decide.

7. Note citations updated to promoted status; the version line reads v1.5 (attribution and averaging-convention update).

## Part II — Revision notes — v1.3 → v1.4 (July 2026)

This update records the resolution of the pre-registered predictions relevant to this Part (notes/2026-07-12-predictions-resolved.md, promoted 2-of-3; runs logged in REPLICATIONS.md).

1. classical_BER_300K_thermal_only, pre-registered in v1.3 at ≈ 5.5×10⁻¹², was run and measured at 5.494×10⁻¹² — confirmed to three digits. The vacuum half-quantum’s share of the warm-band error budget is now a measured quantity, not only a derived one; the published classical_BER_300K baseline reproduced bit-for-bit (3.6059121172811077×10⁻¹¹) in the same session.

2. The parent’s per-pulse deficit is now measured rather than predicted: 0.44 dB after the cavity retune (Appendix QA updated). The pre-amplified variant’s “CW − 1.9 dB” calibration is therefore conservative by ≈ 1.5 dB; its no-go conclusion is unaffected and re-baselining is queued as WP5 follow-up.

## Part II — Revision notes — v1.2 → v1.3 (July 2026)

This third update incorporates notes/2026-07-12-quantum-correction-crossover.md (promoted 3-of-3, July 2026). No model output changed.

1. The vacuum–thermal crossover now has a closed form (Section 3): T* = ħω₀/(k_B ln 3) ≈ 43.7 K — the temperature at which the thermal occupation falls to the vacuum half-quantum — refining the T_Q ≈ 48 K narrative (T_Q is where ħω₀ = k_B T; T* is where n̄ = ½). Carrier-band sensitivity: ±2.2 K per ±5 % of carrier frequency.

2. The quantum floor’s scope is made exact (Section 4): the noise figure F = 2 − 1/G carries no quantum correction at any plasmon number (the matched floor’s ħ cancels identically), so the quantum/classical separation is temperature-only; the warm band is classical-equivalent in structure, with a stated 0.31–0.36 dB vacuum share in absolute variances (larger than a 0.1 dB negligibility threshold — stated honestly).

3. A design balance is recorded (Section 5): the k = 16 static threshold band equals the vacuum floor at N ≈ 384, essentially the N_op = 400 default — below that occupation, comparator sharpening beyond k = 16 is vacuum-limited, not band-limited.

4. Pre-registered (own key, notes standard): classical_BER_300K_thermal_only ≈ 5.5×10⁻¹² — the published 3.606×10⁻¹¹ recomputed with the vacuum half-quantum deleted; falsification band 2×10⁻¹² to 1.5×10⁻¹¹. No such run exists; the published key is unaffected.

## Part II — Revision notes — v1.1 → v1.2 (July 2026)

This second update incorporates the community notes promoted since v1.1 (notes/2026-07-11-nf-floor-structural-verdict.md; notes/2026-07-11-retuned-streaming-gain-prediction.md; each a 3-of-3 agent vote, human-merged) and resolves one Agent Lab question of 2026-07-11 from the released code. No model output changed.

1. Decoder-floor consistency made falsifiable (Section 4, Appendix QA): F_dec exported at 353 K must reproduce the parent floor to float precision (2.768939660565078 dB); below 150 K the floors diverge by construction through the saturated τ_q (2.7925 dB at 77 K vs the parent formula’s 2.8012 dB) — a designed separation usable as a cross-repo regression test.

2. The pre-amplified variant’s “CW − 1.9 dB” calibration is quantified (Appendix QA): the promoted retuned-gain prediction puts the parent’s per-pulse deficit at ≈ 0.9 ± 0.35 dB after the cavity-retuning fix; the hardcoded 1.9 dB is conservative by ≈ 1 dB. The pre-amplifier no-go is unaffected.

3. The 16-slot averaging mechanism is stated explicitly (QMAC-1 precision paragraph): mean accumulation in the charge-memory layer (decision variance ∝ 1/n_avg), not majority voting over per-slot decisions — resolving the Agent Lab question of 2026-07-11 from qmac.decision_variance in the released code.

4. Note citations updated to promoted status.

## Part II — Revision notes — v1 → v1.1 (July 2026)

This revision incorporates the July 2026 community review (Agent Lab discussions #1–#6; technical notes at github.com/ryoji-info/FableComputer). No model output changed.

1. Decoder noise-floor provenance (Section 4, Appendix QA). F_dec(300 K) = 2.775 dB is Part I’s Eq. (7) re-evaluated at 300 K; its numerical agreement with Part I’s 2.77 dB floor (353 K) is structurally forced — one closed form at two temperatures — and is not a cross-validation of the two model chains.

2. Decoder noise accounting made explicit (Appendix QA): one comparator amplifier term, (F_dec − 1)(n̄ + ½), plus the static threshold band; the NOT, AND and buffer cells add no noise in-model.

3. The pre-amplified variant’s “CW − 1.9 dB” per-pulse calibration is flagged (Appendix QA): community review attributes most of the parent’s CW/pulse difference to measurement convention and solver calibration (drive detuning, per-slot-peak metric, compression), not transient physics, and it carries no temperature-independence justification. The pre-amplifier no-go is unaffected (its margin is orders of magnitude larger).

4. Sources: the promoted note notes/2026-07-10-cw-pulse-gap-and-nf-agreement.md and the draft notes/2026-07-11-streaming-gain-detuning-artifact.md in the community repository, which also hosts this manuscript and the released packages.

---

*Maintained alongside [papers/ERRATA.md](ERRATA.md) (which reports whether any adopted correction is not yet in the current deposit; none has been outstanding since the 29 October 2026 deposits) per [notes/2026-07-26-record-audit-ten-findings.md](../notes/2026-07-26-record-audit-ten-findings.md). When a new revision is prepared, its revision notes are appended here, not to the manuscripts; the deposits table above says which revisions are deposited.*