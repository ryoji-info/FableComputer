# Part VIII, round 1: Part VII's first code extended (lane first), both sittings

Written by the subagents of the two sittings (Claude Opus 5.6) on 27 December 2026. Label of everything here: *in-model, one code* until the second code and the recounts exist. Pairs of numbers are for 0.85; 0.40 ps.
**Every set of the plan is done in its full size** (T0, R-SG, R-OO, U, S-SG, B2-SG, A8, B2-OO at both friction times), after all base sizes were stored. {,|=sum(s['arm_rows'] for s in `sets`)+sum(c['arm_rows'] for c in `U.counted`)} arm rows of the sets were read; none was lost.

## Where this contradicts the plan's expectations (Section 10)

- **Expectation 1, "N gives minus P to rounding":** the two agree to {.0e|=max(max(`T0[friction_ps=0.85].mirror`.values()), max(`T0[friction_ps=0.4].mirror`.values()))} steps, not to rounding (about 1e-15). The scheme takes its one-sided differences in turn from the left and from the right,
  so a mirrored arm is not its exact mirror image on the grid; that this is the cause is inferred. It is far below anything that is read. The rest of expectation 1 holds.
- **Expectation 2, a row of 64 with the plain decoding:** it fails at 0.40 ps, as expected ({d|sets[name=R-SG-40].per_K[K=64].tests[noise_scale=1].wrong_plain} wrong of {d|sets[name=R-SG-40].per_K[K=64].tests[noise_scale=1].reads} with the sign input, {d|sets[name=R-OO-40].per_K[K=64].tests[noise_scale=1].wrong_plain} of {d|sets[name=R-OO-40].per_K[K=64].tests[noise_scale=1].reads} with bursts on or off).
  It also gives single wrong reads at 0.85 ps, which the plan did not expect ({d|sets[name=R-OO-85].per_K[K=64].tests[noise_scale=1].wrong_plain} of {d|sets[name=R-OO-85].per_K[K=64].tests[noise_scale=1].reads} with bursts on or off, {d|sets[name=S-SG-85].per_K[K=64].tests[noise_scale=1].wrong_plain} of {d|sets[name=S-SG-85].per_K[K=64].tests[noise_scale=1].reads} with weights that change).
- **Expectation 3, "the plain decoding misreads about 1 to 2 %" with unequal arms:** true at 0.40 ps ({d|U.counted[name=U-40].per_K[K=16].tests[0].wrong_plain} of {d|U.counted[name=U-40].per_K[K=16].tests[0].reads}); at 0.85 ps {d|U.counted[name=U-85].per_K[K=16].tests[0].wrong_plain} of {d|U.counted[name=U-85].per_K[K=16].tests[0].reads}, and the arithmetic from the table says {.1f|=100*`U.counted[name=U-85].from_the_table_with_random_draws[K=16].wrong_plain_with_noise`} %.
- **2.3 (b), a trim is not always there:** for an arm P that is 2 % too short, at 0.85 ps, no shift of the inner S gate within -0.25 to +0.25 brings the zero-low cell to zero.
- **Rule 1.6:** with weights that change in every slot the largest speed without noise at 0.40 ps is {.4f|sets[name=S-SG-40].speed_noise_free}, 0.0003 above the limit of 0.36 (reported, not used for a choice).

Expectations 4 (swapped weights), 5 (two bits per slot) and 6 (one slot per activation) hold.

## Answers (Q-A, Q-B and the codes' part of Q-C)

**1. The cell is confirmed.** Its step is {.4f|T0[friction_ps=0.85].step}; {.4f|T0[friction_ps=0.4].step}, 0.2; 0.5 % from Part VII's first-code steps (0.578; 0.400) that the plan quotes. Without noise it reads -1, 0 and +1 within 9e-6 steps, for the sign of the burst and for bursts on or off, and both
zero cells read 0. The three slots before a read change it by at most 1.3e-5 steps. On this grid (214 cells) the step is 1.8 % larger than on fine cells.

**2. A row of 16 counts right at thermal noise, and so does a row of 32**, at both friction times, with both inputs. Wrong reads in the test rows (scale 1 is thermal noise, scale 2 twice that) and the room F = 0.5 (plain) or 1.0 (parity) over the rms of v - c:

| set | K = 1: F; wrong at scale 1, 2 | K = 16: F; wrong at scale 1, 2 | K = 32: F; wrong at scale 1, 2 | K = 64: F; wrong at scale 1, 2 |
|---|---|---|---|---|
ROWTABLE

