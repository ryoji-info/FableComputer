### TC2: every new thing switched off: 34 stored rows of round 2 run again (17 slots, read ends 38.864, 42.864, 46.864)

| rows | largest difference of an output y | of the largest speed, the lowest density |
|---|---|---|
| A85-G-85, noise scale 0, 2 rows | 0.0e+00 | 0.0e+00, 0.0e+00 |
| A85-G-85, noise scale 1, 16 rows | 0.0e+00 | 0.0e+00, 0.0e+00 |
| A40-G-40, noise scale 1, 16 rows | 0.0e+00 | 0.0e+00, 0.0e+00 |

PASSED (the stored numbers have 12 decimals)

### TC3: held output of A85 at levels between the bits (no noise, third slot, read end 42.864, nominal clock)

| friction (ps), clock | lambda | y (re, im) | size | phase (deg) | u along the axis of the bits (-1 at bit 0, +1 at bit 1); across it | largest speed | lowest density |
|---|---|---|---|---|---|---|---|
| 0.85, 0.185 | 0.00 | -0.51706, -0.33476 | 0.6160 | -147.08 | -1.0000; -0.0000 | 0.3452 | 0.4679 |
| 0.85, 0.185 | 0.25 | -0.51303, -0.50013 | 0.7165 | -135.73 | -0.6871; -0.4399 | 0.3279 | 0.6249 |
| 0.85, 0.185 | 0.50 | -0.40317, -0.64957 | 0.7645 | -121.83 | -0.1171; -0.6434 | 0.3318 | 0.5590 |
| 0.85, 0.185 | 0.75 | -0.20930, -0.72044 | 0.7502 | -106.20 | +0.5366; -0.4809 | 0.3552 | 0.5184 |
| 0.85, 0.185 | 1.00 | -0.00915, -0.67778 | 0.6778 | -90.77 | +1.0000; -0.0000 | 0.3349 | 0.5095 |
| 0.40, 0.255 | 0.00 | -0.52574, -0.34456 | 0.6286 | -146.76 | -1.0000; +0.0000 | 0.3479 | 0.4878 |
| 0.40, 0.255 | 0.25 | -0.50710, -0.47252 | 0.6931 | -137.02 | -0.5286; -0.3978 | 0.3200 | 0.6608 |
| 0.40, 0.255 | 0.50 | -0.43264, -0.57045 | 0.7160 | -127.18 | +0.0470; -0.5118 | 0.2980 | 0.6089 |
| 0.40, 0.255 | 0.75 | -0.32460, -0.62191 | 0.7015 | -117.56 | +0.5955; -0.3536 | 0.2760 | 0.5775 |
| 0.40, 0.255 | 1.00 | -0.21196, -0.62269 | 0.6578 | -108.80 | +1.0000; +0.0000 | 0.2620 | 0.5670 |

### TC4, first part: outputs of the two bits for arms of another width (g_c = 0.5279 W0/W; no noise, third slot, read end 42.864)

| friction (ps) | width / W0 | g_c | bit 0: size, phase (deg) | bit 1: size, phase (deg) | difference of the two bits: size, phase | the same over the standard arm's | largest speed | lowest density |
|---|---|---|---|---|---|---|---|---|
| 0.85 | 1.0000 | 0.5279 | 0.6160, -147.08 | 0.6778, -90.77 | 0.6129, -34.03 | 1.0000 | 0.3452 | 0.4679 |
| 0.85 | 0.7912 | 0.6672 | 0.6091, -146.59 | 0.6708, -91.00 | 0.5993, -34.02 | 0.9779 | 0.3392 | 0.4731 |
| 0.85 | 1.2088 | 0.4367 | 0.6207, -147.42 | 0.6825, -90.62 | 0.6221, -34.03 | 1.0151 | 0.3491 | 0.4644 |
| 0.40 | 1.0000 | 0.5279 | 0.6286, -146.76 | 0.6578, -108.80 | 0.4193, -41.55 | 1.0000 | 0.3479 | 0.4878 |
| 0.40 | 0.7912 | 0.6672 | 0.6243, -146.53 | 0.6533, -108.99 | 0.4120, -41.58 | 0.9827 | 0.3412 | 0.4926 |
| 0.40 | 1.2088 | 0.4367 | 0.6315, -146.92 | 0.6607, -108.67 | 0.4242, -41.52 | 1.0117 | 0.3523 | 0.4844 |

### TC4, second part: thermal noise of the read at rest (no clock, noise scale 1; rms per quadrature; 34 rows, 35 reads per row, 1190 reads per value)

The width changes two things: the strength of every random term (sqrt(W0/W)) and the contact (g_c). To take them apart every row was run three times with the same random numbers: as the standard arm, as the arm of width W with the standard g_c (only the strength differs), and as the arm of width W with its own g_c.

