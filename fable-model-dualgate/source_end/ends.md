# Both codes without the smaller errors at the ends of the cell

Written by `ends_count.py` from the results in `ends/` (22 and 23 December 2026) and `out/` (20 December 2026). All numbers are results of the model; counts are counts, not rates. The errors, and how `ends.py` takes them out, are described there and in `README.md`.

## Table B10. The control and the two forms without these errors

Entries as in Table B9: the onset of one cell; wrong SUMs at the gate / after one / after two followers, and the margin.

| depth | code; grid | noise; slots | control | density kept | pressure kept |
|---|---|---|---|---|---|
| onset | first; MC99 | – | 0.1458 | 0.1416 | 0.1457 |
| onset | first; MC159 | – | 0.1463 | 0.1425 | 0.1463 |
| onset | second; RM240 | – | 0.1465 | 0.1445 | 0.1465 |
| onset | second; RM360 | – | 0.1466 | 0.1454 | 0.1466 |
| 0.1407 | first; MC99 | none; 16 | 0 / 0 / 0; 10.4 % | 0 / 0 / 0; 12.3 % | 0 / 0 / 0; 10.2 % |
| 0.1407 | first; MC99 | thermal; 320 | 0 / 0 / 0; 9.1 % | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 8.8 % |
| 0.1407 | first; MC99 | twice; 320 | 1 / 4 / 4; 7.7 % | 2 / 5 / 5; 8.9 % | 1 / 5 / 4; 7.4 % |
| 0.1407 | second; RM240 | none; 16 | 0 / 0 / 0; 9.5 % | 0 / 0 / 0; 10.6 % | 0 / 0 / 0; 9.2 % |
| 0.1407 | second; RM240 | thermal; 320 | 0 / 0 / 0; 8.4 % | 0 / 1 / 1; 9.0 % | 0 / 0 / 0; 8.0 % |

No CARRY and no OR was wrong in these runs, and no row died. The second code takes its margins over its grid cells. With the speed at x = 0 itself counted too they are 8.4 % (control), 7.9 % (density kept), 8.0 % (pressure kept) at 0.1407 with thermal noise.

With the density kept the second code was also run at depth 0.1555: 0 / 0 / 0 wrong SUMs of 16 without noise, margin 3.2 % and 0 / 0 / 0 wrong SUMs of 128 with thermal noise, margin 2.2 %. The speed at x = 0 itself still goes above the ceiling there, by 0.9 % and 2.4 %.

## The onset of one cell on all grids

All found as in Table B9 (a wave of 0.002, the pump at full depth from the start; for the pump depths see *The pump depths* below). Last column: a straight line through all grids of the row against the grid spacing (least squares), read at spacing zero, and how far the farthest point lies from it.

With the ends as in the runs of Table B9 (the third program sets its conditions at x = 0 and x = L in all its forms):

| program | form | grid cells: onset | line at spacing zero |
|---|---|---|---|
| first | as published | 99: 0.1503, 159: 0.1480 | two grids only |
| first | control | 59: 0.1486, 99: 0.1483, 159: 0.1479, 239: 0.1477 | 0.1475; 0.0001 |
| first | density kept | 99: 0.1444, 159: 0.1441 | two grids only |
| first | pressure kept | 59: 0.1486, 99: 0.1483, 159: 0.1478 | 0.1475; 0.0001 |
| second | as published | 240: 0.1392, 360: 0.1411 | two grids only |
| second | control | 160: 0.1440, 240: 0.1451, 360: 0.1456, 480: 0.1459 | 0.1468; 0.0001 |
| second | density kept | 240: 0.1438, 360: 0.1451 | two grids only |
| second | pressure kept | 160: 0.1440, 240: 0.1450, 360: 0.1456 | 0.1469; 0.0001 |
| second | ghost cell moved only | 160: 0.1436, 240: 0.1447, 360: 0.1454 | 0.1469; 0.0001 |
| third | control | 105: 0.1460, 210: 0.1466, 420: 0.1469 | 0.1473; 0.0000 |
| third | density kept | 105: 0.1435, 210: 0.1436, 420: 0.1434 | 0.1434; 0.0001 |
| third | pressure kept | 105: 0.1458, 210: 0.1464, 420: 0.1467 | 0.1471; 0.0000 |

Without the smaller errors (with the density kept each code in its own way to find the stress at x = 0, see below):

