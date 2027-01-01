### The card's single-precision engine against its double-precision engine: the same arm rows with the same random numbers (steps of T0, counted slots, three read ends)

| friction (ps) | noise scale | arm rows | values | largest difference | root mean square | mean (real, imaginary part) | rows lost: double, single | largest difference of the time of a loss | speed, density |
|---|---|---|---|---|---|---|---|---|---|
| 0.85 | 1 | 416 | 19968 | 1.5e-07 | 7.2e-08 | -1.7e-10, -1.1e-09 | 0, 0 | - | 2.1e-07, 2.8e-07 |
| 0.85 | 2 | 256 | 12288 | 1.5e-07 | 7.2e-08 | -6.8e-11, -5.0e-10 | 0, 0 | - | 1.6e-07, 7.4e-07 |
| 0.40 | 1 | 512 | 24576 | 9.4e-08 | 4.5e-08 | -2.9e-11, -2.2e-11 | 0, 0 | - | 1.8e-07, 2.3e-07 |
| 0.40 | 2 | 256 | 12288 | 1.0e-07 | 4.4e-08 | -2.2e-10, -3.1e-10 | 0, 0 | - | 1.7e-07, 1.5e-06 |

1440 rows of 17 slots in 62.1 s: 0.043 s per arm row (single precision).
