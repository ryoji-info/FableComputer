### All sets

| set | arm | law | friction (ps) | chosen clock, nominal clock | clock | wave for unequal bits | smaller F of SUM and CARRY: tuning; test | noise-free pair: largest speed, lowest density | wrong SUM / CARRY / OR at scale 1 (rows lost) | at scale 2 (rows lost) | works |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M220-M-85 | M220 | M | 0.85 | 0.140, 0.140 | 0.140 (nominal and own choice) | 0.1361 | 7.52; 7.56 | 0.2836, 0.547 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| MC2-M-85 | MC2 | M | 0.85 | 0.150, 0.130 | 0.130 (nominal) | 0.2312 | 13.40; 12.93 | 0.2761, 0.533 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| MC2-M-85 | MC2 | M | 0.85 | 0.150, 0.130 | 0.150 (own choice) | 0.2499 | 14.81; 13.49 | 0.3112, 0.512 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) |  |
| M220-G-85 | M220 | G | 0.85 | 0.140, 0.140 | 0.140 (nominal and own choice) | 0.2508 | 13.38; 13.39 | 0.3122, 0.496 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| MC2-G-85 | MC2 | G | 0.85 | 0.190, 0.190 | 0.190 (nominal and own choice) | 0.3220 | 20.74; 21.89 | 0.3051, 0.455 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| A85-G-85 | A85 | G | 0.85 | 0.185, 0.185 | 0.185 (nominal and own choice) | 0.6123 | 37.23; 34.15 | 0.3482, 0.467 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| A40-G-40 | A40 | G | 0.40 | 0.255, 0.255 | 0.255 (nominal and own choice) | 0.4186 | 24.64; 23.55 | 0.3483, 0.488 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |
| MC2-G-40 | MC2 | G | 0.40 | 0.270, 0.270 | 0.270 (nominal and own choice) | 0.2548 | 15.84; 17.10 | 0.3267, 0.452 | 0 / 0 / 0 of 1024 (0) | 0 / 0 / 0 of 1024 (0) | yes |

### Tuning rows, set by set (one noise-free pair and 8 pairs with thermal noise per clock; read of PLAN2.md, 1.5)

**M220-M-85** (arm M220: 136.056 / 85.29 / 136.056 nm, contact 220 nm, g_c 0.7258)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.100 | 42.864 | 0.3181, 0.3241 | 22.23 | 0.1239 | 0.0619 / 0.0618 / 0.0618 | 7.33 / 7.71 / 7.72 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2188, 0.2801 | 0.624, 0.556 | 0 | yes |
| **0.140** (nominal) | 42.864 | 0.3893, 0.4083 | 19.46 | 0.1361 | 0.0680 / 0.0678 / 0.0678 | 7.52 / 7.61 / 7.64 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2836, 0.3371 | 0.547, 0.452 | 0 | yes |

**MC2-M-85** (arm MC2: 255 / 50 / 110 nm, contact 250 nm, g_c 0.8248)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.130 (nominal) | 42.864 | 0.3796, 0.4845 | 27.81 | 0.2312 | 0.1153 / 0.1149 / 0.1153 | 13.92 / 13.40 / 13.45 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2761, 0.3241 | 0.533, 0.471 | 0 | yes |
| **0.150** | 38.864 | 0.4282, 0.5355 | 27.25 | 0.2499 | 0.1244 / 0.1247 / 0.1244 | 14.81 / 16.26 / 16.22 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3112, 0.3713 | 0.512, 0.461 | 0 | yes |