| program | form | grid cells: onset | line at spacing zero |
|---|---|---|---|
| first | control | 99: 0.1458, 159: 0.1463, 239: 0.1467 | 0.1473; 0.0001 |
| first | density kept | 99: 0.1416, 159: 0.1425, 239: 0.1429 | 0.1438; 0.0000 |
| first | pressure kept | 99: 0.1457, 159: 0.1463 | two grids only |
| second | control | 240: 0.1465, 360: 0.1466, 480: 0.1466 | 0.1468; 0.0000 |
| second | density kept | 240: 0.1445, 360: 0.1454, 480: 0.1468 | 0.1487; 0.0004 |
| second | pressure kept | 240: 0.1465, 360: 0.1466 | two grids only |

All onsets with the density kept, with the sharp switch at the source end and with the switch spread over a fluid speed of 0.01 (`forms.py`, `width`), from a wave of 0.002:

| program | grid cells | switch | as in Table B9 | without the smaller errors |
|---|---|---|---|---|
| first | 99 | sharp | 0.1444 | 0.1416 |
| first | 159 | sharp | 0.1441 | 0.1425 |
| first | 239 | sharp | not run | 0.1429 |
| first | 99 | 0.01 | not run | 0.1439 |
| first | 159 | 0.01 | not run | 0.1439 |
| first | 239 | 0.01 | not run | 0.1435 |
| second | 240 | sharp | 0.1438 | 0.1445 |
| second | 360 | sharp | 0.1451 | 0.1454 |
| second | 480 | sharp | not run | 0.1468 |
| second | 240 | 0.01 | 0.1440 | 0.1444 |
| second | 360 | 0.01 | not run | 0.1452 |
| second | 480 | 0.01 | not run | 0.1463 |
| third | 105 | sharp | – | 0.1435 |
| third | 210 | sharp | – | 0.1436 |
| third | 420 | sharp | – | 0.1434 |
| third | 105 | 0.01 | – | 0.1435 |
| third | 210 | 0.01 | – | 0.1435 |
| third | 420 | 0.01 | – | 0.1434 |

From a millionth, with the switch spread over 0.01, the third program gives 0.1447 and 0.1451 (105 and 210 grid cells). These are read from the rate of the wave itself: on 210 grid cells a carrier period has an odd number of time steps, and in this form that adds a push of the same size to the wave in every period, z(k+1) = r z(k) + b; the table takes ln r. With the plain rates (key `rate`) it is 0.1447 and 0.1450. Why no other run from a millionth is used for this form stands below (*The size of the wave*).

In the second code the pump starts at full depth in this test too, and that makes a far larger wave by itself. Its result with a start of a millionth (`start/second/density_w0.01/cell_onset_RM240`) therefore repeats the one from 0.002; the growth rates differ by at most 8e-05.

Density kept, without the smaller errors, and the viscous stress at x = 0 while fluid flows out found in one or the other way (`ends.py`, `SE_STRESS`). The first code takes it from the equation of the stress at its source node, starting from zero when the flow turns outward; the second continues the stress of the inside to the end in a straight line, and so does the third program:

| program | grid cells | stress from its equation | stress continued from the inside |
|---|---|---|---|
| first | 99 | 0.1416 (its own way) | 0.1436 |
| first | 159 | 0.1425 (its own way) | 0.1439 |
| first | 239 | 0.1429 (its own way) | 0.1435 |
| second | 240 | 0.1436 | 0.1445 (its own way) |
| second | 360 | 0.1447 | 0.1454 (its own way) |
| second | 480 | 0.1454 | 0.1468 (its own way) |
| third | 105 | – | 0.1435 (its own way) |
| third | 210 | – | 0.1436 (its own way) |
| third | 420 | – | 0.1434 (its own way) |

On finer grids the two ways come together in the first code, near the values of the third program. In the second code both onsets rise towards the control, whose onset on 480 grid cells is 0.1466.

The half adder at depth 0.1407 with the density kept, each code in its own way and in that of the other (`stress/`). Entries as in Table B10, and for the second code also the largest speed at x = 0:

