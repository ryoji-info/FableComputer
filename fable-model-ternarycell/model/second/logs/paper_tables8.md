**Table A. Rows of equal arms with full bursts: wrong reads.** With the sign input: wrong with parity / wrong with the nearest count, of the reads. With bursts on or off: nearest count.

| weights, input | friction time (ps) | step | spread of one cell (steps) | 16 cells, thermal noise | 16 cells, twice the noise | 64 cells, thermal noise | 64 cells, twice the noise |
|---|---|---|---|---|---|---|---|
| held, sign of the burst | 0.85 | 0.5735 | 0.0147 | 0 / 0 of 1,024 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 5 of 128 |
| held, sign of the burst | 0.40 | 0.3980 | 0.0201 | 0 / 0 of 1,024 | 0 / 0 of 504 | 0 / 2 of 256 | 0 / 14 of 120 |
| held, burst on or off | 0.85 | 0.5735 | 0.0152 | 0 of 1,024 | 0 of 512 | 0 of 256 | 8 of 128 |
| held, burst on or off | 0.40 | 0.3980 | 0.0213 | 0 of 1,024 | 0 of 486 | 1 of 256 | 14 of 114 |
| new in every slot, sign of the burst | 0.85 | 0.5732 | 0.0149 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 0 of 128 | 0 / 0 of 64 |
| new in every slot, sign of the burst | 0.40 | 0.3975 | 0.0204 | 0 / 0 of 512 | 0 / 0 of 256 | 0 / 0 of 128 | 0 / 4 of 64 |

Four arm rows were lost at twice the noise and 0.40 ps, none at thermal noise; the reads that hold them are left out.

**Table B. Unequal arms and two bits per slot, thermal noise: wrong reads** (wrong with parity / wrong with the nearest count, of the reads; digits from zero: nearest count).

| what | friction time (ps) | 4 cells | 8 cells | 16 cells | 32 cells |
|---|---|---|---|---|---|
| arms of unequal length (1.0 %), sign input | 0.85 | 0 / 0 of 2,048 | 0 / 0 of 1,024 | 0 / 4 of 512 | 0 / 14 of 256 |
| the same | 0.40 | 0 / 0 of 2,048 | 0 / 2 of 1,024 | 0 / 15 of 512 | 0 / 27 of 256 |
| two bits, digits -3, -1, +1, +3 | 0.85 | 0 / 0 of 2,048 | 0 / 0 of 1,024 | 0 / 4 of 512 | - |
| the same | 0.40 | 0 / 0 of 2,048 | 0 / 4 of 1,024 | 0 / 26 of 512 | - |
| two bits, digits 0, 1, 2, 3 | 0.85 | 0 of 1,024 | 0 of 512 | 5 of 256 | - |
| the same | 0.40 | 0 of 1,024 | 5 of 512 | 6 of 256 | - |