**M220-G-85** (arm M220: 136.056 / 85.29 / 136.056 nm, contact 220 nm, g_c 0.7258)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.100 | 38.864 | 0.3676, 0.3803 | 30.57 | 0.1975 | 0.0987 / 0.0987 / 0.0987 | 10.10 / 10.60 / 10.60 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2438, 0.2921 | 0.605, 0.524 | 0 | yes |
| **0.140** (nominal) | 42.864 | 0.4683, 0.5092 | 29.35 | 0.2508 | 0.1254 / 0.1251 / 0.1252 | 15.29 / 13.38 / 13.39 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3122, 0.3556 | 0.496, 0.391 | 0 | yes |
| 0.180 | 42.864 | 0.5447, 0.6231 | 27.52 | 0.2881 | 0.1440 / 0.1436 / 0.1438 | 20.36 / 16.74 / 16.76 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3731, 0.4128 | 0.394, 0.313 | 0 | no: fluid speed without noise 0.3731 above 0.36; lowest density without noise 0.3940 below 0.45 |
| 0.220 | 42.864 | 0.5994, 0.7209 | 25.09 | 0.3103 | 0.1552 / 0.1545 / 0.1547 | 19.40 / 19.05 / 19.07 | 0 / 0 / 0 of 107 | 0 / 0 / 0 | 0.4161, 0.4289 | 0.284, 0.035 | 2 | no: fluid speed without noise 0.4161 above 0.36; lowest density without noise 0.2845 below 0.45; 2 tuning rows with noise lost |
| 0.260 | - | -, - | - | - | - | - | - of None | - | 0.4289, 0.4290 | 0.045, 0.009 | 16 | no: noise-free row lost; fluid speed without noise 0.4289 above 0.36; lowest density without noise 0.0453 below 0.45; 16 tuning rows with noise lost |

**MC2-G-85** (arm MC2: 255 / 50 / 110 nm, contact 250 nm, g_c 0.8248)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.130 | 38.864 | 0.3741, 0.5407 | 24.09 | 0.2510 | 0.1254 / 0.1252 / 0.1255 | 16.38 / 16.78 / 16.82 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2203, 0.2686 | 0.522, 0.461 | 0 | yes |
| 0.150 | 38.864 | 0.4240, 0.6089 | 23.52 | 0.2777 | 0.1388 / 0.1385 / 0.1388 | 17.29 / 17.80 / 17.84 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2494, 0.3084 | 0.500, 0.445 | 0 | yes |
| 0.170 | 42.864 | 0.4713, 0.6729 | 22.94 | 0.3014 | 0.1505 / 0.1502 / 0.1505 | 20.32 / 20.85 / 20.89 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2777, 0.3314 | 0.478, 0.421 | 0 | yes |
| **0.190** (nominal) | 42.864 | 0.5160, 0.7327 | 22.33 | 0.3220 | 0.1608 / 0.1604 / 0.1608 | 25.29 / 20.74 / 20.75 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3051, 0.3530 | 0.455, 0.395 | 0 | yes |
| 0.210 | 42.864 | 0.5578, 0.7885 | 21.70 | 0.3399 | 0.1698 / 0.1692 / 0.1697 | 23.47 / 24.56 / 24.63 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3320, 0.3747 | 0.431, 0.352 | 0 | no: lowest density without noise 0.4311 below 0.45 |

**A85-G-85** (arm A85: 240 / 60 / 85 nm, contact 160 nm, g_c 0.5279)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.125 | 38.864 | 0.4584, 0.4811 | 58.80 | 0.4617 | 0.2299 / 0.2298 / 0.2304 | 26.51 / 26.22 / 26.28 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2563, 0.2965 | 0.558, 0.497 | 0 | yes |
| 0.145 | 38.864 | 0.5161, 0.5495 | 58.15 | 0.5187 | 0.2583 / 0.2582 / 0.2588 | 30.89 / 33.34 / 33.41 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2879, 0.3335 | 0.529, 0.473 | 0 | yes |
| 0.165 | 38.864 | 0.5689, 0.6150 | 57.31 | 0.5692 | 0.2834 / 0.2834 / 0.2841 | 35.57 / 34.69 / 34.78 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3181, 0.3613 | 0.500, 0.441 | 0 | yes |
| **0.185** (nominal) | 38.864 | 0.6166, 0.6776 | 56.23 | 0.6123 | 0.3049 / 0.3048 / 0.3056 | 37.23 / 38.82 / 38.92 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3482, 0.3904 | 0.467, 0.410 | 0 | yes |
| 0.200 | 42.864 | 0.6484, 0.7224 | 55.27 | 0.6392 | 0.3187 / 0.3187 / 0.3192 | 42.63 / 44.46 / 44.58 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3700, 0.4071 | 0.441, 0.398 | 0 | no: fluid speed without noise 0.3700 above 0.36; lowest density without noise 0.4413 below 0.45 |