| code; grid | noise; slots | its own way | the way of the other code |
|---|---|---|---|
| first; MC99 | none; 16 | 0 / 0 / 0; 12.3 % | 0 / 0 / 0; 11.7 % |
| first; MC99 | thermal; 320 | 0 / 0 / 0; 10.6 % | 0 / 1 / 3; 9.9 % |
| first; MC99 | twice; 320 | 2 / 5 / 5; 8.9 % | 2 / 11 / 12; 8.3 % |
| second; RM240 | none; 16 | 0 / 0 / 0; 10.6 %; 0.3858 | 0 / 0 / 0; 10.7 %; 0.3933 |
| second; RM240 | thermal; 320 | 0 / 1 / 1; 9.0 %; 0.3953 | 0 / 0 / 0; 9.1 %; 0.4035 |

No CARRY and no OR was wrong in these runs, and no row died.

The control from a millionth, the way by which the paper's 0.1481 was found: 0.1462 in the first code on 159 grid cells without its smaller error. Part V's own conditions give 0.1481 in the same way.

## The state at x = 0 from the start of a time step or at its middle (second code)

`forms.py` finds the state at x = 0 from the grid cells and H0 at the start of each time step, although the fluxes of the step stand for its middle; `ends.py` finds it half-way through the step. The same runs in both ways, the other two errors taken out (results in `start/` and beside it). Onset of one cell; half adder at 0.1407 (wrong SUMs at the gate / after one / after two followers; margin over the grid cells; largest speed at x = 0). The older half-adder runs were counted by the read rules only.

| what | form | from the start of the step | at its middle |
|---|---|---|---|
| onset, RM240 | control | 0.1463 | 0.1465 |
| onset, RM240 | density kept | 0.1451 | 0.1445 |
| onset, RM240 | pressure kept | 0.1463 | 0.1465 |
| onset, RM240, stress at x = 0 from its equation | density kept | 0.1442 | 0.1436 |
| onset, RM360 | control | 0.1464 | 0.1466 |
| onset, RM360 | density kept | 0.1461 | 0.1454 |
| onset, RM360 | pressure kept | 0.1464 | 0.1466 |
| onset, RM360, stress at x = 0 from its equation | density kept | 0.1454 | 0.1447 |
| onset, RM240, switch spread over 0.01 | density kept | 0.1450 | 0.1444 |
| half adder, noise none; 16 slots | control | 0 / 0 / 0; 9.5 %; 0.3834 | 0 / 0 / 0; 9.5 %; 0.3702 |
| half adder, noise none; 16 slots | density kept | 0 / 0 / 0; 10.7 %; 0.4077 | 0 / 0 / 0; 10.6 %; 0.3858 |
| half adder, noise none; 16 slots | pressure kept | 0 / 0 / 0; 9.1 %; 0.3714 | 0 / 0 / 0; 9.2 %; 0.3711 |
| half adder, noise thermal; 320 slots | control | 0 / 0 / 0; 8.3 %; 0.3946 | 0 / 0 / 0; 8.4 %; 0.3794 |
| half adder, noise thermal; 320 slots | density kept | 0 / 1 / 1; 9.1 %; 0.4168 | 0 / 1 / 1; 9.0 %; 0.3953 |
| half adder, noise thermal; 320 slots | pressure kept | 0 / 0 / 0; 7.9 %; 0.3792 | 0 / 0 / 0; 8.0 %; 0.3733 |

## Smaller waves, and what they do to the margin

Mean wave of cell a, a cell at full level, in the noise-free half adder at 0.1407 (ends as in `out/`), and the margin at the start of that run with the links as they are and stronger by the ratio of the two levels, so that every gate gets inputs as strong as in the control (`links.py`):

| code | level, control | level, density kept | margin, control | margin, density kept | margin, density kept, stronger links |
|---|---|---|---|---|---|
| first; MC99, first slot | 0.3587 | 0.3195 (11 % lower) | 10.9 % | 13.3 % | 12.1 % (links x 1.1228) |
| second; RM240, up to t = 48 | 0.3688 | 0.3448 (7 % lower) | 9.6 % | 10.7 % | 9.6 % (links x 1.0695) |

## The speed at the source end itself

The second code takes the largest speed of a run over its grid cells. The first of them lies half a grid cell inside the source end. With the density kept the speed at x = 0 itself goes above all of them for a few time steps, when a steep front leaves the cell there. `front.py` followed this step by step (the OR gate without noise at 0.1407, ends as in `out/`), on three grids, with the state at x = 0 from the start of each time step as in `out/` and at its middle. The largest speed in the grid cells of the whole run in `out/` is 0.3834.