| read | friction (ps) | bit | width / W0 | rms (linear value; ratio) | over the standard arm | the same with the standard g_c; sqrt(W0/W); ratio of the two | what the other g_c changes: rows (one deviation), linear theory |
|---|---|---|---|---|---|---|---|
| wall | 0.85 | 0 | 1.0000 | 0.006473 (0.006544; 0.989) | 1 | | |
| wall | 0.85 | 0 | 0.7912 | 0.007262 (0.007348; 0.988) | 1.1218 | 1.1234; 1.1242; 0.99927 | 0.9986 (0.0006), 0.9988 |
| wall | 0.85 | 0 | 1.2088 | 0.005896 (0.005957; 0.990) | 0.9107 | 0.9100; 0.9095; 1.00052 | 1.0008 (0.0004), 1.0008 |
| wall | 0.85 | 1 | 1.0000 | 0.005957 (0.006016; 0.990) | 1 | | |
| wall | 0.85 | 1 | 0.7912 | 0.006693 (0.006759; 0.990) | 1.1237 | 1.1240; 1.1242; 0.99977 | 0.9997 (0.0004), 0.9993 |
| wall | 0.85 | 1 | 1.2088 | 0.005419 (0.005474; 0.990) | 0.9098 | 0.9097; 0.9095; 1.00016 | 1.0001 (0.0003), 1.0004 |
| wall | 0.40 | 0 | 1.0000 | 0.006342 (0.006394; 0.992) | 1 | | |
| wall | 0.40 | 0 | 0.7912 | 0.007118 (0.007179; 0.992) | 1.1224 | 1.1238; 1.1242; 0.99965 | 0.9987 (0.0004), 0.9986 |
| wall | 0.40 | 0 | 1.2088 | 0.005774 (0.005821; 0.992) | 0.9105 | 0.9098; 0.9095; 1.00025 | 1.0008 (0.0003), 1.0009 |
| wall | 0.40 | 1 | 1.0000 | 0.005991 (0.006077; 0.986) | 1 | | |
| wall | 0.40 | 1 | 0.7912 | 0.006722 (0.006824; 0.985) | 1.1220 | 1.1240; 1.1242; 0.99981 | 0.9982 (0.0003), 0.9989 |
| wall | 0.40 | 1 | 1.2088 | 0.005456 (0.005531; 0.987) | 0.9108 | 0.9097; 0.9095; 1.00013 | 1.0012 (0.0002), 1.0007 |
| strip | 0.85 | 0 | 1.0000 | 0.006537 (0.006544; 0.999) | 1 | | |
| strip | 0.85 | 0 | 0.7912 | 0.007335 (0.007349; 0.998) | 1.1221 | 1.1235; 1.1242; 0.99931 | 0.9988 (0.0006), 0.9989 |
| strip | 0.85 | 0 | 1.2088 | 0.005953 (0.005956; 0.999) | 0.9106 | 0.9100; 0.9095; 1.00049 | 1.0006 (0.0004), 1.0007 |
| strip | 0.85 | 1 | 1.0000 | 0.005938 (0.006081; 0.976) | 1 | | |
| strip | 0.85 | 1 | 0.7912 | 0.006672 (0.006833; 0.976) | 1.1236 | 1.1240; 1.1242; 0.99983 | 0.9996 (0.0004), 0.9994 |
| strip | 0.85 | 1 | 1.2088 | 0.005402 (0.005533; 0.976) | 0.9098 | 0.9097; 0.9095; 1.00012 | 1.0002 (0.0003), 1.0003 |
| strip | 0.40 | 0 | 1.0000 | 0.006287 (0.006342; 0.991) | 1 | | |
| strip | 0.40 | 0 | 0.7912 | 0.007056 (0.007121; 0.991) | 1.1224 | 1.1238; 1.1242; 0.99965 | 0.9988 (0.0004), 0.9987 |
| strip | 0.40 | 0 | 1.2088 | 0.005724 (0.005773; 0.991) | 0.9104 | 0.9098; 0.9095; 1.00025 | 1.0007 (0.0003), 1.0009 |
| strip | 0.40 | 1 | 1.0000 | 0.005946 (0.006061; 0.981) | 1 | | |
| strip | 0.40 | 1 | 0.7912 | 0.006671 (0.006807; 0.980) | 1.1219 | 1.1241; 1.1242; 0.99984 | 0.9981 (0.0003), 0.9990 |
| strip | 0.40 | 1 | 1.2088 | 0.005416 (0.005516; 0.982) | 0.9108 | 0.9096; 0.9095; 1.00012 | 1.0013 (0.0002), 1.0007 |

Standard g_c against sqrt(W0/W) within 3 %: True. All values within 3 % + 2 deviations (one deviation 0.0145) of the linear value: True.

