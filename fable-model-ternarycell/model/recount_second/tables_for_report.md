### Table 1. Wrong reads at thermal noise (scale 1), full size

Sign input, unequal arms and signed digits: wrong with parity; wrong with the nearest count, of the reads. Bursts on or off and digits from zero: nearest count.

| set | K = 1 | K = 2 | K = 4 | K = 8 | K = 16 | K = 32 | K = 64 | works up to |
|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0; 0 of 16,384 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | K = 64 (largest counted) |
| R-SG-40 | 0; 0 of 16,384 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 2 of 256 | K = 64 (largest counted) |
| R-OO-85 | 0 of 16,384 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 0 of 256 | K = 64 (largest counted) |
| R-OO-40 | 0 of 16,384 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 1 of 256 | K = 32 |
| U-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 4 of 512 | 0; 14 of 256 | - | - |
| U-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 2 of 1,024 | 0; 15 of 512 | 0; 27 of 256 | - | - |
| S-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | K = 64 (largest counted) |
| S-SG-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | K = 64 (largest counted) |
| B2-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 4 of 512 | - | - | K = 16 (largest counted) |
| B2-SG-40 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 4 of 1,024 | 0; 26 of 512 | - | - | K = 16 (largest counted) |
| B2-OO-85 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 5 of 256 | - | - | K = 8 |
| B2-OO-40 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 5 of 512 | 6 of 256 | - | - | K = 4 |

### Table 2. Wrong reads at twice the thermal noise (scale 2)

| set | K = 1 | K = 2 | K = 4 | K = 8 | K = 16 | K = 32 | K = 64 | arm rows, lost; slots lost |
|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0; 0 of 8,192 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 5 of 128 | 1,024, 0; 0 |
| R-SG-40 | 0; 0 of 8,184 | 0; 0 of 4,088 | 0; 0 of 2,040 | 0; 0 of 1,016 | 0; 0 of 504 | 0; 5 of 248 | 0; 14 of 120 | 1,024, 2; 8 |
| R-OO-85 | 0 of 8,192 | 0 of 4,096 | 0 of 2,048 | 0 of 1,024 | 0 of 512 | 4 of 256 | 8 of 128 | 1,024, 0; 0 |
| R-OO-40 | 0 of 8,166 | 0 of 4,070 | 0 of 2,022 | 0 of 998 | 0 of 486 | 5 of 230 | 14 of 114 | 1,024, 2; 26 |
| S-SG-85 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 0 of 128 | 0; 0 of 64 | 512, 0; 0 |
| S-SG-40 | 0; 0 of 4,096 | 0; 0 of 2,048 | 0; 0 of 1,024 | 0; 0 of 512 | 0; 0 of 256 | 0; 3 of 128 | 0; 4 of 64 | 512, 0; 0 |

### Table 3. Step, axis, spread and F

F as the plan defines it: from the tuning groups with noise. Beside it 0.5 (parity: 1) over the root mean square of v - c of the test reads at scale 1. B2: thirds of a step.

| set | step | angle (deg) | tuning reads K = 1; 16 | spread K = 1; 16 | F plain K = 1; 16 (plan) | F parity K = 16 (plan) | root mean square of v - c, tests, K = 1; 16 (chance error) | 0.5 over it, K = 1; 16 |
|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0.57354 | -33.519 | 1,024; 64 | 0.01496; 0.07354 | 33.42; 6.80 | 13.60 | 0.01472 (0.00008); 0.05804 (0.00128) | 33.96; 8.61 |
| R-SG-40 | 0.39795 | -45.558 | 1,024; 64 | 0.01945; 0.06549 | 25.71; 7.63 | 15.27 | 0.02006 (0.00011); 0.08021 (0.00177) | 24.93; 6.23 |
| R-OO-85 | 0.57355 | -33.519 | 1,024; 64 | 0.01462; 0.05667 | 34.19; 8.82 | - | 0.01519 (0.00008); 0.06121 (0.00135) | 32.91; 8.17 |
| R-OO-40 | 0.39796 | -45.557 | 1,024; 64 | 0.02050; 0.07111 | 24.39; 7.03 | - | 0.02125 (0.00012); 0.08534 (0.00189) | 23.53; 5.86 |
| S-SG-85 | 0.57319 | -33.511 | 512; 32 | 0.01427; 0.05870 | 35.04; 8.52 | 17.04 | 0.01490 (0.00012); 0.05869 (0.00183) | 33.56; 8.52 |
| S-SG-40 | 0.39754 | -45.515 | 512; 32 | 0.01999; 0.09671 | 25.01; 5.17 | 10.34 | 0.02039 (0.00016); 0.08240 (0.00258) | 24.52; 6.07 |
| B2-SG-85 | 0.57354 | -33.519 | 512; 32 | 0.04701; 0.19529 | 10.64; 2.56 | 5.12 | 0.04576 (0.00036); 0.18322 (0.00573) | 10.93; 2.73 |
| B2-SG-40 | 0.39795 | -45.558 | 512; 32 | 0.06449; 0.24743 | 7.75; 2.02 | 4.04 | 0.06348 (0.00050); 0.25061 (0.00783) | 7.88; 2.00 |
| B2-OO-85 | 0.57355 | -33.519 | 512; 32 | 0.04456; 0.21074 | 11.22; 2.37 | - | 0.04652 (0.00051); 0.19447 (0.00859) | 10.75; 2.57 |
| B2-OO-40 | 0.39796 | -45.557 | 512; 32 | 0.06415; 0.24182 | 7.79; 2.07 | - | 0.06397 (0.00071); 0.23211 (0.01026) | 7.82; 2.15 |