| grid | state at x = 0 from | largest speed at x = 0 | at time | mean speed there 0.05 to 0.15 time units later | time steps above the middle of the two | the same in time units | time steps with more than in the cells |
|---|---|---|---|---|---|---|---|
| RM240 | the start of the step | 0.4064 | 45.965 | 0.306 | 5 | 0.0067 | 3 |
| RM240 | its middle | 0.3851 | 45.966 | 0.307 | 5 | 0.0067 | 1 |
| RM360 | the start of the step | 0.4047 | 45.959 | 0.304 | 5 | 0.0045 | 3 |
| RM360 | its middle | 0.3840 | 45.961 | 0.305 | 5 | 0.0045 | 1 |
| RM480 | the start of the step | 0.4058 | 45.958 | 0.304 | 5 | 0.0034 | 3 |
| RM480 | its middle | 0.3832 | 45.958 | 0.305 | 5 | 0.0034 | 0 |

Most of what goes above the speeds in the grid cells comes from the state at the start of the step. What is left with the state at its middle is read as an overshoot of the front on the grid: it lasts five time steps on each of the three grids, so it gets shorter with the grid spacing and the time step but hardly lower, and behind the front the speed is far lower. The first code has a grid point at x = 0 and counts the speed there. With the density kept, at 0.1407 with thermal noise, its largest speed anywhere is 0.380 (as in `out/`) and 0.384 (without its smaller error). In the same time the speed at x = 0 with the two other forms, on RM240, is at most 0.382 (control) and 0.369 (pressure kept).

The speed at x = 0 over the whole run, from results of `out/` that were computed again with this speed recorded (second code, RM240):

| depth | noise; slots | form | largest speed in the grid cells | largest speed at x = 0 | longest time above the ceiling of 0.429 there, one cell, whole run (time units) |
|---|---|---|---|---|---|
| 0.1407 | none; 16 | control | 0.3879 | 0.3831 | none |
| 0.1407 | none; 16 | density kept | 0.3834 | 0.4074 | none |
| 0.1407 | none; 16 | pressure kept | 0.3896 | 0.3706 | none |
| 0.1407 | thermal; 320 | control | 0.3928 | 0.3953 | none |
| 0.1407 | thermal; 320 | density kept | 0.3899 | 0.4179 | none |
| 0.1407 | thermal; 320 | pressure kept | 0.3946 | 0.3788 | none |
| 0.1407 | twice; 160 | control | 0.3959 | 0.3994 | none |
| 0.1407 | twice; 160 | density kept | 0.3943 | 0.4186 | none |
| 0.1407 | twice; 160 | pressure kept | 0.3979 | 0.3844 | none |
| 0.1259 | none; 16 | density kept | 0.3530 | 0.3528 | none |
| 0.1259 | thermal; 128 | density kept | 0.3566 | 0.3578 | none |
| 0.1555 | none; 16 | density kept | 0.4143 | 0.4590 | 0.09 |
| 0.1555 | thermal; 128 | density kept | 0.4188 | 0.4656 | 0.09 |
| 0.1555 | twice; 128 | density kept | 0.4228 | 0.4748 | 0.09 |

These are 17 results. Their waves differ from the stored ones by at most 0e+00 and their largest speeds by at most 0e+00.

If the speed at x = 0 were counted, the margin with the density kept would be 2.6 % at 0.1407 with thermal noise instead of 9.1 %. In the control at 0.1407 the largest speed at x = 0 is at most 0.0035 above the largest in the grid cells, with the pressure kept it is always below it.

The same without the smaller errors, from the runs of Table B10 themselves:

| depth | noise; slots | form | largest speed in the grid cells | largest speed at x = 0 | longest time above the ceiling there |
|---|---|---|---|---|---|
| 0.1407 | none; 16 | control | 0.3881 | 0.3702 | none |
| 0.1407 | none; 16 | density kept | 0.3837 | 0.3858 | none |
| 0.1407 | none; 16 | pressure kept | 0.3896 | 0.3711 | none |
| 0.1407 | thermal; 320 | control | 0.3930 | 0.3794 | none |
| 0.1407 | thermal; 320 | density kept | 0.3904 | 0.3953 | none |
| 0.1407 | thermal; 320 | pressure kept | 0.3947 | 0.3733 | none |
| 0.1555 | none; 16 | density kept | 0.4151 | 0.4328 | 0.0162 |
| 0.1555 | thermal; 128 | density kept | 0.4197 | 0.4395 | 0.0202 |