**A40-G-40** (arm A40: 240 / 60 / 85 nm, contact 160 nm, g_c 0.5279)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.165 | 38.864 | 0.4439, 0.4463 | 37.87 | 0.2889 | 0.1438 / 0.1437 / 0.1441 | 16.63 / 15.34 / 15.37 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2387, 0.2866 | 0.583, 0.525 | 0 | yes |
| 0.195 | 38.864 | 0.5109, 0.5198 | 37.95 | 0.3352 | 0.1668 / 0.1668 / 0.1672 | 18.51 / 21.01 / 21.06 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2764, 0.3367 | 0.552, 0.479 | 0 | yes |
| 0.225 | 42.864 | 0.5727, 0.5902 | 37.99 | 0.3788 | 0.1889 / 0.1888 / 0.1892 | 24.64 / 22.33 / 22.37 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3128, 0.3680 | 0.522, 0.462 | 0 | yes |
| **0.255** (nominal) | 38.864 | 0.6291, 0.6575 | 37.89 | 0.4186 | 0.2084 / 0.2082 / 0.2087 | 24.64 / 26.04 / 26.11 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3483, 0.3978 | 0.488, 0.432 | 0 | yes |
| 0.275 | 38.864 | 0.6632, 0.7007 | 37.77 | 0.4429 | 0.2204 / 0.2203 / 0.2209 | 27.51 / 27.91 / 27.98 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3712, 0.4142 | 0.465, 0.409 | 0 | no: fluid speed without noise 0.3712 above 0.36 |

**MC2-G-40** (arm MC2: 255 / 50 / 110 nm, contact 250 nm, g_c 0.8248)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of the slots read | wrong without noise | largest speed: noise-free, with noise | lowest density: noise-free, with noise | rows lost | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.150 | 38.864 | 0.3490, 0.4235 | 20.46 | 0.1555 | 0.0777 / 0.0777 / 0.0777 | 11.05 / 9.95 / 9.95 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.1918, 0.2585 | 0.551, 0.483 | 0 | yes |
| 0.190 | 38.864 | 0.4306, 0.5247 | 20.23 | 0.1916 | 0.0957 / 0.0957 / 0.0957 | 11.79 / 13.11 / 13.11 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2389, 0.2933 | 0.517, 0.457 | 0 | yes |
| 0.230 | 38.864 | 0.5064, 0.6197 | 19.97 | 0.2248 | 0.1123 / 0.1123 / 0.1122 | 14.33 / 14.63 / 14.63 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.2837, 0.3440 | 0.485, 0.428 | 0 | yes |
| **0.270** (nominal) | 42.864 | 0.5760, 0.7080 | 19.64 | 0.2548 | 0.1273 / 0.1271 / 0.1271 | 15.84 / 17.36 / 17.37 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3267, 0.3798 | 0.452, 0.400 | 0 | yes |
| 0.310 | 38.864 | 0.6390, 0.7896 | 19.26 | 0.2813 | 0.1405 / 0.1403 / 0.1402 | 21.38 / 18.82 / 18.80 | 0 / 0 / 0 of 128 | 0 / 0 / 0 | 0.3661, 0.4132 | 0.421, 0.357 | 0 | no: fluid speed without noise 0.3661 above 0.36; lowest density without noise 0.4214 below 0.45 |

### Test rows (read end, axes and thresholds frozen from the tuning rows of the clock)

