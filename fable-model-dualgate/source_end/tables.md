# Tables B7, B8 and B9 of Part V, and the single pumped cell

Written by `paper_tables.py` from the stored results. All numbers are results of the model; counts are counts, not rates.

## Table B7. The half adder with the right number of conditions at the source end

Wrong SUMs at the gate / after one / after two followers, and the margin: how far the largest fluid speed stays below the ceiling 0.429. No CARRY and no OR was wrong. "Earlier runs": the runs as published, with both conditions at all times.

| depth | code; grid | noise; slots | earlier runs | density kept | pressure kept |
|---|---|---|---|---|---|
| 0.1259 | first; MC99 | none; 16 | 0 / 0 / 0; 18.0 % | 0 / 0 / 0; 18.5 % | 0 / 0 / 0; 18.2 % |
| 0.1259 | first; MC99 | thermal; 128 | 0 / 1 / 3; 16.8 % | 0 / 1 / 3; 17.5 % | 0 / 1 / 3; 17.0 % |
| 0.1259 | first; MC99 | twice; 128 | 5 / 13 / 16; 16.1 % | 4 / 14 / 13; 16.8 % | 5 / 10 / 16; 16.3 % |
| 0.1259 | first; MC99 | thermal; 1024 | 0 / 11 / 34; 16.5 % | 1 / 10 / 24; 17.2 % | 0 / 10 / 28; 16.6 % |
| 0.1259 | first; MC99 | twice; 1024 | 26 / 80 / 117; 14.3 % | 31 / 83 / 115; 15.7 % | 27 / 78 / 105; 14.4 % |
| 0.1259 | second; RM240 | none; 16 | 0 / 0 / 0; 18.2 % | 0 / 0 / 0; 17.7 % | 0 / 0 / 0; 17.0 % |
| 0.1259 | second; RM240 | thermal; 128 | 0 / 0 / 0; 17.0 % | 0 / 5 / 5; 16.9 % | 0 / 0 / 1; 15.6 % |
| 0.1407 | first; MC99 | none; 16 | 0 / 0 / 0; 10.8 % | 0 / 0 / 0; 13.3 % | 0 / 0 / 0; 10.6 % |
| 0.1407 | first; MC99 | thermal; 320 | 0 / 0 / 0; 9.3 % | 0 / 0 / 0; 11.4 % | 0 / 0 / 0; 9.2 % |
| 0.1407 | first; MC99 | twice; 320 | 2 / 8 / 7; 7.8 % | 2 / 10 / 8; 9.6 % | 2 / 8 / 7; 7.8 % |
| 0.1407 | first; MC99 | thermal; 1024 | 0 / 0 / 0; 9.1 % | 0 / 0 / 1; 11.2 % | 0 / 0 / 0; 9.0 % |
| 0.1407 | first; MC99 | twice; 1024 | 5 / 18 / 27; 8.1 % | 8 / 29 / 31; 9.8 % | 5 / 19 / 28; 8.1 % |
| 0.1407 | first; MC99 | thermal; 2048 | 0 / 2 / 3; 9.1 % | 0 / 5 / 6; 11.4 % | 0 / 1 / 3; 9.1 % |
| 0.1407 | first; MC99 | twice; 2048 | 6 / 41 / 50; 7.9 % | 18 / 56 / 74; 9.6 % | 6 / 40 / 46; 7.9 % |
| 0.1407 | first; MC159 | none; 16 | 0 / 0 / 0; 10.2 % | 0 / 0 / 0; 12.9 % | 0 / 0 / 0; 10.3 % |
| 0.1407 | first; MC159 | thermal; 32 | 0 / 0 / 0; 9.4 % | 0 / 0 / 0; 11.6 % | 0 / 0 / 0; 9.5 % |
| 0.1407 | first; MC159 | twice; 32 | 1 / 2 / 2; 8.9 % | 2 / 2 / 2; 10.7 % | 1 / 2 / 2; 9.0 % |
| 0.1407 | first; MC159 | thermal; 256 | 0 / 0 / 0; 9.0 % | 0 / 0 / 1; 10.8 % | 0 / 0 / 0; 9.0 % |
| 0.1407 | first; MC159 | twice; 256 | 0 / 0 / 3; 8.0 % | 2 / 5 / 5; 9.6 % | 0 / 0 / 3; 8.1 % |
| 0.1407 | second; RM240 | none; 16 | 0 / 0 / 0; 10.7 % | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 9.2 % |
| 0.1407 | second; RM240 | thermal; 320 | 0 / 0 / 0; 9.6 % | 0 / 1 / 1; 9.1 % | 0 / 0 / 0; 8.0 % |
| 0.1407 | second; RM240 | twice; 160 | 0 / 1 / 1; 9.0 % | 3 / 5 / 8; 8.1 % | 0 / 3 / 3; 7.2 % |
| 0.1407 | second; RM360 | none; 16 | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 10.7 % | 0 / 0 / 0; 9.2 % |
| 0.1555 | first; MC99 | none; 16 | 0 / 0 / 0; 4.5 % | 0 / 0 / 0; 6.5 % | 0 / 0 / 0; 4.4 % |
| 0.1555 | first; MC99 | thermal; 320 | 0 / 0 / 0; 3.3 % | 0 / 0 / 0; 5.1 % | 0 / 0 / 0; 3.6 % |
| 0.1555 | first; MC99 | twice; 320 | 0 / 1 / 1; 2.3 % | 0 / 1 / 3; 3.5 % | 0 / 1 / 1; 2.8 % |
| 0.1555 | first; MC99 | thermal; 1024 | 0 / 0 / 0; 3.3 % | 0 / 0 / 0; 4.9 % | 0 / 0 / 0; 3.5 % |
| 0.1555 | first; MC99 | twice; 1024 | 0 / 7 / 10; 2.1 % | 3 / 13 / 15; 3.4 % | 0 / 6 / 7; 2.4 % |
| 0.1555 | second; RM240 | none; 16 | 0 / 0 / 0; 4.2 % | 0 / 0 / 0; 3.4 % | 0 / 0 / 0; 2.6 % |
| 0.1555 | second; RM240 | thermal; 128 | 0 / 0 / 0; 3.4 % | 0 / 0 / 0; 2.4 % | 0 / 0 / 0; 1.7 % |
| 0.1555 | second; RM240 | twice; 128 | 0 / 0 / 0; 2.6 % | 0 / 0 / 2; 1.4 % | 0 / 0 / 1; 0.9 % |
| 0.1259 | first; MC99 | lowest SUM; 128 | −0.21 | −0.23 | −0.21 |
| 0.1259 | second; RM240 | lowest SUM; 128 | 0.23 | −0.19 | −0.02 |
| 0.1407 | first; MC99 | lowest SUM; 320 | 0.10 | 0.00 | 0.08 |
| 0.1407 | second; RM240 | lowest SUM; 320 | 0.69 | −0.02 | 0.50 |
| 0.1555 | first; MC99 | lowest SUM; 320 | 0.66 | 0.64 | 0.68 |
| 0.1555 | second; RM240 | lowest SUM; 128 | 0.75 | 0.63 | 0.71 |

