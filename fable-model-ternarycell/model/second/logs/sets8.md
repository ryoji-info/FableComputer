### Step, axis, zeros (noise-free tuning groups, read end 42.864)

| set | friction (ps), clock | weights, input | size | step | theta (deg) | zero-high: along, across | zero-low: along, across | largest y at g = 0 | largest speed, lowest density without noise | with noise, tuning | arm rows (lost) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 0.85, 0.260 | resident, sign | full | 0.57354 | -33.519 | -0.0000, -0.0000 | -0.0000, -0.0000 | - | 0.3342, 0.4879 | 0.3836, 0.3935 | 3328 (0) |
| R-SG-40 | 0.40, 0.375 | resident, sign | full | 0.39795 | -45.558 | -0.0000, -0.0000 | -0.0000, +0.0000 | - | 0.3535, 0.4769 | 0.4118, 0.3779 | 3328 (2) |
| R-OO-85 | 0.85, 0.260 | resident, on or off | full | 0.57355 | -33.519 | +0.0000, -0.0000 | -0.0000, -0.0000 | 1.8e-06 | 0.3342, 0.4881 | 0.3957, 0.3884 | 3328 (0) |
| R-OO-40 | 0.40, 0.375 | resident, on or off | full | 0.39796 | -45.557 | +0.0000, +0.0000 | +0.0000, -0.0000 | 9.5e-07 | 0.3535, 0.4765 | 0.4065, 0.3908 | 3328 (2) |

### Spread and F (tuning groups), noise-free reads

| set | K | tuning reads | spread (steps) | F plain | F parity | noise-free reads: wrong plain, wrong parity | largest size of v - c without noise |
|---|---|---|---|---|---|---|---|
| R-SG-85 | 1 | 1024 | 0.01496 | 33.42 | 66.85 | 1024: 0, 0 | 0.0009 |
| R-SG-85 | 2 | 512 | 0.02237 | 22.35 | 44.71 | 512: 0, 0 | 0.0019 |
| R-SG-85 | 4 | 256 | 0.03263 | 15.32 | 30.65 | 256: 0, 0 | 0.0038 |
| R-SG-85 | 8 | 128 | 0.04767 | 10.49 | 20.98 | 128: 0, 0 | 0.0036 |
| R-SG-85 | 16 | 64 | 0.07354 | 6.80 | 13.60 | 64: 0, 0 | 0.0054 |
| R-SG-85 | 32 | 32 | 0.10708 | 4.67 | 9.34 | 32: 0, 0 | 0.0072 |
| R-SG-85 | 64 | 16 | 0.14184 | 3.53 | 7.05 | 16: 0, 0 | 0.0109 |
| R-SG-40 | 1 | 1024 | 0.01945 | 25.71 | 51.42 | 1024: 0, 0 | 0.0007 |
| R-SG-40 | 2 | 512 | 0.02752 | 18.17 | 36.33 | 512: 0, 0 | 0.0014 |
| R-SG-40 | 4 | 256 | 0.03797 | 13.17 | 26.34 | 256: 0, 0 | 0.0028 |
| R-SG-40 | 8 | 128 | 0.05199 | 9.62 | 19.23 | 128: 0, 0 | 0.0035 |
| R-SG-40 | 16 | 64 | 0.06549 | 7.63 | 15.27 | 64: 0, 0 | 0.0037 |
| R-SG-40 | 32 | 32 | 0.09437 | 5.30 | 10.60 | 32: 0, 0 | 0.0041 |
| R-SG-40 | 64 | 16 | 0.12267 | 4.08 | 8.15 | 16: 0, 0 | 0.0055 |
| R-OO-85 | 1 | 1024 | 0.01462 | 34.19 | - | 1024: 0, - | 0.0010 |
| R-OO-85 | 2 | 512 | 0.02048 | 24.42 | - | 512: 0, - | 0.0019 |
| R-OO-85 | 4 | 256 | 0.02887 | 17.32 | - | 256: 0, - | 0.0019 |
| R-OO-85 | 8 | 128 | 0.03903 | 12.81 | - | 128: 0, - | 0.0034 |
| R-OO-85 | 16 | 64 | 0.05667 | 8.82 | - | 64: 0, - | 0.0051 |
| R-OO-85 | 32 | 32 | 0.08206 | 6.09 | - | 32: 0, - | 0.0032 |
| R-OO-85 | 64 | 16 | 0.10857 | 4.61 | - | 16: 0, - | 0.0027 |
| R-OO-40 | 1 | 1024 | 0.02050 | 24.39 | - | 1024: 0, - | 0.0007 |
| R-OO-40 | 2 | 512 | 0.02945 | 16.98 | - | 512: 0, - | 0.0014 |
| R-OO-40 | 4 | 256 | 0.04083 | 12.25 | - | 256: 0, - | 0.0017 |
| R-OO-40 | 8 | 128 | 0.05463 | 9.15 | - | 128: 0, - | 0.0014 |
| R-OO-40 | 16 | 64 | 0.07111 | 7.03 | - | 64: 0, - | 0.0023 |
| R-OO-40 | 32 | 32 | 0.10097 | 4.95 | - | 32: 0, - | 0.0028 |
| R-OO-40 | 64 | 16 | 0.15059 | 3.32 | - | 16: 0, - | 0.0023 |

