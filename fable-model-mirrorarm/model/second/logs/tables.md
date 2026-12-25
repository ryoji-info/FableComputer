### All sets

| set | cell, contact, form | chosen clock (note) | wave for unequal bits | smaller F of SUM and CARRY: tuning; test | largest fluid speed at the chosen clock: noise-free; thermal test rows, any point and step; 40-fs average | wrong SUM / CARRY / OR of 1,024 at scale 1 | at scale 2 | step 4b (scale 0.5) | works |
|---|---|---|---|---|---|---|---|---|---|
| QB0 | quarter, 0 ohm um, form P | 0.120 | 0.2777 | 9.34; 8.87 | 0.3450; 0.5406; 0.4257 | 0 / 0 / 0 | 0 / 0 / 0 of 432, 44 rows failed | not needed | yes |
| QB150 | quarter, 150 ohm um, form P | 0.400 | 0.0410 | 2.07; 1.98 | 0.1965; 0.3932; 0.2662 | 41 / 14 / 23 | 234 / 114 / 126 of 1008, 1 rows failed | 0 / 0 / 0 | no |
| QV150 | quarter, 150 ohm um, form V | 0.400 | 0.0202 | 0.99; 1.01 | 0.1951; 0.3895; 0.2563 | 230 / 137 / 128 | 453 / 266 / 241 of 992, 2 rows failed | 49 / 24 / 16 | no |
| M50 | mirror, design M0, contact c50, form V | 0.100 | 0.1110 | 3.59; 3.48 | 0.2401; 0.4669; 0.3129 | 0 / 0 / 0 | 12 / 5 / 14 of 848, 11 rows failed | not needed | yes |
| M220 | mirror, design M0, contact c220, form V | 0.140 | 0.1308 | 6.59; 6.34 | 0.3046; 0.5940; 0.4017 | 0 / 0 / 0 | 0 / 0 / 0 of 80, 93 rows failed | not needed | yes |
| MC1 | mirror, design MC1, contact c250, form V | 0.140 | 0.4065 | 23.32; 22.51 | 0.3122; 0.8074; 0.4457 | 0 / 0 / 0 | no slot can be read, 128 rows failed | not needed | yes |
| MC2 | mirror, design MC2, contact c250, form V | 0.130 | 0.2592 | 13.90; 12.81 | 0.3064; 0.5194; 0.3456 | 0 / 0 / 0 | 0 / 0 / 0 of 720, 22 rows failed | not needed | yes |
| QB0p | quarter, 0 ohm um, pressure kept, form P | 0.120 | 0.2718 | 8.90; 9.11 | 0.3247; 0.5200; 0.3908 | 0 / 0 / 0 | 0 / 0 / 0 of 720, 20 rows failed | not needed | yes |
| QB150p | quarter, 150 ohm um, pressure kept, form P | 0.400 | 0.0413 | 1.88; 1.99 | 0.1932; 0.3929; 0.2713 | 27 / 9 / 23 | 242 / 121 / 137 | 0 / 0 / 0 | no |
| QV150p | quarter, 150 ohm um, pressure kept, form V | 0.400 | 0.0203 | 0.99; 0.98 | 0.1936; 0.3954; 0.2508 | 254 / 109 / 127 | 440 / 240 / 259 | 34 / 24 / 15 | no |

### Tuning rows, set by set

**QB0** (quarter, 0 ohm um, form P)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.120** | 42.864 | 0.4633, 0.4943 | 33.52 | 0.2777 | 0.1388 / 0.1386 / 0.1387 | 9.38 / 9.34 / 9.35 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3450; 0.5176; 0.4177 | 0.519, 0.258 | yes |

chosen: 0.120. With the largest speed of the thermal rows at any point and step at most 0.386: 0.120 (none admissible, best one anyway). With their 40-fs average at most 0.386: 0.120 (none admissible, best one anyway).