## Table B8. The depth scan with the right number of conditions at the source end

First code, MC99, 16 rows with thermal noise (256 slots) per depth. Entries as in Table B7. Without noise no output was wrong.

| depth × onset | depth | earlier runs (Table B5) | density kept | pressure kept |
|---|---|---|---|---|
| 0.800 | 0.1185 | 2 / 23 / 25; 19.7 % | 2 / 15 / 19; 19.8 % | 2 / 18 / 22; 20.2 % |
| 0.825 | 0.1222 | 0 / 4 / 11; 18.3 % | 0 / 4 / 7; 18.9 % | 0 / 4 / 8; 18.4 % |
| 0.850 | 0.1259 | 0 / 6 / 10; 16.3 % | 0 / 7 / 8; 17.2 % | 0 / 5 / 8; 16.4 % |
| 0.875 | 0.1296 | 0 / 2 / 10; 14.9 % | 0 / 4 / 10; 16.2 % | 0 / 2 / 8; 14.9 % |
| 0.900 | 0.1333 | 0 / 0 / 0; 12.8 % | 0 / 2 / 0; 14.8 % | 0 / 0 / 0; 12.7 % |
| 0.925 | 0.1370 | 0 / 0 / 0; 11.4 % | 0 / 0 / 0; 13.7 % | 0 / 0 / 0; 11.3 % |
| 0.950 | 0.1407 | 0 / 0 / 0; 9.2 % | 0 / 0 / 0; 11.3 % | 0 / 0 / 0; 9.2 % |
| 0.975 | 0.1444 | 0 / 0 / 0; 7.8 % | 0 / 0 / 0; 10.0 % | 0 / 0 / 0; 7.8 % |
| 1.000 | 0.1481 | 0 / 0 / 0; 6.5 % | 0 / 0 / 0; 8.3 % | 0 / 0 / 0; 6.4 % |
| 1.025 | 0.1518 | 0 / 0 / 0; 4.8 % | 0 / 0 / 0; 6.6 % | 0 / 0 / 0; 4.7 % |
| 1.050 | 0.1555 | 0 / 0 / 0; 3.5 % | 0 / 0 / 0; 5.2 % | 0 / 0 / 0; 3.5 % |
| 1.075 | 0.1592 | 0 / 0 / 0; 2.0 % | 0 / 0 / 0; 3.6 % | 0 / 0 / 0; 2.5 % |
| 1.100 | 0.1629 | 0 / 0 / 0; 0.6 % | 0 / 0 / 0; 2.1 % | 0 / 0 / 0; 1.4 % |