### Counted reads (test groups)

"F of the test reads" (an addition): 0.5 (plain) or 1 (parity) over the root mean square of v less the v that the four mean outputs of the noise-free tuning rows give for the same read.

| set | K | noise scale | groups | reads | wrong, plain | wrong, parity | mean of v - c | root mean square of v - c | largest size of v - c | lowest right: plain, parity | F of the test reads: plain; parity | works |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 1 | 1 | 64 | 16384 | 0 | 0 | -0.0001 | 0.0147 | 0.0753 | 0.849, 0.925 | 33.96; 67.92 | yes |
| R-SG-85 | 1 | 2 | 32 | 8192 | 0 | 0 | -0.0001 | 0.0297 | 0.1196 | 0.761, 0.880 | 16.85; 33.71 |  |
| R-SG-85 | 2 | 1 | 64 | 8192 | 0 | 0 | -0.0001 | 0.0206 | 0.0921 | 0.816, 0.908 | 24.33; 48.66 | yes |
| R-SG-85 | 2 | 2 | 32 | 4096 | 0 | 0 | -0.0003 | 0.0414 | 0.1784 | 0.643, 0.822 | 12.09; 24.18 |  |
| R-SG-85 | 4 | 1 | 64 | 4096 | 0 | 0 | -0.0002 | 0.0292 | 0.1009 | 0.798, 0.899 | 17.15; 34.30 | yes |
| R-SG-85 | 4 | 2 | 32 | 2048 | 0 | 0 | -0.0005 | 0.0587 | 0.2324 | 0.535, 0.768 | 8.52; 17.03 |  |
| R-SG-85 | 8 | 1 | 64 | 2048 | 0 | 0 | -0.0004 | 0.0416 | 0.1616 | 0.677, 0.838 | 12.01; 24.02 | yes |
| R-SG-85 | 8 | 2 | 32 | 1024 | 0 | 0 | -0.0011 | 0.0829 | 0.3198 | 0.360, 0.680 | 6.03; 12.07 |  |
| R-SG-85 | 16 | 1 | 64 | 1024 | 0 | 0 | -0.0008 | 0.0580 | 0.2025 | 0.595, 0.797 | 8.61; 17.23 | yes |
| R-SG-85 | 16 | 2 | 32 | 512 | 0 | 0 | -0.0021 | 0.1193 | 0.3800 | 0.240, 0.620 | 4.19; 8.38 |  |
| R-SG-85 | 32 | 1 | 64 | 512 | 0 | 0 | -0.0017 | 0.0815 | 0.2597 | 0.481, 0.740 | 6.14; 12.27 | yes |
| R-SG-85 | 32 | 2 | 32 | 256 | 0 | 0 | -0.0043 | 0.1647 | 0.4306 | 0.139, 0.569 | 3.04; 6.07 |  |
| R-SG-85 | 64 | 1 | 64 | 256 | 0 | 0 | -0.0034 | 0.1184 | 0.3290 | 0.342, 0.671 | 4.22; 8.45 | yes |
| R-SG-85 | 64 | 2 | 32 | 128 | 5 | 0 | -0.0086 | 0.2307 | 0.7048 | 0.111, 0.295 | 2.17; 4.33 |  |
| R-SG-40 | 1 | 1 | 64 | 16384 | 0 | 0 | -0.0001 | 0.0201 | 0.0808 | 0.838, 0.919 | 24.93; 49.85 | yes |
| R-SG-40 | 1 | 2 | 32 | 8184 | 0 | 0 | -0.0005 | 0.0399 | 0.1693 | 0.661, 0.831 | 12.54; 25.07 |  |
| R-SG-40 | 2 | 1 | 64 | 8192 | 0 | 0 | -0.0002 | 0.0287 | 0.1163 | 0.767, 0.884 | 17.41; 34.82 | yes |
| R-SG-40 | 2 | 2 | 32 | 4088 | 0 | 0 | -0.0011 | 0.0567 | 0.2050 | 0.590, 0.795 | 8.82; 17.63 |  |
| R-SG-40 | 4 | 1 | 64 | 4096 | 0 | 0 | -0.0003 | 0.0408 | 0.1639 | 0.672, 0.836 | 12.26; 24.51 | yes |
| R-SG-40 | 4 | 2 | 32 | 2040 | 0 | 0 | -0.0021 | 0.0805 | 0.2571 | 0.486, 0.743 | 6.21; 12.42 |  |
| R-SG-40 | 8 | 1 | 64 | 2048 | 0 | 0 | -0.0006 | 0.0564 | 0.1858 | 0.628, 0.814 | 8.87; 17.74 | yes |
| R-SG-40 | 8 | 2 | 32 | 1016 | 0 | 0 | -0.0042 | 0.1109 | 0.4229 | 0.154, 0.577 | 4.51; 9.02 |  |
| R-SG-40 | 16 | 1 | 64 | 1024 | 0 | 0 | -0.0012 | 0.0802 | 0.2806 | 0.439, 0.719 | 6.23; 12.47 | yes |
| R-SG-40 | 16 | 2 | 32 | 504 | 0 | 0 | -0.0085 | 0.1526 | 0.4575 | 0.085, 0.542 | 3.28; 6.55 |  |
| R-SG-40 | 32 | 1 | 64 | 512 | 0 | 0 | -0.0025 | 0.1160 | 0.4482 | 0.104, 0.552 | 4.31; 8.62 | yes |
| R-SG-40 | 32 | 2 | 32 | 248 | 5 | 0 | -0.0180 | 0.2114 | 0.5633 | 0.018, 0.437 | 2.36; 4.73 |  |
| R-SG-40 | 64 | 1 | 64 | 256 | 2 | 0 | -0.0049 | 0.1640 | 0.5412 | 0.052, 0.459 | 3.05; 6.10 | yes |
| R-SG-40 | 64 | 2 | 32 | 120 | 14 | 0 | -0.0309 | 0.3028 | 0.8277 | 0.092, 0.172 | 1.65; 3.30 |  |
| R-OO-85 | 1 | 1 | 64 | 16384 | 0 | - | +0.0001 | 0.0152 | 0.0577 | 0.885, - | 32.91; - | yes |
| R-OO-85 | 1 | 2 | 32 | 8192 | 0 | - | -0.0001 | 0.0303 | 0.1142 | 0.772, - | 16.50; - |  |
| R-OO-85 | 2 | 1 | 64 | 8192 | 0 | - | +0.0002 | 0.0217 | 0.0906 | 0.819, - | 23.01; - | yes |
| R-OO-85 | 2 | 2 | 32 | 4096 | 0 | - | -0.0003 | 0.0427 | 0.1432 | 0.714, - | 11.72; - |  |
| R-OO-85 | 4 | 1 | 64 | 4096 | 0 | - | +0.0004 | 0.0307 | 0.1072 | 0.786, - | 16.30; - | yes |
| R-OO-85 | 4 | 2 | 32 | 2048 | 0 | - | -0.0005 | 0.0610 | 0.1895 | 0.621, - | 8.19; - |  |
| R-OO-85 | 8 | 1 | 64 | 2048 | 0 | - | +0.0009 | 0.0431 | 0.1755 | 0.649, - | 11.61; - | yes |
| R-OO-85 | 8 | 2 | 32 | 1024 | 0 | - | -0.0010 | 0.0838 | 0.2975 | 0.405, - | 5.97; - |  |
| R-OO-85 | 16 | 1 | 64 | 1024 | 0 | - | +0.0017 | 0.0612 | 0.2464 | 0.507, - | 8.17; - | yes |
| R-OO-85 | 16 | 2 | 32 | 512 | 0 | - | -0.0021 | 0.1175 | 0.3689 | 0.262, - | 4.26; - |  |
| R-OO-85 | 32 | 1 | 64 | 512 | 0 | - | +0.0034 | 0.0872 | 0.2918 | 0.416, - | 5.74; - | yes |
| R-OO-85 | 32 | 2 | 32 | 256 | 4 | - | -0.0042 | 0.1715 | 0.5583 | 0.035, - | 2.92; - |  |
| R-OO-85 | 64 | 1 | 64 | 256 | 0 | - | +0.0068 | 0.1244 | 0.3981 | 0.204, - | 4.02; - | yes |
| R-OO-85 | 64 | 2 | 32 | 128 | 8 | - | -0.0083 | 0.2371 | 0.6632 | 0.019, - | 2.11; - |  |
| R-OO-40 | 1 | 1 | 64 | 16384 | 0 | - | -0.0001 | 0.0213 | 0.0899 | 0.820, - | 23.53; - | yes |
| R-OO-40 | 1 | 2 | 32 | 8166 | 0 | - | -0.0002 | 0.0425 | 0.1717 | 0.657, - | 11.76; - |  |
| R-OO-40 | 2 | 1 | 64 | 8192 | 0 | - | -0.0002 | 0.0297 | 0.1153 | 0.769, - | 16.83; - | yes |
| R-OO-40 | 2 | 2 | 32 | 4070 | 0 | - | -0.0003 | 0.0602 | 0.2216 | 0.557, - | 8.31; - |  |
| R-OO-40 | 4 | 1 | 64 | 4096 | 0 | - | -0.0003 | 0.0420 | 0.1317 | 0.737, - | 11.90; - | yes |
| R-OO-40 | 4 | 2 | 32 | 2022 | 0 | - | -0.0006 | 0.0838 | 0.3416 | 0.317, - | 5.97; - |  |
| R-OO-40 | 8 | 1 | 64 | 2048 | 0 | - | -0.0007 | 0.0606 | 0.2038 | 0.592, - | 8.25; - | yes |
| R-OO-40 | 8 | 2 | 32 | 998 | 0 | - | -0.0015 | 0.1150 | 0.4186 | 0.163, - | 4.35; - |  |
| R-OO-40 | 16 | 1 | 64 | 1024 | 0 | - | -0.0014 | 0.0853 | 0.3231 | 0.354, - | 5.86; - | yes |
| R-OO-40 | 16 | 2 | 32 | 486 | 0 | - | -0.0034 | 0.1650 | 0.4824 | 0.035, - | 3.03; - |  |
| R-OO-40 | 32 | 1 | 64 | 512 | 0 | - | -0.0028 | 0.1188 | 0.3897 | 0.221, - | 4.21; - | yes |
| R-OO-40 | 32 | 2 | 32 | 230 | 5 | - | -0.0048 | 0.2251 | 0.5982 | 0.015, - | 2.22; - |  |
| R-OO-40 | 64 | 1 | 64 | 256 | 1 | - | -0.0056 | 0.1728 | 0.5088 | 0.073, - | 2.89; - | no |
| R-OO-40 | 64 | 2 | 32 | 114 | 14 | - | -0.0112 | 0.3326 | 1.0347 | 0.011, - | 1.50; - |  |