Zeros (zero-high, zero-low; along, across): at most 6.4e-05 steps in every set. Largest y at g = 0: 1.8e-06 (R-OO-85), 9.5e-07 (R-OO-40). Largest v - c without noise at K = 16: R-SG-85 0.0054, R-SG-40 0.0037, R-OO-85 0.0051, R-OO-40 0.0023, S-SG-85 0.0087, S-SG-40 0.0100, B2-SG-85 0.0059, B2-SG-40 0.0066, B2-OO-85 0.0068, B2-OO-40 0.0062.

### Table 4. Unequal arms (U), scale 1, and the same groups without noise from the table of 2.3 (a)

| set | K | reads | wrong plain; parity: with noise | without noise | mean of v - c: with; without | root mean square of v - c: with; without | noise alone | largest | lowest right plain; parity |
|---|---|---|---|---|---|---|---|---|---|
| U-85 | 1 | 8,192 | 0; 0 | 0; 0 | +0.0007; +0.0007 | 0.0473; 0.0445 | 0.0148 | 0.1617 | 0.677; 0.838 |
| U-85 | 2 | 4,096 | 0; 0 | 0; 0 | +0.0015; +0.0013 | 0.0666; 0.0623 | 0.0211 | 0.2298 | 0.540; 0.770 |
| U-85 | 4 | 2,048 | 0; 0 | 0; 0 | +0.0030; +0.0027 | 0.0934; 0.0879 | 0.0291 | 0.3352 | 0.330; 0.665 |
| U-85 | 8 | 1,024 | 0; 0 | 0; 0 | +0.0060; +0.0053 | 0.1333; 0.1252 | 0.0408 | 0.4032 | 0.194; 0.597 |
| U-85 | 16 | 512 | 4; 0 | 3; 0 | +0.0120; +0.0106 | 0.1888; 0.1790 | 0.0585 | 0.6033 | 0.051; 0.397 |
| U-85 | 32 | 256 | 14; 0 | 7; 0 | +0.0239; +0.0212 | 0.2667; 0.2518 | 0.0839 | 0.7746 | 0.030; 0.225 |
| U-40 | 1 | 8,192 | 0; 0 | 0; 0 | +0.0009; +0.0006 | 0.0533; 0.0494 | 0.0200 | 0.1838 | 0.632; 0.816 |
| U-40 | 2 | 4,096 | 0; 0 | 0; 0 | +0.0019; +0.0012 | 0.0748; 0.0685 | 0.0288 | 0.2772 | 0.446; 0.723 |
| U-40 | 4 | 2,048 | 0; 0 | 0; 0 | +0.0037; +0.0024 | 0.1051; 0.0965 | 0.0408 | 0.3352 | 0.330; 0.665 |
| U-40 | 8 | 1,024 | 2; 0 | 0; 0 | +0.0075; +0.0047 | 0.1519; 0.1412 | 0.0586 | 0.5407 | 0.071; 0.459 |
| U-40 | 16 | 512 | 15; 0 | 9; 0 | +0.0150; +0.0095 | 0.2206; 0.2036 | 0.0821 | 0.7692 | 0.022; 0.231 |
| U-40 | 32 | 256 | 27; 0 | 20; 0 | +0.0299; +0.0190 | 0.2978; 0.2771 | 0.1115 | 0.9110 | 0.006; 0.089 |

