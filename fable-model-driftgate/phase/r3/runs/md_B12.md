## B1. What a port wave can make as a steady level in a following cell (one code; `r3\runs\b1.json`, `code\r3_b1.py`; CPU)

Detector: unshifted G1, no clock of its own, continuous wave at the carrier on its source clamp, 400 units, averages over the last 8 carrier periods (the 8 before in brackets for (i), the settling check). K at the drain 0.361032.

| bias (J_th) | clamp amplitude | (i) h(L) - 1 | (ii) cell mean of h - 1 | (iii) K (h - h_ref) at the drain | (iii) in mV | (iv) drain-side S stretch mean of h - 1 | umax (run) | usable |
|---|---|---|---|---|---|---|---|---|
| 0.0 | 0.02 | +0.00293 [+0.00293] | +0.00154 | +0.00106 | +0.67 | +0.00262 | 0.062 | yes |
| 0.0 | 0.05 | +0.01635 [+0.01635] | +0.00876 | +0.00590 | +3.74 | +0.01464 | 0.147 | yes |
| 0.0 | 0.10 | +0.04912 [+0.04912] | +0.02750 | +0.01773 | +11.24 | +0.04396 | 0.239 | yes |
| 0.0 | 0.20 | +0.11450 [+0.11450] | +0.07056 | +0.04134 | +26.21 | +0.10267 | 0.346 | yes |
| 0.0 | 0.40 | +0.24448 [+0.24448] | +0.17193 | +0.08827 | +55.96 | +0.22318 | 0.449 | **no** |
| 0.3 | 0.02 | +0.00544 [+0.00544] | +0.00273 | +0.00197 | +1.25 | +0.00482 | 0.120 | yes |
| 0.3 | 0.05 | +0.02642 [+0.02642] | +0.01354 | +0.00954 | +6.05 | +0.02334 | 0.207 | yes |
| 0.3 | 0.10 | +0.06390 [+0.06390] | +0.03403 | +0.02307 | +14.63 | +0.05592 | 0.287 | yes |
| 0.3 | 0.20 | +0.12647 [+0.12647] | +0.07494 | +0.04566 | +28.95 | +0.11083 | 0.385 | yes |
| 0.3 | 0.40 | +0.25608 [+0.25608] | +0.17678 | +0.09245 | +58.61 | +0.23075 | 0.514 | **no** |
| 0.5 | 0.02 | +0.00927 [+0.00927] | +0.00451 | +0.00335 | +2.12 | +0.00816 | 0.173 | yes |
| 0.5 | 0.05 | +0.03498 [+0.03498] | +0.01726 | +0.01263 | +8.01 | +0.03037 | 0.263 | yes |
| 0.5 | 0.10 | +0.06913 [+0.06913] | +0.03509 | +0.02496 | +15.82 | +0.05906 | 0.341 | yes |
| 0.5 | 0.20 | +0.12569 [+0.12569] | +0.07265 | +0.04538 | +28.77 | +0.10796 | 0.448 | **no** |
| 0.5 | 0.40 | +0.25358 [+0.25358] | +0.17514 | +0.09155 | +58.04 | +0.22772 | 0.569 | **no** |
| 0.7 | 0.02 | +0.01500 [+0.01500] | +0.00704 | +0.00542 | +3.43 | +0.01302 | 0.232 | yes |
| 0.7 | 0.05 | +0.03909 [+0.03909] | +0.01820 | +0.01411 | +8.95 | +0.03308 | 0.319 | yes |
| 0.7 | 0.10 | +0.06529 [+0.06529] | +0.03108 | +0.02357 | +14.94 | +0.05401 | 0.406 | yes |
| 0.7 | 0.20 | +0.11125 [+0.11125] | +0.06433 | +0.04016 | +25.46 | +0.09486 | 0.517 | **no** |
| 0.7 | 0.40 | +0.23053 [+0.23053] | +0.16810 | +0.08323 | +52.76 | +0.21542 | 0.913 | **no** |

Arithmetic (scale only): m* = hbar sqrt(pi n0) / v_F = 1.0546e-34 x sqrt(pi x 1e16 m^-2) / 1.0001e+06 m/s = 1.8690e-32 kg; m* u0^2 / e = 1.8690e-32 x (2.3312e+06)^2 / 1.6022e-19 = 0.6340 V per unit of K (h - h_ref).
Largest usable steady shift: 0.1265 (bias 0.3 J_th, amplitude 0.20; the larger of (i) and (iv)). Against the swing an S gate needs: D1 0.60 -> 21.1 % (5 x too small); D2 0.45 -> 28.1 % (4 x); smallest admissible grid swing 0.20 -> 63.2 % (2 x) (arithmetic).
Largest usable (iii): 28.95 mV, against S-gate swings (parallel plates): D1 0.60 = 163.5 mV on 5/5/5 and 65.4 mV on 10/2/2; D2 0.45 = 122.6 / 49.0 mV; 0.20 = 54.5 / 21.8 mV.

## B2. Tolerances of D1, linear (one code; `r3\runs\b2.json`, `code\r3_b2.py`; T = top-gate clock -> y at the carrier, linearised about each static state)

Nominal: |T(s0 = -0.20)| = 11.280 at -124.3 deg, |T(s1 = +0.40)| = 5.940 at -64.6 deg; SUM level |T(s1) - T(s0)| = 9.739 (per unit clock).

| error in one arm | T at s0: dB, deg | T at s1: dB, deg | left for (0,0) / (1,1), share of the SUM level | error allowed for a share under 10 % |
|---|---|---|---|---|
| (i) source-side level +0.02 | +0.25, +3.02 | -0.25, +0.31 | 0.070 / 0.018 | 0.0285 in level (7.8 mV on 5 nm) |
| (ii) drain-side level +0.02 | -0.05, -0.40 | +0.01, -0.30 | 0.011 / 0.003 | 0.1848 in level (50.4 mV on 5 nm) |
| (iii) bias current +2 % | +0.15, -0.95 | +0.07, +0.23 | 0.028 / 0.005 | 7.06 % |
| (iv) cell 1 % longer | -0.85, -6.46 | +0.43, -5.00 | 0.165 / 0.063 | 0.61 % |
| (v) source-side S stretch 1 % longer | -0.37, -2.88 | +0.18, -1.78 | 0.075 / 0.023 | 1.34 % |

(The allowed error is the linear scaling of the larger share to 10 %: allowed = size x 0.10 / share; arithmetic.)