### TC5, first part: the strip read at the clock 0.002 (per unit clock: size, phase in degrees), third slot, read end 42.864

| friction (ps) | bit | direct linear solution | rows, normal grid: difference of the phasor | rows, twice the cells: difference | linear answer of the code's own step on the normal grid: difference |
|---|---|---|---|---|---|
| 0.85 | 0 | 2.8387, -142.54 | 2.8518, -142.86; 0.72 % | 2.8444, -142.71; 0.36 % | 0.74 % |
| 0.85 | 1 | 2.7809, -80.99 | 2.8560, -81.06; 2.70 % | 2.8178, -81.09; 1.34 % | 2.71 % |
| 0.40 | 0 | 1.9993, -142.46 | 2.0102, -142.59; 0.59 % | 2.0045, -142.54; 0.29 % | 0.59 % |
| 0.40 | 1 | 1.9273, -103.80 | 1.9594, -103.82; 1.67 % | 1.9432, -103.85; 0.83 % | 1.67 % |

The two bits together (difference of the two phasors, per unit clock): 0.85 ps: direct 2.8757, rows 2.9311 (+1.93 %), twice the cells 2.9003 (+0.86 %); 0.40 ps: direct 1.3018, rows 1.3187 (+1.30 %), twice the cells 1.3092 (+0.57 %).

### TC5, second part: the strip read against the wall read of the same rows (arm A85S, third slot, read end 42.864)

| friction (ps) | clock | bit | strip: size, phase | wall: size, phase | strip over wall: size, phase | on twice the cells: strip over wall |
|---|---|---|---|---|---|---|
| 0.85 | 0.002 | 0 | 0.0057, -142.86 | 0.0058, -142.99 | 0.9905, 0.13 | 0.9905, 0.13 |
| 0.85 | 0.002 | 1 | 0.0057, -81.06 | 0.0058, -81.22 | 0.9891, 0.16 | 0.9891, 0.16 |
| 0.85 | 0.260 | 0 | 0.5697, -148.84 | 0.5748, -148.94 | 0.9911, 0.10 | 0.9906, 0.09 |
| 0.85 | 0.260 | 1 | 0.6122, -90.90 | 0.6171, -90.83 | 0.9920, -0.07 | 0.9927, -0.09 |
| 0.40 | 0.002 | 0 | 0.0040, -142.59 | 0.0041, -142.84 | 0.9905, 0.25 | 0.9905, 0.25 |
| 0.40 | 0.002 | 1 | 0.0039, -103.82 | 0.0040, -104.11 | 0.9891, 0.30 | 0.9891, 0.30 |
| 0.40 | 0.375 | 0 | 0.5809, -151.71 | 0.5860, -151.95 | 0.9913, 0.24 | 0.9909, 0.23 |
| 0.40 | 0.375 | 1 | 0.6065, -112.60 | 0.6114, -112.84 | 0.9919, 0.24 | 0.9925, 0.23 |

- 0.85 ps, clock 0.002: difference of the two bits 0.00586 (strip), 0.00592 (wall): the strip read is 1.0 % smaller.
- 0.85 ps, clock 0.260: difference of the two bits 0.57359 (strip), 0.57999 (wall): the strip read is 1.1 % smaller.
- 0.40 ps, clock 0.002: difference of the two bits 0.00264 (strip), 0.00266 (wall): the strip read is 0.9 % smaller.
- 0.40 ps, clock 0.375: difference of the two bits 0.39809 (strip), 0.40146 (wall): the strip read is 0.8 % smaller.

### TC5, third part: card against processor, rows with every new thing (strip, shortened clock, width, levels between the bits that change, noise), 62 time units

| row | largest difference of a recorded number | of the state at the end | of the strip read, of the wall read | cells of the extremes the same |
|---|---|---|---|---|
| 0.85 ps, width 1.2088, lambda 0.30 to 0.85, noise scale 1 | 1.0e-14 | 3.3e-15 | 2.0e-16, 4.2e-16 | 1.0000 of the blocks |
| 0.85 ps, width 0.7912, lambda 1.00 to 0.15, noise scale 2 | 1.0e-14 | 4.2e-15 | 6.9e-16, 7.7e-16 | 1.0000 of the blocks |
| 0.40 ps, width 1.2088, lambda 0.55 to 0.00, noise scale 1 | 6.8e-15 | 3.2e-15 | 5.6e-16, 4.6e-16 | 1.0000 of the blocks |
| 0.40 ps, width 0.7912, lambda 0.00 to 0.70, noise scale 1 | 7.1e-15 | 2.7e-15 | 2.3e-16, 3.3e-16 | 1.0000 of the blocks |

PASSED (limit 1e-9)