| set | clock (why) | variant | noise scale | wrong SUM / CARRY / OR | slots read of planned | rows lost, slots lost | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | largest speed, lowest density with noise |
|---|---|---|---|---|---|---|---|---|---|
| M220-M-85 | 0.140 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.542 / 0.546 / 0.600 | 7.56 / 7.60 / 7.62 | 0.3511, 0.431 |
| M220-M-85 | 0.140 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.096 / 0.004 / 0.175 | 3.73 / 3.76 / 3.77 | 0.4203, 0.331 |
| M220-M-85 | 0.140 (nominal) | noise of round 1 | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.552 / 0.630 / 0.539 | 7.05 / 6.85 / 6.86 | 0.5746, 0.248 |
| MC2-M-85 | 0.130 (nominal) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.759 / 0.768 / 0.716 | 13.50 / 12.93 / 12.98 | 0.3327, 0.468 |
| MC2-M-85 | 0.130 (nominal) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.532 / 0.562 / 0.526 | 6.52 / 6.58 / 6.61 | 0.4069, 0.382 |
| MC2-M-85 | 0.150 (own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.720 / 0.817 / 0.784 | 13.49 / 13.59 / 13.56 | 0.3725, 0.452 |
| MC2-M-85 | 0.150 (own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.541 / 0.587 / 0.449 | 7.24 / 7.08 / 7.06 | 0.4472, 0.338 |
| MC2-M-85 | 0.130 (nominal) | noise of round 1 | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.718 / 0.695 / 0.721 | 12.36 / 11.75 / 11.79 | 0.5102, 0.282 |
| M220-G-85 | 0.140 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.757 / 0.774 / 0.687 | 14.09 / 13.39 / 13.40 | 0.3666, 0.395 |
| M220-G-85 | 0.140 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.451 / 0.524 / 0.491 | 7.13 / 6.91 / 6.91 | 0.4164, 0.284 |
| MC2-G-85 | 0.190 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.841 / 0.840 / 0.870 | 22.28 / 21.89 / 21.91 | 0.3574, 0.377 |
| MC2-G-85 | 0.190 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.686 / 0.716 / 0.712 | 10.66 / 10.72 / 10.75 | 0.4102, 0.269 |
| A85-G-85 | 0.185 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.922 / 0.920 / 0.917 | 36.48 / 34.15 / 34.23 | 0.3909, 0.406 |
| A85-G-85 | 0.185 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.795 / 0.835 / 0.827 | 17.48 / 17.37 / 17.41 | 0.4232, 0.337 |
| A85-G-85 | 0.185 (nominal) | kappa 1 | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.884 / 0.902 / 0.894 | 32.33 / 33.10 / 33.19 | 0.3828, 0.426 |
| A85-G-85 | 0.185 (nominal) | twice the cells | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.913 / 0.915 / 0.910 | 35.54 / 35.63 / 35.68 | 0.3935, 0.405 |
| A40-G-40 | 0.255 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.869 / 0.867 / 0.853 | 24.40 / 23.55 / 23.61 | 0.4030, 0.422 |
| A40-G-40 | 0.255 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.747 / 0.705 / 0.690 | 12.46 / 11.49 / 11.52 | 0.4289, 0.096 |
| MC2-G-40 | 0.270 (nominal and own choice) | - | 1 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.789 / 0.821 / 0.800 | 17.39 / 17.10 / 17.11 | 0.3962, 0.388 |
| MC2-G-40 | 0.270 (nominal and own choice) | - | 2 | 0 / 0 / 0 | 1024 of 1024 | 0, 0 | 0.670 / 0.606 / 0.643 | 9.03 / 8.29 / 8.29 | 0.4198, 0.305 |

### Lost rows

Tuning rows: 20

M220-G-85, clock 0.220, 2 rows (scale 0: without noise):

- scale 1, pair 3, arm A, seed 5040030030: lost at t = 21.6 (slot 0)
- scale 1, pair 7, arm B, seed 5040030071: lost at t = 729.1 (slot 12)

M220-G-85, clock 0.260, 18 rows (scale 0: without noise):

- scale 0, pair 0, arm A, seed None: lost at t = 7.5 (slot 0)
- scale 0, pair 0, arm B, seed None: lost at t = 7.5 (slot 0)
- scale 1, pair 0, arm A, seed 5040040000: lost at t = 7.4 (slot 0)
- scale 1, pair 0, arm B, seed 5040040001: lost at t = 7.2 (slot 0)
- scale 1, pair 1, arm A, seed 5040040010: lost at t = 7.2 (slot 0)
- scale 1, pair 1, arm B, seed 5040040011: lost at t = 7.1 (slot 0)
- scale 1, pair 2, arm A, seed 5040040020: lost at t = 9.1 (slot 0)
- scale 1, pair 2, arm B, seed 5040040021: lost at t = 7.3 (slot 0)
- scale 1, pair 3, arm A, seed 5040040030: lost at t = 9.4 (slot 0)
- scale 1, pair 3, arm B, seed 5040040031: lost at t = 7.4 (slot 0)
- scale 1, pair 4, arm A, seed 5040040040: lost at t = 9.3 (slot 0)
- scale 1, pair 4, arm B, seed 5040040041: lost at t = 7.5 (slot 0)
- scale 1, pair 5, arm A, seed 5040040050: lost at t = 9.1 (slot 0)
- scale 1, pair 5, arm B, seed 5040040051: lost at t = 7.2 (slot 0)
- scale 1, pair 6, arm A, seed 5040040060: lost at t = 7.3 (slot 0)
- scale 1, pair 6, arm B, seed 5040040061: lost at t = 11.1 (slot 0)
- scale 1, pair 7, arm A, seed 5040040070: lost at t = 9.3 (slot 0)
- scale 1, pair 7, arm B, seed 5040040071: lost at t = 7.4 (slot 0)

Test rows: none

### One change of the model at a time (noise-free pair of 17 slots at the nominal clock)

| set | model | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | largest speed | lowest density | wave with Part VI's y |
|---|---|---|---|---|---|---|---|---|---|
| M220-M-85 | round 1's model | 42.864 | 0.4028, 0.4181 | 18.20 | 0.1307 | 0.0653 / 0.0651 / 0.0650 | 0.3046 | 0.5289 | 0.1308 |
| M220-M-85 | + 10-nm edge of K | 42.864 | 0.4028, 0.4177 | 18.34 | 0.1316 | 0.0657 / 0.0655 / 0.0655 | 0.3036 | 0.5297 | 0.1318 |
| M220-M-85 | + contact of 1.2, kappa 0.45 | 42.864 | 0.3893, 0.4083 | 19.46 | 0.1361 | 0.0680 / 0.0678 / 0.0678 | 0.2836 | 0.5468 | 0.1363 |
| M220-M-85 | + kappa 1 | 42.864 | 0.3740, 0.3963 | 19.53 | 0.1325 | 0.0662 / 0.0659 / 0.0660 | 0.2664 | 0.5648 | 0.1330 |
| MC2-M-85 | round 1's model | 42.864 | 0.4015, 0.5073 | 29.27 | 0.2514 | 0.1253 / 0.1249 / 0.1253 | 0.3028 | 0.5208 | 0.2514 |
| MC2-M-85 | + 10-nm edge of K | 42.864 | 0.4020, 0.5082 | 29.46 | 0.2532 | 0.1262 / 0.1258 / 0.1263 | 0.2990 | 0.5209 | 0.2532 |
| MC2-M-85 | + contact of 1.2, kappa 0.45 | 42.864 | 0.3796, 0.4845 | 27.81 | 0.2312 | 0.1153 / 0.1149 / 0.1153 | 0.2761 | 0.5327 | 0.2305 |
| MC2-M-85 | + kappa 1 | 42.864 | 0.3625, 0.4625 | 26.62 | 0.2134 | 0.1064 / 0.1060 / 0.1064 | 0.2511 | 0.5426 | 0.2127 |

### The same rows with other reads (clocks and read ends stay; axes from the noise-free pair with that read)

| set | clock | noise scale, variant | read | wrong SUM / CARRY / OR | F SUM / CARRY / OR |
|---|---|---|---|---|---|
| M220-M-85 | 0.140 | 1 | 1.5 | 0 / 0 / 0 | 7.56 / 7.60 / 7.62 |
| M220-M-85 | 0.140 | 1 | round 1's main read | 0 / 0 / 0 | 7.56 / 7.60 / 7.62 |
| M220-M-85 | 0.140 | 1 | Part VI's y | 0 / 0 / 0 | 6.91 / 6.82 / 6.75 |
| M220-M-85 | 0.140 | 2 | 1.5 | 0 / 0 / 0 | 3.73 / 3.76 / 3.77 |
| M220-M-85 | 0.140 | 2 | round 1's main read | 0 / 0 / 0 | 3.73 / 3.76 / 3.77 |
| M220-M-85 | 0.140 | 2 | Part VI's y | 0 / 1 / 0 | 3.52 / 3.48 / 3.45 |
| M220-M-85 | 0.140 | 1, noise of round 1 | 1.5 | 0 / 0 / 0 | 7.05 / 6.85 / 6.86 |
| M220-M-85 | 0.140 | 1, noise of round 1 | round 1's main read | 0 / 0 / 0 | 7.05 / 6.85 / 6.86 |
| M220-M-85 | 0.140 | 1, noise of round 1 | Part VI's y | 0 / 0 / 0 | 4.61 / 4.48 / 4.43 |
| MC2-M-85 | 0.130 | 1 | 1.5 | 0 / 0 / 0 | 13.50 / 12.93 / 12.98 |
| MC2-M-85 | 0.130 | 1 | round 1's main read | 0 / 0 / 0 | 14.05 / 13.47 / 13.52 |
| MC2-M-85 | 0.130 | 1 | Part VI's y | 0 / 0 / 0 | 12.68 / 12.06 / 11.91 |
| MC2-M-85 | 0.130 | 2 | 1.5 | 0 / 0 / 0 | 6.52 / 6.58 / 6.61 |
| MC2-M-85 | 0.130 | 2 | round 1's main read | 0 / 0 / 0 | 6.78 / 6.86 / 6.88 |
| MC2-M-85 | 0.130 | 2 | Part VI's y | 0 / 0 / 0 | 6.38 / 6.33 / 6.25 |
| MC2-M-85 | 0.150 | 1 | 1.5 | 0 / 0 / 0 | 13.49 / 13.59 / 13.56 |
| MC2-M-85 | 0.150 | 1 | round 1's main read | 0 / 0 / 0 | 14.06 / 14.15 / 14.11 |
| MC2-M-85 | 0.150 | 1 | Part VI's y | 0 / 0 / 0 | 12.86 / 12.52 / 12.39 |
| MC2-M-85 | 0.150 | 2 | 1.5 | 0 / 0 / 0 | 7.24 / 7.08 / 7.06 |
| MC2-M-85 | 0.150 | 2 | round 1's main read | 0 / 0 / 0 | 7.55 / 7.38 / 7.36 |
| MC2-M-85 | 0.150 | 2 | Part VI's y | 0 / 0 / 0 | 6.97 / 6.73 / 6.67 |
| MC2-M-85 | 0.130 | 1, noise of round 1 | 1.5 | 0 / 0 / 0 | 12.36 / 11.75 / 11.79 |
| MC2-M-85 | 0.130 | 1, noise of round 1 | round 1's main read | 0 / 0 / 0 | 12.85 / 12.22 / 12.26 |
| MC2-M-85 | 0.130 | 1, noise of round 1 | Part VI's y | 0 / 0 / 0 | 8.18 / 7.87 / 7.79 |
| M220-G-85 | 0.140 | 1 | 1.5 | 0 / 0 / 0 | 14.09 / 13.39 / 13.40 |
| M220-G-85 | 0.140 | 1 | round 1's main read | 0 / 0 / 0 | 14.09 / 13.39 / 13.40 |
| M220-G-85 | 0.140 | 1 | Part VI's y | 0 / 0 / 0 | 13.42 / 12.78 / 12.75 |
| M220-G-85 | 0.140 | 2 | 1.5 | 0 / 0 / 0 | 7.13 / 6.91 / 6.91 |
| M220-G-85 | 0.140 | 2 | round 1's main read | 0 / 0 / 0 | 7.13 / 6.91 / 6.91 |
| M220-G-85 | 0.140 | 2 | Part VI's y | 0 / 0 / 0 | 6.86 / 6.59 / 6.57 |
| MC2-G-85 | 0.190 | 1 | 1.5 | 0 / 0 / 0 | 22.28 / 21.89 / 21.91 |
| MC2-G-85 | 0.190 | 1 | round 1's main read | 0 / 0 / 0 | 23.14 / 22.73 / 22.79 |
| MC2-G-85 | 0.190 | 1 | Part VI's y | 0 / 0 / 0 | 21.88 / 21.22 / 21.27 |
| MC2-G-85 | 0.190 | 2 | 1.5 | 0 / 0 / 0 | 10.66 / 10.72 / 10.75 |
| MC2-G-85 | 0.190 | 2 | round 1's main read | 0 / 0 / 0 | 11.08 / 11.15 / 11.18 |
| MC2-G-85 | 0.190 | 2 | Part VI's y | 0 / 0 / 0 | 10.46 / 10.50 / 10.53 |
| A85-G-85 | 0.185 | 1 | 1.5 | 0 / 0 / 0 | 36.48 / 34.15 / 34.23 |
| A85-G-85 | 0.185 | 1 | round 1's main read | 0 / 0 / 0 | 37.66 / 35.23 / 35.31 |
| A85-G-85 | 0.185 | 1 | Part VI's y | 0 / 0 / 0 | 34.92 / 32.79 / 32.86 |
| A85-G-85 | 0.185 | 2 | 1.5 | 0 / 0 / 0 | 17.48 / 17.37 / 17.41 |
| A85-G-85 | 0.185 | 2 | round 1's main read | 0 / 0 / 0 | 18.03 / 17.92 / 17.96 |
| A85-G-85 | 0.185 | 2 | Part VI's y | 0 / 0 / 0 | 16.72 / 16.74 / 16.78 |
| A85-G-85 | 0.185 | 1, kappa 1 | 1.5 | 0 / 0 / 0 | 32.33 / 33.10 / 33.19 |
| A85-G-85 | 0.185 | 1, kappa 1 | round 1's main read | 0 / 0 / 0 | 33.45 / 34.15 / 34.24 |
| A85-G-85 | 0.185 | 1, kappa 1 | Part VI's y | 0 / 0 / 0 | 31.77 / 32.32 / 32.31 |
| A85-G-85 | 0.185 | 1, twice the cells | 1.5 | 0 / 0 / 0 | 35.54 / 35.63 / 35.68 |
| A85-G-85 | 0.185 | 1, twice the cells | round 1's main read | 0 / 0 / 0 | 36.72 / 36.80 / 36.85 |
| A85-G-85 | 0.185 | 1, twice the cells | Part VI's y | 0 / 0 / 0 | 34.50 / 34.39 / 34.37 |
| A40-G-40 | 0.255 | 1 | 1.5 | 0 / 0 / 0 | 24.40 / 23.55 / 23.61 |
| A40-G-40 | 0.255 | 1 | round 1's main read | 0 / 0 / 0 | 25.50 / 24.67 / 24.73 |
| A40-G-40 | 0.255 | 1 | Part VI's y | 0 / 0 / 0 | 23.66 / 22.91 / 22.94 |
| A40-G-40 | 0.255 | 2 | 1.5 | 0 / 0 / 0 | 12.46 / 11.49 / 11.52 |
| A40-G-40 | 0.255 | 2 | round 1's main read | 0 / 0 / 0 | 13.04 / 12.01 / 12.04 |
| A40-G-40 | 0.255 | 2 | Part VI's y | 0 / 0 / 0 | 12.05 / 11.29 / 11.30 |
| MC2-G-40 | 0.270 | 1 | 1.5 | 0 / 0 / 0 | 17.39 / 17.10 / 17.11 |
| MC2-G-40 | 0.270 | 1 | round 1's main read | 0 / 0 / 0 | 18.28 / 17.99 / 18.00 |
| MC2-G-40 | 0.270 | 1 | Part VI's y | 0 / 0 / 0 | 16.96 / 16.73 / 16.73 |
| MC2-G-40 | 0.270 | 2 | 1.5 | 0 / 0 / 0 | 9.03 / 8.29 / 8.29 |
| MC2-G-40 | 0.270 | 2 | round 1's main read | 0 / 0 / 0 | 9.50 / 8.72 / 8.73 |
| MC2-G-40 | 0.270 | 2 | Part VI's y | 0 / 0 / 0 | 8.80 / 8.13 / 8.13 |
