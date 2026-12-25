# R1: is common/noise_sizes.json right?

**Yes. The table is right. The sizes in plan_values.json can be used as they stand.** (12:05, 23 December 2026)

Checked with my own program `noise_check.py` (output `noise_check.log`, `noise_check.json`). It imports nothing from the programs that made the table.

| what | largest distance from the file, over all 20 sets |
|---|---|
| contact value of each bit, R x 0.80^(-a) and R x 1.40^(-a) | 0 |
| sigma_T (thermal noise, 353 K, 1 um, both bits) | 0.02 % |
| k_lin (answer to Part VI's source noise, both bits) | 0.000001 % |
| A_n / A_n(0) of rule B | 0.02 % |
| the sizes in plan_values.json (first and second code, 8 sets) | 0.016 % |

How it was checked:

1. The linear cell at rest was solved a second way: two equations of first order, integrated through the cell with a Runge-Kutta method. Halving the steps changes the answers by at most 4e-7.
   From it came k_lin and, with the fluctuation-dissipation theorem, sigma_T.
2. sigma_T was also computed in the time domain, from "every degree of freedom holds k T/2", without impedances and without a frequency integral. Bits, contacts: 0, 20, 57.2, 100, 150, 200, 65 with the exponent 0.5, 150 with the exponent 0.26.
   The two ways agree within 0.03 %. The ratios sigma_T(R)/sigma_T(0) agree within 0.012 %.

What the table does not say (none of it is an error of the table):

- The sizes are matched for the mean square over both bit states. For one bit state alone rule B gives a little more or less than the thermal noise of that state:

| set | rule B over thermal noise, bit 0 | bit 1 |
|---|---|---|
| 0 | 1.02 | 0.98 |
| 20 | 1.05 | 0.95 |
| 57.2 | 1.06 | 0.94 |
| 100 | 1.06 | 0.93 |
| 150 | 1.07 | 0.92 |
| 200 | 1.07 | 0.92 |
| 65, exponent 0.5 | 0.98 | 1.02 |
| 150, exponent 0.26 | 1.03 | 0.98 |

- k_lin is taken with the reading 'half' of the stress at the wall. That is what the density form gives without drift. The other two readings change the ratio by at most 1.2 % ('dens' up, 'pres' down).
- The sizes are matched at rest and without drift. What the clock and the drift change is R5 (REPORT.md, later).
