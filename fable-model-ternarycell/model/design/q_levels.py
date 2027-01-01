# -*- coding: utf-8 -*-
"""q_levels.py (lane design, addition to PLAN8 Section 4, 3 (e)): input codes when not the noise of the arms but the reader's number of levels sets the size of a row.
A reader that can tell M levels apart: the largest row whose valid counts are at most M, and the multiply-accumulate bits of one read.  Arithmetic, no run.  Writes q_levels.json.
   bursts on or off: counts -K ... K, 2 K + 1 levels, K bits;   sign with parity: K + 1 valid counts (n is known), K bits;   two bits, sizes from zero: -3K ... 3K in thirds, 6 K + 1 levels, 2 K bits;   two bits, signed sizes with parity: 3 K + 1 valid counts, 2 K bits."""
import json
import os

out = []
for M in (2, 3, 4, 5, 8, 9, 16, 17, 32, 33, 64, 128):
    r = dict(levels=M, on_or_off=max(0, (M - 1) // 2), sign_parity=M - 1, two_bits_from_zero=2 * ((M - 1) // 6), two_bits_signed_parity=2 * ((M - 1) // 3))
    out.append(r)
    print("reader with %3d levels: bits per read: on or off %3d (K %d), sign and parity %3d (K %d), two bits from zero %3d (K %d), two bits signed and parity %3d (K %d)" % (M, r["on_or_off"], r["on_or_off"], r["sign_parity"], M - 1, r["two_bits_from_zero"], (M - 1) // 6, r["two_bits_signed_parity"], (M - 1) // 3))
json.dump(dict(what=__doc__, label="arithmetic", unit="ternary weight times input bit, per read", rows=out), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "q_levels.json"), "w"), indent=1)
