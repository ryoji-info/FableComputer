# For the paper: the blind recount of the second code (round 1)

Label: *in-model, one program (the second code)*, recounted. "In-model, two codes" only after the first code's recount and the comparison of the two.
Written on 27 December 2026.

## Text (could stand in the method section; under 300 words)

**The second code was counted twice.** A second reader was written from the plan alone. It counted every read again from the stored outputs of 24,576 arm rows, and
its result was stored before the first count was opened. No count differs: 2,261 whole numbers were compared, among them the wrong reads of every set, every row length and both noise levels.
Of 3,425 other numbers 20 differ. They belong to one derived quantity, the error that two-bit inputs would make without the measured table of burst sizes, and they differ by at most
0.0033 thirds of a step. The two readers had taken that table on slightly different axes.

**The rows were checked, too.** The weights, inputs, lengths and random seeds of every row were drawn again from the plan's rules and are the stored ones. No seed was used twice.
Every arm gives the output that its label says, within the noise. A sample of 775 arm rows, taken from all engines of the code, was run again. All came out the same to the last stored digit, also the four rows that the code had lost at twice the
thermal noise.

**What a recount does not show.** It tests rows, reads and counts. It does not test the model or the scheme of the code. For that there is the first code.

## Claims, labels, sources

Folder of all sources: `model\recount_second`.

| # | claim | label | source file and key |
|---|---|---|---|
| 1 | All counts of the second code agree with the recount (2,261 whole numbers and words, 0 differ) | in-model, one program, recounted | `compare8_second.json`: `whole`, `differences` |
| 2 | 20 of 3,425 real numbers differ, at most 0.0033 thirds of a step, cause known | the same | `compare8_second.json`: `real`, `differences`; `cause_checks.json`: `without_table` |
| 3 | The recount was stored (09:59:23) before the driver's files were opened (10:03:04) | record | `notes.md`; SHA-256 of `recount8_second.json` there |
| 4 | Trits, inputs, lengths, clock factors and seeds of all 24,576 rows are right; 22,400 noisy rows have 22,400 different seeds | check | `checks8_rows.json`: `tests` |
| 5 | Every arm gives the output of its label: within 0.0024 steps without noise, 0.075 at scale 1, 0.151 at scale 2 | check | `checks8_more.json`: `single_arms` |
| 6 | 775 arm rows run again with their own engines, largest difference 0 in the 12 stored decimals | check | `rerun8_result.json`: `results` |
| 7 | Rows of 16 cells: no wrong read in 5,120 at thermal noise (plain) and in 3,072 with parity; in 2,526 and 1,528 at twice the noise. 34 more reads at twice the noise and 0.40 ps were spoiled by lost rows | in-model, one program, recounted | `recount8_second.json`: `sets[R-*, S-SG-*].per_K[K=16].tests` |
| 8 | Rows of 64 cells at thermal noise: 0 of 768 with parity; plain 0 of 640 (0.85 ps) and 3 of 640 (0.40 ps) | the same | the same, `K=64` |
| 9 | Unequal arms, 16 cells: plain 4 and 15 of 512 wrong, parity 0; 32 cells: 14 and 27 of 256, parity 0 | the same | `recount8_second.json`: `U.counted[].per_K` |
| 10 | Two bits, 16 cells: signed digits with parity 0 of 512 each, plain 4 and 26; digits from zero 5 and 6 of 256 | the same | `sets[B2-*].per_K[K=16].tests` |
| 11 | One slot per activation, 16 cells: 30.4 and 27.7 dB with noise, 70.3 and 66.7 dB without | the same | `sets[A8-*].per_K[K=16]` |
| 12 | F of the plan's definition at 16 cells rests on 64 or 32 reads and scatters: 6.8, 8.8, 8.5 and 7.6, 7.0, 5.2; from the test reads 8.6, 8.2, 8.5 and 6.2, 5.9, 6.1 | the same | `sets[].per_K[K=16].F_plain`, `tests[0].rms_v_minus_c` |

If the paper says that a set "works", it should say that a lost row counts at thermal noise only. At twice the noise and 0.40 ps two rows each were lost in the sets R-SG-40 and R-OO-40.