## Table B9. What the number of conditions does alone

"Earlier runs": as published, both conditions at all times, as in all other runs of the paper. "Control" (form `both_end`): both conditions at all times too, but set at x = 0 with the formulas of the new forms. From the first to the second only the place and the way of setting them change; from the control to the last two columns only their number. Onset: the pump depth from which one cell rings by itself (table below, start 0.002). Other entries as in Table B7.

| depth | code; grid | noise; slots | earlier runs | control | density kept | pressure kept |
|---|---|---|---|---|---|---|
| onset | first; MC99 | – | 0.1503 | 0.1483 | 0.1444 | 0.1483 |
| onset | first; MC159 | – | 0.1480 | 0.1479 | 0.1441 | 0.1478 |
| onset | second; RM240 | – | 0.1392 | 0.1451 | 0.1438 | 0.1450 |
| onset | second; RM360 | – | 0.1411 | 0.1456 | 0.1451 | 0.1456 |
| 0.1259 | first; MC99 | none; 16 | 0 / 0 / 0; 18.0 % | 0 / 0 / 0; 18.5 % | 0 / 0 / 0; 18.5 % | 0 / 0 / 0; 18.2 % |
| 0.1259 | first; MC99 | thermal; 128 | 0 / 1 / 3; 16.8 % | 0 / 1 / 3; 17.3 % | 0 / 1 / 3; 17.5 % | 0 / 1 / 3; 17.0 % |
| 0.1259 | first; MC99 | twice; 128 | 5 / 13 / 16; 16.1 % | 5 / 10 / 15; 16.6 % | 4 / 14 / 13; 16.8 % | 5 / 10 / 16; 16.3 % |
| 0.1259 | second; RM240 | none; 16 | 0 / 0 / 0; 18.2 % | 0 / 0 / 0; 17.3 % | 0 / 0 / 0; 17.7 % | 0 / 0 / 0; 17.0 % |
| 0.1259 | second; RM240 | thermal; 128 | 0 / 0 / 0; 17.0 % | 0 / 0 / 1; 16.0 % | 0 / 5 / 5; 16.9 % | 0 / 0 / 1; 15.6 % |
| 0.1407 | first; MC99 | none; 16 | 0 / 0 / 0; 10.8 % | 0 / 0 / 0; 10.9 % | 0 / 0 / 0; 13.3 % | 0 / 0 / 0; 10.6 % |
| 0.1407 | first; MC99 | thermal; 320 | 0 / 0 / 0; 9.3 % | 0 / 0 / 0; 9.5 % | 0 / 0 / 0; 11.4 % | 0 / 0 / 0; 9.2 % |
| 0.1407 | first; MC99 | twice; 320 | 2 / 8 / 7; 7.8 % | 2 / 6 / 7; 8.0 % | 2 / 10 / 8; 9.6 % | 2 / 8 / 7; 7.8 % |
| 0.1407 | second; RM240 | none; 16 | 0 / 0 / 0; 10.7 % | 0 / 0 / 0; 9.6 % | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 9.2 % |
| 0.1407 | second; RM240 | thermal; 320 | 0 / 0 / 0; 9.6 % | 0 / 0 / 0; 8.4 % | 0 / 1 / 1; 9.1 % | 0 / 0 / 0; 8.0 % |
| 0.1407 | second; RM240 | twice; 160 | 0 / 1 / 1; 9.0 % | 0 / 3 / 3; 7.7 % | 3 / 5 / 8; 8.1 % | 0 / 3 / 3; 7.2 % |
| 0.1407 | second; RM360 | none; 16 | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 9.6 % | 0 / 0 / 0; 10.7 % | 0 / 0 / 0; 9.2 % |
| 0.1555 | first; MC99 | none; 16 | 0 / 0 / 0; 4.5 % | 0 / 0 / 0; 4.5 % | 0 / 0 / 0; 6.5 % | 0 / 0 / 0; 4.4 % |
| 0.1555 | first; MC99 | thermal; 320 | 0 / 0 / 0; 3.3 % | 0 / 0 / 0; 3.4 % | 0 / 0 / 0; 5.1 % | 0 / 0 / 0; 3.6 % |
| 0.1555 | first; MC99 | twice; 320 | 0 / 1 / 1; 2.3 % | 0 / 1 / 1; 2.5 % | 0 / 1 / 3; 3.5 % | 0 / 1 / 1; 2.8 % |
| 0.1555 | second; RM240 | none; 16 | 0 / 0 / 0; 4.2 % | 0 / 0 / 0; 3.1 % | 0 / 0 / 0; 3.4 % | 0 / 0 / 0; 2.6 % |
| 0.1555 | second; RM240 | thermal; 128 | 0 / 0 / 0; 3.4 % | 0 / 0 / 0; 2.2 % | 0 / 0 / 0; 2.4 % | 0 / 0 / 0; 1.7 % |
| 0.1555 | second; RM240 | twice; 128 | 0 / 0 / 0; 2.6 % | 0 / 0 / 0; 1.5 % | 0 / 0 / 2; 1.4 % | 0 / 0 / 1; 0.9 % |
| 0.1259 | first; MC99 | lowest SUM; 128 | −0.21 | −0.20 | −0.23 | −0.21 |
| 0.1259 | second; RM240 | lowest SUM; 128 | 0.23 | −0.01 | −0.19 | −0.02 |
| 0.1407 | first; MC99 | lowest SUM; 320 | 0.10 | 0.10 | 0.00 | 0.08 |
| 0.1407 | second; RM240 | lowest SUM; 320 | 0.69 | 0.54 | −0.02 | 0.50 |
| 0.1555 | first; MC99 | lowest SUM; 320 | 0.66 | 0.67 | 0.64 | 0.68 |
| 0.1555 | second; RM240 | lowest SUM; 128 | 0.75 | 0.71 | 0.63 | 0.71 |