### Table 5. Trims of 2.3 (b): shift d of the inner S gate of arm P (arm N nominal), slot 3, g = +1

| friction (ps) | eps of P | zero cell | d of the last row | my own zero of the curve | all zeros in the range | v left; w left | speed; density | v of the +1 or -1 cell |
|---|---|---|---|---|---|---|---|---|
| 0.85 | -0.02 | zero-high | -0.13736 | -0.13736 | -0.1374 | 4e-11; +0.0113 | 0.3228; 0.4640 | +0.9999 |
| 0.85 | -0.02 | zero-low | none | none | none (v from +0.0154 at -0.25 to +0.2009 at +0.25, smallest 0.0151 at -0.20) | - | - | - |
| 0.85 | -0.01 | zero-high | -0.07114 | -0.07114 | -0.0711 | -2e-13; +0.0039 | 0.3208; 0.4747 | +0.9999 |
| 0.85 | -0.01 | zero-low | -0.14178 | -0.14178 | -0.2344, -0.1418 | 8e-12; +0.1182 | 0.3455; 0.4014 | -0.9999 |
| 0.85 | +0.01 | zero-high | +0.07697 | +0.07697 | +0.0770 | 8e-12; -0.0000 | 0.3073; 0.5041 | +0.9999 |
| 0.85 | +0.01 | zero-low | +0.09173 | +0.09173 | +0.0917 | 3e-13; -0.0633 | 0.3258; 0.5678 | -0.9999 |
| 0.85 | +0.02 | zero-high | +0.16125 | +0.16125 | +0.1612 | 4e-13; +0.0046 | 0.2984; 0.5214 | +0.9999 |
| 0.85 | +0.02 | zero-low | +0.17117 | +0.17117 | +0.1712 | -2e-12; -0.1102 | 0.3181; 0.6255 | -0.9999 |
| 0.40 | -0.02 | zero-high | -0.15154 | -0.15154 | -0.1515 | 2e-12; +0.0111 | 0.2946; 0.4858 | +0.9997 |
| 0.40 | -0.02 | zero-low | -0.08818 | -0.08818 | -0.0882 | -5e-12; +0.0813 | 0.3683; 0.4030 | -0.9997 |
| 0.40 | -0.01 | zero-high | -0.07866 | -0.07866 | -0.0787 | 4e-14; +0.0039 | 0.2879; 0.4963 | +0.9997 |
| 0.40 | -0.01 | zero-low | -0.04502 | -0.04502 | -0.0450 | -2e-11; +0.0400 | 0.3610; 0.4404 | -0.9997 |
| 0.40 | +0.01 | zero-high | +0.08528 | +0.08528 | +0.0853 | 2e-12; -0.0004 | 0.2737; 0.5210 | +0.9997 |
| 0.40 | +0.01 | zero-low | +0.04682 | +0.04682 | +0.0468 | 1e-12; -0.0383 | 0.3459; 0.5210 | -0.9997 |
| 0.40 | +0.02 | zero-high | +0.17831 | +0.17831 | +0.1783 | -1e-12; +0.0030 | 0.2661; 0.5352 | +0.9997 |
| 0.40 | +0.02 | zero-low | +0.09537 | +0.09537 | +0.0954 | 5e-12; -0.0745 | 0.3385; 0.5641 | -0.9997 |

### Table 6. Two bits per slot without the table (g = size / 3), arithmetic from the frozen table, inputs of the test groups, no noise

| set | K = 2 | K = 4 | K = 8 | K = 16 |
|---|---|---|---|---|
| B2-SG-85 | 0; 218 of 4,096 | 4; 365 of 2,048 | 32; 344 of 1,024 | 61; 252 of 512 |
| B2-SG-40 | 0; 0 of 4,096 | 0; 50 of 2,048 | 1; 128 of 1,024 | 10; 133 of 512 |
| B2-OO-85 | 118 of 2,048 | 202 of 1,024 | 172 of 512 | 118 of 256 |
| B2-OO-40 | 0 of 2,048 | 42 of 1,024 | 74 of 512 | 63 of 256 |

### Table 7. One slot per activation (A8), e = v - sum of t x