## The size of the wave

The third program (105 grid cells) at depth 0.1440, all runs with the same slow start of the pump, and after 12 carrier periods an added wave of ten different sizes (`sizes.py`). Growth per time unit over the carrier periods 24 to 40, in brackets the mean size of the wave there as a part of the rest density:

| added | control | pressure kept | density kept, switch spread over 0.01 | the same, time steps a quarter as long | switch spread over 0.005, time steps half as long | density kept, sharp switch | the same, time steps a quarter as long |
|---|---|---|---|---|---|---|---|
| 0.0003 | -0.0030 (3.0e-05) | -0.0027 (3.0e-05) | -0.0009 (1.4e-05) | -0.0010 (1.4e-05) | -0.0006 (9.3e-06) | -0.0031 (1.4e-05) | +0.0053 (4.3e-05) |
| 0.001 | -0.0030 (1.4e-04) | -0.0027 (1.5e-04) | -0.0009 (1.1e-04) | -0.0010 (1.0e-04) | -0.0006 (1.0e-04) | -0.0031 (4.9e-05) | +0.0007 (9.3e-05) |
| 0.003 | -0.0030 (4.7e-04) | -0.0027 (4.8e-04) | -0.0010 (3.7e-04) | -0.0010 (3.7e-04) | -0.0005 (3.6e-04) | +0.0003 (4.2e-04) | -0.0014 (3.4e-04) |
| 0.01 | -0.0030 (1.6e-03) | -0.0027 (1.6e-03) | -0.0010 (1.3e-03) | -0.0010 (1.3e-03) | -0.0005 (1.3e-03) | -0.0010 (1.2e-03) | -0.0005 (1.3e-03) |
| 0.03 | -0.0030 (4.8e-03) | -0.0027 (4.9e-03) | -0.0011 (4.0e-03) | -0.0011 (4.0e-03) | -0.0006 (4.1e-03) | +0.0001 (4.3e-03) | -0.0004 (4.2e-03) |
| 0.1 | -0.0030 (1.6e-02) | -0.0028 (1.6e-02) | -0.0013 (1.3e-02) | -0.0013 (1.3e-02) | -0.0011 (1.3e-02) | -0.0009 (1.4e-02) | -0.0011 (1.4e-02) |
| 0.2 | -0.0030 (3.0e-02) | -0.0028 (3.0e-02) | -0.0016 (2.5e-02) | -0.0016 (2.5e-02) | -0.0016 (2.5e-02) | -0.0015 (2.5e-02) | -0.0016 (2.5e-02) |
| 0.3 | -0.0030 (4.1e-02) | -0.0028 (4.2e-02) | -0.0017 (3.6e-02) | -0.0017 (3.6e-02) | -0.0018 (3.5e-02) | -0.0017 (3.6e-02) | -0.0017 (3.6e-02) |
| 0.4 | -0.0031 (5.0e-02) | -0.0028 (5.1e-02) | -0.0007 (4.7e-02) | -0.0007 (4.7e-02) | -0.0012 (4.7e-02) | +0.0007 (5.1e-02) | +0.0007 (5.1e-02) |
| 0.5 | -0.0031 (5.7e-02) | -0.0028 (5.8e-02) | +0.0010 (5.9e-02) | +0.0010 (5.9e-02) | +0.0010 (6.0e-02) | +0.0009 (5.9e-02) | +0.0009 (5.9e-02) |

In the control and with the pressure kept the size does not matter: in each form the rates differ by at most 0.0001, whatever the switch and the time step. With the density kept, and the switch spread, waves of up to 0.05 fade and that of 0.06 grows, with both time steps. So with the density kept the onsets of Tables B9 and B10 are those of a wave of several hundredths, as the start of the pump leaves it; a very small wave needs a deeper pump.

With the sharp switch the growth of the five smallest waves lies anywhere between -0.0031 and +0.0053, and it changes with the time step; with the spread switch it is -0.0009 to -0.0011 for all of them, and with half that spread -0.0005 to -0.0006. A wave acts on the cell also by moving the moment at which the flow at x = 0 turns inward and the stress there jumps to zero. The program changes the conditions only at its time steps, and a small wave moves that moment by less than a step. So it is either not followed, or it gets a push of a fixed size in every period (a reading of these runs, not tested further). Therefore no onset of this form is taken from runs that start at a millionth with the sharp switch. In the first code the spread switch jumps too, from the stress of the source node's equation to the one continued from the inside (`forms.py`), so its runs from a millionth with the density kept are not used either.

