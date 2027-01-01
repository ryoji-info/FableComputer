### (i) Rows of Part VII's sets HS-85 and HS-40 again (kind P, g = 1 in every slot)

| friction (ps) | precision | noise scale | arm rows | largest difference of an output y (all slots, three read ends) | root mean square difference, read end 42.864 | largest speed, lowest density |
|---|---|---|---|---|---|---|
| 0.85 | double | 0 | 4 | 0.0e+00 | 0.0e+00 | 5.6e-16, 1.6e-15 |
| 0.85 | double | 1 | 4 | 0.0e+00 | 0.0e+00 | 5.3e-05, 5.0e-04 (looked at every 8th step only) |
| 0.85 | double | 2 | 4 | 0.0e+00 | 0.0e+00 | 9.8e-04, 7.7e-04 (looked at every 8th step only) |
| 0.85 | single | 0 | 4 | 1.7e-06 | 1.3e-06 | 5.8e-07, 1.8e-06 |
| 0.85 | single | 1 | 4 | 2.1e-06 | 1.6e-06 | 5.3e-05, 5.0e-04 (looked at every 8th step only) |
| 0.85 | single | 2 | 4 | 2.1e-06 | 1.3e-06 | 9.8e-04, 7.7e-04 (looked at every 8th step only) |
| 0.40 | double | 0 | 4 | 0.0e+00 | 0.0e+00 | 8.9e-16, 1.3e-15 |
| 0.40 | double | 1 | 4 | 0.0e+00 | 0.0e+00 | 2.9e-04, 5.1e-04 (looked at every 8th step only) |
| 0.40 | double | 2 | 4 | 0.0e+00 | 0.0e+00 | 3.4e-04, 1.3e-02 (looked at every 8th step only) |
| 0.40 | single | 0 | 4 | 1.4e-06 | 1.1e-06 | 5.3e-07, 5.4e-07 |
| 0.40 | single | 1 | 4 | 1.5e-06 | 1.1e-06 | 2.9e-04, 5.1e-04 (looked at every 8th step only) |
| 0.40 | single | 2 | 4 | 1.5e-06 | 1.1e-06 | 3.4e-04, 1.3e-02 (looked at every 8th step only) |

### The fast program against cell4.py's own array version with the clock factor (six rows: both kinds, held and changing levels, g = 1, -1, 0, 0.35, -0.6, noise scales 0, 1, 2; 1.3 slots)

| friction (ps) | arm length | precision | steps | largest difference of h, p, P at the end | of the strip record | of the outputs y | speed, density | seconds: cell4, cell8 |
|---|---|---|---|---|---|---|---|---|
| 0.85 | +2 % | double | 67232 | 1.1e-14, 6.4e-15, 5.8e-16 | 3.6e-15 | 1.3e-15 | 9.4e-16, 8.9e-16 | 170, 26 |
| 0.85 | +2 % | single | 67232 | 1.9e-05, 1.0e-05, 6.4e-07 | 4.6e-06 | 1.9e-06 | 6.9e-07, 2.8e-06 | 170, 19 |
| 0.40 | -2 % | double | 67232 | 4.9e-15, 3.9e-15, 4.3e-16 | 2.6e-15 | 6.9e-16 | 1.2e-15, 1.0e-15 | 198, 30 |
| 0.40 | -2 % | single | 67232 | 6.6e-06, 4.3e-06, 5.0e-07 | 4.5e-06 | 1.4e-06 | 6.9e-07, 2.0e-06 | 198, 22 |

### (iii) The step on the normal and on the fine grid (four arm states held, g = 1, mean of three counted slots, no noise)

| friction (ps) | cells, steps per half period | step | angle (deg) | zero-high: along, across | zero-low: along, across | largest speed, lowest density |
|---|---|---|---|---|---|---|
| 0.85 | 518, 1751 | 0.57354 | -33.550 | +0.0e+00, +0.0e+00 | +0.0e+00, +0.0e+00 | 0.3342, 0.4881 |
| 0.85 | 1036, 3502 | 0.57063 | -33.356 | +0.0e+00, +0.0e+00 | +0.0e+00, +0.0e+00 | 0.3344, 0.4897 |
| | fine over coarse | 0.99493 | +0.194 | | | |
| 0.40 | 518, 1751 | 0.39800 | -45.586 | +0.0e+00, +0.0e+00 | +0.0e+00, +0.0e+00 | 0.3535, 0.4797 |
| 0.40 | 1036, 3502 | 0.39621 | -45.480 | +0.0e+00, +0.0e+00 | +0.0e+00, +0.0e+00 | 0.3538, 0.4799 |
| | fine over coarse | 0.99551 | +0.107 | | | |