| set | K | reads | root mean square of the sum | of e without noise | of e with noise | ratio without noise (dB) | ratio with noise (dB) |
|---|---|---|---|---|---|---|---|
| A8-85 | 1 | 4,096 | 0.497 | 0.00016 | 0.0157 | 70.1 | 30.0 |
| A8-85 | 16 | 256 | 2.187 | 0.00067 | 0.0661 | 70.3 | 30.4 |
| A8-85 | 64 | 64 | 3.988 | 0.00120 | 0.1209 | 70.4 | 30.4 |
| A8-40 | 1 | 4,096 | 0.463 | 0.00020 | 0.0215 | 67.2 | 26.7 |
| A8-40 | 16 | 256 | 1.933 | 0.00090 | 0.0795 | 66.7 | 27.7 |
| A8-40 | 64 | 64 | 3.764 | 0.00177 | 0.1807 | 66.6 | 26.4 |

### Table 8. T0, without noise (steps of T0's own held rows)

| what | 0.85 ps | 0.40 ps |
|---|---|---|
| step | 0.57354 | 0.39800 |
| angle (deg) | -33.550 | -45.586 |
| mirror, H | 0.0e+00 | 0.0e+00 |
| mirror, L | 0.0e+00 | 0.0e+00 |
| histories on or off: along | 3.3e-06 | 1.3e-05 |
| histories on or off: across | 1.7e-06 | 5.8e-06 |
| histories sign: along | 2.4e-07 | 1.9e-08 |
| histories sign: across | 5.8e-07 | 2.6e-08 |
| changed weight: along | 0.00137 | 0.00189 |
| changed weight: across | 0.00098 | 0.00134 |
| sizes changing at random: along | 0.00094 | 0.00051 |
| sizes changing at random: across | 0.00141 | 0.00161 |
| g_1 | 0.262080 | 0.281482 |
| g_2 | 0.561828 | 0.591877 |
| inner gate alone, outer gates at +0.2: step over s, angle | 0.9826, +0.31 deg | 0.9563, -1.33 deg |
| inner gate alone, outer gates at +0.6: step over s, angle | 0.9683, -0.71 deg | 0.9503, -1.92 deg |
| inner gate alone, outer gates at +1.0: step over s, angle | 0.9365, -0.71 deg | 0.9270, -2.05 deg |

### Table 9. Reads per engine at scale 1 (amendment A1, item 5): wrong plain of the reads; root mean square of v - c (chance error)

| set | K | processor, single | card, double | card, single | together |
|---|---|---|---|---|---|
| R-SG-85 | 1 | 0 of 4,096; 0.01470 (0.00016) | - | 0 of 12,288; 0.01473 (0.00009) | 0 of 16,384; 0.01472 (0.00008) |
| R-SG-85 | 16 | 0 of 256; 0.05686 (0.00251) | - | 0 of 768; 0.05843 (0.00149) | 0 of 1,024; 0.05804 (0.00128) |
| R-SG-40 | 1 | 0 of 4,096; 0.02030 (0.00022) | - | 0 of 12,288; 0.01998 (0.00013) | 0 of 16,384; 0.02006 (0.00011) |
| R-SG-40 | 16 | 0 of 256; 0.08555 (0.00378) | - | 0 of 768; 0.07835 (0.00200) | 0 of 1,024; 0.08021 (0.00177) |
| R-OO-85 | 1 | 0 of 768; 0.01487 (0.00038) | 0 of 3,328; 0.01543 (0.00019) | 0 of 12,288; 0.01515 (0.00010) | 0 of 16,384; 0.01519 (0.00008) |
| R-OO-85 | 16 | 0 of 48; 0.06157 (0.00628) | 0 of 208; 0.06618 (0.00324) | 0 of 768; 0.05977 (0.00153) | 0 of 1,024; 0.06121 (0.00135) |
| R-OO-40 | 1 | - | 0 of 4,096; 0.02100 (0.00023) | 0 of 12,288; 0.02133 (0.00014) | 0 of 16,384; 0.02125 (0.00012) |
| R-OO-40 | 16 | - | 0 of 256; 0.08268 (0.00365) | 0 of 768; 0.08621 (0.00220) | 0 of 1,024; 0.08534 (0.00189) |

### Table 10. Arm rows run again with the code's own engines