## The grid next to the source end

In the model the two ways to find the stress at x = 0 with the density kept are the same: while fluid flows out, the stress there is the one that comes back from the inside. The slowest of the three waves carries it, and what it brings in while fluid flows in gets only a short way into the cell of 289 nm before the flow turns. `cell_fine_end.py` is the third program on grids whose cells are 4 and 10 times shorter there. Its onsets of one cell, found as in the other tables:

| grid cells as in `cell_third.py` | first cells shorter by a factor of | length of the first cell (nm) | grid cells | way of the slowest wave (nm) | control | pressure kept | density kept, stress from the inside | density kept, stress from its equation |
|---|---|---|---|---|---|---|---|---|
| 105 | 1 | 2.75 | 105 | 7.2 to 11.6 | 0.1460 | 0.1458 | 0.1435 | 0.1419 |
| 105 | 4 | 0.69 | 132 | 7.6 to 11.2 | 0.1460 | 0.1458 | 0.1425 | 0.1420 |
| 105 | 10 | 0.27 | 177 | 7.6 to 11.1 | 0.1461 | 0.1458 | 0.1424 | 0.1421 |
| 210 | 4 | 0.34 | 253 | 7.3 to 10.5 | 0.1467 | 0.1464 | 0.1430 | 0.1428 |

With a factor of 1 the program gives the growth rates of `cell_third.py` again, to 2e-15. On the finer grids the two ways come together, 2.4 to 2.7 % below the control on the same grid. The way of the slowest wave is that at depths from 0.1410 to 0.1435 (key `slow`), from its speed at x = 0 over the last period.

## The pump depths

At first all onsets were read from runs at pump depths 0.0025 apart. The straight line from the last depth with a clear loss to the next one without is right only if the growth rate is straight in between. With the density kept it is not: it climbs to about zero within a part of the step and hardly rises above it. So the depths in between were run as well, 0.0005 apart (`fine/`), and every onset here and in `tables.md` is read from both together. At the depths that both have the growth rates are the same. The onsets with the density kept, from the first runs alone and with the depths in between:

| program | grid cells | switch | ends | stress at x = 0 | 0.0025 apart | with the depths in between |
|---|---|---|---|---|---|---|
| first | 99 | sharp | right | its own way | 0.1422 | 0.1416 |
| first | 99 | sharp | right | the other way | 0.1446 | 0.1436 |
| first | 99 | sharp | as in `out/` | its own way | 0.1447 | 0.1444 |
| first | 99 | 0.01 | right | its own way | 0.1445 | 0.1439 |
| first | 159 | sharp | right | its own way | 0.1424 | 0.1425 |
| first | 159 | sharp | right | the other way | 0.1447 | 0.1439 |
| first | 159 | sharp | as in `out/` | its own way | 0.1447 | 0.1441 |
| first | 159 | 0.01 | right | its own way | 0.1446 | 0.1439 |
| first | 239 | sharp | right | its own way | 0.1437 | 0.1429 |
| first | 239 | sharp | right | the other way | 0.1446 | 0.1435 |
| second | 240 | sharp | right | its own way | 0.1448 | 0.1445 |
| second | 240 | sharp | right | the other way | 0.1446 | 0.1436 |
| second | 240 | sharp | right, state from the start of the step | its own way | 0.1452 | 0.1451 |
| second | 240 | sharp | right, state from the start of the step | the other way | 0.1447 | 0.1442 |
| second | 240 | sharp | as in `out/` | its own way | 0.1447 | 0.1438 |
| second | 240 | 0.01 | right | its own way | 0.1448 | 0.1444 |
| second | 240 | 0.01 | right, state from the start of the step | its own way | 0.1451 | 0.1450 |
| second | 240 | 0.01 | as in `out/` | its own way | 0.1447 | 0.1440 |
| second | 360 | sharp | right | its own way | 0.1457 | 0.1454 |
| second | 360 | sharp | right | the other way | 0.1449 | 0.1447 |
| second | 360 | sharp | right, state from the start of the step | its own way | 0.1469 | 0.1461 |
| second | 360 | sharp | right, state from the start of the step | the other way | 0.1454 | 0.1454 |
| second | 360 | sharp | as in `out/` | its own way | 0.1452 | 0.1451 |
| second | 480 | sharp | right | its own way | 0.1467 | 0.1468 |
| second | 480 | sharp | right | the other way | 0.1465 | 0.1454 |
| third | 105 | sharp | right | its own way | 0.1446 | 0.1435 |
| third | 210 | sharp | right | its own way | 0.1446 | 0.1436 |
| third | 420 | sharp | right | its own way | 0.1445 | 0.1434 |