## Onsets of one pumped cell

Pump depth from which a cell rings by itself. "0.000001": a wave of a millionth, the pump rising over 40 time units, growth per carrier period from the 20th period on; with the density kept only the third program's, with the switch at the source end spread over a fluid speed of 0.01 (`forms.py`, `width`), because no other run of this form follows so small a wave (`ends.md`, *The size of the wave*). "0.002": a wave of 0.002, the pump at full depth from the start, growth from 200 to 315 time units; from pump depths 0.0025 apart and, around the onset, 0.0005 apart. With the density kept the onset depends on the size of the wave (`ends.md`).

| program; grid cells | start | both at all times | density kept | pressure kept | control |
|---|---|---|---|---|---|
| first; 99 | 0.000001 | 0.1504 | – | 0.1481 | – |
| first; 159 | 0.000001 | 0.1481 | – | 0.1477 | – |
| first; 239 | 0.000001 | 0.1469 | – | 0.1476 | – |
| third; 105 | 0.000001 | 0.1459 | 0.1447 | 0.1457 | – |
| third; 210 | 0.000001 | 0.1465 | 0.1450 | 0.1463 | – |
| first; 99 | 0.002 | 0.1503 | 0.1444 | 0.1483 | 0.1483 |
| first; 159 | 0.002 | 0.1480 | 0.1441 | 0.1478 | 0.1479 |
| second; 240 | 0.002 | 0.1392 | 0.1438 | 0.1450 | 0.1451 |
| second; 360 | 0.002 | 0.1411 | 0.1451 | 0.1456 | 0.1456 |
| third; 105 | 0.002 | 0.1460 | 0.1435 | 0.1458 | – |
| third; 210 | 0.002 | 0.1466 | 0.1436 | 0.1464 | – |