### Test reads per engine, for the sets that hold rows of more than one engine (amendment A1, item 5), K = 1 and K = 16

The other K are in result8_second.json (by_engine; "both" there: reads joined from groups of two engines). The chance error of a root mean square from n reads is taken as 1 / sqrt(2 n) of it.

| set | K | noise scale | engine | reads | wrong, plain | wrong, parity | mean of v - c | root mean square of v - c (chance error) | largest size of v - c |
|---|---|---|---|---|---|---|---|---|---|
| R-SG-85 | 1 | 1 | processor | 4096 | 0 | 0 | -0.0003 | 0.0147 (0.0002) | 0.0506 |
| R-SG-85 | 1 | 1 | card, single | 12288 | 0 | 0 | +0.0000 | 0.0147 (0.0001) | 0.0753 |
| R-SG-85 | 1 | 2 | processor | 2048 | 0 | 0 | +0.0001 | 0.0296 (0.0005) | 0.1178 |
| R-SG-85 | 1 | 2 | card, single | 6144 | 0 | 0 | -0.0002 | 0.0297 (0.0003) | 0.1196 |
| R-SG-85 | 16 | 1 | processor | 256 | 0 | 0 | -0.0048 | 0.0569 (0.0025) | 0.2025 |
| R-SG-85 | 16 | 1 | card, single | 768 | 0 | 0 | +0.0005 | 0.0584 (0.0015) | 0.1952 |
| R-SG-85 | 16 | 2 | processor | 128 | 0 | 0 | +0.0023 | 0.1292 (0.0081) | 0.3800 |
| R-SG-85 | 16 | 2 | card, single | 384 | 0 | 0 | -0.0036 | 0.1158 (0.0042) | 0.3718 |
| R-SG-40 | 1 | 1 | processor | 4096 | 0 | 0 | -0.0000 | 0.0203 (0.0002) | 0.0773 |
| R-SG-40 | 1 | 1 | card, single | 12288 | 0 | 0 | -0.0001 | 0.0200 (0.0001) | 0.0808 |
| R-SG-40 | 1 | 2 | processor | 2042 | 0 | 0 | -0.0002 | 0.0391 (0.0006) | 0.1693 |
| R-SG-40 | 1 | 2 | card, single | 6142 | 0 | 0 | -0.0006 | 0.0401 (0.0004) | 0.1662 |
| R-SG-40 | 16 | 1 | processor | 256 | 0 | 0 | -0.0004 | 0.0856 (0.0038) | 0.2412 |
| R-SG-40 | 16 | 1 | card, single | 768 | 0 | 0 | -0.0015 | 0.0784 (0.0020) | 0.2806 |
| R-SG-40 | 16 | 2 | processor | 122 | 0 | 0 | -0.0022 | 0.1526 (0.0098) | 0.4400 |
| R-SG-40 | 16 | 2 | card, single | 382 | 0 | 0 | -0.0105 | 0.1526 (0.0055) | 0.4575 |
| R-OO-85 | 1 | 1 | processor | 768 | 0 | - | +0.0000 | 0.0149 (0.0004) | 0.0522 |
| R-OO-85 | 1 | 1 | card, double | 3328 | 0 | - | +0.0001 | 0.0154 (0.0002) | 0.0577 |
| R-OO-85 | 1 | 1 | card, single | 12288 | 0 | - | +0.0001 | 0.0151 (0.0001) | 0.0567 |
| R-OO-85 | 1 | 2 | card, double | 2048 | 0 | - | -0.0005 | 0.0304 (0.0005) | 0.1134 |
| R-OO-85 | 1 | 2 | card, single | 6144 | 0 | - | -0.0000 | 0.0303 (0.0003) | 0.1142 |
| R-OO-85 | 16 | 1 | processor | 48 | 0 | - | +0.0004 | 0.0616 (0.0063) | 0.1621 |
| R-OO-85 | 16 | 1 | card, double | 208 | 0 | - | +0.0010 | 0.0662 (0.0032) | 0.1887 |
| R-OO-85 | 16 | 1 | card, single | 768 | 0 | - | +0.0020 | 0.0598 (0.0015) | 0.2464 |
| R-OO-85 | 16 | 2 | card, double | 128 | 0 | - | -0.0073 | 0.1163 (0.0073) | 0.3238 |
| R-OO-85 | 16 | 2 | card, single | 384 | 0 | - | -0.0003 | 0.1179 (0.0043) | 0.3689 |
| R-OO-40 | 1 | 1 | card, double | 4096 | 0 | - | -0.0003 | 0.0210 (0.0002) | 0.0899 |
| R-OO-40 | 1 | 1 | card, single | 12288 | 0 | - | -0.0000 | 0.0213 (0.0001) | 0.0820 |
| R-OO-40 | 1 | 2 | card, double | 2048 | 0 | - | +0.0001 | 0.0434 (0.0007) | 0.1717 |
| R-OO-40 | 1 | 2 | card, single | 6118 | 0 | - | -0.0003 | 0.0422 (0.0004) | 0.1636 |
| R-OO-40 | 16 | 1 | card, double | 256 | 0 | - | -0.0050 | 0.0827 (0.0037) | 0.2373 |
| R-OO-40 | 16 | 1 | card, single | 768 | 0 | - | -0.0002 | 0.0862 (0.0022) | 0.3231 |
| R-OO-40 | 16 | 2 | card, double | 128 | 0 | - | +0.0015 | 0.1648 (0.0103) | 0.4318 |
| R-OO-40 | 16 | 2 | card, single | 358 | 0 | - | -0.0051 | 0.1650 (0.0062) | 0.4824 |

