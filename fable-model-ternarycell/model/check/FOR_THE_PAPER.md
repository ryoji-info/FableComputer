# Lane check, round 1: text that could stand in the paper

Labels: design arithmetic (a second program) for the unit and the machine; a small ternary network (a second program) for the network,
which was trained on the series' own papers and is not the language model of the request. The prose below has fewer than 700 words.

## How the numbers were checked

Every number was worked out a second time, by programs written before those of the first count were opened.

The workload (25.6 × 10^9 products and 257 matrix steps per token), a bit-exact dot product through single arms in eleven versions
and 270 numbers of the machine agree with the first count. The rebuilt small network gives its stored loss to seven digits. Errors
put into it in another way do the same damage: the KL agrees within 3 % in 19 cases, and within 2 to 8 % for fixed errors.

## What the check changes

A sample without a wrong read is not exact. Where the first count printed "exact", its own error model expects up to 6,200 wrong
reads per token. Part III's line still holds there.

The slots and joules of a read with published parts belong to Part III's line, which allows 520,808 wrong reads per token. For
less than one, a read takes 2.2 to 2.6 times as long: a row of 16 needs 34 to 36 slots at 0.85 ps, not 14 to 15.

A single cell that takes the sign of the burst and knows its parity needs only the 248 full adders of a plain adder tree per 32
products, and published parts read it within one slot.

Sixteen tokens of one prompt share their cache, so swapped weights reach 30 % of the held rate, not 87 %.

In the small network, when many reads are wrong, errors in the last block do the most harm, not those in the first.

The noise of hot arms is now that of lane physics: F = 18 and 12 for a cell. One slot per activation then changes the top byte of the
small network at 4.9 and 7.2 % of positions, and two bits per slot miss Part III's line at both friction times.

## Errors as random seeds

A noisy last read is close to sampling at a temperature, but not equal to it. With noise of one size on all outputs the KL from the
sampler is 0.028 at T = 1; with the unit's own noise, unequal over the outputs, it is 0.15. Noise inside the network is no
temperature: one temperature removes a fifth of its effect at 20 dB. Averaged over 16 or 32 passes and given a temperature of its own,
it does as well as the clean network with its own temperature (difference −0.002 ± 0.002 nats per byte); one pass does worse by 0.04.
A plainer use was not tested: random bits read from rows whose count is known could feed an ordinary sampler (inferred).

## Errors and error correction

The parity of a row is a real code: it doubles the distance to a wrong count. Reading again when the parity is wrong costs 1.05 reads
for a row at 0.25 steps of noise, but rows on the same clock lines wait for the slowest: 1.6 slots for a unit and 6 for a whole
matrix step.

Training with the noise switched on wins back a part of the loss under strong noise. After 250 steps a network trained at 10 dB is
still worse under that noise, by 0.013 ± 0.003 nats per byte (six seeds), but better under 5 dB, by 0.025 ± 0.003. After 1,500 steps
it is better under 10 dB by 0.009 ± 0.002 and under 5 dB by 0.066 ± 0.002, and it loses nothing without noise; by then all networks
overfit this small text. The noise of the arms leaves nothing to win back: it costs 0.0005.

## What the counts leave out

The strip of a row was taken as a point, but a row of 16 is longer than a quarter wave. The trim of the arms is 16 GB of settings for
held weights. Dead cells were in no count; in the small network one dead cell in 100,000 costs about as much as its 8-bit blocks. The two lanes give the reads different energies: 1.5 to 8.9 J per token with
Part VII's stage, 0.09 to 1.4 J at the devices and 5 to 56 J from the supply with lane physics' mixer. A comparison with silicon is still missing.

## Table A. What the second programs found

| part | compared | agrees |
|---|---|---|
| workload and traffic (Part III, whitepaper) | 11 tests | 11 |
| dot products through single arms, 11 versions | 40,960 block sums per version | all, exactly (A8 to 2 × 10^-13) |
| machine, adders, cached keys, tiers | 270 numbers | 270 |
| shares of wrong reads | arch's Tables 9 and 14 | within chance; 16 of 48 "exact" entries expect wrong reads |
| small network, clean | loss, top bytes, 29 signal-to-error ratios | to 7 digits; 128 of 128; within 0.02 dB |
| small network with errors | 19 cases of wrong counts, noise and codes; 4 of fixed errors; single wrong reads | KL within 3 %; within 2 to 8 %; within 4 % |
| small network, dead and stuck cells | new: in no count of the lanes | one dead cell in 100,000: KL 1.1 × 10^-4 |