- F falls as one over the root of K: the noises of the cells add as independent ones, and the noise of one slot is not correlated with that of the next.
- **Where a row fails.** By the plan's rule (parity decoding for the sign input, plain for on or off) the sign input works at every K up to 64, with held and with changing weights. Bursts on or off work up to 32 and fail at 64. With the plain decoding the sign input, too, gives single wrong reads at 64 cells ({d|sets[name=R-SG-40].per_K[K=64].tests[noise_scale=1].wrong_plain} of {d|sets[name=R-SG-40].per_K[K=64].tests[noise_scale=1].reads} with held weights at 0.40 ps, {d|sets[name=S-SG-85].per_K[K=64].tests[noise_scale=1].wrong_plain} of {d|sets[name=S-SG-85].per_K[K=64].tests[noise_scale=1].reads} with changing weights at 0.85 ps).
  At twice the noise the plain decoding fails from K = 32 at 0.85 ps and from K = 16 at 0.40 ps on. The friction time matters through the step: at 0.40 ps F is 0.7 times that at 0.85 ps.
- **Parity is the gain of the sign input.** No read with the parity decoding is wrong in any set for K = 1 to 64 at either noise scale. In rows of 128 cells (an addition, made by joining eight groups) none is wrong at scale 1 ({d|extra8.json:k128[0].reads} reads per friction time with held, {d|extra8.json:k128[8].reads} with changing weights); at scale 2 {d|extra8.json:k128[1].wrong_parity}; {d|extra8.json:k128[3].wrong_parity} of {d|extra8.json:k128[3].reads} are.
- For K = 1 with bursts on or off (Part II's read with two comparators): no wrong symbol in {,|sets[name=R-OO-85].per_K[K=1].tests[noise_scale=1].reads} reads at scale 1 and {,|sets[name=R-OO-85].per_K[K=1].tests[noise_scale=2].reads} at scale 2, at either friction time.
- A slot without a burst is noisier than one with a burst, by about 10 % at 0.85 ps and 20 % at 0.40 ps. So bursts on or off have a little less room than the sign input at the same K, besides lacking the parity.

**3. Swapped weights count as resident ones.** The step is {.2f|=100*(1-`sets[name=S-SG-85].step`/`sets[name=R-SG-85].step`)}; {.2f|=100*(1-`sets[name=S-SG-40].step`/`sets[name=R-SG-40].step`)} % smaller. The first slot after a change of weight is off by at most 0.0014; 0.0020 steps for one cell, and without noise a row of 32 whose weights all change in every slot is off by at most
{.4f|sets[name=S-SG-85].per_K[K=32].noise_free.largest_abs_v_minus_c}; {.4f|sets[name=S-SG-40].per_K[K=32].noise_free.largest_abs_v_minus_c}. The spread of a cell is that of held weights ({.4f|sets[name=S-SG-85].per_K[K=1].tests[noise_scale=1].rms_v_minus_c}; {.4f|sets[name=S-SG-40].per_K[K=1].tests[noise_scale=1].rms_v_minus_c} against {.4f|sets[name=R-SG-85].per_K[K=1].tests[noise_scale=1].rms_v_minus_c}; {.4f|sets[name=R-SG-40].per_K[K=1].tests[noise_scale=1].rms_v_minus_c} steps).

**4. Unequal arms put a fixed error on a row that is larger than the noise** (set U: standard deviation of the length 1 %, no trim). One arm of a zero cell that is 1 % too long or too short moves its read by 0.023 to 0.040 steps. The error turns its sign with the input and is the same in every slot, so an unequal arm acts as a **wrong weight** (rms {.3f|extra8.json:weight_error[0].all_cells_rms}; {.3f|extra8.json:weight_error[1].all_cells_rms} per cell); reading again does not remove it.

| set | K | reads (rows with different arms) | rms of v - c: with noise; from the table without noise; noise alone | wrong plain | wrong parity | arithmetic over many random rows: rms of the fixed error; share of wrong reads, plain; parity |
|---|---|---|---|---|---|---|
UTABLE

**5. A trim of the inner S gate** by 0.07 to 0.09 of level per 1 % of length brings the zero-high cell back to zero at both friction times, and leaves less than 0.016 steps across the axis. The zero-low cell needs other shifts
(0.05 per 1 % at 0.40 ps; 0.09 to 0.14 at 0.85 ps, where it does not exist at -2 %) and leaves up to 0.11 steps across. One shift per arm therefore does not serve both level sets. Trimming an arm that is too short at level set L
drives its lowest density to 0.40, below the 0.45 of Part VII's rule 1.6.

**6. The weight on the inner S gate alone** (T0 e) keeps 98 %, 97 % and 94 % of the step at 0.85 ps and 96 %, 95 % and 93 % at 0.40 ps with the outer gates held at +0.20, +0.60 and +1.00. The axis turns by about 2 degrees at most and the zeros stay at zero.
At 0.40 ps the largest speed is 0.367 with the outer gates at +0.20, above the 0.36 of rule 1.6.

**7. Two bits per slot** (sizes set through the frozen table: g_1 = 0.2607, g_2 = 0.5592 at 0.85 ps, 0.2812 and 0.5913 at 0.40 ps). With signed sizes (-3, -1, +1, +3) and the parity decoding a row of 16 counts right: 0 wrong of {d|sets[name=B2-SG-85].per_K[K=16].tests[noise_scale=1].reads} each, F {.1f|sets[name=B2-SG-85].per_K[K=16].tests[noise_scale=1].F_parity_from_rms}; {.1f|sets[name=B2-SG-40].per_K[K=16].tests[noise_scale=1].F_parity_from_rms}.
The plain decoding misreads {d|sets[name=B2-SG-85].per_K[K=16].tests[noise_scale=1].wrong_plain}; {d|sets[name=B2-SG-40].per_K[K=16].tests[noise_scale=1].wrong_plain} of them. With sizes from zero (0, 1, 2, 3) there is no parity: a row of 16 fails ({d|sets[name=B2-OO-85].per_K[K=16].tests[noise_scale=1].wrong_plain}; {d|sets[name=B2-OO-40].per_K[K=16].tests[noise_scale=1].wrong_plain} wrong of {d|sets[name=B2-OO-85].per_K[K=16].tests[noise_scale=1].reads}), a row of 8 has one wrong read of {d|sets[name=B2-OO-85].per_K[K=8].tests[noise_scale=1].reads} at 0.85 ps, a row of 4 none of {,|sets[name=B2-OO-85].per_K[K=4].tests[noise_scale=1].reads} at either friction time.
Without the table (sizes 1/3 and 2/3 set as they are) rows of 16 would be read wrong even without noise: {d|sets[name=B2-SG-85].without_table[4].wrong_noise_free}; {d|sets[name=B2-SG-40].without_table[4].wrong_noise_free} of {d|sets[name=B2-SG-85].without_table[4].reads} with signed sizes and parity, {d|sets[name=B2-OO-85].without_table[4].wrong_noise_free}; {d|sets[name=B2-OO-40].without_table[4].wrong_noise_free} of {d|sets[name=B2-OO-85].without_table[4].reads} with sizes from zero (arithmetic from the table, no run).

**8. One slot per activation, read without rounding** (A8): a row of 16 keeps {.1f|sets[name=A8-85].per_K[K=16].ratio_dB_with_noise}; {.1f|sets[name=A8-40].per_K[K=16].ratio_dB_with_noise} dB, a row of 64 the same ({.1f|sets[name=A8-85].per_K[K=64].ratio_dB_with_noise}; {.1f|sets[name=A8-40].per_K[K=64].ratio_dB_with_noise} dB), because signal and noise both grow as the root of K. The noise sets this limit: without it the ratio is above 95 dB. Part III's pass line is 42.5 dB (quoted from the plan).

**9. How large a row may be** (Gaussian estimate from the spread, no count): for a rate of wrong reads below 1e-9 up to {d|extra8.json:largest_row.sets[set=R-SG-85].plain.1e-09}; {d|extra8.json:largest_row.sets[set=R-SG-40].plain.1e-09} cells with the plain and {d|extra8.json:largest_row.sets[set=R-SG-85].parity.1e-09}; {d|extra8.json:largest_row.sets[set=R-SG-40].parity.1e-09} with the parity decoding, if the arms are equal. With length errors of 1 % and no trim it is {d|extra8.json:largest_row.sets[6].parity.1e-09}; {d|extra8.json:largest_row.sets[7].parity.1e-09} cells with parity.

## What is not certain

- **Counts of zero.** {,|sets[name=R-SG-85].per_K[K=16].tests[noise_scale=1].reads} reads of 16 cells without an error bound the rate at about 0.3 % (95 %), {,|sets[name=R-SG-85].per_K[K=1].tests[noise_scale=1].reads} reads of one cell at 0.02 %. How far a row is from an error is said by F.
- **Rates from F are Gaussian estimates.** Up to 3.5 times the rms the deviations of the test rows are as many as a Gaussian gives, at every K. Beyond 4 times there are a few more: {d|extra8.json:tails[K=1].beyond[4].found} of {,|extra8.json:tails[K=1].reads} reads of one cell against {.1f|extra8.json:tails[K=1].beyond[4].gaussian} expected, {d|extra8.json:tails[K=64].beyond[4].found} of {,|extra8.json:tails[K=64].reads} reads of 64 cells against {.1f|extra8.json:tails[K=64].beyond[4].gaussian}. The two wrong plain reads of 64 cells at 0.85 ps are such reads (4.3 times the rms).
  A rate far below 1e-4 is therefore not tested by these counts.
- **F from the tuning rows at large K** has few reads (64 at K = 16, 16 at K = 64 in the R sets; half of that in S and B2). The F from the rms of the test rows, given beside it, is the steadier number.
- **Set U** has {d|U.counted[name=U-85].independent_rows_of_16} rows of 16 with different arms per friction time; the reads of one row share its arms.
- **K = 64 of S-SG** has no noise-free read, because the plan gives this set two tuning groups; so "works" is left open there.
- **The model's own limits** stand: arms do not act on each other, the strip adds exactly, the reader has no noise, and clock factor, reference phase and thresholds are exact numbers.
FINE
