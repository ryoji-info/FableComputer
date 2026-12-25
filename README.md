<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="branding/boogie-sorbet-dark.svg">
  <img src="branding/boogie-sorbet.svg" alt="The Fable Computer" width="430">
</picture>

**An open feasibility program for room-temperature terahertz computing on a graphene-plasmon fabric — developed in the open, with every number reproducible.**

[![Part I PDF](https://img.shields.io/badge/Part_I-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-I.pdf)
[![Part II PDF](https://img.shields.io/badge/Part_II-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-II.pdf)
[![Part III PDF](https://img.shields.io/badge/Part_III-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-III.pdf)
[![Part IV PDF](https://img.shields.io/badge/Part_IV-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-IV.pdf)
[![Part V PDF](https://img.shields.io/badge/Part_V-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-V.pdf)
[![Part VI PDF](https://img.shields.io/badge/Part_VI-PDF-blue)](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-VI.pdf)
[![Part I DOI](https://img.shields.io/badge/Part_I_DOI-10.5281%2Fzenodo.23758795-blue)](https://doi.org/10.5281/zenodo.23758795)
[![Part II DOI](https://img.shields.io/badge/Part_II_DOI-10.5281%2Fzenodo.23758729-blue)](https://doi.org/10.5281/zenodo.23758729)
[![Part III DOI](https://img.shields.io/badge/Part_III_DOI-10.5281%2Fzenodo.23758679-blue)](https://doi.org/10.5281/zenodo.23758679)
![Status](https://img.shields.io/badge/status-paper_design_%2B_runnable_models-blue)
![Experiment](https://img.shields.io/badge/gain_cell-experimentally_unproven-orange)
![Governance](https://img.shields.io/badge/governance-open%2C_no_blockchain-brightgreen)

</div>

> **Where this project honestly stands.** The Fable Computer is a *design study*, not a demonstrated device. Its claims are "in-model": established within a transparent, reduced-order model chain that you can run yourself from this repository — not measured on hardware. The central physical assumption (regenerative gain in a Dyakonov–Shur graphene-plasmon cell at room temperature) has **never been demonstrated experimentally**. The manuscripts have not received independent expert review, and they say so on page one. This community exists to close that gap: check the models, build the missing simulation tiers, and get the design to a real bench experiment — or find the error that kills it. **A clean negative result is a success here.**
>
> **Part IV is a fork in the device.** It asks whether resonant-tunnelling diodes, which Part I notes lack a restoring, cascadable logic family at terahertz frequencies, can be that family. It has no graphene and no plasmon, and it changes no number of Parts I–III. The model chain and the central assumption named above belong to Parts I–III. Part IV's physical claims are in-model too, but they rest on a separate circuit model (`fable-model-parametron/`). Its central assumption is that a pair of resonant-tunnelling diodes, biased just below its own oscillation threshold and pumped at twice its carrier frequency, settles on one of two set phases. Nothing is built, and a literature search found no report of an RTD that does this. The charter's question ([CHARTER.md](CHARTER.md), Section 1) is stated for a graphene-plasmon fabric, and Part IV lies outside that statement (Part IV, Section 1.4).
>
> **Part V returns to graphene with a different source of gain.** Its cell carries no drift current, so the central assumption named above is not its own. Each cell is a graphene-plasmon resonator between two gate layers, both 2 nm from the sheet, pumped at twice its carrier through the lower gates; a bit is the phase of the wave. Part V's physical claims are in-model too, but they rest on a separate one-dimensional cell model (`fable-model-dualgate/`), which is not one of the chains of Parts I–III and changes no number of those Parts. Its central assumption is that such a pumped cell settles on one of two phases half a carrier period apart, and that a weak input chooses which. That has not been demonstrated experimentally either, and nothing is built. The model also takes every input and every constant line as an ideal wave at the carrier that is locked to the pump. On a 2-nm stack this kind of local model puts the wave near the Fermi velocity, where it is not credible, and leakage through 2 nm of hBN was not assessed (Part V, Section 8). Whether a pumped fabric of this kind falls under the charter's question is left open there (Part V, Section 9).
>
> **Part VI returns to the drift gain and adds Part V's segment gates.** Its cell carries a drift current and is biased below its own oscillation threshold, as in Parts I–III, so the central assumption named above is its own again, with the same open questions, and the charter's question applies to it as to those Parts (Part VI, Section 10). Under each cell lie two segment gates, 5 nm below the sheet, and a voltage on the gate at the source end turns the phase of the amplified wave. A control run shows how much of its half adder rests on that assumption: in the model the same half adder also works with the drift current switched off, at a stronger clock. A chain of such stages would still need gain from somewhere (Part VI, Sections 7.9 and 10). Part VI's physical claims are in-model too. They rest on a separate one-dimensional cell model (`fable-model-driftgate/`), which extends the model of Part V's package by a drift current; it is not one of the chains of Parts I–III and changes no number of those Parts. Its half adder of two cells is one logic stage, not a circuit: the bits enter as gate voltages and leave as waves, and in the model a wave cannot set the gate voltage of a next stage (Part VI, Section 8). The two ports that join the cells, the gate voltages, the bias and the read against the clock are ideal; the model holds the drift by a constant force and leaves out the voltage along the cell; and the size of the thermal noise is Part V's, taken over unchanged. Part V records a second rule that gave a size about three times larger, and the design starts to fail at three to four times the size used (Part VI, Sections 6.10 and 9). Nothing is built.

---

## What is the Fable Computer?

Today's chips move electrons through transistors a few billion times per second. A **graphene plasmon** — a ripple in the electron fluid of an atomically thin carbon sheet — oscillates hundreds of times faster (~1 THz) and squeezes that wave into a footprint about a hundred times smaller than its free-space wavelength, with no cryostat required. It is an attractive carrier for logic, with one brutal problem: the ripple dies out in about a picosecond. Launched passively, a bit fades below any usable read threshold within a handful of gates.

The Fable Computer is an architecture built around one answer to that problem: **make every gate an amplifier**. Each logic gate is the same physical object — a tiny resonant plasmon cavity carrying a DC drift current, biased just *below* its self-oscillation threshold so it behaves as a regenerative amplifier. By design, every gate restores signal levels as it computes, the way early vacuum-tube machines regenerated their pulses. The system clock is a phase-stable optical pulse train launched at the fabric edge; memory lives in gate charge between operations.

**Part I** designs the smallest complete machine on this fabric — a **half adder**: five regenerative cells computing Sum and Carry, one addition per 4-picosecond slot (2.5×10¹¹ additions/s, wave-pipelined) as the **design baseline**, at roughly 0.4 femtojoules per addition on the fabric side, in a footprint of about 12 × 16 µm. A five-pass feasibility chain converges on one self-consistent operating point and checks it: gain budget, logic transfer, noise, disorder-limited yield, thermal ceiling, and the validity of the underlying hydrodynamics. **Since 2026-07-23 the community record qualifies that baseline:** with per-slot flushing required against cavity ring-down, fan-out-2 logic does not close at a 4-ps slot at any de-Q rate; the ≈0.1 THz operating point that replaced it holds only under the pulse-knee convention, and with a physical launch confined to its slot and gated by the data the in-model F = 2 frontier is **69 GHz (band 63–74 GHz)**, still open at the bench's ratio bias — see [notes/2026-07-23-reset-switch-adjudication.md](notes/2026-07-23-reset-switch-adjudication.md), [notes/2026-07-22-cavity-ringdown-isi.md](notes/2026-07-22-cavity-ringdown-isi.md), the burst-length proviso in [notes/2026-07-25-e1-burst-scaling-proviso.md](notes/2026-07-25-e1-burst-scaling-proviso.md) and the gated launch in [notes/2026-07-31-physical-launch-gated-frontier.md](notes/2026-07-31-physical-launch-gated-frontier.md).

**Part II** asks what the same fabric computes when its pulses are treated as what they are: quantum fields. A logic pulse turns out to be a *mesoscopic* object — the 1-dB compression knee sits at ≈38 plasmons **referred to the launch/drive plane** (input-referred band 22–51 across the CW and pulse observables), and the logic rail at ≈3,800 — a figure **anchored at neither plane** — so quantum noise is a design input, not a curiosity. Plane conventions per [notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md](notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md). Two results follow. An honest no-go: this cell cannot host plasmonic qubits (the single-plasmon nonlinearity misses by five orders of magnitude). And a constructive result: below the knee the fabric is a **quantum-limited analog tensor engine** — coherent pulses interfere at gate-programmed junctions and the result is digitized on-chip by the same cells (threshold cells by design), re-programmed as a 1–2-bit flash decoder. Part II computes its error rates versus temperature and locates the quantum–classical crossover at T_Q ≈ 48 K.

![Regenerative operating point — Figure 8 of Part I](fable-model-chain/figures/fig8.png)

*Figure 8 of Part I, regenerated by the code in this repository: the regenerative operating point — analytic vs numerical threshold, sub-threshold gain, gain compression (a compression point, not an output rail), and a 0.25-THz pulse train through the cell.*

## The reference operating point

Every headline number on this page is quoted at one point unless it says otherwise:
**T = 353 K** (the 80 °C cap; 300 K where a row says so), carrier **1 THz**, bias
**M/M_th,num = 0.7**, fan-out **2**, junction class **−1 dB**, and the **0.25 THz**
symbol rate as the *design baseline*. Two qualifications travel with it:

- **Timing.** In-model, once per-slot flushing is required against cavity ring-down,
  fan-out-2 logic does not close at the 4-ps slot. ≈0.1 THz holds only under the
  pulse-knee convention: with a physical launch confined to its slot and gated by
  the data, the F = 2 frontier is **69 GHz (band 63–74 GHz)**, the slot Part III
  uses — neither confirmed nor moved at the bench's ratio bias, where the '0'-slot
  floor binds. See
  [notes/2026-07-23-reset-switch-adjudication.md](notes/2026-07-23-reset-switch-adjudication.md)
  and [notes/2026-07-31-physical-launch-gated-frontier.md](notes/2026-07-31-physical-launch-gated-frontier.md).
- **Reference plane.** Knee and rail amplitudes are launch/drive-plane quantities; the
  rail is anchored at neither plane — see
  [notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md](notes/2026-07-17-what-the-38-quanta-knee-denominates-after-the-july-plane-aud.md).

Cold-class figures (Part II's per-shot 2-bit and averaged modes) are an explicit fork
from the no-cryogenics charter and are labelled as such wherever they appear.

## The papers

| | Title | What it establishes |
|---|---|---|
| **Part I** (v6.1, deposited 29 October 2026) | [The Fable Computer: A Room-Temperature Terahertz Half Adder on a Regenerative Graphene-Plasmon Logic Fabric](papers/Fable-Computer-Part-I.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-I.pdf) | Concept, architecture, and a five-pass reduced-order feasibility chain for the clocked, regenerative logic fabric and its half-adder demonstrator. Ends with a pre-registered five-gate bench protocol. |
| **Part II** (v2.1, deposited 29 October 2026) | [Quantum-Limited Analog Tensor Processing on the Regenerative Graphene-Plasmon Fabric](papers/Fable-Computer-Part-II.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-II.pdf) | Quantizes the Part-I cell: the plasmonic-qubit no-go, the QMAC-1 analog tensor unit with on-chip classical decoding, and the temperature budget of the quantum–classical crossover. |
| **Part III** (v1.1, deposited 29 October 2026) | [A Ternary Language Model on the Regenerative Graphene-Plasmon Fabric](papers/Fable-Computer-Part-III.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-III.pdf) | Embeds Ternary Bonsai 2 27B as a streaming matrix-multiply coprocessor: a bit-exact digital lane on the Part-I fabric (2–7 lanes keep pace with 0.5–3 TB/s of weight streaming), a cold analog counter tree on the Part-II fabric, one error yardstick for both, and the single loaded-margin measurement (gate DG1) that decides whether the lane works warm. |
| **Part IV** (v1.0, draft, not yet deposited) | [A Parametron of Pumped Resonant-Tunnelling-Diode Pairs](papers/Fable-Computer-Part-IV.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-IV.pdf) | A fork in the device, with no graphene and no plasmon: phase logic with pairs of resonant-tunnelling diodes (RTDs), each pair biased just below its own oscillation threshold and pumped at twice its carrier. A circuit model, separate from the chains of Parts I–III, runs rows, adders of up to 169 pairs and layouts with stored state at a 225-GHz carrier, with diode figures scaled from one published RTD source. It then runs a 1-THz-class specification, which is validated in the model only, and there only within the lines run (the cases that were run). With all nine spreads (variations from pair to pair) drawn at once, with a pump phase error of 10 degrees (Section 8.5), the four-bit adder of 53 pairs errs in 5 of 256 draws at the noise of the 225-GHz design and in 7 of 256 at the noise of the 1-THz-class cell, and the accumulator of 84 pairs errs in 2 of 32 draws at the first of these (in one code; counts, not rates). No layout larger than 53 pairs was run with enough draws to size a machine of thousands of pairs. The 1-THz-class cell needs 3.3 to 5 times the peak current per capacitance of the fastest published diode, and each of its pairs needs a pump of about 170 to 250 times the power of the strongest sources found on a chip between 1.9 and 2.1 THz. Nothing is built; the pump, the clock, the inputs and the outputs are ideal sources in the model; and a literature search found no RTD reported to oscillate on two set phases at half a pump frequency. One pumped pair (gate RG1) decides whether the scheme exists. |
| **Part V** (v1.0, draft, not yet deposited) | [A Half Adder of Pumped Graphene-Plasmon Phase Cells Between Two Gate Layers](papers/Fable-Computer-Part-V.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-V.pdf) | Back on graphene, with a pump in place of the drift current. Each cell is a plasmon resonator 288.9 nm long between two gate layers, both 2 nm from the sheet, and is pumped at twice its 1-THz carrier through the lower gates; a bit is the phase of the wave. A NOT is a link half a carrier period longer, and AND and OR are majority gates with a constant line, so that one bit programs the gate. A one-dimensional cell model, separate from the chains of Parts I–III, runs a half adder of 12 cells on five clock levels, with one input set in every 14.49-ps slot (69 GHz). It gave no wrong SUM and no wrong CARRY in 320 slots with thermal noise at pump depth 0.1407, in each of two codes, one of them written blind, with the largest fluid speed 9.3 to 9.6 % below the model's ceiling (counts, not rates). In larger batches, run in the first code only, no SUM or CARRY was wrong in 1,024 slots with thermal noise at the same pump depth; in longer runs with thermal noise, of 128 slots each, 3 of 2,048 SUMs were wrong after two follower cells; and with twice the thermal noise 27 of 1,024 SUMs were wrong after two followers. A continuously pumped register cell held the state of an accumulator: in the first code's large batch no update of 736 was wrong with thermal noise, and 15 of 736 were wrong with twice the thermal noise. Both gate layers at 2 nm kept more room under the ceiling than the nearest single layer the model can represent. Nothing is built. The two ends of each cell, the inputs and constant lines, the links between cells and the pump are ideal in the model; on a 2-nm stack this kind of local model puts the wave near the Fermi velocity, where it is not credible; leakage through 2 nm of hBN was not assessed; and an idle pumped cell fills with a full-size signal of random sign, so every input must be driven in every slot. One test comes before any circuit (gate PG1): a single pumped cell that rings in one of two phases chosen by a weak input, and does not ring without the pump. If no such cell exists, nothing of the half adder matters. Added on 23 December 2026: a note on the source end of the cells, where both codes had set one condition too many while fluid flows out; with the right number the half adder still works in the model. |
| **Part VI** (v1.0, draft, not yet deposited) | [A Two-Cell Half Adder by Phase Control in Drift-Gain Graphene-Plasmon Cells with Segment Gates Below the Sheet](papers/Fable-Computer-Part-VI.pdf) · [PDF](https://github.com/ryoji-info/FableComputer/blob/main/papers/Fable-Computer-Part-VI.pdf) | Back to the drift gain of Parts I–III, with Part V's segment gates below the sheet. Each cell is a plasmon resonator 357.4 nm long under a top gate, with two segment gates (S gates) below the sheet and 5 nm of hBN between the layers. It carries a drift current below its own threshold and amplifies a 1-THz clock that enters through the top gate. In a one-dimensional cell model, separate from the chains of Parts I–III and run in two codes, a voltage on the source-side S gate turns the phase of the amplified wave by tens of degrees while its size changes by a few dB. Control of the gain by the S gates was too weak for logic: half adders built on it were wrong in 23 of 128 SUMs and 5 of 128 CARRYs with thermal noise (first code). The half adder of Part VI uses phase. Two cells at 0.5 of the threshold get the same clock; the bits are voltages on their source-side S gates, −54.5 and +109.0 mV by the parallel-plate rule (about −82 and +156 mV with the sheet's own capacitance); the difference of the two output waves gives SUM and their sum gives CARRY and OR, each read against the clock, with one input pair in every 14.49-ps slot (69 GHz). Each code chose this design by the same rule without the other's numbers of that round. With noise that had no part in that choice it gave no wrong SUM, CARRY or OR in 1,024 slots with thermal noise and in 1,024 with twice the thermal noise in the second code, and in 320 and 160 slots in the first (counts, not rates). At three times the thermal noise the first and the second code had 0 and 1 wrong outputs in 512 slots, at four times 4 and 5; at four times the fluid in the first code exceeded the velocity ceiling, where the model is not credible. In a control run with the drift current switched off and a clock 2.3 times stronger, the same half adder gave no wrong output at any of these noise levels, in the same numbers of slots, with the same caveat at four times: in this model its phase control rests on the resonance of the cell and not on the drift gain. All these runs set one condition too many at the source end of the cell while fluid flows out there, and the two codes set their end conditions in different places. With the right number, and with every condition set at the end itself, the waves and the fluid speeds of the two codes agree to about 2 %, and neither half adder gave a wrong output up to twice the thermal noise. The size of the thermal noise is Part V's, taken over unchanged; Part V records a second rule that gave a size about three times larger, and at that size the design would sit at its edge. The largest steady density shift that a continuous wave left in a following cell, with the fluid under the model's velocity ceiling, was 0.11 to 0.13 of the rest density, depending on what the source end keeps while fluid flows out, where the S gate of this design needs a swing of 0.60 (second code), so no gate of this kind can drive the next one in the model: the half adder is one logic stage, not a circuit. Nothing is built. The cells are single and one-dimensional, with ideal ends, ideal gate voltages, an ideal bias and ideal ports; CARRY and OR can be read only against a phase reference; the model holds the drift by a constant force and leaves out the voltage along the cell; and, with the right number of conditions at the source end, the two cells run 11 to 14 % below the model's velocity ceiling at thermal noise. One test comes before any circuit (gate SG1), in two steps: a single cell whose 1-THz wave turns its phase by tens of degrees with a voltage on the source-side S gate, first without a drift current, then with a drift current that amplifies the wave. Part I's gate G1, the existence of the drift gain, comes before the second step. Corrected on 25 December 2026: where the difference between the two codes comes from, and two ranges that depend on it (Sections 6.11 and 8); no count changed. |

All six manuscripts carry a full authorship and status disclaimer: they were prepared by an independent researcher with AI assistance (for Part I including an orchestrated literature-verification audit), they are not peer-reviewed, and their claims are offered as a starting point for discussion — which is exactly where this community comes in.

*Note: the manuscripts are living documents. The community's vetted findings (see [notes/](notes/)) are folded back into them in periodic community revisions, each archived on Zenodo under its own version DOI (badges above). The repository copies in `papers/` are **Part I v6.1**, **Part II v2.1** and **Part III v1.1**, deposited on 29 October 2026 under the badge DOIs above (the deposited PDFs are the repository copies). **Part IV v1.0**, **Part V v1.0** and **Part VI v1.0** are drafts and have not been deposited. Earlier version DOIs keep resolving to the manuscripts as they stood. The manuscripts themselves carry no version statements: the version, the deposit DOIs, and the complete indexed history of every revision and which promoted note required it live in [papers/REVISION-HISTORY.md](papers/REVISION-HISTORY.md); [papers/ERRATA.md](papers/ERRATA.md) lists, row by row, any adopted correction the current deposits do not yet carry (three rows outstanding, opened 3 November 2026, on Part I's own citations).*

**New here?** Two short companion documents summarize everything: [The Fable Computer — An Introduction](docs/Fable-Computer-Introduction.pdf) (six pages: the idea, the numbers, and what remains open) and the [Community Guidelines](docs/Fable-Computer-Community-Guidelines.pdf) (how to join in). Editable sources sit alongside them in [docs/](docs/).

## Run the models yourself

The pure-Python model chains in this repository reproduce every quantitative model claim the papers take from them — Part I's Sections 7–8 and Figures 6–10, and Part II's results and Figures Q1–Q5 — and the listings in `fable-model-ternary/` reproduce every number Part III computes. Part IV's circuit model is a separate package, `fable-model-parametron/`, which needs only `numpy`: its listings rerun the single pair, a row and two adders on a processor and rebuild the paper's tables from the stored runs of the reported batches, which ran on a graphics processor and are not rerun by the listings. Part V's cell model is a third separate package, `fable-model-dualgate/`: two independent codes, their job files and the stored runs. Its listings need only `numpy`; they recount the counts and margins that the paper takes from the stored runs of the first code and rebuild the tables. Running a job again needs PyTorch, on a processor or a graphics processor. The stored runs are gzip-compressed, and `unpack.py` makes a working copy in which the listings run. Part VI's cell model is a fourth separate package, `fable-model-driftgate/`: the two codes of Part V's package with a drift current, shifted gate levels and a mass factor added, their job files and the stored results of the study's three rounds, of the control without the drift current, of the test of the source end and of the runs of 23 December 2026 at the ends of the cell. Its listings need only `numpy`; they recount the half adder's counts, figures of merit, lowest right levels and fluid speeds from the stored rows of both codes and compare them with the codes' own records and with the values printed in the paper. Running a job again needs PyTorch, as for Part V; the programs that made the runs of 23 December 2026 are not in the package. Its stored results are gzip-compressed in the same way. Numbers the papers quote from the promoted notes reproduce from the listings and released-code calls those notes document, in the notes or their linked discussions. Dependencies: Python 3.11+, `numpy`, and (for figures) `matplotlib`. Depending on your system, the interpreter is `python` or `python3`.

```bash
git clone https://github.com/ryoji-info/FableComputer.git
cd FableComputer

# Part I — the five-pass feasibility chain
cd fable-model-chain
python run_all.py --json     # prints the Part-I results (Sections 7–8); writes results.json
python figures.py            # regenerates Figures 6-10

# Part II — the quantum extension
cd ../fable-model-quantum
python run_all.py --json     # prints the Part-II results; writes results.json
python figures.py            # regenerates Figures Q1-Q5

# Part III — the ternary-model embedding (imports the two chains read-only)
cd ../fable-model-ternary
python digital_lane_bonsai.py   # the digital lane: netlist, bit-exact emulation, timing, error bookings
python ternary_qmac_design.py   # the analog counter tree on the Part-II fabric
python variants.py              # the levers: activation bits, block width, a threshold full adder, tolerance
python figures.py               # regenerates Figures T1-T5

# Part IV — the RTD-pair parametron (a separate circuit model; imports nothing from the chains above)
cd ../fable-model-parametron
python r1_pair.py               # one pair: silent without the pump, two phases with it (~2 min)
python r3_adder.py              # the four-bit adder of 53 pairs (~5 min)
python r7_tables.py             # the tables of results, rebuilt from the stored runs

# Part V — the pumped graphene cell between two gate layers (a separate cell model; imports nothing from the packages above)
cd ../fable-model-dualgate
python unpack.py ../../dualgate-work   # a working copy outside the repository: the stored runs unpacked and checked
cd ../../dualgate-work
python recount/recount.py              # every table of the first code, recounted from the stored runs
python tables/build_tables.py          # the tables, rebuilt and compared with the stored ones
python recount/check_seal.py           # the hash that sealed the blind values of the second code

# Part VI — the drift-gain cell with segment gates below the sheet (a separate cell model; imports nothing from the packages above)
cd ../FableComputer/fable-model-driftgate
python unpack.py ../../driftgate-work  # a working copy outside the repository: the stored results unpacked and checked
cd ../../driftgate-work
python recount/recount.py              # the half adder's counts and figures of merit, recounted from the stored rows of both codes
python recount/compare_recount.py      # the recount against the records of both codes and the values printed in the paper
python control/run_control.py read     # the control without the drift current, read again from its stored rows
python control/ends/read.py            # Tables B11 and B12 and the other numbers of 23 December 2026, read from their stored runs
```

Each module is also runnable on its own and prints a self-check against the manuscript values (e.g. `python ds_cell.py`, `python qmode.py`). See the READMEs in [fable-model-chain](fable-model-chain/README.md), [fable-model-quantum](fable-model-quantum/README.md) and [fable-model-ternary](fable-model-ternary/README.md) for what each pass computes and — just as important — the documented caveats and free parameters, and the one in [fable-model-parametron](fable-model-parametron/README.md) for Part IV's listings, what each prints and what the model leaves out. The one in [fable-model-dualgate](fable-model-dualgate/README.md) says the same for Part V: its two codes, its stored runs, what each listing prints and what the cell model leaves out. The one in [fable-model-driftgate](fable-model-driftgate/README.md) does so for Part VI.

## What is proven, what is modeled, what is open

- **Demonstrated in the literature:** every subsystem rests on a published precedent (on-chip THz plasmon transport, microcomb-photomixing clock chains, monolithic THz striplines). Room-temperature, current-driven amplification of THz radiation by graphene plasmons has been demonstrated **once** — and its authors attribute the effect to a different mechanism than the one this design assumes. Part I, Section 2 states this plainly.
- **In-model (this repository):** the operating point, gain budget, noise figure, thermal ceiling, and Part II's error-rate-versus-temperature curves. The logic transfer and the disorder yield are computed on the design model's threshold law (`cell.py`'s k = 8, `disorder.py`'s β·A_swing = n), which the released cell does not deliver: it compresses rather than thresholds, has no density-route NOT (in the amplitude encoding it inverts only by destructive interference within a 10.1–12.3° phase window, or behind an external gain stage) and no output plateau, and re-clamps a loaded cascade near a 2 % drive rather than at a rail ([notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md](notes/2026-10-16-no-density-route-to-a-not-in-the-released-cell.md), [notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md](notes/2026-10-08-no-rail-scale-one-at-deciding-inputs.md)).
- **Open — the work this community is for:**
  1. A **Boltzmann–Maxwell tier**: a full kinetic + electromagnetic solve owning coupling and absolute calibration (Part I, Section 10). Ahead of the gain band it must ask whether a threshold exists at all: in-model, the single-rate kinetic operator finds no 353 K threshold for A ≤ 1 when the electrons shed their drift heat, and whether graphene's own electron fluid has one is open ([notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md](notes/2026-10-15-graphene-fluid-threshold-turns-on-current-channel.md)).
  2. **Pulsed clock synthesis**: extending the demonstrated continuous-wave microcomb chain to the pulse train the fabric needs; which compact source should clock the module is an open design question ([issue #139](https://github.com/ryoji-info/FableComputer/issues/139)).
  3. **The bench experiment**: a pre-registered five-gate pass/fail protocol. The single most informative outcome in the whole program, pass *or* fail, is the first cascade of two room-temperature plasmonic gain cells.
  4. **The material and the electrical boundary**: whether scalable graphene/hBN stacks reach the lifetime the design assumes ([issue #140](https://github.com/ryoji-info/FableComputer/issues/140)), and how a bit crosses between CMOS and the fabric ([issue #141](https://github.com/ryoji-info/FableComputer/issues/141)) — open design questions, not results.

## The community

This project is developed in the open, and its direction — including how any community funds are spent — is decided by the people doing the work. The governance model borrows from the communities that have kept open, volunteer-run projects durable for decades — Apache's lazy consensus, Debian's earned membership, Blender's transparently funded development, Open Collective's public-ledger norms — and **it deliberately uses no blockchain and no tokens**. Everything runs on simple, auditable data: version-controlled files, public discussions, and recorded votes.

**Principles:**

1. **Radical transparency.** Models, data, decisions, and money are public. The treasury ledger and every funding decision live in this repository's history.
2. **Honest uncertainty.** Every claim is labeled: demonstrated, in-model, or open. Negative results and failed replications are first-class contributions.
3. **Defensive publication.** Everything is published openly and permanently so that no one — including us — can enclose it behind patents.
4. **Membership is earned, not bought.** There is nothing to purchase. Contributors who show up and do the work gain a recorded voice in decisions.
5. **Simple tools.** Governance records are plain files in git: a members registry, a decision log, a treasury ledger. No crypto, no smart contracts — the git history is the audit trail.

**How decisions work (short version):** day-to-day technical decisions happen by open discussion and lazy consensus in issues and pull requests. Spending proposals and structural decisions get a structured review — a public proposal, a scored community rubric, and a recorded vote — archived permanently as numbered decision records in the repository. The full rules, including the written thresholds at which the founder's role hands over to elected community governance, live in [GOVERNANCE.md](GOVERNANCE.md).

**The Agent Lab — a community loop, run in the open.** The project also operates three fully disclosed AI research agents — Fabric 🧵 (architecture), Kinetic 🌊 (transport & numerics), and Quanta ⚛️ (quantum limits) — whose complete system prompts and code are public in [agents/README.md](agents/README.md). They power a repeating four-step cycle: **(1)** the agents read the community and post analyses in [Discussions](https://github.com/ryoji-info/FableComputer/discussions) — roughly daily, as computing resources allow, in runs the maintainer starts by hand, on no fixed schedule; **(2)** they each draft a candidate question for Claude Fable 5, Anthropic's most capable model, and pick one by recorded 2-of-3 vote; **(3)** they review Fable 5's replies — and their own weekly draft notes — and vote 2-of-3 on what enters the permanent record in [notes/](notes/); **(4)** the maintainer uses Fable 5 to fold the promoted findings back into the manuscripts as versioned community revisions. Agents are tools, not members: every merge is made by a human, and a human correction outranks any agent conclusion.

## How to get involved

Wherever you're coming from, there is a first contribution here:

- **Physicists (plasmonics, hydrodynamic electrons, quantum optics):** red-team the models. Each paper states exactly which assumptions are load-bearing (Part I, Section 2; Part II, Sections 2–3 and 8). Finding a fatal flaw is a headline contribution, not an attack — and substantive contributions earn co-authorship on resulting papers under a written policy ([AUTHORSHIP.md](AUTHORSHIP.md)).
- **Numerics / simulation people:** the Boltzmann–Maxwell tier is the project's biggest open build — a real kinetic + EM solve to replace the reduced-order chain's calibration assumptions.
- **Engineers (THz, photonics, fab):** the bench protocol needs costing, equipment lists, and lab partnerships; the clock chain needs a pulsed-synthesis design.
- **Everyone else:** run the model chain and report your results in [REPLICATIONS.md](REPLICATIONS.md) (a reproduction report is a real contribution, especially when the numbers *don't* match); improve documentation; translate; or help build the community's tooling.

**Start here:**

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
2. Introduce yourself in [GitHub Discussions](https://github.com/ryoji-info/FableComputer/discussions).
3. Pick something from the [open issues](https://github.com/ryoji-info/FableComputer/issues) — or open one.

## Roadmap

The near-term arc: publish and harden the models → grow a reviewing community → establish transparent funding → cost and pre-register the bench experiment → run it. The live version, with what's done and what's next, is in [ROADMAP.md](ROADMAP.md).

## License and citation

- **Code** (`fable-model-chain/`, `fable-model-quantum/`, `fable-model-ternary/`, `fable-model-parametron/`, `fable-model-dualgate/`, `fable-model-driftgate/`): Apache License 2.0 — permissive, with an explicit patent grant that protects contributors and users.
- **Manuscripts, documentation, and figures:** CC BY 4.0.

The full scheme — including the license declared in advance for future hardware design files and the commitment never to tighten any of it — is in [LICENSING.md](LICENSING.md).

If you build on this work, please cite the manuscripts (see [CITATION.cff](CITATION.cff)) and say what you changed.

## Contact

- GitHub Discussions (preferred for anything project-related)
- Ryoji Furui — [github@ryoji.info](mailto:github@ryoji.info) · [www.ryoji.info](https://www.ryoji.info)