| rows | engine | arm rows | outputs compared | largest difference (steps) | rows with no difference in any output | same missing outputs, same losses | largest difference of speed; density |
|---|---|---|---|---|---|---|---|
| double precision, no noise, R-SG-85_tune0_g01 cells 9 to 16 | processor, f8 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, no noise, R-SG-40_tune0_g01 cells 9 to 16 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, noise scale 1, R-SG-85_test1_g09 cells 9 to 16 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, noise scale 1, R-SG-40_test1_g11 cells 1 to 8 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, noise scale 1, R-OO-40_tune1_g02 cells 1 to 8 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, noise scale 2, R-SG-85_test2_g06 cells 1 to 8 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| single precision, noise scale 2, tile with the lost row (chosen, not drawn), R-SG-40_test2_g07 cells 1 to 8 | processor, f4 | 16 | 798 | 0.0e+00 | 16 | yes, yes (1 lost) | 0.0e+00; 0.0e+00 |
| single precision, noise from 601 lanes, R-SG-85_tune1_g02 cells 1 to 8 | processor, f4 | 16 | 816 | 0.0e+00 | 16 | yes, yes | 0.0e+00; 0.0e+00 |
| cross check: rows of the card (single precision) on the processor in double precision, 601 lanes, B2-SG-85_test1_g30 cells 1 to 8 | processor, f8 | 16 | 816 | 1.4e-07 | 0 | yes, yes | 4.7e-04; 5.2e-04 |
| card_f8, all | card_f8 | 68 | 3,468 | 0.0e+00 | 68 | yes, yes | 0.0e+00; 0.0e+00 |
| card_f4, all | card_f4 | 579 | 29,445 | 0.0e+00 | 579 | yes, yes (3 lost) | 0.0e+00; 0.0e+00 |
| card_f8, rows of set U's trims (raw) | card_f8 | 54 | 648 | 0.0e+00 | 54 | yes, yes | 0.0e+00; 0.0e+00 |

### Table 11. Recount against the driver's `result8_second.json`

| part | whole numbers and words compared | real numbers compared | largest difference of a real number |
|---|---|---|---|
| T0 | 8 | 244 | 3.4e-15 |
| sets | 12 | 0 | 0.0e+00 |
| set R-SG-85 | 235 | 228 | 3.4e-14 |
| set R-SG-40 | 235 | 228 | 4.3e-14 |
| set R-OO-85 | 279 | 232 | 1.2e-14 |
| set R-OO-40 | 255 | 208 | 9.8e-15 |
| set S-SG-85 | 196 | 183 | 5.7e-14 |
| set S-SG-40 | 196 | 183 | 7.1e-15 |
| set B2-SG-85 | 89 | 71 | 8.7e-04 |
| set B2-SG-40 | 89 | 71 | 1.6e-03 |
| set B2-OO-85 | 99 | 62 | 1.1e-03 |
| set B2-OO-40 | 99 | 62 | 3.3e-03 |
| set A8-85 | 6 | 27 | 2.2e-12 |
| set A8-40 | 6 | 27 | 1.0e-12 |
| wrong reads | 230 | 115 | 5.0e-07 |
| U table | 81 | 320 | 0.0e+00 |
| U cells | 1 | 800 | 2.2e-16 |
| U trim | 5 | 119 | 1.2e-08 |
| set U-85 | 70 | 100 | 4.5e-07 |
| set U-40 | 70 | 145 | 5.0e-07 |
| **all** | **2,261** | **3,425** | **3.3e-03** |

### Table 12. Checks of the stored rows against the plan (`checks8_rows.json`)

