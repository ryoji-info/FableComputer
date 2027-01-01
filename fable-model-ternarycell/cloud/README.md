# The author's cloud tasks

The author ran three Claude tasks in the cloud that belong to this Part. Their programs, stored outputs and records are here because the author let them into this package on 28 December 2026. **They are the starting point of the study, and claims that it checked. They
are not its results.** Every figure in them is the cloud task's own. What the study found when it checked them is in the reports named below, and in the paper's Appendix D.3.
(Two additions to the paper were drafted in later cloud tasks, on 30 and 31 December 2026. Their drafts are not in the package; `PROVENANCE.md`, "The arithmetic of two additions to the paper", says what was made of them.)

| | what the task was | what is here | who checked it, and what came out |
|---|---|---|---|
| 1 | **a first model of the ternary cell**, made in the early morning of 27 December 2026, Japan time, with one program for the rows (Part VII's design program with a clock factor), Part VII's kinetic program for the hot cell, and an ideal reader | `part8-cloud-model/`: its programs and stored outputs | `model/design/REPORT.md`, Section 2 (cells and rows), `model/physics/REPORT.md`, P1 (kinetic runs), `model/arch/REPORT.md` (counts). All 21 numbers that were made again came out the same, and so did the kinetic results. One statement did not hold as it stood: its "0 wrong of 4,000 rows" were drawn from a pool that holds 45 independent rows |
| 2 | **a task on Part IV's pumped pair as the reader of an arm** (26 to 27 December 2026, Japan time, by the head of its record), with a second program in which a pair and a kinetic arm run together | `RTD_PAIR_RECORD.md`, the record that the task sent; `part8-cloud-rtd-pair/`: its programs and stored outputs | `model/pump/REPORT.md`, Table 1. It came out again wherever it could be tested, with two shifts: the pair is about 10 times as noisy as an arm and not 13 to 15 times, and the lower noise at a stronger pump belongs to the task's own timing. Its counts with noise in the joined program were not repeated |
| 3 | **a task on a read by light** (27 December, by its record), of which only the record came to the study's computer | `PHOTONIC_READ_RECORD.md` | `model/photon/REPORT.md`. 18 of 19 statements of its arithmetic came out again; it had not looked at reads of many slots |

**The dates.** The files of the first task have stamps from 15:54 to 17:48 on 26 December, by the clock of the cloud machine, whose time zone they do not name. If that clock ran at Coordinated Universal Time, they were written from 00:54 to 02:48 on 27 December, Japan time; at 03:08 they reached the study's computer.
For the second task the date is the one at the head of its record, in Japan time. The stamps of its files seem to be times of copying: 84 of the 322 have one and the same minute, and 236 another. They run from 14:45 on 26 December to 08:12 on 27 December; if that is Coordinated Universal Time too, it was 23:45 to 17:12 in Japan, which fits the record.
Some programs here, the study's plan and the first lines of the study's copies say "26 December" or "26 and 27 December": the first goes by the cloud machine's clock, the second mixes the two.

## What is in the two folders

| folder | what |
|---|---|
| `part8-cloud-model/model/` | `tern3.py` (Part VII's design program with the clock factor); `t0_check.py`, `s1_free.py`, `s1_read.py`, `s1b_trim.py`, `s2_noise.py`, `s2_read.py`, `s3_sign.py` (cells and rows with it); `kin_gate.py`, `k0_check.py`, `k1_read.py`, `k2_row.py` (kinetic runs), `quad_standin.py`; `u1_unit.py` (arithmetic of a unit); `out/`: what they wrote and printed |
| `part8-cloud-model/scripts/` | `counts.py` (cells, reads, power of the first design), `lincell.py`, `linmap.py` (small waves); their outputs stand one folder up |
| `part8-cloud-rtd-pair/rtd-pair/runs-rtd/` | a pair alone, seeded by the read of one arm: `scripts/pairread.py`, `second_read.py`, `latch.py`, `latch_static.py`, `table.py`; `out/` |
| `part8-cloud-rtd-pair/rtd-pair/runs-joint/` | a pair and a kinetic arm stepped together: `scripts/joint.py`, `a1.py`, `b1.py` and small programs; `out/` |

The names of the folders are those of the study. Programs of `model/arch/`, `model/design/`, `model/physics/`, `model/pump/` and `model/photon/` read files here, so do not rename them. The programs that the study itself ran are copies in its own folders (`model/design/cloudcheck/cl_*.py`, `model/physics/cl_*.py`, `model/pump/cl_*.py`,
`model/pump/joint8.py`); their first lines name the original and what was changed.

## To run one

    python cloud/part8-cloud-model/scripts/counts.py                                                      # numpy; under 1 s; prints counts.out again
    python cloud/part8-cloud-rtd-pair/rtd-pair/runs-joint/scripts/hs.py 0.85 16                              # PyTorch, scipy; 69 s; prints out/hs_85.txt again

The joined program takes Part VII's kinetic modules from `model/pump/p7arm/` and Part IV's package from beside this one; other places can be given in the environment variables `FC_ARM` and `FC_PKG`. Both were run on 31 December 2026 from a copy of this package: but for the run time every printed digit is that of the stored output.

## What was changed, and what is not here

- The tasks ran on another computer, under a path that names no person. In these files that path is replaced by a relative one (79 files), a channel's name is left out of `part8-cloud-rtd-pair/README.txt` (marked there), and each of the two records got two notes in square brackets. Nothing else differs from what the
  study received; `CHANGES_FROM_THE_STUDY.md`, Section 2.1, has the proof.
- **Left out:** the notes and hand-over files of the tasks (`working-notes.md`, `HANDOVER.md`), because they hold identifiers of the tasks, and the archives in which the files came. `README.txt` and some programs name these notes.
- `runs-joint/out/table2.txt` has two lines for 0.40 ps at its end that `table2.py` as it stands here does not print.