### Seconds per arm row of 17 slots, by engine

| set | engine | arm rows | seconds per arm row |
|---|---|---|---|
| R-SG-85 | processor, double precision, without noise | 128 | 24.58 |
| R-SG-85 | processor, single precision, with noise | 896 | 15.30 |
| R-SG-85 | card, single precision, with noise | 2304 | 0.04 |
| R-SG-40 | processor, single precision, without noise | 128 | 10.68 |
| R-SG-40 | processor, single precision, with noise | 896 | 14.54 |
| R-SG-40 | card, single precision, with noise | 2304 | 0.04 |
| R-OO-85 | processor, single precision, without noise | 128 | 10.90 |
| R-OO-85 | processor, single precision, with noise | 224 | 16.11 |
| R-OO-85 | card, double precision, with noise | 672 | 0.65 |
| R-OO-85 | card, single precision, with noise | 2304 | 0.04 |
| R-OO-40 | processor, single precision, without noise | 128 | 10.44 |
| R-OO-40 | processor, single precision, with noise | 128 | 14.69 |
| R-OO-40 | card, double precision, with noise | 768 | 0.67 |
| R-OO-40 | card, single precision, with noise | 2304 | 0.04 |

### Speed and density of the test groups

| set | noise scale | largest speed | lowest density | rows lost |
|---|---|---|---|---|
| R-SG-85 | 1 | 0.3970 | 0.3627 | 0 |
| R-SG-85 | 2 | 0.4258 | 0.2656 | 0 |
| R-SG-40 | 1 | 0.4175 | 0.3524 | 0 |
| R-SG-40 | 2 | 0.4290 | 0.0104 | 2 |
| R-OO-85 | 1 | 0.3986 | 0.3716 | 0 |
| R-OO-85 | 2 | 0.4243 | 0.2922 | 0 |
| R-OO-40 | 1 | 0.4181 | 0.3580 | 0 |
| R-OO-40 | 2 | 0.4289 | 0.0493 | 2 |

