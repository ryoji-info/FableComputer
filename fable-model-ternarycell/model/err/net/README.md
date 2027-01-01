# The small ternary network of lane err: what a checker needs to rebuild its forward pass

Made by lane err of Part VIII, round 1 (PLAN8.md, Section 7). Label: **a small ternary network** (one program). It was trained
on this computer on the series' own published Parts. It is not Ternary Bonsai 2.5 27B, and what holds for it need not hold
for 27 billion parameters.

## Files

- `ternary.npz`: the trained ternary network (packed). `full.npz`: the full-precision reference of the same shape (if present).
- `positions8.json`: the held-out windows that every test of lane err scores, with the SHA-256 of every source text.
- Python reads the files with `numpy.load`; the layout is below. Nothing else of lane err's code is needed.

## Layout of a packed network (numpy arrays)

| key | type and shape | what |
|---|---|---|
| `cfg` | text (JSON) | D (width), L (blocks), H (heads), FF (width of the MLP), ctx (context), ternary, training settings |
| `emb` | float16 [256, D] | one row per byte |
| `g:b<i>.n1`, `g:b<i>.n2`, `g:nf` | float32 [D] | gains of the norms |
| `t:<matrix>` | uint8 | trits of the matrix [M, N] in row order (row = output), five to a byte, first trit lowest: byte = a0 + 3 a1 + 9 a2 + 27 a3 + 81 a4 with a = trit + 1; the last byte is filled with zeros |
| `s:<matrix>` | float16 [M, N/128] | one scale per output and group of 128 inputs |
| `shape:<matrix>` | int32 [2] | M, N |
| `w:<matrix>` | float16 [M, N] | only in the full-precision reference: the weights themselves |

Matrices: `b<i>.q`, `b<i>.k`, `b<i>.v`, `b<i>.o`, `b<i>.gate`, `b<i>.up`, `b<i>.down` for blocks i = 0 ... L-1, and `head`.
The weight of output m and input n is `trit[m, n] * s[m, n // 128]`.

## The forward pass (all arithmetic in 32-bit floats; whole numbers where said)

1. x = emb[byte] for every position (as float32).
2. For every block i = 0 ... L-1:
   - h = n1(x), where n(x) = x / sqrt(mean over the D values of x^2 + 1e-6) * gain.
   - Q = q(h), K = k(h), V = v(h): three ternary matrices on the same input (see 4).
   - Split Q, K, V into H heads of hd = D / H values (head j holds values j*hd ... j*hd + hd - 1).
   - Rotary positions on Q and K: for position p and j = 0 ... hd/2 - 1, angle = p / 10000^(2j / hd); with a = value j and
     b = value j + hd/2 of a head: a' = a cos(angle) - b sin(angle), b' = a sin(angle) + b cos(angle).
   - Causal attention per head: softmax over positions p' <= p of (Q_p . K_p') / sqrt(hd), times V; heads joined again.
   - x = x + o(attention output).
   - h = n2(x); x = x + down( silu(gate(h)) * up(h) ), silu(u) = u / (1 + exp(-u)).
3. logits = head(nf(x)); the next byte has probabilities softmax(logits).
4. A ternary matrix y = M(x) on an input x of N values: cut x into blocks of 32 values. For each block: d = max |x| / 255
   (d = 1 if the block is all zero); q = 2 * round((x / d + 255) / 2) - 255, kept within -255 ... 255 (odd whole numbers;
   round half to even, as numpy.rint and torch.round do). Block sum U = sum over the 32 inputs of trit * q (a whole
   number). y[m] = sum over blocks b of s[m, b // 4] * d[b] * U[m, b].
   (The tests of lane err with version D1 use the Q8_0 form instead: d = max |x| / 127, q = round(x / d) within -127 ... 127.)
5. The reference `full.npz` has no 8-bit blocks and no trits: y = W x with W = `w:<matrix>`.

## Positions

`positions8.json` lists 16 windows (two per Part, from the last tenth of each Part, which the training never saw). A window is
257 bytes from `first_byte` of the named file; the network reads its first 256 bytes, and positions 128 ... 255 are scored
(target = the next byte). That gives 2,048 scored positions. Results of lane err are means over these positions.
Numbers to compare with are in `..\result_err.json` under `network` (loss on these positions and the first logits of window 0).

## How exactly a rebuilt pass can agree (read this before comparing)

The 8-bit blocks round every input of every matrix. A difference in the last place of a 32-bit number can turn one 8-bit
value over, and that change travels on. Measured on `ternary.npz` (`..\out\t_round8_ternary.json`, 4 windows, 1,024
positions): moving the embedding by one part in 10^7 moves the output by a mean KL of 2.5e-5 (same top byte at 99.7 %); the
same numpy pass in 64-bit and in 32-bit floats differs by 7.0e-5; lane err's 32-bit engine against a 64-bit pass by 7.4e-5
(99.6 %). With the engine's own 8-bit values put into the 64-bit pass, the two agree to a KL of 5e-13 (largest logit
difference 1.2e-5). So: compare a rebuilt pass either with the 8-bit values held fixed, or by statistics of the error
effects, not logit by logit. The clean output of this network is fixed only to a KL of about 1e-5 to 1e-4 by its arithmetic.

## Where the errors go in

Errors of the unit are added to the block sums U of step 4 (lane arch's `error_model.json`, how_to_inject). A wrong read of a
row of 16 cells in slot m (version D16, sign input, parity known) changes U by plus or minus 2 * 2^m (in units of d of the odd
form). An unrounded read (version A8) adds normal noise of 255 * sigma_cell * sqrt(32) to U. Unequal arms add to U the sum over
the row's cells of (cell error in steps) * (the cell's digit in slot m) * 2^m, rounded by the version's decoding.
