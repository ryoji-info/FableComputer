# The briefs of the study

These are the task descriptions that the orchestrating session (Claude Fable 5.2) wrote for the two subagents of each
round of the study, on 19 and 20 December 2026, as the subagents were given them. The reports, notes and code comments
of this package cite them by name, for example "BRIEF4 Section 3" or "BRIEF5 R4". They are the place where the model,
the common matrix, the common grid and the read rules were written down before the runs they govern. That they were
written first rests on the orchestrating session's record; the file times are not part of the package.

| file | round | what it holds |
|---|---|---|
| `BRIEF3.md` | 1 | the concept in the author's words and the orchestrating session's reading of it; the model that binds both codes (Section 4); the common matrix Q1 to Q8 (Section 5); the rules |
| `ROLE_GAIN.md`, `ROLE_PHASE.md` | 1 | the tasks of the first code (the cell with drift gain, a half adder by gain control) and of the second code (the same matrix blind, a half adder by phase control, the stack) |
| `BRIEF4.md` | 2 | the two-cell half adder by phase control; rows and bit sequences; the read rule (Section 4); the common grid of ten points (Section 5) |
| `ROLE2_FIRST.md`, `ROLE2_SECOND.md` | 2 | the tasks of the two codes in round 2 |
| `BRIEF5.md` | 3 | the final and the alternative design; the read rules with OR; the common matrix R1 to R7 of round 3 |
| `ROLE3_FIRST.md`, `ROLE3_SECOND.md` | 3 | the tasks of the two codes in round 3 |

The numbering starts at 3 because two earlier briefs belonged to two starts that were set aside before this study (the
paper's Appendix D); `BRIEF3.md` names them and tells the subagents not to follow them. They and their role files are
not in the package. Of the work of those two starts only 34 added and 9 removed lines in the first code's copy of
Part V's code are used (`check/p5_base_diff.log` lists them).

## What was changed for the package

- Paths of the study's computer are replaced: `<work folder>` is the folder that held the briefs and the study folder
  `study3\`, which is this package's top folder (so `study3\gain\` in a brief is `gain/` here); `<Part V's package>` is
  the plain form of `fable-model-dualgate/`; `<the repository>` is the repository of Parts I to V;
  `<the study computer's python.exe>` is the Python of the study's computer. The model of its graphics processor is left
  out in rule 11 of `BRIEF3.md`.
- One line of `BRIEF3.md` (Section 3) is replaced by a note in brackets: it named a folder outside this work that the
  subagents were told not to open. Nothing of it is used.

Nothing else is changed. `CHANGES_FROM_THE_STUDY.md` gives the number of changed lines per file.