**QB150** (quarter, 150 ohm um, form P)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.400** | 42.864 | 0.5041, 0.4647 | 1.33 | 0.0410 | 0.0205 / 0.0205 / 0.0204 | 2.07 / 2.10 / 2.09 | 3 / 4 / 1 | 0 / 0 / 0 | 0.1965; 0.3747; 0.2530 | 0.646, 0.428 | yes |

chosen: 0.400. With the largest speed of the thermal rows at any point and step at most 0.386: 0.400. With their 40-fs average at most 0.386: 0.400.

**QV150** (quarter, 150 ohm um, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.400** | 38.864 | 0.5130, 0.4928 | 0.15 | 0.0202 | 0.0101 / 0.0100 / 0.0100 | 0.99 / 1.05 / 1.05 | 38 / 11 / 21 | 0 / 0 / 0 | 0.1951; 0.3831; 0.2526 | 0.658, 0.432 | yes |

chosen: 0.400. With the largest speed of the thermal rows at any point and step at most 0.386: 0.400. With their 40-fs average at most 0.386: 0.400.

**M50** (mirror, design M0, contact c50, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.060 | 46.864 | 0.2139, 0.2137 | 26.18 | 0.0969 | 0.0345 / 0.0345 / 0.0310 | 3.51 / 3.21 / 2.91 | 0 / 0 / 0 | 0 / 0 / 0 | 0.1722; 0.3557; 0.2272 | 0.650, 0.397 | yes |
| **0.100** | 46.864 | 0.2964, 0.3083 | 21.04 | 0.1110 | 0.0391 / 0.0376 / 0.0316 | 3.59 / 3.67 / 3.05 | 0 / 0 / 1 | 0 / 0 / 0 | 0.2401; 0.4514; 0.3076 | 0.551, 0.312 | yes |
| 0.140 | 42.864 | 0.3980, 0.4181 | 15.30 | 0.1105 | 0.0354 / 0.0390 / 0.0351 | 3.44 / 3.91 / 3.50 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3289; 0.5887; 0.3915 | 0.453, 0.211 | yes |
| 0.180 | 42.864 | 0.4427, 0.4796 | 12.72 | 0.1086 | 0.0369 / 0.0404 / 0.0372 | 3.83 / 4.03 / 3.68 | 0 / 0 / 0 | 0 / 0 / 0 | 0.4124; 0.6613; 0.4753 | 0.365, 0.102 | no: fluid speed without noise 0.4124 above 0.360 |
| 0.240 | 42.864 | 0.4856, 0.5440 | 10.43 | 0.1102 | 0.0423 / 0.0453 / 0.0431 | 5.02 / 5.06 / 4.83 | 0 / 0 / 0 | 0 / 0 / 0 | 0.5208; 0.8296; 0.5537 | 0.265, 0.032 | no: fluid speed without noise 0.5208 above 0.360 |

chosen: 0.100. With the largest speed of the thermal rows at any point and step at most 0.386: 0.060. With their 40-fs average at most 0.386: 0.100.

**M220** (mirror, design M0, contact c220, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.060 | 42.864 | 0.2338, 0.2239 | 26.53 | 0.1055 | 0.0526 / 0.0527 / 0.0526 | 5.24 / 5.21 / 5.20 | 0 / 0 / 0 | 0 / 0 / 0 | 0.1624; 0.3561; 0.2274 | 0.668, 0.405 | yes |
| 0.100 | 46.864 | 0.2910, 0.3011 | 23.90 | 0.1230 | 0.0612 / 0.0576 / 0.0537 | 6.75 / 6.20 / 5.78 | 0 / 0 / 0 | 0 / 0 / 0 | 0.2354; 0.4649; 0.3185 | 0.608, 0.336 | yes |
| **0.140** | 38.864 | 0.3948, 0.4113 | 18.53 | 0.1308 | 0.0653 / 0.0652 / 0.0651 | 6.60 / 6.59 / 6.56 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3046; 0.5840; 0.3950 | 0.529, 0.255 | yes |
| 0.180 | 38.864 | 0.4420, 0.4751 | 16.27 | 0.1338 | 0.0668 / 0.0667 / 0.0664 | 7.52 / 6.76 / 6.73 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3702; 0.7746; 0.4701 | 0.442, 0.185 | no: fluid speed without noise 0.3702 above 0.360 |
| 0.240 | 42.864 | 0.4908, 0.5441 | 14.54 | 0.1412 | 0.0706 / 0.0699 / 0.0701 | 7.70 / 8.25 / 8.29 | 0 / 0 / 0 | 0 / 0 / 0 | 0.4706; 0.8887; 0.5678 | 0.324, 0.068 | no: fluid speed without noise 0.4706 above 0.360 |

chosen: 0.140. With the largest speed of the thermal rows at any point and step at most 0.386: 0.060. With their 40-fs average at most 0.386: 0.100.

**MC1** (mirror, design MC1, contact c250, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.100 | 38.864 | 0.2568, 0.3950 | 54.58 | 0.3231 | 0.1611 / 0.1613 / 0.1613 | 19.41 / 18.81 / 18.81 | 0 / 0 / 0 | 0 / 0 / 0 | 0.2236; 0.5796; 0.3295 | 0.388, 0.139 | yes |
| 0.120 | 38.864 | 0.3044, 0.4528 | 53.94 | 0.3680 | 0.1835 / 0.1837 / 0.1837 | 20.38 / 20.20 / 20.21 | 0 / 0 / 0 | 0 / 0 / 0 | 0.2681; 0.6195; 0.3824 | 0.368, 0.142 | yes |
| **0.140** | 38.864 | 0.3492, 0.5048 | 53.12 | 0.4065 | 0.2027 / 0.2029 / 0.2028 | 23.32 / 23.54 / 23.53 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3122; 0.8394; 0.4269 | 0.350, 0.104 | yes |
| 0.155 | 38.864 | 0.3807, 0.5405 | 52.46 | 0.4316 | 0.2152 / 0.2154 / 0.2153 | 23.03 / 25.33 / 25.32 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3447; 0.8182; 0.4681 | 0.337, 0.112 | yes |
| 0.175 | 38.864 | 0.4198, 0.5838 | 51.54 | 0.4607 | 0.2297 / 0.2299 / 0.2298 | 26.05 / 26.47 / 26.46 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3872; 2.1073; 0.5104 | 0.322, 0.016 | no: fluid speed without noise 0.3872 above 0.360 |

chosen: 0.140. With the largest speed of the thermal rows at any point and step at most 0.386: 0.175 (none admissible, best one anyway). With their 40-fs average at most 0.386: 0.120.

**MC2** (mirror, design MC2, contact c250, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.110 | 38.864 | 0.3363, 0.4438 | 31.52 | 0.2358 | 0.1174 / 0.1177 / 0.1176 | 11.58 / 11.94 / 11.93 | 0 / 0 / 0 | 0 / 0 / 0 | 0.2578; 0.4589; 0.2838 | 0.544, 0.309 | yes |
| **0.130** | 42.864 | 0.3902, 0.4992 | 30.89 | 0.2592 | 0.1291 / 0.1288 / 0.1292 | 13.92 / 13.90 / 13.95 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3064; 0.4919; 0.3311 | 0.521, 0.299 | yes |
| 0.150 | 42.864 | 0.4394, 0.5489 | 30.07 | 0.2773 | 0.1381 / 0.1377 / 0.1382 | 15.25 / 13.57 / 13.62 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3438; 0.5453; 0.3744 | 0.498, 0.271 | yes |
| 0.165 | 42.864 | 0.4731, 0.5825 | 29.37 | 0.2878 | 0.1434 / 0.1429 / 0.1434 | 14.25 / 13.11 / 13.16 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3710; 0.6470; 0.4080 | 0.482, 0.251 | no: fluid speed without noise 0.3710 above 0.360 |
| 0.185 | 42.864 | 0.5141, 0.6233 | 28.39 | 0.2983 | 0.1487 / 0.1481 / 0.1486 | 16.36 / 14.79 / 14.85 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3989; 0.6518; 0.4500 | 0.462, 0.191 | no: fluid speed without noise 0.3989 above 0.360 |

chosen: 0.130. With the largest speed of the thermal rows at any point and step at most 0.386: 0.185 (none admissible, best one anyway). With their 40-fs average at most 0.386: 0.130.

**QB0p** (quarter, 0 ohm um, pressure kept, form P)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.120** | 38.864 | 0.4544, 0.4853 | 33.42 | 0.2718 | 0.1359 / 0.1358 / 0.1357 | 9.90 / 8.90 / 8.89 | 0 / 0 / 0 | 0 / 0 / 0 | 0.3247; 0.5005; 0.3857 | 0.534, 0.276 | yes |

chosen: 0.120. With the largest speed of the thermal rows at any point and step at most 0.386: 0.120 (none admissible, best one anyway). With their 40-fs average at most 0.386: 0.120.

**QB150p** (quarter, 150 ohm um, pressure kept, form P)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.400** | 38.864 | 0.5034, 0.4638 | 1.42 | 0.0413 | 0.0206 / 0.0206 / 0.0206 | 1.91 / 1.88 / 1.88 | 4 / 2 / 4 | 0 / 0 / 0 | 0.1932; 0.3700; 0.2419 | 0.649, 0.441 | yes |

chosen: 0.400. With the largest speed of the thermal rows at any point and step at most 0.386: 0.400. With their 40-fs average at most 0.386: 0.400.

**QV150p** (quarter, 150 ohm um, pressure kept, form V)

| clock | read end | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 slots | wrong without noise | fluid speed: noise-free; thermal at any point and step; thermal, 40-fs average | smallest density noise-free, thermal | admissible |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **0.400** | 42.864 | 0.5122, 0.4919 | 0.15 | 0.0203 | 0.0101 / 0.0101 / 0.0101 | 0.99 / 1.01 / 1.01 | 31 / 13 / 16 | 0 / 0 / 0 | 0.1936; 0.3784; 0.2656 | 0.660, 0.452 | yes |

chosen: 0.400. With the largest speed of the thermal rows at any point and step at most 0.386: 0.400. With their 40-fs average at most 0.386: 0.400.


### Test rows (frozen clock, read end, axes, thresholds)

| set | clock, read end | noise scale (width) | wrong SUM / CARRY / OR | slots | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | fluid speed at any point and step; 40-fs average | smallest density | rows failed |
|---|---|---|---|---|---|---|---|---|---|
| QB0 | 0.120, 42.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.682 / 0.687 / 0.700 | 9.70 / 8.87 / 8.88 | 0.5406; 0.4257 | 0.246 | 0 |
| QB0 | 0.120, 42.864 | 2 (0.1715 um) | 0 / 0 / 0 | 432 | 0.353 / 0.475 / 0.396 | 4.59 / 4.07 / 4.07 | 1.8784; 0.5258 | 0.003 | 44 |
| QB150 | 0.400, 42.864 | 1 (0.6860 um) | 41 / 14 / 23 | 1024 | 0.009 / 0.019 / 0.005 | 1.98 / 2.01 / 2.01 | 0.3932; 0.2662 | 0.404 | 0 |
| QB150 | 0.400, 42.864 | 2 (0.1715 um) | 234 / 114 / 126 | 1008 | 0.001 / 0.004 / 0.007 | 1.02 / 1.04 / 1.04 | 0.7052; 0.3705 | 0.129 | 1 |
| QB150 | 0.400, 42.864 | 0.5 (2.7440 um) | 0 / 0 / 0 | 1024 | 0.095 / 0.258 / 0.316 | 3.96 / 4.02 / 4.02 | 0.3005; 0.2219 | 0.532 | 0 |
| QV150 | 0.400, 38.864 | 1 (0.6860 um) | 230 / 137 / 128 | 1024 | 0.001 / 0.002 / 0.006 | 1.02 / 1.01 / 1.01 | 0.3895; 0.2563 | 0.423 | 0 |
| QV150 | 0.400, 38.864 | 2 (0.1715 um) | 453 / 266 / 241 | 992 | 0.003 / 0.000 / 0.000 | 0.47 / 0.49 / 0.49 | 0.7210; 0.3841 | 0.123 | 2 |
| QV150 | 0.400, 38.864 | 0.5 (2.7440 um) | 49 / 24 / 16 | 1024 | 0.008 / 0.003 / 0.013 | 1.98 / 1.98 / 1.99 | 0.2945; 0.2281 | 0.545 | 0 |
| M50 | 0.100, 46.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.182 / 0.373 / 0.130 | 3.82 / 3.48 / 2.95 | 0.4669; 0.3129 | 0.282 | 0 |
| M50 | 0.100, 46.864 | 2 (0.1715 um) | 12 / 5 / 14 | 848 | 0.008 / 0.002 / 0.001 | 1.86 / 1.76 / 1.48 | 1.3297; 0.4904 | 0.012 | 11 |
| M220 | 0.140, 38.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.485 / 0.464 / 0.542 | 6.57 / 6.34 / 6.32 | 0.5940; 0.4017 | 0.249 | 0 |
| M220 | 0.140, 38.864 | 2 (0.1715 um) | 0 / 0 / 0 | 80 | 0.231 / 0.210 / 0.353 | 3.56 / 3.26 / 3.27 | 3.9786; 0.5077 | 0.007 | 93 |
| MC1 | 0.140, 38.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.863 / 0.883 / 0.877 | 22.51 / 23.43 / 23.43 | 0.8074; 0.4457 | 0.083 | 0 |
| MC1 | 0.140, 38.864 | 2 (0.1715 um) | - | 0 | - | - | -; - | - | 128 |
| MC2 | 0.130, 42.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.705 / 0.783 / 0.738 | 12.81 / 13.07 / 13.12 | 0.5194; 0.3456 | 0.268 | 0 |
| MC2 | 0.130, 42.864 | 2 (0.1715 um) | 0 / 0 / 0 | 720 | 0.518 / 0.452 / 0.483 | 6.53 / 6.25 / 6.27 | 3.4499; 0.4973 | 0.011 | 22 |
| QB0p | 0.120, 38.864 | 1 (0.6860 um) | 0 / 0 / 0 | 1024 | 0.671 / 0.684 / 0.657 | 9.57 / 9.11 / 9.10 | 0.5200; 0.3908 | 0.218 | 0 |
| QB0p | 0.120, 38.864 | 2 (0.1715 um) | 0 / 0 / 0 | 720 | 0.244 / 0.292 / 0.259 | 4.40 / 4.00 / 3.99 | 1.8762; 0.4908 | 0.004 | 20 |
| QB150p | 0.400, 38.864 | 1 (0.6860 um) | 27 / 9 / 23 | 1024 | 0.003 / 0.039 / 0.001 | 2.08 / 1.99 / 1.99 | 0.3929; 0.2713 | 0.418 | 0 |
| QB150p | 0.400, 38.864 | 2 (0.1715 um) | 242 / 121 / 137 | 1024 | 0.000 / 0.004 / 0.003 | 1.00 / 1.00 / 1.00 | 0.8000; 0.3526 | 0.107 | 0 |
| QB150p | 0.400, 38.864 | 0.5 (2.7440 um) | 0 / 0 / 0 | 1024 | 0.180 / 0.112 / 0.251 | 4.09 / 4.05 / 4.05 | 0.2809; 0.2210 | 0.542 | 0 |
| QV150p | 0.400, 42.864 | 1 (0.6860 um) | 254 / 109 / 127 | 1024 | 0.000 / 0.000 / 0.008 | 0.98 / 1.01 / 1.01 | 0.3954; 0.2508 | 0.410 | 0 |
| QV150p | 0.400, 42.864 | 2 (0.1715 um) | 440 / 240 / 259 | 1024 | 0.000 / 0.006 / 0.011 | 0.49 / 0.50 / 0.50 | 0.7131; 0.3666 | 0.147 | 0 |
| QV150p | 0.400, 42.864 | 0.5 (2.7440 um) | 34 / 24 / 15 | 1024 | 0.010 / 0.005 / 0.001 | 1.98 / 1.95 / 1.95 | 0.2837; 0.2207 | 0.552 | 0 |

### The same rows with other reads (clock frozen with the read of part A; axes, thresholds and read end from the tuning rows with the other read)

| set | read | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | smaller F of SUM and CARRY: tuning; test scale 1; scale 2 | wrong at scale 1 | wrong at scale 2 |
|---|---|---|---|---|---|---|---|
| QB0 | part A as written | 0.4633, 0.4943 | 33.52 | 0.2777 | 9.34; 8.87; 4.07 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB0 | Part VI's y, last cell | 0.4701, 0.5001 | 33.10 | 0.2778 | 6.21; 6.31; 3.16 | 0 / 0 / 0 | 0 / 1 / 0 |
| QB0 | part A without the clock's swing | 0.4702, 0.5002 | 33.08 | 0.2777 | 9.34; 8.87; 4.07 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB0 | first sitting's read | 0.4699, 0.5000 | 33.10 | 0.2778 | 9.33; 9.07; 4.24 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB150 | part A as written | 0.5041, 0.4647 | 1.33 | 0.0410 | 2.07; 1.98; 1.02 | 41 / 14 / 23 | 234 / 114 / 126 |
| QB150 | Part VI's y, last cell | 0.5234, 0.4843 | 1.39 | 0.0410 | 1.09; 1.11; 0.56 | 207 / 96 / 115 | 430 / 208 / 253 |
| QB150 | part A without the clock's swing | 0.5234, 0.4843 | 1.39 | 0.0410 | 2.07; 1.98; 1.02 | 41 / 14 / 23 | 234 / 114 / 126 |
| QB150 | first sitting's read | 0.5234, 0.4843 | 1.39 | 0.0410 | 2.10; 2.02; 1.04 | 34 / 13 / 21 | 237 / 113 / 119 |
| QV150 | part A as written | 0.5130, 0.4928 | 0.15 | 0.0202 | 0.99; 1.01; 0.47 | 230 / 137 / 128 | 453 / 266 / 241 |
| QV150 | Part VI's y, last cell | 0.5323, 0.5122 | 0.20 | 0.0202 | 0.54; 0.54; 0.27 | 431 / 236 / 230 | 482 / 364 / 354 |
| QV150 | part A without the clock's swing | 0.5323, 0.5122 | 0.20 | 0.0202 | 0.99; 1.01; 0.47 | 230 / 137 / 128 | 453 / 266 / 241 |
| QV150 | first sitting's read | 0.5323, 0.5122 | 0.20 | 0.0202 | 1.05; 1.04; 0.49 | 212 / 113 / 115 | 446 / 270 / 216 |
| M50 | part A as written | 0.2964, 0.3083 | 21.04 | 0.1110 | 3.59; 3.48; 1.76 | 0 / 0 / 0 | 12 / 5 / 14 |
| M50 | Part VI's y, last cell | 0.3007, 0.3124 | 20.73 | 0.1109 | 2.64; 2.48; 1.25 | 3 / 1 / 4 | 56 / 32 / 43 |
| M50 | part A without the clock's swing | 0.2993, 0.3107 | 20.88 | 0.1111 | 3.59; 3.46; 1.76 | 0 / 0 / 0 | 12 / 6 / 15 |
| M50 | first sitting's read | 0.3006, 0.3120 | 20.78 | 0.1111 | 3.63; 3.45; 1.74 | 0 / 0 / 0 | 10 / 5 / 17 |
| M220 | part A as written | 0.3948, 0.4113 | 18.53 | 0.1308 | 6.59; 6.34; 3.26 | 0 / 0 / 0 | 0 / 0 / 0 |
| M220 | Part VI's y, last cell | 0.4027, 0.4178 | 18.28 | 0.1312 | 4.40; 4.11; 2.04 | 0 / 0 / 0 | 4 / 0 / 3 |
| M220 | part A without the clock's swing | 0.4026, 0.4180 | 18.22 | 0.1308 | 6.59; 6.34; 3.26 | 0 / 0 / 0 | 0 / 0 / 0 |
| M220 | first sitting's read | 0.4026, 0.4180 | 18.22 | 0.1308 | 6.67; 6.50; 3.22 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB0p | part A as written | 0.4544, 0.4853 | 33.42 | 0.2718 | 8.90; 9.11; 4.00 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB0p | Part VI's y, last cell | 0.4612, 0.4913 | 32.98 | 0.2719 | 6.56; 6.06; 3.06 | 0 / 0 / 0 | 0 / 1 / 0 |
| QB0p | part A without the clock's swing | 0.4613, 0.4913 | 32.97 | 0.2718 | 8.90; 9.11; 4.00 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB0p | first sitting's read | 0.4613, 0.4913 | 32.97 | 0.2718 | 8.72; 9.17; 3.94 | 0 / 0 / 0 | 0 / 0 / 0 |
| QB150p | part A as written | 0.5034, 0.4638 | 1.42 | 0.0413 | 1.88; 1.99; 1.00 | 27 / 9 / 23 | 242 / 121 / 137 |
| QB150p | Part VI's y, last cell | 0.5227, 0.4834 | 1.47 | 0.0413 | 0.99; 1.14; 0.55 | 192 / 85 / 107 | 423 / 233 / 247 |
| QB150p | part A without the clock's swing | 0.5227, 0.4834 | 1.47 | 0.0413 | 1.88; 1.99; 1.00 | 27 / 9 / 23 | 242 / 121 / 137 |
| QB150p | first sitting's read | 0.5227, 0.4834 | 1.47 | 0.0413 | 1.95; 2.02; 1.02 | 25 / 7 / 20 | 233 / 124 / 131 |
| QV150p | part A as written | 0.5122, 0.4919 | 0.15 | 0.0203 | 0.99; 0.98; 0.49 | 254 / 109 / 127 | 440 / 240 / 259 |
| QV150p | Part VI's y, last cell | 0.5315, 0.5113 | 0.21 | 0.0203 | 0.59; 0.54; 0.28 | 429 / 242 / 252 | 505 / 338 / 362 |
| QV150p | part A without the clock's swing | 0.5315, 0.5113 | 0.20 | 0.0203 | 0.99; 0.98; 0.49 | 254 / 109 / 127 | 440 / 240 / 259 |
| QV150p | first sitting's read | 0.5315, 0.5113 | 0.20 | 0.0203 | 1.00; 1.00; 0.50 | 241 / 99 / 118 | 452 / 257 / 252 |
| MC1 | part A as written | 0.3492, 0.5048 | 53.12 | 0.4065 | 23.32; 22.51; - | 0 / 0 / 0 | - |
| MC1 | Part VI's y, last cell | 0.3635, 0.5136 | 50.19 | 0.3961 | 14.65; 14.75; - | 0 / 0 / 0 | - |
| MC1 | part A without the clock's swing | 0.3635, 0.5140 | 50.22 | 0.3965 | 22.42; 21.65; - | 0 / 0 / 0 | - |
| MC1 | first sitting's read | 0.3635, 0.5139 | 50.21 | 0.3965 | 22.29; 22.18; - | 0 / 0 / 0 | - |
| MC2 | part A as written | 0.3902, 0.4992 | 30.89 | 0.2592 | 13.90; 12.81; 6.25 | 0 / 0 / 0 | 0 / 0 / 0 |
| MC2 | Part VI's y, last cell | 0.4016, 0.5075 | 29.10 | 0.2503 | 8.75; 8.52; 4.25 | 0 / 0 / 0 | 0 / 0 / 0 |
| MC2 | part A without the clock's swing | 0.4014, 0.5074 | 29.28 | 0.2515 | 13.37; 12.33; 6.02 | 0 / 0 / 0 | 0 / 0 / 0 |
| MC2 | first sitting's read | 0.4014, 0.5074 | 29.27 | 0.2515 | 13.70; 12.52; 6.07 | 0 / 0 / 0 | 0 / 0 / 0 |