Wrong reads, one by one (first 40 of each set and K with the decoding of the set):

- R-OO-85, K = 32, scale 2, groups [9, 10], first cell 1, slot 4: count 0 (17 cells with a nonzero trit), v = -0.5374, plain -1, parity -
- R-OO-85, K = 32, scale 2, groups [17, 18], first cell 1, slot 6: count -2 (20 cells with a nonzero trit), v = -2.5583, plain -3, parity -
- R-OO-85, K = 32, scale 2, groups [19, 20], first cell 1, slot 8: count 0 (19 cells with a nonzero trit), v = -0.5106, plain -1, parity -
- R-OO-85, K = 32, scale 2, groups [23, 24], first cell 1, slot 8: count 4 (25 cells with a nonzero trit), v = 4.5492, plain 5, parity -
- R-OO-85, K = 64, scale 2, groups [1, 2, 3, 4], first cell 1, slot 10: count 0 (45 cells with a nonzero trit), v = -0.6632, plain -1, parity -
- R-OO-85, K = 64, scale 2, groups [1, 2, 3, 4], first cell 1, slot 11: count 2 (45 cells with a nonzero trit), v = 2.5218, plain 3, parity -
- R-OO-85, K = 64, scale 2, groups [9, 10, 11, 12], first cell 1, slot 16: count -3 (35 cells with a nonzero trit), v = -2.4098, plain -2, parity -
- R-OO-85, K = 64, scale 2, groups [17, 18, 19, 20], first cell 1, slot 6: count -7 (39 cells with a nonzero trit), v = -7.5400, plain -8, parity -
- R-OO-85, K = 64, scale 2, groups [17, 18, 19, 20], first cell 1, slot 8: count 0 (39 cells with a nonzero trit), v = -0.5764, plain -1, parity -
- R-OO-85, K = 64, scale 2, groups [17, 18, 19, 20], first cell 1, slot 15: count -10 (39 cells with a nonzero trit), v = -9.4260, plain -9, parity -
- R-OO-85, K = 64, scale 2, groups [21, 22, 23, 24], first cell 1, slot 8: count 10 (46 cells with a nonzero trit), v = 10.5541, plain 11, parity -
- R-OO-85, K = 64, scale 2, groups [29, 30, 31, 32], first cell 1, slot 12: count 0 (38 cells with a nonzero trit), v = 0.5821, plain 1, parity -
- R-OO-40, K = 32, scale 2, groups [3, 4], first cell 1, slot 8: count 7 (24 cells with a nonzero trit), v = 6.4018, plain 6, parity -
- R-OO-40, K = 32, scale 2, groups [11, 12], first cell 1, slot 7: count 0 (19 cells with a nonzero trit), v = -0.5862, plain -1, parity -
- R-OO-40, K = 32, scale 2, groups [11, 12], first cell 1, slot 10: count 2 (19 cells with a nonzero trit), v = 1.4683, plain 1, parity -
- R-OO-40, K = 32, scale 2, groups [25, 26], first cell 1, slot 7: count -2 (21 cells with a nonzero trit), v = -1.4164, plain -1, parity -
- R-OO-40, K = 32, scale 2, groups [27, 28], first cell 1, slot 16: count 1 (19 cells with a nonzero trit), v = 0.4256, plain 0, parity -
- R-OO-40, K = 64, scale 1, groups [45, 46, 47, 48], first cell 1, slot 7: count 2 (36 cells with a nonzero trit), v = 1.4912, plain 1, parity -
- R-OO-40, K = 64, scale 2, groups [1, 2, 3, 4], first cell 1, slot 4: count 2 (47 cells with a nonzero trit), v = 2.5386, plain 3, parity -
- R-OO-40, K = 64, scale 2, groups [1, 2, 3, 4], first cell 1, slot 8: count 5 (47 cells with a nonzero trit), v = 4.1152, plain 4, parity -
- R-OO-40, K = 64, scale 2, groups [1, 2, 3, 4], first cell 1, slot 13: count 4 (47 cells with a nonzero trit), v = 4.5178, plain 5, parity -
- R-OO-40, K = 64, scale 2, groups [5, 6, 7, 8], first cell 1, slot 9: count 4 (43 cells with a nonzero trit), v = 4.5571, plain 5, parity -
- R-OO-40, K = 64, scale 2, groups [5, 6, 7, 8], first cell 1, slot 13: count 3 (43 cells with a nonzero trit), v = 2.4988, plain 2, parity -
- R-OO-40, K = 64, scale 2, groups [9, 10, 11, 12], first cell 1, slot 8: count -1 (40 cells with a nonzero trit), v = -0.3595, plain 0, parity -
- R-OO-40, K = 64, scale 2, groups [9, 10, 11, 12], first cell 1, slot 15: count -1 (40 cells with a nonzero trit), v = -0.4741, plain 0, parity -
- R-OO-40, K = 64, scale 2, groups [17, 18, 19, 20], first cell 1, slot 11: count 0 (44 cells with a nonzero trit), v = 0.6878, plain 1, parity -
- R-OO-40, K = 64, scale 2, groups [17, 18, 19, 20], first cell 1, slot 16: count -1 (44 cells with a nonzero trit), v = -1.6164, plain -2, parity -
- R-OO-40, K = 64, scale 2, groups [21, 22, 23, 24], first cell 1, slot 5: count 0 (43 cells with a nonzero trit), v = -0.5839, plain -1, parity -
- R-OO-40, K = 64, scale 2, groups [25, 26, 27, 28], first cell 1, slot 13: count 5 (40 cells with a nonzero trit), v = 5.5272, plain 6, parity -
- R-OO-40, K = 64, scale 2, groups [25, 26, 27, 28], first cell 1, slot 16: count -4 (40 cells with a nonzero trit), v = -5.0347, plain -5, parity -
- R-OO-40, K = 64, scale 2, groups [29, 30, 31, 32], first cell 1, slot 11: count -5 (42 cells with a nonzero trit), v = -5.8034, plain -6, parity -
- R-OO-40, K = 64, scale 2, groups [29, 30, 31, 32], first cell 1, slot 13: count 0 (42 cells with a nonzero trit), v = -0.5000, plain -1, parity -
