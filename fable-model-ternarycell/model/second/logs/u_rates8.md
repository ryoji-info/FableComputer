### Unequal arms: the rate of wrong reads from the table of (a) and the noise (an addition; arithmetic, not a count)

Lengths with a standard deviation of 1.0 %, no trim, thermal noise. In brackets: counted reads and wrong reads of sets U-85 and U-40.

| friction (ps) | K | fixed error, noise (root mean square, steps) | nearest count: rate; expected in the counted reads (found) | parity: rate; expected (found) |
|---|---|---|---|---|
| 0.85 | 1 | 0.041, 0.015 | below 1e-10; 0 (0 of 8192) | below 1e-10; 0 (0 of 8192) |
| 0.85 | 4 | 0.083, 0.030 | 6.6e-09; 1.3e-05 (0 of 2048) | below 1e-10; 0 (0 of 2048) |
| 0.85 | 8 | 0.117, 0.042 | 5.5e-05; 0.056 (0 of 1024) | below 1e-10; 0 (0 of 1024) |
| 0.85 | 16 | 0.165, 0.059 | 0.0043; 2.2 (4 of 512) | 1.1e-08; 5.9e-06 (0 of 512) |
| 0.85 | 32 | 0.233, 0.084 | 0.044; 11 (14 of 256) | 5.5e-05; 0.014 (0 of 256) |
| 0.85 | 64 | 0.330, 0.118 | 0.15 | 0.0043 |
| 0.40 | 1 | 0.048, 0.020 | below 1e-10; 0 (0 of 8192) | below 1e-10; 0 (0 of 8192) |
| 0.40 | 4 | 0.096, 0.040 | 8.2e-07; 0.0017 (0 of 2048) | below 1e-10; 0 (0 of 2048) |
| 0.40 | 8 | 0.136, 0.057 | 0.00066; 0.67 (2 of 1024) | below 1e-10; 0 (0 of 1024) |
| 0.40 | 16 | 0.193, 0.080 | 0.016; 8.4 (15 of 512) | 1.4e-06; 0.00072 (0 of 512) |
| 0.40 | 32 | 0.272, 0.113 | 0.09; 23 (27 of 256) | 0.00069; 0.18 (0 of 256) |
| 0.40 | 64 | 0.385, 0.160 | 0.23 | 0.017 |

The rates take the cells of a row as independent and the noise as normal; they are worked out from the characteristic function of the sum. 400,000 rows drawn as the plan draws them give the same within their error where the rate is above 1e-5 (`u_rates8.json`, `rate_plain_drawn`, `rate_parity_drawn`). The lengths end at 2 % in the plan's distribution. With lengths that can be further off, the small rates would be larger.
