# Lane D: where a chain of cells could get its gain (first round)

Draft, written item by item. The ten lines at the top are filled in at the end.

## D0. The program and what it repeats

Program: `cell.py` (time domain, processor, both geometries), `onset.py` (growth of a small odd wave by power iteration), `design.py` (fast linear tool). Units and equations as in PLAN.md.

| Test | This program | Known | Passed |
|---|---|---|---|
| Table B9 "density kept", control bit 0: wave; speed (105 cells) | 0.5167; 0.3871 | 0.515; 0.386 (third program, 400 cells) | yes |
| control bit 1 | 0.5646; 0.3069 | 0.561; 0.304 | yes |
| final design bit 0 | 0.4227; 0.3639 | 0.423; 0.356 | yes |
| final design bit 1 | 0.3591; 0.2554 | 0.352; 0.252 (first and second code 0.359, 0.357) | yes |
| Part V's pump onset, 2/2/2, form P, end "both" (105 cells) | 0.14615 | 0.1460 to 0.1469 (third program), 0.1463 and 0.1465 (codes) | yes |
| the same, end "pressure" | 0.14586 | 0.1458 to 0.1467 | yes |
| the same, end "density" | 0.14356 | 0.1434 to 0.1436 | yes |
| Free wave, quarter 5/5/5, ideal source end | 1.0067 THz, decay 0.1887 | 1.0067, 0.1887 (lin_cell.py) | yes |

Files: `d0_b9_m5.json`, `d0_onset_m5.json`, `d0_free.json`.

Part V's pump is the plan's form P on the two S gates in antiphase, with the clamp following. Form V differs only at the gate edges, where K steps.
It moves the onset by +0.0003 (both: 0.14648) and +0.0004 (density: 0.14392). So the choice of form does not matter for the pump.

Free waves (full program, 84 cells per half; frequency in THz, decay per time unit of 0.24735 ps in brackets; + even, - odd):

| Cell | 0.85 ps | 0.40 ps |
|---|---|---|
| mirror 5/5/5, 136/85/136 nm, no contact | -1.007 (0.189), +2.027 (0.247), -3.132 (0.274) | -0.989 (0.357), +2.020 (0.417), -3.128 (0.442) |
| the same, contact c50 | -1.007 (0.189), +2.030 (0.292) | -0.989 (0.357), +2.024 (0.461) |
| the same, contact c220 | -1.008 (0.204), +2.030 (0.398) | -0.992 (0.373), +2.029 (0.568) |
| mirror 2/2/2, 110/69/110 nm, no contact | -1.014 (0.212), +2.080 (0.298), -3.206 (0.336) | -0.996 (0.383), +2.074 (0.471) |
| quarter 5/5/5 with 57.2 ohm um at the source | 0.968 (0.843) | 0.893 (1.058) |
| quarter 5/5/5 with 150 ohm um | no wave near 1 THz | no wave near 1 THz |
| quarter 2/2/2 with 57.2 ohm um | 0.973 (1.133) | none |
| quarter 2/2/2 with 150 ohm um | no wave near 1 THz | none |

## D2. The mirrored pumped cell

### The cells of the plan: no onset

Pump at 2 THz on Si (+p) and So (-p). 234 rows (`d2_plan.py`, `d2_plan_cells_m3.json`, 126 cells): stacks 5/5/5 and 2/2/2, contacts none, c50, c220, forms V and P, 0.85 and 0.40 ps, p from 0 to 0.28.
**No row grows, at any pump amplitude, inside or outside the ceiling.** Rates are natural logs per carrier period.

| Cell | without pump | best inside the ceiling |
|---|---|---|
| 5/5/5, no contact, 0.85 ps | -0.761 | -0.691 at p = 0.04 |
| 5/5/5, c50 | -0.762 | -0.692 at p = 0.16 |
| 5/5/5, c220 | -0.825 | -0.723 at p = 0.04 |
| 2/2/2, no contact, 0.85 ps | -0.865 | -0.728 at p = 0.02 |
| 2/2/2, c50 | -0.866 | -0.729 at p = 0.02 |
| 2/2/2, c220 | -0.944 | -0.801 at p = 0.04 |
| 5/5/5, no contact, 0.40 ps | -1.431 | -1.321 at p = 0.18 |
| 2/2/2, no contact, 0.40 ps | -1.552 | -1.407 at p = 0.24 |

### Why

The even resonance does meet the pump, and the even wave does become large (0.24 of the rest density at p = 0.05). But the resonances of the closed cell are nearly equally spaced (1.007, 2.027, 3.13, 4.25 THz).
So the 2-THz wave lifts the 1-THz wave to 3 THz, 5 THz and so on just as well as it feeds it. For waves that run one way a small disturbance d obeys d_t + (v d)_x = -g d + nu d_xx, with v set by the pump.
The integral of |d| can then only shrink. No pump of any size gives gain in this approximation. The best possible rate is that of friction alone, -0.588 per period at 0.85 ps.

Checks of this statement:
- A lossless uniform cell without pump, where the answer is known (`t3_free_even.py`): the odd wave makes the even wave at 0.977 of the theory, so the coupling in the program is right; but a small odd wave on a free even wave does not grow.
- A second solver with other variables and other functions, no shared rates (`t2_modal.py`, uniform K): at p = 0.05 it gives -0.6908 and -0.6940 (64 and 96 modes), `cell.py` -0.6941 and -0.6939 (126 and 252 cells).

My own estimate before the runs said the opposite (onset near p = 0.045). It kept only the 1-THz and the 2-THz wave and was wrong for this cell.

## Tests that failed or were thrown away

- First scan of D2 (`invalid_d2_onset_m3.json`): the fit window reached rounding (1e-16). At 0.40 ps it printed three "onsets" for 2/2/2 (0.0671, 0.1182, 0.0853). They were fits to rounding noise. Not used.
- First version of the second solver (`t2_modal.py`): unstable with the pump, no filter for the highest modes. Not used. The version named above has the filter.
