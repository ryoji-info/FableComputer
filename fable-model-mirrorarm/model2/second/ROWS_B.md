# Rows of the second code, round 2, stage B, part B1 (Part VI's published quarter cell)

Made by `b_mk_rows.py` on 2026-12-24 06:31 from the row files themselves. All row files are in `model2\second\b_rows`.

## How a row file is laid out

As stage A's files (`ROWS.md`, first section), with these differences, because the cell is a quarter cell and not a mirrored arm:

- `Z[slot][read end] = [re, im]` is the phasor y at the drain, the closed right end of the cell, by the read of PLAN2.md, 1.5 (**the read that decides**), fitted over the carrier period that ends at the read end. y(t) = Im(Z exp(i w0 t)), t from the start of slot 0. `Z_plan` and `Z_part6` are the same rows with round 1's main read and with Part VI's y (density of the last grid cell minus h_ref).
- `Z_ends.left` is the same formula at the source end. It has no use here. `Z2_even` has none either.
- The bit of a slot sets the level of the S gate at the source, `Ss`: bit 0 -0.20, bit 1 +0.40 (`sets[...].levels`). The clock is the 1-THz voltage on the top gate `T`, in form P (`sets[...].form`), with the amplitude `clock`.
- `sets[...].J` is the drift, `R` the resistance in the path of the wave (0 here), `stack` the three distances (nm).
- `design`: "Part VI, design N" (no drift, clock 0.120) or "Part VI, design D" (drift 0.05975, clock 0.060).

17 slots; slot 0 is the warm-up slot and is not counted. Inputs of the slots 0 to 16 (Part VI, Appendix C):

- arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0
- arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0

Ports: difference Z_A - Z_B (SUM: size against the threshold) and sum Z_A + Z_B (CARRY and OR: projections on their axes).

Every set has one clock, the published one. Read end, axes and thresholds were frozen from the tuning rows (noise-free pair and 8 pairs) in `b_rows\choice_<set>.json` before any test row of the set was run.

## Seeds

    seed = 5,000,000,000 + 20,000,000 x S + 1,000,000 x kind + 10 x pair + (0 for arm A, 1 for arm B)

S: P6N-M 8, P6N-G 9, P6D-M 10, P6D-G 11. kind: 0 tuning, 1 test at scale 1. (Stage A used S = 0 to 7.)

## Which rows are where

| file | set | what | noise scale | clocks | pairs | rows | rows lost | seeds from ... to | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|
| `tune_P6N-M_01.json` | P6N-M | tune | 0 | 0.120 | 1 | 2 | 0 | - | da3b712ead2ac05b86de5f6239e19fa421aecdbb0b46b932473319a0a4c6f7a3 |
| `tune_P6N-M_01.json` | P6N-M | tune | 1 | 0.120 | 8 | 16 | 0 | 5160000000 ... 5160000071 | da3b712ead2ac05b86de5f6239e19fa421aecdbb0b46b932473319a0a4c6f7a3 |
| `tune_P6N-G_01.json` | P6N-G | tune | 0 | 0.120 | 1 | 2 | 0 | - | afd29287a461e144af016834c94f43644ae9b120588891f2f37f9e46e5845099 |
| `tune_P6N-G_01.json` | P6N-G | tune | 1 | 0.120 | 8 | 16 | 0 | 5180000000 ... 5180000071 | afd29287a461e144af016834c94f43644ae9b120588891f2f37f9e46e5845099 |
| `tune_P6D-M_01.json` | P6D-M | tune | 0 | 0.060 | 1 | 2 | 0 | - | eff85566a45c5e6a77f1a40c69b433f6db4708b892bd336bb7d3a173fc15429c |
| `tune_P6D-M_01.json` | P6D-M | tune | 1 | 0.060 | 8 | 16 | 0 | 5200000000 ... 5200000071 | eff85566a45c5e6a77f1a40c69b433f6db4708b892bd336bb7d3a173fc15429c |
| `tune_P6D-G_01.json` | P6D-G | tune | 0 | 0.060 | 1 | 2 | 0 | - | 440dfb105f24cc2164bffe5c8811ef5e631d54bae909afc15dcaa4d4e31a0815 |
| `tune_P6D-G_01.json` | P6D-G | tune | 1 | 0.060 | 8 | 16 | 0 | 5220000000 ... 5220000071 | 440dfb105f24cc2164bffe5c8811ef5e631d54bae909afc15dcaa4d4e31a0815 |
| `test_P6N-M_01.json` | P6N-M | test | 1 | 0.120 | 64 | 128 | 0 | 5161000000 ... 5161000631 | cb2a3a01d4542a25319384442b70c57178fcd5f1d3b547e0aeff1d4139f53609 |
| `test_P6N-G_01.json` | P6N-G | test | 1 | 0.120 | 64 | 128 | 0 | 5181000000 ... 5181000631 | 90d9e80bb632a352fe2d4f1ddef6d4766c106c0095c8ec9de38b451678a50674 |
| `test_P6D-M_01.json` | P6D-M | test | 1 | 0.060 | 64 | 128 | 0 | 5201000000 ... 5201000631 | 2b27452117932c4caeea4d696839bdf1616f37508873a65f82ee3e6d22631730 |
| `test_P6D-G_01.json` | P6D-G | test | 1 | 0.060 | 64 | 128 | 0 | 5221000000 ... 5221000631 | c1634df3a20e4c99380583c10568b68747b249365e1f38e810be9420b8c64a9e |

| frozen choice | SHA-256 | written |
|---|---|---|
| `choice_P6D-G.json` | 48fb3c66fef910488c7abfbaf5693077fb3797a2958479172fe039f894c6560a | 2026-12-24 06:26:15 |
| `choice_P6D-M.json` | 5a2e7fdc3cd9d317c5952b7fe6427a68cc8f4ad68da943d07860b8206186cb5d | 2026-12-24 06:26:15 |
| `choice_P6N-G.json` | 441221e5c5f23e4cd86e6379d453c128602edf5b07ca9f12b16a9773164d3538 | 2026-12-24 06:26:15 |
| `choice_P6N-M.json` | 8dec90ca1b4d13cb5d3938fc0ff67e0ae9bb5ccff8f2dc0787c91d7b8d56420f | 2026-12-24 06:26:15 |
