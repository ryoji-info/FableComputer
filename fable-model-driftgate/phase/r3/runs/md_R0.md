## R0. Regression (Part V's stored second-code result `va\va_circ_CKTEST_straight.json`; `code\va_regcmp.py`)

| when | result file | max abs dZ (relative) | max d umax | bad flags differing | steps |
|---|---|---|---|---|---|
| before any round-3 change (00:01) | `r3\runs\va_circ_CKTEST_K0a.json` | 9.0e-16 (3.2e-15) | 8.9e-16 | 0 | 188861 = 188861 |
| after the round-3 code changes (00:36) | `r3\runs\va_circ_CKTEST_K0b.json` | 9.0e-16 (3.2e-15) | 8.9e-16 | 0 | 188861 = 188861 |

Round 3 changed no file of Part V's code, nor p6core.py or r2core.py: the repair and everything else are in new modules
(CHANGES.md section 4). Level-function test: `r3\runs\t_r3edge.json`; EH against round 2's engine, bit for bit:
`r3\runs\t_r3chk.json`.