| check | passed | detail |
|---|---|---|
| every name once, 32 rows and 17 slots per file, full number of groups of the plan | yes | 768 files, 24576 arm rows; sets with another number of groups: []; problems: [] |
| friction time, clock, noise scale and length error of every row are those of its set and part | yes | 0 wrong entries |
| level set of every arm and slot follows from kind and trit; both arms of a cell have the same trit, input and clock factor | yes | 0 wrong entries, 0 wrong zero words in 417792 arm slots |
| zero cells: in turn zero-high, zero-low in the order of the group (resident); by cell + slot number (swapped) | yes | 0 wrong of 13475 zero cells or cell slots |
| resident weights never change; slot 0 has g = +1 and the levels of slot 1 | yes | 0 changes, 0 wrong slots 0 |
| inputs, their values q and the clock factors g follow the plan (R, U, S: 2b - 1 or b; B2: table sizes; A8: G from the table) | yes | 0 wrong entries; A8: largest difference from my own G 0.0e+00; {'largest \|x - u(g)\| with u over g, A8-40': 0.0004074956061708157, 'largest \|x - u(g)\| with u over g, A8-85': 0.0001189099610459099} |
| trits, inputs and length errors drawn again from the stored seeds are the stored ones | yes | 0 differences |
| noise seeds follow the formula; no seed occurs twice in all sets together; rows without noise have none | yes | 22400 noisy arm rows, 22400 different seeds, 0 wrong |
| noise-free groups and the groups with noise of the same number have the same trits, inputs and levels | yes | 0 differences; R-SG-85 tune0/tune1 4 groups; R-SG-40 tune0/tune1 4 groups; R-OO-85 tune0/tune1 4 groups; R-OO-40 tune0/tune1 4 groups; S-SG-85 tune0/tune1 2 groups; S-SG-85 twin1/test1 4 groups; S-SG-40 tune0/tune1 2 groups; S-SG-40 twin1/test1 4 groups; B2-SG-85 tune0/tune1 2 groups; B2-SG-40 tune0/tune1 2 groups; B2-OO-85 tune0/tune1 2 groups; B2-OO-40 tune0/tune1 2 groups; A8-85 twin1/test1 16  ... (all of it in the file) |
| no two groups have the same draws and no two noisy arm rows have the same output | yes | 0 equal draws, 0 equal outputs among 22400 noisy arm rows |
| no arm row is used twice in one read or in two reads of the same K | yes | 0 sets of indices with a repeat |
| parity: every true count of the sign sets (R-SG, U, S-SG, B2-SG) has the parity of n | yes | 0 of 231584 reads |
| trit x input from the levels and the clock factors alone equals trit x q as stored (A8: within 2e-4 steps, inputs beyond the end of the table at its end) | yes | 0 of 196608 cell slots differ; A8 inputs beyond the end of the table (number, values of a, missing part of a step): {'A8-40': (33, [0, 255], 0.0004074956061708157), 'A8-85': (44, [0, 255], 0.0001189099610459099)} |
| the draws fit the plan's distributions (chi squared, probability above 0.001 each) | yes | trits 2.53 (p 0.282); bits 4.26 (p 0.039); B2-SG digits 1.52 (p 0.678); B2-OO digits 5.76 (p 0.124); A8 a in 16 bins 8.62 (p 0.896); eps 3.56 (p 0.469); trits [11750, 11604, 11846]; eps [139, 496, 764, 505, 144] |
| in noise-free rows of zero cells N gives minus P (all slots, three read ends) | yes | largest \|y_N + y_P\| 4.30e-06 steps |
| the noise of the arms is independent: mean square of the sum of 16 cells = sum of the 16 mean squares (within 4 chance errors) | yes | card f4, scale 1: 0.983 +- 0.018 (6336 reads); card f8, scale 1: 1.024 +- 0.066 (464 reads); card f4, scale 2: 0.950 +- 0.031 (2020 reads); card f8, scale 2: 0.905 +- 0.088 (256 reads); processor f4, scale 1: 1.005 +- 0.050 (816 reads); processor f4, scale 2: 1.035 +- 0.089 (250 reads) |
| the tuning rows were finished before the first test rows of the set were started; the table of sizes before B2 and A8 | yes | R-SG-85 axis rows done 05:00:20, own tuning done 05:00:20, first test batch started about 05:18:26; R-SG-40 axis rows done 05:17:25, own tuning done 05:17:25, first test batch started about 05:56:58; R-OO-85 axis rows done 07:44:39, own tuning done 07:44:39, first test batch started about 08:01:40; R-OO-40 axis rows done 08:01:28, own tuning done 08:01:28, first test batch started about 08:26:24;  ... (all of it in the file) |
| engine of every file is the one of the table in ROWS8.md | yes | 768 files compared, 0 differ |
| every stored ROW names its engine and generator (A1, item 5) | **no** | rows that do not (their file's head does): {'card f8': 704, 'processor f4': 2528, 'processor f8': 128} of {'card f4': 20480, 'card f8': 1440, 'processor f4': 2528, 'processor f8': 128} |
| the head of every file with noise names the generator | **no** | files without: ['R-SG-85 tune1 group 1', 'R-SG-85 tune1 group 2'] (ROWS8.md names it for them) |
| no row is lost at noise scale 0 or 1; every row without a finite output is marked lost | yes | lost: [('R-OO-40', 'test2', 14, 10, 'P', 'card f4', 14), ('R-OO-40', 'test2', 15, 15, 'P', 'card f4', 12), ('R-SG-40', 'test2', 7, 5, 'N', 'processor f4', 6), ('R-SG-40', 'test2', 26, 15, 'N', 'card f4', 2)]; rows with a missing output that are not marked: 0 |