## Table B. Numbers that change

| what | first count | after the check |
|---|---|---|
| slots for a row of 16 at 0.85 ps | 14 to 15 (Part III's line) | 34 to 36 (less than one wrong read per token) |
| full adders behind single cells | 504 | 248 (sign of the burst, parity) |
| 16 tokens of one prompt, share of the held rate | 87 % | 30 % |
| block where many errors do most harm | first | last |
| top byte changed by one slot per activation, hot arms, 0.85 / 0.40 ps | 3.7 / 5.6 % | 4.9 / 7.2 % (lane physics' noise) |
| network trained at 10 dB against its control, nats per byte | worse under 10 dB (one run, 250 steps) | 250 steps: +0.013 under 10 dB, −0.025 under 5 dB; 1,500 steps: −0.009 and −0.066 |

## Claims, labels and sources

All files in `model\check\`.

| claim | label | file | key |
|---|---|---|---|
| 25,598,361,600 products, 2,167,808 different inputs, 257 matrix steps | design arithmetic (a second program); input external (Part III) | out\c1_workload.json | workload |
| every block sum equal in 11 versions | design arithmetic (a second program) | out\c1_unit.json | many_dot_products_without_noise; bit_exact_dot_products_from_arms |
| 270 numbers of the machine agree | design arithmetic (a second program) | out\c1_budget.json; out\c1_more.json; out\c1_netlist.json | agree; rows |
| loss of the rebuilt network 1.9688551 | a small ternary network (a second program) | out\c2_base.json | loss.none |
| the same damage from another injection | a small ternary network (a second program) | out\c2_damage_*.jsonl; out\c2_fixed.jsonl; out\c2_fixed4.json; out\c2_more_single.json | kl_ratio; kl; mean_total_kl |
| up to 6,200 wrong reads per token where "exact" is printed; 16 of 48 entries | design arithmetic (a second program) | out\c7_exact.json | rows |
| 34 to 36 slots for less than one wrong read per token | design arithmetic (a second program) | out\c1_budget.json | exact_tokens."D16 0.85" |
| 248 full adders behind single cells | design arithmetic (a second program) | out\c1_netlist.json | rows |
| 30 % for 16 tokens of one prompt | design arithmetic (a second program) | out\c1_budget.json | extra.prompt_16_tokens_tok_s_swapped |
| last block does most harm | a small ternary network (a second program) | out\c2_more_layers.json | kl_by_block |
| 4.9 and 7.2 % with lane physics' noise | a small ternary network (a second program); input from lane physics (one program) | out\c2_damage_new.jsonl | case "A8, lane physics' hot arms" |
| KL 0.028 and 0.15 of a noisy last read | a small ternary network (a second program) | out\c2_seeds_last.json | last |
| one temperature removes a fifth of the effect of noise inside | a small ternary network (a second program) | out\c2_seeds_inside.json | rows[0].removed |
| averaged noise as good as a temperature, −0.002 ± 0.002 | a small ternary network (a second program) | out\c2_mean_10dB.json | rows |
| 1.6 and 6 slots for detect-and-repeat | arithmetic of one read (a second program) | out\c3b_repeat.json | rows |
| training with noise: +0.013 and −0.025 at 250 steps, −0.009 and −0.066 at 1,500 | a small ternary network (a second program, graphics card) | out\c4_summary.json | rows |
| energies 1.5 to 8.9, 0.09 to 1.4, 5 to 56 J | design arithmetic on two lanes' numbers | out\c8_energy.json | arch; physics |
| 16 GB of trim settings | design arithmetic (a second program) | out\c8_energy.json | trim_GB |
| one dead cell in 100,000 costs about as much as the 8-bit blocks | a small ternary network (a second program) | out\c2_more_dead.json | rows |
| random bits for an ordinary sampler | inferred | - | - |