In the other forms, 41 onsets, the growth rate is nearly straight in between, and the depths in between move them by at most 0.0004.

## Rounding errors

The wave at the start, 0.002 of the rest density, was changed by a very small part of itself, at a few pump depths around the onset (`ends.py`, `SE_SEED`; `rounding/`). In the third program these are 0.1430 to 0.1440 in all three forms, below the onsets of the control and with the pressure kept: there only the growth rates are compared. A change by 1e-14 of itself is less than the last digit with which the density is stored. The onsets are read with the changed runs in the place of the stored ones:

| program | grid cells | form | stress at x = 0 | wave changed by | largest change of a growth rate | onset | with the change |
|---|---|---|---|---|---|---|---|
| first | 159 | control | – | 1e-12 | 5.3e-16 | 0.1463 | 0.1463 |
| first | 159 | density kept | its own way | 1e-12 | 2.3e-16 | 0.1425 | 0.1425 |
| first | 159 | density kept | the other way | 1e-12 | 1.0e-15 | 0.1439 | 0.1439 |
| first | 239 | control | – | 1e-12 | 4.8e-16 | 0.1467 | 0.1467 |
| first | 239 | density kept | its own way | 1e-12 | 6.1e-16 | 0.1429 | 0.1429 |
| first | 239 | density kept | the other way | 1e-12 | 3.4e-16 | 0.1435 | 0.1435 |
| second | 240 | control | – | 1e-12 | 7.8e-16 | 0.1465 | 0.1465 |
| second | 240 | density kept | its own way | 1e-12 | 3.3e-16 | 0.1445 | 0.1445 |
| second | 240 | density kept | the other way | 1e-12 | 2.0e-16 | 0.1436 | 0.1436 |
| second | 360 | control | – | 1e-12 | 5.4e-16 | 0.1466 | 0.1466 |
| second | 360 | density kept | its own way | 1e-12 | 4.3e-16 | 0.1454 | 0.1454 |
| second | 360 | density kept | the other way | 1e-12 | 6.1e-16 | 0.1447 | 0.1447 |
| second | 480 | control | – | 1e-14, 1e-12 | 9.5e-16 | 0.1466 | 0.1466 |
| second | 480 | density kept | its own way | 1e-14, 3e-14, 1e-13, 1e-12, 1e-11 | 6.4e-04 | 0.1468 | 0.1467 to 0.1470 |
| second | 480 | density kept | the other way | 1e-14, 3e-14, 1e-13, 1e-12, 1e-11 | 2.0e-04 | 0.1454 | 0.1454 |
| third | 105 | control | – | 1e-12 | 1.6e-15 | 0.1460 | 0.1460 |
| third | 105 | density kept | its own way | 1e-12 | 1.7e-16 | 0.1435 | 0.1435 |
| third | 105 | pressure kept | – | 1e-12 | 9.3e-16 | 0.1458 | 0.1458 |
| third | 210 | control | – | 1e-12 | 9.1e-16 | 0.1466 | 0.1466 |
| third | 210 | density kept | its own way | 1e-12 | 2.6e-16 | 0.1436 | 0.1436 |
| third | 210 | pressure kept | – | 1e-12 | 1.3e-15 | 0.1464 | 0.1464 |
| third | 420 | control | – | 1e-12 | 1.1e-15 | 0.1469 | 0.1469 |
| third | 420 | density kept | its own way | 1e-12 | 4.3e-16 | 0.1434 | 0.1434 |
| third | 420 | pressure kept | – | 1e-12 | 1.2e-15 | 0.1467 | 0.1467 |

With the density kept on 480 grid cells rounding errors matter in the second code: the growth rates change by up to 0.0007 and the onsets by up to 0.0002. In all other cases of the table no rate changes by more than 2e-15. On another processor the results of the second code with the density kept on 480 grid cells may therefore differ from the stored ones by about as much.