The third program sets its conditions at x = 0 in all its forms, so it needs no control. One more test of the place, in the second code alone (form `both_mirror`): Part V's own step, both conditions at all times, with one change: the ghost cell holds 2 H0 − h instead of H0, h being the density of the first cell, so that the density half-way between them, at x = 0, is H0. Its onset is 0.1447 on 240 and 0.1454 on 360 grid cells.

## The state of one pumped cell under a steady pump

From a start of +0.002. Each entry: size of the wave at the drain, as a part of the rest density (mean of the last 20 carrier periods); its phase in degrees at the end; largest fluid speed of the run. Last column: the share of the last carrier period in which fluid flows out of the source end, smallest to largest over these depths. A size below 0.01 has no phase here: the cell does not ring.

| program; grid cells | form | 0.1407 | 0.1481 | 0.1560 | 0.1635 | 0.1783 | outflow |
|---|---|---|---|---|---|---|---|
| first; 99 | both at all times | 0.000; –; 0.221 | 0.003; –; 0.235 | 0.195; 166.9°; 0.315 | 0.242; 164.1°; 0.342 | 0.306; 160.5°; 0.370 | 51 to 67 % |
| first; 99 | density kept | 0.001; –; 0.224 | 0.140; 171.5°; 0.267 | 0.200; 167.9°; 0.321 | 0.236; 165.7°; 0.344 | 0.292; 162.2°; 0.373 | 52 to 65 % |
| first; 99 | pressure kept | 0.000; –; 0.223 | 0.055; 172.9°; 0.237 | 0.201; 167.1°; 0.321 | 0.247; 164.5°; 0.346 | 0.313; 161.0°; 0.373 | 52 to 67 % |
| first; 99 | control: both at all times, set at x = 0 | 0.000; –; 0.223 | 0.052; 172.9°; 0.237 | 0.200; 167.2°; 0.320 | 0.246; 164.5°; 0.346 | 0.312; 161.0°; 0.373 | 51 to 67 % |
| first; 159 | density kept | 0.001; –; 0.227 | 0.142; 171.5°; 0.273 | 0.202; 167.8°; 0.327 | 0.240; 165.4°; 0.349 | 0.297; 161.8°; 0.375 | 52 to 65 % |
| first; 159 | pressure kept | 0.000; –; 0.226 | 0.081; 172.5°; 0.241 | 0.207; 166.9°; 0.328 | 0.251; 164.3°; 0.350 | 0.316; 160.8°; 0.375 | 52 to 66 % |
| first; 159 | control: both at all times, set at x = 0 | 0.000; –; 0.226 | 0.081; 172.5°; 0.240 | 0.205; 166.9°; 0.327 | 0.250; 164.4°; 0.350 | 0.315; 160.9°; 0.374 | 52 to 66 % |
| second; 240 | both at all times | 0.122; 170.2°; 0.239 | 0.197; 166.6°; 0.318 | 0.240; 164.0°; 0.341 | 0.274; 162.3°; 0.355 | 0.328; 159.6°; 0.373 | 59 to 68 % |
| second; 240 | density kept | 0.001; –; 0.231 | 0.143; 171.5°; 0.283 | 0.201; 167.5°; 0.332 | 0.236; 165.2°; 0.352 | 0.296; 161.6°; 0.376 | 52 to 65 % |
| second; 240 | pressure kept | 0.000; –; 0.231 | 0.164; 169.2°; 0.300 | 0.224; 165.6°; 0.338 | 0.263; 163.3°; 0.355 | 0.325; 160.2°; 0.375 | 51 to 68 % |
| second; 240 | control: both at all times, set at x = 0 | 0.000; –; 0.231 | 0.162; 169.3°; 0.299 | 0.222; 165.6°; 0.337 | 0.262; 163.4°; 0.355 | 0.323; 160.2°; 0.375 | 51 to 67 % |
| third; 105 | both at all times | 0.000; –; 0.230 | 0.155; 170.2°; 0.296 | 0.222; 166.4°; 0.362 | 0.263; 164.0°; 0.392 | – | 52 to 65 % |
| third; 105 | density kept | 0.002; –; 0.231 | 0.150; 171.7°; 0.295 | 0.202; 168.3°; 0.354 | 0.247; 165.3°; 0.390 | – | 52 to 65 % |
| third; 105 | pressure kept | 0.000; –; 0.231 | 0.159; 170.0°; 0.302 | 0.225; 166.3°; 0.364 | 0.266; 163.9°; 0.393 | – | 52 to 65 % |
| third; 210 | both at all times | 0.000; –; 0.231 | 0.139; 170.8°; 0.275 | 0.215; 166.6°; 0.360 | 0.257; 164.2°; 0.389 | – | 51 to 64 % |
| third; 210 | density kept | 0.001; –; 0.231 | 0.145; 171.9°; 0.289 | 0.197; 168.6°; 0.354 | 0.234; 166.0°; 0.382 | – | 52 to 63 % |
| third; 210 | pressure kept | 0.000; –; 0.231 | 0.146; 170.6°; 0.287 | 0.218; 166.5°; 0.362 | 0.260; 164.1°; 0.391 | – | 51 to 64 % |
| third; 420 | both at all times | 0.000; –; 0.231 | 0.126; 171.3°; 0.255 | 0.212; 166.8°; 0.359 | 0.254; 164.3°; 0.388 | – | 51 to 64 % |
| third; 420 | density kept | 0.001; –; 0.232 | 0.149; 171.6°; 0.295 | 0.198; 168.5°; 0.355 | 0.233; 166.1°; 0.382 | – | 52 to 63 % |
| third; 420 | pressure kept | 0.000; –; 0.232 | 0.137; 170.9°; 0.273 | 0.216; 166.6°; 0.361 | 0.258; 164.2°; 0.390 | – | 51 to 64 % |
| first; 99 | density kept, stress left to decay | 0.000; –; 0.221 | 0.021; 173.6°; 0.235 | 0.168; 168.6°; 0.299 | 0.211; 165.9°; 0.332 | 0.272; 162.2°; 0.366 | 51 to 64 % |
| first; 99 | pressure kept, stress left to decay | 0.000; –; 0.221 | 0.002; –; 0.235 | 0.157; 168.4°; 0.291 | 0.217; 165.1°; 0.333 | 0.289; 161.3°; 0.368 | 52 to 64 % |

The third program overshoots by about 10 % in speed where a steep front leaves through the source end; its largest speeds are not used in the paper. "Stress left to decay" is the way of Part VI's wrapper (README.md).

One input bit (0.0197, the first slot) chooses the state: a bit of the other sign gives the other state. In the 9 pairs of runs in which the cell rings (first code, both new forms; second code, pressure kept) the two sizes differ by at most 0.0003 and the two phases by 180° to within 0.05°.
The sign of the small start wave does not choose it: from +0.002 and -0.002 the cell reaches the same state at 0.1560 (22 pairs; sizes equal to 5e-06, phases to 5e-04 degrees).

Best input phase of one gated cell (first code, 99 grid cells, depth 0.1337): both at all times 77.5°; density kept 78.1°; pressure kept 76.1°.
