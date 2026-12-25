# Check of lane D of round 2 ("gain"): report of the independent checker

First form: 24 December 2026, 12:30 JST. The work started at 12:16 JST. This report is kept current; what is still open is marked OPEN.

## Verdicts

1. No closed pumped cell has gain to spare under graphene's own law, and Part V's cell passes its onset only through the rule for the held middle: OPEN.
2. The pumped cell with the next gate as load gives 0.80 without pump and 3.0 with pump: OPEN.
3. The electrical stage: smallest gain 0.85 (0.65 when every stage inverts), and 1.0 with a noise of five times the read noise: OPEN.

## My programs and their tests (nothing from lane D)

| Test | Result | Log |
|---|---|---|
| Algebra of law G | passed: flow and B come from one energy (1e-10); my closed form of the wave speeds on a flow fits the 3 x 3 system (2e-10) | logs\t0_algebra.log |
| Uniform channel, formula alone | passed: +0.1594, +0.3225, +0.4933 per ps at 0.1, 0.2, 0.3 of the Fermi velocity (round 1's P3: +0.159, +0.323, +0.493); constant mass +0.3162, +0.6247, +0.9177 (P3: +0.316, +0.625, +0.918) | logs\t0_algebra.log |
| Uniform channel, program tdg2.py against the formula | passed: largest difference 0.0002 per ps, for both laws, with and without friction and viscosity, at the densities 1.0 and 1.5 | logs\t1c_channel.log |
| Small wave | passed: law M and law G agree to five digits; -0.7630, -0.8573, -0.6684 per ps against the exact -0.7631, -0.8574, -0.6691 of round 1 (those with a sharp step of the stiffness) | logs\t1_b_smoke.log |
| Second harmonic, plan's T4 | passed: law G within 0.1 % of design\law_reference.json at the clock voltages 0.002 to 0.14 (0.9138 against 0.9139 at 0.020; 0.7068 against 0.7065 at 0.060); law M within 0.5 % up to 0.10 | logs\t1_d.log |
| Law M, run B's cell | OPEN (running) | logs\t1_a.log |

## Not done

(to be written at the end)

## Rule breaks

(to be written at the end)
